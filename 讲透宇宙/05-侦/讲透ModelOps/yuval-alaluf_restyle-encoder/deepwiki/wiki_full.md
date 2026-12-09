# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This page provides a comprehensive overview of the ReStyle encoder system, which implements a residual-based StyleGAN inversion technique through iterative refinement. ReStyle is designed to accurately transform real images into StyleGAN's latent space while maintaining editability for downstream tasks.

For installation instructions, see [Installation & Setup](#1.1).

## What is ReStyle?

ReStyle is a framework that extends existing StyleGAN encoder architectures by introducing an iterative refinement mechanism. Instead of directly predicting the final latent code of an image in a single pass (as in traditional encoders), ReStyle predicts residuals that progressively refine the latent representation over multiple iterations.

```mermaid
flowchart TD
    A["Input Image"] --> B["ReStyle Framework"]
    B --> C["Iterative Refinement Cycle"]
    C --> D["Final Latent Code"]
    D --> E["StyleGAN Generator"]
    E --> F["Reconstructed Image"]
    
    subgraph "ReStyle Framework"
        G["Base Encoder (pSp or e4e)"]
        H["Residual Prediction"]
        I["Latent Update Mechanism"]
    end
    
    subgraph "Applications"
        J["Image Inversion"]
        K["Semantic Editing"]
        L["Toonification"]
        M["Animation"]
    end
    
    D --> J
    D --> K
    D --> L
    D --> M
```

Sources: [README.md:3-4](), [README.md:22-24]()

## Key Capabilities

ReStyle offers several key capabilities:

1. **Improved Inversion Accuracy**: Achieves higher reconstruction quality compared to single-pass encoder methods
2. **Minimal Inference Time Increase**: Maintains reasonable inference speed despite the iterative approach
3. **Support for Multiple Encoders**: Compatible with both pSp and e4e encoder architectures
4. **Domain Versatility**: Works across multiple domains including faces, cars, churches, and animals
5. **Encoder Bootstrapping**: Enables cross-domain image translation (e.g., toonification) without paired training data

```mermaid
graph TD
    subgraph "Supported Domains"
        A["FFHQ (Human Faces)"]
        B["Stanford Cars"]
        C["LSUN Church"]
        D["LSUN Horse"]
        E["AFHQ Wild (Animals)"]
    end
    
    subgraph "Encoder Architectures"
        F["pSp (Pixel2Style2Pixel)"]
        G["e4e (Encoder for Editing)"]
    end
    
    subgraph "ReStyle Framework"
        H["Iterative Refinement"]
        I["Residual Learning"]
    end
    
    F --> H
    G --> H
    H --> J["ReStyle-pSp"]
    H --> K["ReStyle-e4e"]
    
    J --> A
    J --> B
    J --> C
    J --> D
    J --> E
    K --> A
    K --> B
    K --> C
    K --> D
    K --> E
```

Sources: [README.md:63-85]()

## System Architecture

The ReStyle system consists of several interconnected components:

```mermaid
graph TD
    A["Input Image"] --> B["Image Preprocessing"]
    B --> C["ReStyle Encoder"]
    
    subgraph "ReStyle Encoder"
        D["Input + Previous Output Concatenation"] --> E["Base Encoder (pSp/e4e)"]
        E --> F["Latent Code Prediction"]
        F --> G["StyleGAN Generator"]
        G --> H["Generated Output"]
        H --> I["Iterative Feedback"]
        I --> D
    end
    
    C --> J["Final Latent Code (W+)"]
    J --> K["StyleGAN Generator"]
    K --> L["Final Reconstructed Image"]
    J --> M["Latent Space Editing"]
    M --> K
```

Sources: [README.md:22-24](), [README.md:127-133]()

## Iterative Refinement Process

The core innovation of ReStyle is its iterative refinement process. This works as follows:

1. Initially, the system starts with an average latent code or a predefined initialization
2. The current latent code is used to generate an intermediate output image
3. The original input image is concatenated with this generated image
4. This concatenated input is fed to the encoder to predict a residual
5. The residual is applied to update the current latent estimate
6. Steps 2-5 are repeated for a predefined number of iterations (typically 3-5)

```mermaid
sequenceDiagram
    participant Input as "Input Image"
    participant Encoder as "Encoder (pSp/e4e)"
    participant Latent as "Latent Code W+"
    participant Generator as "StyleGAN Generator"
    participant Output as "Output Image"
    
    Note over Latent: Initialize with average latent
    
    loop N iterations
        Generator->>Output: Generate image from current latent
        Input->>Encoder: Concatenate input + current output
        Encoder->>Latent: Predict residual
        Latent->>Latent: Update latent estimation
    end
    
    Latent->>Generator: Final latent code
    Generator->>Output: Final reconstruction
```

Sources: [README.md:140-157](), [README.md:267-267]()

## Training Pipeline

The ReStyle training process follows these steps:

1. Load dataset and initialize the chosen encoder (pSp or e4e)
2. Initialize the training coach with appropriate loss functions
3. For each training batch:
   - Perform N iterative steps (typically 5)
   - For each step, concatenate the input image with the previous output
   - Compute losses (LPIPS, L2, ID Loss, etc.)
   - Backpropagate and update parameters
4. Validate and save checkpoints periodically

```mermaid
flowchart TD
    A["Dataset Loading"] --> B["Model Initialization"]
    B --> C["Choose Encoder Type"]
    C -->|"pSp"| D["pSp Encoder"]
    C -->|"e4e"| E["e4e Encoder"]
    D --> F["Coach Initialization"]
    E --> F
    F --> G["Iterative Training Loop"]
    
    subgraph "Training Iteration"
        H["Batch Processing"] --> I["Iterative Steps (N=5)"]
        I --> J["Concat Input + Previous Output"]
        J --> K["Forward Pass"]
        K --> L["Loss Computation"]
        L --> M["Backward Pass"]
        M --> N["Parameter Update"]
    end
    
    G --> O["Validation"]
    O --> P["Checkpoint Saving"]
    P --> G
```

Sources: [README.md:154-202]()

## Inference Pipeline

During inference, the ReStyle system applies the following steps:

1. Load a pre-trained model (ReStyle-pSp or ReStyle-e4e)
2. For each input image:
   - Initialize with average latent or zero tensor
   - Perform N iterative refinement steps (typically 3-5)
   - For each step, concatenate the input with previous output
   - Update the latent code prediction
3. Generate the final output using the refined latent code
4. Optionally perform latent space manipulations for editing

```mermaid
graph TD
    A["Input Image"] --> B["Load Pre-trained Model"]
    B --> C["Initialize Latent Code"]
    C --> D["Iterative Refinement Loop"]
    
    subgraph "Iterative Refinement"
        E["Generate Current Output"] --> F["Concatenate Input + Current Output"]
        F --> G["Predict Residual"]
        G --> H["Update Latent Code"]
        H --> E
    end
    
    D --> I["Final Latent Code W+"]
    I --> J["StyleGAN Generator"]
    J --> K["Final Output Image"]
    
    I --> L["Optional: Latent Editing"]
    L --> J
```

Sources: [README.md:228-242](), [README.md:260-267]()

## Applications

ReStyle supports several applications through its accurate latent code representations:

1. **Image Inversion**: Converting real images into the StyleGAN latent space
2. **Semantic Editing**: Manipulating facial attributes like age, pose, and smile using InterFaceGAN directions
3. **Toonification**: Converting real faces to cartoon-like renderings using encoder bootstrapping
4. **Animation**: Creating smooth transitions between images through latent space interpolation

### Encoder Bootstrapping

A notable application is encoder bootstrapping for toonification, which works as follows:

1. Use an FFHQ-trained ReStyle encoder to convert a real face to FFHQ latent space
2. Use the obtained latent code as initialization for a Toonify-domain encoder
3. The Toonify encoder refines this latent code to fit the toonified domain
4. Generate the final toonified image using a Toonify generator

```mermaid
graph LR
    A["Real Face Image"] --> B["FFHQ ReStyle Encoder"]
    B --> C["FFHQ Latent Code"]
    C --> D["Toonify ReStyle Encoder"]
    D --> E["Toonify Latent Code"]
    E --> F["Toonify Generator"]
    F --> G["Toonified Image"]
```

Sources: [README.md:337-356]()

## Available Models

The repository provides pre-trained ReStyle models for both pSp and e4e encoders across various domains:

| Encoder Type | Domains |
|--------------|---------|
| ReStyle-pSp  | FFHQ, Stanford Cars, LSUN Church, AFHQ Wild |
| ReStyle-e4e  | FFHQ, Stanford Cars, LSUN Church, AFHQ Wild, LSUN Horse |

Sources: [README.md:63-85]()

## Model Architecture Differences

### ReStyle-pSp vs. ReStyle-e4e

While both models use the iterative refinement approach of ReStyle, they differ in their base architecture:

1. **ReStyle-pSp**:
   - Uses the Pixel2Style2Pixel mapping approach
   - Better for general image reconstruction quality
   - Training flags: `--encoder_type=BackboneEncoder` (for faces) or `--encoder_type=ResNetBackboneEncoder` (for other domains)

2. **ReStyle-e4e**:
   - Uses progressive training and additional regularization
   - Optimized for editability while maintaining reasonable reconstruction
   - Training flags: `--encoder_type=ProgressiveBackboneEncoder` (for faces) or `--encoder_type=ResNetProgressiveBackboneEncoder` (for other domains)

Sources: [README.md:205-216]()

---

# Page: Installation & Setup

# Installation & Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [cog.yaml](cog.yaml)
- [configs/paths_config.py](configs/paths_config.py)
- [predict.py](predict.py)

</details>



This document provides a comprehensive guide for installing and setting up the ReStyle Encoder system on your machine. It covers environment configuration, dependency installation, and pretrained model preparation. For system architecture details, see [System Architecture](#2), and for inference and usage instructions, see [Inference](#5).

## System Requirements

Before proceeding with installation, ensure your system meets the following requirements:

- **Operating System**: Linux or macOS
- **Hardware**: NVIDIA GPU with CUDA and CuDNN support
- **Software**: Python 3.8 or higher

> Note: While CPU-only execution may be possible with code modifications, it is not officially supported.

Sources: [README.md:53-56]()

## Environment Setup

The ReStyle Encoder system requires a specific Python environment with several dependencies. The recommended setup method is using Anaconda/Miniconda.

### Installation Flow

```mermaid
flowchart TD
    A["Clone Repository"] --> B["Create Conda Environment"]
    B --> C["Install Dependencies"]
    C --> D["Download Pretrained Models"]
    D --> E["Configure Path Settings"]
    E --> F["Verify Installation"]
```

### Step 1: Clone the Repository

First, clone the ReStyle Encoder repository from GitHub:

```bash
git clone https://github.com/yuval-alaluf/restyle-encoder.git
cd restyle-encoder
```

### Step 2: Create Conda Environment

Create and activate a new Conda environment using the provided environment file:

```bash
conda env create -f environment/restyle_env.yaml
conda activate restyle_env
```

Alternatively, you can manually create an environment with the required packages listed in the Python packages section below.

Sources: [README.md:58-61](), [cog.yaml:11-24]()

### Step 3: Install Dependencies

The ReStyle system requires several Python packages. If you created the environment from the YAML file, these should already be installed. For reference, here are the core dependencies:

| Package | Version | Purpose |
|---------|---------|---------|
| torch | 1.8.0 | Deep learning framework |
| torchvision | 0.9.0 | Computer vision utilities |
| dlib | 19.22.1 | Face detection and alignment |
| scipy | 1.4.1 | Scientific computing |
| numpy | 1.21.1 | Numerical operations |
| Pillow | 8.3.1 | Image processing |
| opencv-python | 4.5.3.56 | Computer vision operations |
| matplotlib | 3.1.3 | Visualization |
| tensorboard | 2.2.1 | Training visualization |

If installing manually, you can install these packages using pip:

```bash
pip install torch==1.8.0 torchvision==0.9.0 dlib==19.22.1 scipy==1.4.1 numpy==1.21.1 Pillow==8.3.1 opencv-python==4.5.3.56 matplotlib==3.1.3 tensorboard==2.2.1
```

Some systems may require additional system packages for dlib installation:

```bash
apt-get install cmake libgl1-mesa-glx libglib2.0-0
```

Sources: [cog.yaml:5-24]()

## Downloading Pretrained Models

The ReStyle system requires pretrained models for operation. These include StyleGAN generators, encoder models, and auxiliary models for face alignment and loss computation.

### Model Component Relationships

```mermaid
graph TD
    subgraph "Required Models"
        A["ReStyle Encoders"] --> A1["ReStyle-pSp Encoders"]
        A --> A2["ReStyle-e4e Encoders"]
        B["StyleGAN Generators"] --> B1["FFHQ Generator"]
        B --> B2["Cars Generator"]
        B --> B3["Church Generator"]
        B --> B4["Horse Generator"]
        B --> B5["AFHQ Wild Generator"]
        B --> B6["Toonify Generator"]
        C["Auxiliary Models"] --> C1["IR-SE50 Model"]
        C --> C2["ResNet-34 Model"]
        C --> C3["MoCo v2 Model"]
        C --> C4["MTCNN Models"]
        C --> C5["Shape Predictor"]
    end
    
    subgraph "Application Combinations"
        D["Face Inversion"] --> A1
        D --> A2
        D --> B1
        D --> C1
        D --> C5
        
        E["Car Inversion"] --> A1
        E --> A2
        E --> B2
        E --> C2
        E --> C3
        
        F["Toonification"] --> A1
        F --> B1
        F --> B6
        F --> C1
        F --> C5
    end
```

### Step 1: Create Directory for Pretrained Models

First, create a directory to store all pretrained models:

```bash
mkdir -p pretrained_models
```

### Step 2: Download ReStyle Encoder Models

Download the required encoder models based on your intended application domain:

#### ReStyle-pSp Models

| Domain | Download Link |
|--------|---------------|
| FFHQ (Faces) | [Link provided in README](https://drive.google.com/file/d/1sw6I2lRIB0MpuJkpc8F5BJiSZrc0hjfE/view?usp=sharing) |
| Stanford Cars | [Link provided in README](https://drive.google.com/file/d/1zJHqHRQ8NOnVohVVCGbeYMMr6PDhRpPR/view?usp=sharing) |
| LSUN Church | [Link provided in README](https://drive.google.com/file/d/1bcxx7mw-1z7dzbJI_z7oGpWG1oQAvMaD/view?usp=sharing) |
| AFHQ Wild | [Link provided in README](https://drive.google.com/file/d/1GyFXVTNDUw3IIGHmGS71ChhJ1Rmslhk7/view?usp=sharing) |

#### ReStyle-e4e Models

| Domain | Download Link |
|--------|---------------|
| FFHQ (Faces) | [Link provided in README](https://drive.google.com/file/d/1e2oXVeBPXMQoUoC_4TNwAWpOPpSEhE_e/view?usp=sharing) |
| Stanford Cars | [Link provided in README](https://drive.google.com/file/d/1v6Yi-Yne6JX0Pyas6XPS83IzKKUvCe8r/view?usp=sharing) |
| LSUN Church | [Link provided in README](https://drive.google.com/file/d/1sCRzbM1fGTgTbWO87jP_rxApw-tS0CH_/view?usp=sharing) |
| AFHQ Wild | [Link provided in README](https://drive.google.com/file/d/1HQlUPKirShHyL3kGnwVRjhfcb-j9s4V3/view?usp=sharing) |
| LSUN Horse | [Link provided in README](https://drive.google.com/file/d/19_sUpTYtJmhSAolKLm3VgI-ptYqd-hgY/view?usp=sharing) |

Sources: [README.md:70-86]()

### Step 3: Download StyleGAN Generators and Auxiliary Models

For complete functionality, you'll need to download the appropriate StyleGAN generators and auxiliary models:

#### StyleGAN Generators

| Domain | Download Link |
|--------|---------------|
| FFHQ | [Link provided in README](https://drive.google.com/file/d/1EM87UquaoQmk17Q8d5kYIAHqu0dkYqdT/view?usp=sharing) |
| LSUN Car | [Link provided in README](https://drive.google.com/file/d/1UmMHHB3DU1trTB8_9Fjkck5ZwArnD81B/view?usp=sharing) |
| LSUN Church | [Link provided in README](https://drive.google.com/file/d/1ZSZOFtw5wZfPhWEzHFB9LI__bikaHsn6/view?usp=sharing) |
| LSUN Horse | [Link provided in README](https://drive.google.com/file/d/1bM7ms1tWCucnySjiS6-NNrPJGDkqQQWi/view?usp=sharing) |
| AFHQ Wild | [Link provided in README](https://drive.google.com/file/d/1z6IVVaCJuFTksKwp1CM3emWOVHbrBip-/view?usp=sharing) |
| Toonify | [Link provided in README](https://drive.google.com/file/d/1r3XVCt_WYUKFZFxhNH-xO2dTtF6B5szu/view?usp=sharing) |

#### Auxiliary Models

| Model | Purpose | Download Link |
|-------|---------|---------------|
| IR-SE50 | ID loss and encoder backbone for faces | [Link provided in README](https://drive.google.com/file/d/1KW7bjndL3QG3sxBbZxreGHigcCCpsDgn/view?usp=sharing) |
| ResNet-34 | Encoder backbone initialization | [Link provided in README](https://download.pytorch.org/models/resnet34-333f7ec4.pth) |
| MoCov2 | Loss computation for non-facial domains | [Link provided in README](https://drive.google.com/file/d/18rLcNGdteX5LwT7sv_F7HWr12HpVEzVe/view) |
| CurricularFace | ID similarity computation | [Link provided in README](https://drive.google.com/file/d/1f4IwVa2-Bn9vWLwB-bUwm53U_MlvinAj/view?usp=sharing) |
| MTCNN | Face detection for ID similarity metrics | [Link provided in README](https://drive.google.com/file/d/1tJ7ih-wbCO6zc3JhI_1ZGjmwXKKaPlja/view?usp=sharing) |
| Shape Predictor | Face alignment | [Link to dlib's model](http://dlib.net/files/shape_predictor_68_face_landmarks.dat.bz2) |

Sources: [README.md:92-102](), [cog.yaml:30-31]()

### Step 4: Place Models in the Correct Location

After downloading, place all models in the `pretrained_models` directory. MTCNN models should be extracted to a subdirectory:

```bash
mkdir -p pretrained_models/mtcnn
# Place pnet.npy, rnet.npy, onet.npy in this directory
```

For the shape predictor, you need to extract it from the bz2 file:

```bash
bzip2 -dk shape_predictor_68_face_landmarks.dat.bz2
mv shape_predictor_68_face_landmarks.dat pretrained_models/
```

## Configuration

### Setting Up Paths

The file `configs/paths_config.py` contains the paths to all models and datasets. Update this file to point to the correct locations of your models:

```python
model_paths = {
    'ir_se50': 'pretrained_models/model_ir_se50.pth',
    'resnet34': 'pretrained_models/resnet34-333f7ec4.pth',
    'stylegan_ffhq': 'pretrained_models/stylegan2-ffhq-config-f.pt',
    # Update other paths as needed
}
```

If you're using datasets for training, also update the dataset paths:

```python
dataset_paths = {
    'ffhq': '/path/to/ffhq/dataset',
    'celeba_test': '/path/to/celeba_test/dataset',
    # Update other paths as needed
}
```

Sources: [configs/paths_config.py:1-33]()

## Verifying Installation

To verify that your installation works correctly:

1. Try running the inference script with a pretrained model on a test image:

```bash
python scripts/inference_iterative.py \
--exp_dir=experiment/test_run \
--checkpoint_path=pretrained_models/restyle_psp_ffhq_encode.pt \
--data_path=./test_images \
--test_batch_size=1 \
--test_workers=1 \
--n_iters_per_batch=5
```

2. Or run one of the provided Colab notebooks:
   - Inference Playground: For basic inference
   - Animations Playground: For creating interpolation animations

Sources: [README.md:220-226](), [README.md:230-240]()

## Installation Structure

```mermaid
graph TD
    subgraph "Repository Structure"
        A["restyle-encoder/"] --> B["configs/"]
        A --> C["pretrained_models/"]
        A --> D["models/"]
        A --> E["scripts/"]
        A --> F["environment/"]
        A --> G["notebooks/"]
    end
    
    subgraph "Pretrained Models Directory"
        C --> H["StyleGAN generators (.pt)"]
        C --> I["ReStyle encoders (.pt)"]
        C --> J["Auxiliary models"]
        J --> K["IR-SE50, ResNet-34"]
        J --> L["MTCNN/"]
        J --> M["shape_predictor_68_face_landmarks.dat"]
    end
    
    subgraph "Execution Path"
        N["Create environment"] --> O["Download models"]
        O --> P["Configure paths"]
        P --> Q["Run inference scripts"]
    end
```

## Docker Installation (Alternative)

If you prefer to use Docker, the ReStyle system provides a Cog-based Docker image:

1. Install [Cog](https://github.com/replicate/cog)
2. Build the Docker image:

```bash
cog build
```

3. Run the prediction:

```bash
cog predict -i input=@path/to/image.jpg -i encoding_type=faces -i num_iterations=5
```

The Cog configuration includes all necessary dependencies and automatically downloads the shape predictor model.

Sources: [cog.yaml:1-32](), [predict.py:1-248]()

## Troubleshooting

Here are some common issues and their solutions:

1. **CUDA/GPU issues**: Ensure NVIDIA drivers and CUDA toolkit are installed and compatible with PyTorch 1.8.0.

2. **dlib installation failures**: Make sure you have CMake installed. On Ubuntu:
   ```bash
   apt-get install cmake
   ```

3. **Missing models**: Double-check the paths in `configs/paths_config.py` and ensure all downloaded models match the expected filenames.

4. **Shape predictor download issue**: If the dlib website is down, you can find alternative sources or use the one downloaded by the Cog configuration.

Sources: [cog.yaml:5-10](), [cog.yaml:30-31]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [cog.yaml](cog.yaml)
- [models/encoders/restyle_e4e_encoders.py](models/encoders/restyle_e4e_encoders.py)
- [models/mtcnn/mtcnn_pytorch/src/detector.py](models/mtcnn/mtcnn_pytorch/src/detector.py)
- [predict.py](predict.py)

</details>



## Purpose and Scope

This document describes the high-level architecture of the ReStyle encoder system, a residual-based StyleGAN inversion framework that employs iterative refinement to accurately encode real images into the StyleGAN latent space. The system applies this iterative refinement approach to two different base encoder architectures: pSp (Pixel2Style2Pixel) and e4e (Encoder for Editing). 

For more details about the core concepts behind ReStyle, see [Core Concepts & Technology](#2.1). For specific details on the model implementations, see [Model Architecture](#3).

## System Overview

```mermaid
graph TD
    subgraph "Input Processing"
        A["Input Image"] --> B["Face Alignment"]
        B --> C["Image Transformation"]
    end
    
    subgraph "ReStyle Framework"
        C --> D["Initial Latent Prediction"]
        D --> E["StyleGAN Generator"]
        E --> F["Generated Image"]
        F --> G["Concat Input + Generated"]
        G --> H["Residual Prediction"]
        H --> I["Update Latent"]
        I --> E
    end
    
    subgraph "Output"
        I --> J["Final Latent Code"]
        E --> K["Final Output Image"]
    end
    
    style D fill:#f5f5f5,stroke:#333
    style H fill:#f5f5f5,stroke:#333
    style I fill:#f5f5f5,stroke:#333
```

The ReStyle framework implements a novel approach to StyleGAN inversion by iteratively refining latent code predictions. Unlike traditional encoders that attempt to predict the final latent code in a single pass, ReStyle provides incremental updates by encoding the residual between the current estimation and the target image.

Sources: [README.md:22-24](), [predict.py:117-124]()

## Core Components

```mermaid
flowchart LR
    subgraph "ReStyle Encoder System"
        A["Input Processing"] --> B["Encoder Module"]
        B --> C["Latent Code W+"]
        C --> D["StyleGAN Generator"]
        D --> E["Output Image"]
        
        F["Iterative Refinement Loop"] -.- B
        F -.- C
        F -.- D
        
        subgraph "Encoder Variants"
            G["pSp Encoder"]
            H["e4e Encoder"]
        end
        
        G -.- B
        H -.- B
    end
```

The system consists of these primary components:

1. **Input Processing Module**: Handles image loading, alignment (for faces), and transformation.
2. **Encoder Module**: Maps images to StyleGAN latent codes, with two variants:
   - **pSp Encoder**: Optimized for reconstruction quality
   - **e4e Encoder**: Optimized for editability with progressive learning
3. **StyleGAN Generator**: Pretrained generator that produces images from latent codes
4. **Iterative Refinement Mechanism**: Core innovation that enables progressive improvement of inversion

Sources: [README.md:62-86](), [models/encoders/restyle_e4e_encoders.py:32-149]()

## Component Interaction and Data Flow

```mermaid
sequenceDiagram
    participant User
    participant Preprocessor
    participant Encoder
    participant Generator
    
    User->>Preprocessor: Input Image
    Preprocessor->>Preprocessor: Align faces (if applicable)
    Preprocessor->>Preprocessor: Apply transformations
    Preprocessor->>Encoder: Transformed Image
    
    rect rgb(240, 240, 240)
        Note over Encoder,Generator: Iterative Refinement Loop
        Encoder->>Encoder: Get average image
        loop n_iters_per_batch times
            Encoder->>Encoder: Predict latent code
            Encoder->>Generator: Feed latent code
            Generator->>Encoder: Return generated image
            Encoder->>Encoder: Concat input + generated
            Encoder->>Encoder: Predict residual
        end
    end
    
    Encoder->>Generator: Final latent code
    Generator->>User: Final output image
```

The data flow in the ReStyle system follows these steps:

1. **Image Preprocessing**:
   - For facial domains, the system uses alignment via facial landmarks detection
   - Images are transformed to the appropriate size and normalized

2. **Initial Latent Prediction**:
   - The encoder generates an initial latent code estimate

3. **Iterative Refinement**:
   - The current latent code is passed to the StyleGAN generator
   - The resulting image is concatenated with the input image
   - This combined input is fed back to the encoder to predict a residual
   - The latent code is updated and the process repeats for a fixed number of iterations

4. **Final Output Generation**:
   - After completing the specified number of iterations, the final latent code is used to generate the output image

Sources: [predict.py:82-142](), [predict.py:217-229]()

## Domain-Specific Architectures

ReStyle adapts its architecture based on the specific domain:

```mermaid
graph TD
    A["ReStyle Framework"] --> B["Human Faces Domain"]
    A --> C["Non-Facial Domains"]
    
    B --> D["MTCNN Face Alignment"]
    B --> E["IRSE-50 Backbone"]
    B --> F["ID Loss"]
    
    C --> G["No Specific Alignment"]
    C --> H["ResNet-34 Backbone"]
    C --> I["MoCo-based Similarity Loss"]
    
    D --> J["Encoder Input"]
    E --> J
    G --> J
    H --> J
    
    J --> K["ReStyle Iterative Process"]
    
    F --> L["Training Objective"]
    I --> L
```

1. **Human Facial Domain**:
   - Uses MTCNN for face alignment
   - Employs an IRSE-50 backbone encoder
   - Utilizes identity preservation loss during training

2. **Non-Facial Domains** (cars, churches, horses):
   - Uses a ResNet-34 backbone encoder
   - Employs MoCo-based similarity loss instead of identity loss
   - Different output resolutions based on domain (e.g., 512x384 for cars)

Sources: [README.md:205-216](), [models/mtcnn/mtcnn_pytorch/src/detector.py:8-125]()

## Encoder Bootstrapping Architecture

```mermaid
graph LR
    A["Input Image"] --> B["Face Alignment"]
    B --> C["Domain A Encoder<br>(e.g., FFHQ)"]
    C --> D["Latent Code A"]
    D --> E["Domain B Encoder<br>(e.g., Toonify)"]
    E --> F["Latent Code B"]
    F --> G["Domain B Generator"]
    G --> H["Output Image<br>(e.g., Toonified Face)"]
    
    subgraph "Domain A Refinement"
        I["Iterative Refinement"]
        I -.- C
    end
    
    subgraph "Domain B Refinement"
        J["Iterative Refinement"]
        J -.- E
    end
```

Encoder bootstrapping is a technique introduced in ReStyle that enables cross-domain image translation without paired training data:

1. A source domain encoder (e.g., trained on FFHQ faces) encodes the input image to get an initial latent code
2. This latent code is used as input to a target domain encoder (e.g., trained on toonified faces)
3. The resulting latent code is fed to the target domain's StyleGAN generator
4. The process can apply iterative refinement at each stage

This approach is particularly effective for applications like toonification, where the goal is to transform a realistic face into a cartoon style while preserving identity and structure.

Sources: [README.md:337-370](), [predict.py:144-204]()

## Implementation Details

### ReStyle with pSp vs e4e

The ReStyle framework can be implemented with either pSp or e4e as the underlying encoder architecture:

| Feature | ReStyle-pSp | ReStyle-e4e |
|---------|-------------|-------------|
| **Primary Goal** | High reconstruction quality | Better editability |
| **Encoder Type** | BackboneEncoder or ResNetBackboneEncoder | ProgressiveBackboneEncoder or ResNetProgressiveBackboneEncoder |
| **W-space Mapping** | Direct mapping to W+ | Progressive training for more disentangled latent codes |
| **Additional Losses** | LPIPS, L2, ID (for faces) | LPIPS, L2, ID (for faces), Delta regularization, W-discriminator |
| **Training Complexity** | Simpler training | Progressive training strategy |

Both variants maintain the core ReStyle iterative refinement mechanism but differ in how they map to the StyleGAN latent space and their optimization objectives.

Sources: [README.md:155-178](), [README.md:180-203]()

### Inference Process

During inference, the ReStyle system follows these steps:

1. Load the pretrained encoder model (either pSp or e4e variant)
2. Preprocess the input image (alignment for faces, resizing, normalization)
3. Get the average latent code as a starting point
4. Run iterative refinement for a specified number of iterations:
   - Generate an image from the current latent estimate
   - Concatenate the original input with the generated image
   - Predict a residual update to the latent code
   - Update the latent code
5. Generate the final output image using the refined latent code

The number of iterations can be adjusted based on the desired quality/speed tradeoff, with 5 iterations being the default for face domains and 1-2 iterations for toonification.

Sources: [predict.py:54-77](), [predict.py:82-142]()

## System Configuration and Integration

The ReStyle system integrates several key components that must work together:

```mermaid
graph TD
    subgraph "Model Components"
        A["StyleGAN2 Generator"] --> B["ReStyle Encoder"]
        C["Auxiliary Models<br>(IR-SE50, MTCNN, etc.)"] --> B
    end
    
    subgraph "Data Processing"
        D["Dataset Preparation"] --> E["Training Pipeline"]
        F["Face Alignment"] --> G["Inference Pipeline"]
    end
    
    subgraph "Application Layer"
        H["Image Inversion"] --> I["Applications"]
        J["Latent Editing"] --> I
        K["Toonification"] --> I
        L["Animation"] --> I
    end
    
    B --> E
    B --> G
    G --> H
    G --> J
    G --> K
    G --> L
```

The system requires configuration of:

1. **Model Paths**: Locations of pretrained StyleGAN generators and encoders
2. **Domain-Specific Settings**: Different configurations for faces, cars, churches, etc.
3. **Inference Parameters**: Number of iterations, batch size, etc.
4. **Optional Components**: For applications like face alignment, editing, or toonification

These configurations are typically specified through command-line arguments or configuration files.

Sources: [README.md:62-104](), [cog.yaml:1-32]()

## Summary

The ReStyle architecture represents a significant advancement in StyleGAN inversion by introducing an iterative refinement mechanism that progressively improves latent code accuracy. By building on existing encoder architectures (pSp and e4e) and incorporating the iterative approach, ReStyle achieves both better reconstruction quality and improved editability.

The system is highly adaptable to different domains through specialized backbones and loss functions, and extends to cross-domain applications through the encoder bootstrapping technique. Whether the goal is high-fidelity reconstruction or latent space manipulation, the ReStyle architecture provides an effective framework for StyleGAN encoding.

---

# Page: Core Concepts & Technology

# Core Concepts & Technology

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [models/encoders/restyle_e4e_encoders.py](models/encoders/restyle_e4e_encoders.py)
- [models/mtcnn/mtcnn_pytorch/src/detector.py](models/mtcnn/mtcnn_pytorch/src/detector.py)
- [scripts/encoder_bootstrapping_inference.py](scripts/encoder_bootstrapping_inference.py)

</details>



This document explains the fundamental concepts and technologies that power the ReStyle encoder system. It focuses on the key innovations that enable accurate StyleGAN inversion via iterative refinement, the underlying architectures, and the technical mechanisms that make the system effective. For details about the model implementations, see [Model Architecture](#3).

## 1. Core Framework Innovations

ReStyle introduces two key innovations to StyleGAN inversion that distinguish it from previous encoder-based approaches:

1. **Residual Learning** - Instead of directly predicting the final latent code in a single pass, the encoder predicts residuals (deltas) that refine the current latent estimate
2. **Iterative Refinement** - The inversion process runs for multiple iterations, with each step using the previous output as a reference for further refinement

These innovations work together to create a more accurate and robust inversion system.

```mermaid
flowchart LR
    subgraph "Traditional Encoder"
        A["Input Image"] --> B["Encoder"] --> C["W+ Latent"]
    end

    subgraph "ReStyle Approach"
        D["Input Image"] --> E["Concat"] --> F["Encoder"] --> G["Residual"] --> H["Add"]
        I["Previous Output Image"] --> E
        H --> J["Updated W+ Latent"]
        J --> K["StyleGAN"]
        K --> L["Output Image"]
        L -.-> I
    end
```

Sources: [README.md:3-20](), [scripts/encoder_bootstrapping_inference.py:113-141]()

## 2. Iterative Refinement Process

The most fundamental concept in ReStyle is the iterative refinement process. The system doesn't attempt to solve the inversion task in a single step; instead, it performs multiple iterations, each refining the previous result.

```mermaid
sequenceDiagram
    participant I as "Input Image"
    participant E as "Encoder"
    participant L as "Latent Code"
    participant G as "StyleGAN"
    participant O as "Output Image"
    
    Note over I,O: Initialization
    I ->> E: Input image + Average image
    E ->> L: Initial latent prediction
    L ->> G: Generate image
    G ->> O: First output
    
    Note over I,O: Iteration 1
    I ->> E: Input image + First output
    E ->> L: Update latent with residual
    L ->> G: Generate image
    G ->> O: Second output
    
    Note over I,O: Iteration 2+
    I ->> E: Input image + Previous output
    E ->> L: Update latent with residual
    L ->> G: Generate image 
    G ->> O: Refined output
```

### Technical Implementation

The iterative refinement process is implemented in the `run_on_batch` function, which performs the following steps:

1. **Initialization**: Uses the average face (or other domain-appropriate image) concatenated with the input image
2. **Forward Pass**: Passes the concatenated input through the encoder to get an initial latent code prediction
3. **Iterative Updates**: For each subsequent iteration:
   - Concatenates the input image with the previous output image
   - Predicts a residual to update the latent code
   - Generates a new output image using the updated latent

The latent code is progressively refined with each iteration, converging to a more accurate representation.

Sources: [scripts/encoder_bootstrapping_inference.py:113-141]()

## 3. Dual Encoder Architecture Support

ReStyle can work with two different encoder architectures, each with different advantages:

| Encoder | Optimized For | Key Characteristics |
|---------|---------------|---------------------|
| pSp | Reconstruction Quality | Better visual fidelity to input image |
| e4e | Editability | Better latent space disentanglement for editing |

Both encoder types implement the same iterative refinement concept but have architectural differences that affect their performance characteristics.

```mermaid
graph TD
    subgraph "ReStyle Framework"
        A["Input Image"] --> B["Input Preprocessing"]
        B --> C{"Encoder Type"}
        
        C -->|"pSp" Architecture| D["ReStyle + pSp"]
        C -->|"e4e" Architecture| E["ReStyle + e4e"]
        
        D --> F["Iterative Refinement"]
        E --> F
        
        F --> G["W+ Latent Code"]
        G --> H["StyleGAN Generator"]
        H --> I["Output Image"]
    end
```

Sources: [README.md:63-86]()

## 4. Residual-Based Learning

The residual-based approach is a key innovation of ReStyle. Rather than predicting the complete latent code directly, the system predicts residuals (deltas) that are added to the current latent estimate.

```mermaid
graph LR
    subgraph "Residual Learning Process"
        A["Initial Latent W0"] --> B["W"]
        C["Delta 1"] --> D(("+"))
        B --> D
        D --> E["Updated Latent W1"]
        F["Delta 2"] --> G(("+"))
        E --> G
        G --> H["Final Latent Wn"]
    end
```

This approach has several advantages:
- Easier to learn incremental changes than to predict the entire solution at once
- More robust to image variations and challenging cases
- Allows the model to self-correct previous errors

Sources: [models/encoders/restyle_e4e_encoders.py:81-88](), [models/encoders/restyle_e4e_encoders.py:140-148]()

## 5. Progressive Training

The e4e version of ReStyle employs a progressive training approach that gradually increases the complexity of the latent space representation. This is implemented through the `ProgressiveStage` enum in the encoder.

```mermaid
graph TD
    subgraph "Progressive Training Stages"
        A["WTraining"] --> B["Delta1Training"]
        B --> C["Delta2Training"]
        C --> D["..."]
        D --> E["Delta17Training"]
        E --> F["Inference"]
    end
```

During training, the model gradually learns to predict more delta values, starting with just the base latent code and progressively adding the ability to predict additional deltas. This is controlled by setting the appropriate `ProgressiveStage` on the encoder.

The progressive approach helps to disentangle the latent space, making it more suitable for editing operations after inversion.

Sources: [models/encoders/restyle_e4e_encoders.py:10-29](), [models/encoders/restyle_e4e_encoders.py:66-88]()

## 6. Encoder Bootstrapping

Encoder bootstrapping is a novel technique introduced with ReStyle that enables cross-domain translation, such as toonification, without requiring paired training data.

```mermaid
flowchart LR
    subgraph "Encoder Bootstrapping Pipeline"
        A["Real Face Image"] --> B["Domain A Encoder"]
        B --> C["Initial Latent"]
        C --> D["Domain B Encoder"]
        D --> E["Final Latent"]
        E --> F["StyleGAN B"]
        F --> G["Toonified Output"]
    end
```

The bootstrapping process consists of:
1. Using a first encoder (e.g., trained on real faces) to get an initial latent code estimate
2. Using this latent as a starting point for a second encoder (e.g., trained on cartoon faces)
3. The second encoder refines the latent for the target domain

This technique allows for effective cross-domain translation without requiring paired data, as both encoders are trained independently on their respective domains.

Sources: [scripts/encoder_bootstrapping_inference.py:26-57](), [scripts/encoder_bootstrapping_inference.py:113-141]()

## 7. Face Alignment & Preprocessing

To achieve optimal results, especially in the facial domain, ReStyle utilizes face alignment preprocessing using MTCNN (Multi-task Cascaded Convolutional Networks).

```mermaid
flowchart LR
    subgraph "Face Alignment Pipeline"
        A["Input Image"] --> B["MTCNN Detection"]
        B --> C["Detect Facial Landmarks"]
        C --> D["Apply Alignment Transform"]
        D --> E["Aligned Face"]
    end
```

The MTCNN detector performs three stages of cascaded detection:
1. P-Net (Proposal Network): Detects candidate face regions
2. R-Net (Refinement Network): Refines the bounding boxes
3. O-Net (Output Network): Outputs facial landmarks and final bounding boxes

Proper alignment ensures consistent inputs to the encoder, which is essential for achieving high-quality inversion results.

Sources: [models/mtcnn/mtcnn_pytorch/src/detector.py:8-125]()

## 8. Technical Implementation Details

### Input Structure

ReStyle encoders accept a 6-channel input created by concatenating:
- The original input image (3 channels)
- The previous iteration's output image (3 channels)
  
For the first iteration, the average image of the dataset is used in place of the previous output.

### W+ Latent Space

ReStyle operates in the W+ latent space of StyleGAN, which consists of 18 different 512-dimensional vectors (one for each layer of StyleGAN). This extended latent space allows for more detailed control over the generated image compared to the standard W space.

```mermaid
graph TD
    subgraph "W+ Latent Space Structure"
        A["Encoder Output"] --> B["W+ Latent"]
        B --> C["w0 (512-dim)"]
        B --> D["w1 (512-dim)"]
        B --> E["..."]
        B --> F["w17 (512-dim)"]
        
        C --> G["StyleGAN Coarse Layers"]
        D --> H["StyleGAN Medium Layers"]
        F --> I["StyleGAN Fine Layers"]
    end
```

### Inference Process

During inference, the model typically performs 3-5 iterations to reach optimal results. The number of iterations is configurable via the `n_iters_per_batch` parameter.

Sources: [README.md:174-175](), [README.md:199-200]()

---

# Page: Model Architecture

# Model Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [models/e4e.py](models/e4e.py)
- [models/encoders/restyle_e4e_encoders.py](models/encoders/restyle_e4e_encoders.py)
- [models/mtcnn/mtcnn_pytorch/src/detector.py](models/mtcnn/mtcnn_pytorch/src/detector.py)
- [models/psp.py](models/psp.py)
- [notebooks/animations_playground.ipynb](notebooks/animations_playground.ipynb)

</details>



This page provides a comprehensive overview of the ReStyle encoder system's model architecture, explaining the key components that enable the iterative refinement process for StyleGAN inversion. The architecture combines specialized encoder networks with StyleGAN generators to transform input images into the latent space and back.

For specific details about the individual encoder implementations, see [pSp Encoder](#3.1) and [e4e Encoder](#3.2).

## Overall Architecture

The ReStyle framework extends existing GAN inversion encoders by introducing an iterative refinement mechanism. Rather than producing the final latent code in a single pass, the system predicts residual updates to progressively refine the latent representation.

```mermaid
flowchart TD
    subgraph "ReStyle Framework"
        I["Input Image"] --> C["Concat with Previous Output"]
        C --> E["Encoder"]
        E --> R["Residual Latent"]
        R --> A["Add to Previous Latent"]
        A --> W["W+ Latent Space"]
        W --> G["StyleGAN Generator"]
        G --> O["Output Image"]
        O --> |"Next Iteration"| C
    end
    
    subgraph "Initialization"
        LA["Latent Average"]
        LA --> |"First Iteration"| A
        I2["Input Image"] --> |"First Iteration"| C
    end
```

Sources: [models/psp.py:54-67](), [models/e4e.py:53-63]()

## Encoder Options

ReStyle supports two types of encoder architectures, each with different trade-offs between reconstruction quality and editability:

```mermaid
flowchart TD
    subgraph "Encoder Options"
        E["ReStyle Encoder"] --> PSP["pSp Encoder"]
        E --> E4E["e4e Encoder"]
        
        PSP --> |"Better for"| REC["Reconstruction"]
        E4E --> |"Better for"| EDT["Editability"]
        
        PSP --> PSPBB["Backbone Options"]
        E4E --> E4EBB["Backbone Options"]
        
        PSPBB --> PSPIR["IR-SE50 for Faces"]
        PSPBB --> PSPRN["ResNet34 for Other Domains"]
        
        E4EBB --> E4EIR["IR-SE50 for Faces"]
        E4EBB --> E4ERN["ResNet34 for Other Domains"]
        
        E4E --> PROG["Progressive Training"]
    end
```

Sources: [models/psp.py:27-38](), [models/e4e.py:27-34]()

### pSp Encoder

The pSp (Pixel2Style2Pixel) encoder maps input images directly to the W+ latent space of StyleGAN. It features:

- A backbone encoder (either IRSE50 or ResNet34)
- A simplified architecture where style vectors are extracted from feature maps
- Direct mapping to the W+ space without progressive constraints

### e4e Encoder

The e4e (Encoder for Editing) encoder is designed to produce more disentangled latent codes that allow for better editing. Key features include:

- Progressive training scheme that gradually activates different layers
- Delta-based learning of latent codes (starting from a base W and learning deltas)
- Regularization to keep latents close to the W space for better editability

```mermaid
flowchart TD
    subgraph "e4e Progressive Training"
        I["Input Image"] --> BB["Backbone Encoder"]
        BB --> FM["Feature Maps"]
        FM --> MS0["Map2Style 0"]
        FM --> MS1["Map2Style 1"]
        FM --> MSN["Map2Style n"]
        
        MS0 --> W0["w0 (Base)"]
        MS1 --> D1["Delta 1"]
        MSN --> DN["Delta n"]
        
        W0 --> |"Repeat"| WR["w0 × 18"]
        WR --> ADD1["Add Delta 1"]
        ADD1 --> ADD2["Add Delta 2"]
        ADD2 --> ADDN["Add Remaining Deltas"]
        
        ADDN --> W["Final W+"]
    end
```

Sources: [models/encoders/restyle_e4e_encoders.py:32-89]()

## Iterative Refinement Mechanism

The core innovation of ReStyle is its iterative refinement approach, which produces progressively better reconstructions:

```mermaid
sequenceDiagram
    participant I as Input Image
    participant E as Encoder
    participant G as Generator
    
    Note over I,G: Iteration 1
    I->>E: Original Image
    E->>E: + Avg Latent Code
    E->>G: Initial W+ Code
    G->>I: Output Image 1
    
    Note over I,G: Iteration 2
    I->>E: Concatenate (Original, Output 1)
    E->>E: + Previous Latent
    E->>G: Refined W+ Code
    G->>I: Output Image 2
    
    Note over I,G: Iterations 3-5...
    I->>E: Concatenate (Original, Output n-1)
    E->>E: + Previous Latent
    E->>G: Refined W+ Code
    G->>I: Final Output Image
```

Sources: [models/psp.py:54-67](), [models/e4e.py:53-63]()

## Encoder-Decoder Structure

The model follows an encoder-decoder architecture where the encoder maps images to latent codes and the StyleGAN generator acts as the decoder:

```mermaid
flowchart LR
    subgraph "Model Structure"
        I["Input Image"] --> E["Encoder"]
        E --> L["Latent Code (W+)"]
        L --> G["StyleGAN Generator"]
        G --> O["Output Image"]
        
        subgraph "Encoder Components"
            BB["Backbone Network"] --> FE["Feature Extractor"]
            FE --> MS["Map2Style Blocks"]
        end
        
        subgraph "StyleGAN Components"
            M["Mapping Network"] 
            S["Synthesis Network"]
            N["Noise Inputs"]
            
            M --> S
            N --> S
        end
    end
```

Sources: [models/psp.py:14-26](), [models/e4e.py:14-26]()

## Model Implementation Details

The ReStyle framework is implemented using two primary model classes:

1. `pSp` class - Implements the ReStyle mechanism with pSp encoder
2. `e4e` class - Implements the ReStyle mechanism with e4e encoder

Both share similar structure but use different encoders:

```mermaid
classDiagram
    class pSp {
        +encoder
        +decoder
        +latent_avg
        +n_styles
        +set_encoder()
        +forward(x, latent)
        +load_weights()
    }
    
    class e4e {
        +encoder
        +decoder
        +latent_avg
        +n_styles
        +set_encoder()
        +forward(x, latent)
        +load_weights()
    }
    
    class BackboneEncoder {
        +input_layer
        +body
        +styles
        +forward(x)
    }
    
    class ProgressiveBackboneEncoder {
        +input_layer
        +body
        +styles
        +progressive_stage
        +forward(x)
        +set_progressive_stage()
    }
    
    class Generator {
        +style
        +convs
        +to_rgbs
        +forward(styles, input_is_latent)
    }
    
    pSp --> BackboneEncoder: uses
    pSp --> Generator: uses
    e4e --> ProgressiveBackboneEncoder: uses
    e4e --> Generator: uses
```

Sources: [models/psp.py:14-142](), [models/e4e.py:14-138](), [models/encoders/restyle_e4e_encoders.py:32-89]()

## Forward Pass Process

The forward pass in both model architectures includes several key steps:

1. **Initial Forward Pass**:
   - For the first iteration: Input image → Encoder → Residual code + Latent average → Generator
   - For subsequent iterations: Concatenated input → Encoder → Residual code + Previous latent → Generator

2. **Residual Learning**:
   - Instead of predicting the full latent code, the encoder predicts a residual update
   - This residual is added to either the latent average (first step) or previous prediction

3. **StyleGAN Generation**:
   - The updated latent code is passed to the StyleGAN generator
   - The generated image becomes input for the next iteration

Here's the pseudocode for the forward pass:

```
# First iteration
latent = latent_avg
for i in range(n_iterations):
    if i == 0:
        input = original_image
    else:
        input = concat(original_image, previous_output)
    
    residual = encoder(input)
    latent = residual + latent
    output = generator(latent)
    previous_output = output
```

Sources: [models/psp.py:54-95](), [models/e4e.py:53-91]()

## Input-Output Characteristics

| Component | Input | Output | Dimensions |
|-----------|-------|--------|------------|
| Encoder (First Iteration) | RGB Image (3 channels) | W+ Latent Code | (batch_size, 18, 512) |
| Encoder (Later Iterations) | Concatenated Image (6 channels) | Residual W+ Code | (batch_size, 18, 512) |
| StyleGAN Generator | W+ Latent Code | Output Image | (batch_size, 3, output_size, output_size) |
| Overall ReStyle | Input Image | Refined Output Image | (batch_size, 3, output_size, output_size) |

Sources: [models/psp.py:54-67](), [models/e4e.py:53-63]()

## Domain-Specific Configurations

The ReStyle framework can be configured for different domains with appropriate backbone networks:

| Domain | Encoder Backbone | Loss Functions | Output Resolution |
|--------|------------------|----------------|-------------------|
| Human Faces (FFHQ) | IR-SE50 | LPIPS, L2, ID | 1024×1024 |
| Cars | ResNet34 | LPIPS, L2, MoCo | 512×384 |
| Churches | ResNet34 | LPIPS, L2, MoCo | 256×256 |
| Horses | ResNet34 | LPIPS, L2, MoCo | 256×256 |
| AFHQ Wild | ResNet34 | LPIPS, L2, MoCo | 512×512 |

Sources: [models/psp.py:104-134](), [models/e4e.py:104-130]()

## Model Initialization and Weights Loading

Both encoder architectures load weights either from a checkpoint or from pre-trained models:

1. If a checkpoint is provided, the encoder and decoder weights are loaded from it
2. Otherwise:
   - The encoder is initialized with pre-trained weights (IR-SE50 for faces, ResNet34 for other domains)
   - The StyleGAN generator is loaded from a pre-trained model
   - The latent average is computed and stored

Sources: [models/psp.py:40-53](), [models/e4e.py:36-49]()

This architecture allows for efficient, high-quality image inversion with the ability to balance between reconstruction quality and editability through the choice of encoder.

---

# Page: pSp Encoder

# pSp Encoder

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [models/e4e.py](models/e4e.py)
- [models/psp.py](models/psp.py)
- [notebooks/animations_playground.ipynb](notebooks/animations_playground.ipynb)

</details>



The pSp (pixel2style2pixel) Encoder is a key component in the ReStyle encoder system that serves as one of the two backbone encoder architectures for StyleGAN inversion. This document details the architecture and implementation of the pSp Encoder in the context of the ReStyle framework. For information about the alternative e4e encoder architecture, see [e4e Encoder](#3.2).

## 1. Overview

The pSp Encoder transforms input images into latent codes that can be fed into a StyleGAN generator to reconstruct the original image. It is based on the pixel2style2pixel architecture introduced by Richardson et al. (2020), which has been extended in ReStyle to support iterative refinement.

```mermaid
graph LR
    A["Input Image"] --> B["pSp Encoder"]
    B --> C["W+ Latent Code"]
    C --> D["StyleGAN Generator"]
    D --> E["Output Image"]
    
    subgraph "ReStyle Iterative Refinement"
        F["Previous Output"] --> G["Concatenated Input"]
        A --> G
        G --> B
        B --> H["Residual Update"]
        H --> C
    end
```

Sources: [models/psp.py:1-142](), [README.md:1-459]()

## 2. Core Architecture

The pSp Encoder is implemented as a PyTorch module that consists of an encoder for feature extraction and a StyleGAN2 generator as a decoder. The encoder transforms the input image into a W+ latent code, which is then fed to the generator to produce the output image.

```mermaid
classDiagram
    class pSp {
        +encoder
        +decoder
        +latent_avg
        +face_pool
        +set_encoder()
        +load_weights()
        +forward()
        +set_opts()
    }
    
    class Encoder {
        +BackboneEncoder
        +ResNetBackboneEncoder
        +GradualStyleEncoder
        +ResNetGradualStyleEncoder
    }
    
    class Generator {
        +StyleGAN2 Generator
    }
    
    pSp --> Encoder : contains
    pSp --> Generator : contains
```

Sources: [models/psp.py:14-96]()

### 2.1 Encoder Options

The pSp class supports multiple encoder architectures that can be selected through the `encoder_type` option:

| Encoder Type | Description |
|--------------|-------------|
| `BackboneEncoder` | Uses an IRSE-50 backbone for facial domains |
| `ResNetBackboneEncoder` | Uses a ResNet34 backbone for non-facial domains |
| `GradualStyleEncoder` | Original pSp encoder with feature pyramid network |
| `ResNetGradualStyleEncoder` | ResNet-based gradual style encoder |

The encoder architecture is initialized in the `set_encoder` method:

```python
def set_encoder(self):
    if self.opts.encoder_type == 'GradualStyleEncoder':
        encoder = fpn_encoders.GradualStyleEncoder(50, 'ir_se', self.n_styles, self.opts)
    elif self.opts.encoder_type == 'ResNetGradualStyleEncoder':
        encoder = fpn_encoders.ResNetGradualStyleEncoder(self.n_styles, self.opts)
    elif self.opts.encoder_type == 'BackboneEncoder':
        encoder = restyle_psp_encoders.BackboneEncoder(50, 'ir_se', self.n_styles, self.opts)
    elif self.opts.encoder_type == 'ResNetBackboneEncoder':
        encoder = restyle_psp_encoders.ResNetBackboneEncoder(self.n_styles, self.opts)
    else:
        raise Exception(f'{self.opts.encoder_type} is not a valid encoders')
    return encoder
```

Sources: [models/psp.py:27-38]()

## 3. Forward Pass

The forward pass of the pSp Encoder is responsible for processing the input and generating a latent code that can be fed to the StyleGAN generator.

```mermaid
flowchart TD
    A["Input Image"] --> B{"Is input_code?"}
    B -- "Yes" --> C["Use input as codes"]
    B -- "No" --> D["Encode input"]
    D --> E{"Is 6-channel input\nand latent exists?"}
    E -- "Yes" --> F["Add latent to codes\n(residual step)"]
    E -- "No" --> G["Add latent_avg to codes\n(first iteration)"]
    C --> H["Apply latent mask\n(if provided)"]
    F --> H
    G --> H
    H --> I["Determine input_is_latent flag"]
    I --> J["Decoder forward pass"]
    J --> K{"Resize?"}
    K -- "Yes" --> L["Apply face_pool"]
    K -- "No" --> M["Return images"]
    L --> M
    M --> N{"Return latents?"}
    N -- "Yes" --> O["Return images, result_latent"]
    N -- "No" --> P["Return images"]
```

Sources: [models/psp.py:55-95]()

### 3.1 Residual Mechanism

A key feature of the pSp Encoder in ReStyle is its residual learning mechanism. Instead of directly predicting the final latent code in one pass, it predicts a residual with respect to a previous latent code:

1. In the first iteration, it adds the predicted code to the average latent code (`latent_avg`)
2. In subsequent iterations, it adds the predicted code to the latent from the previous iteration

This is implemented in the following code section:

```python
if x.shape[1] == 6 and latent is not None:
    # learn error with respect to previous iteration
    codes = codes + latent
else:
    # first iteration is with respect to the avg latent code
    codes = codes + self.latent_avg.repeat(codes.shape[0], 1, 1)
```

This residual approach helps the encoder converge to a more accurate latent representation through iterative refinement.

Sources: [models/psp.py:57-67]()

## 4. Iterative Refinement in ReStyle

In the ReStyle framework, the pSp Encoder is used in an iterative manner to progressively refine the latent code and improve reconstruction quality.

```mermaid
graph TD
    subgraph "Iterative Refinement Process"
        A["Input Image"] --> B["Iteration 1"]
        B --> C["Concatenate Input + Generated Image"]
        C --> D["pSp Encoder"]
        D --> E["Update Latent Code"]
        E --> F["StyleGAN Generator"]
        F --> G["Generated Image"]
        G --> H["Iteration 2+"]
        H --> C
    end
    
    subgraph "Input Format"
        I["Original Image"] --> J["Concatenated 6-channel Input"]
        K["Previously Generated Image"] --> J
    end
```

The iterative process involves:

1. In the first iteration:
   - The pSp Encoder processes the original input image
   - It produces an initial latent code by adding its output to the average latent
   - The StyleGAN generator creates an initial reconstruction

2. In subsequent iterations:
   - The original input is concatenated with the previous reconstruction
   - This 6-channel input is processed by the pSp Encoder
   - The encoder predicts a residual update to the previous latent code
   - The updated latent code is fed to the generator to produce a refined output

This iterative refinement allows the model to gradually converge to a more accurate reconstruction, correcting errors from previous iterations.

Sources: [README.md:220-243](), [models/psp.py:57-67]()

## 5. Weight Loading and Initialization

The pSp Encoder supports loading weights from different sources:

1. **From a checkpoint**: Loads both encoder and decoder weights from a saved checkpoint
2. **From pretrained models**: 
   - For facial domains: Loads encoder weights from an IRSE-50 model
   - For non-facial domains: Loads encoder weights from a ResNet34 model
   - Loads decoder weights from a pretrained StyleGAN2 model

The weight loading process is handled by the `load_weights` method:

```python
def load_weights(self):
    if self.opts.checkpoint_path is not None:
        print(f'Loading ReStyle pSp from checkpoint: {self.opts.checkpoint_path}')
        ckpt = torch.load(self.opts.checkpoint_path, map_location='cpu')
        self.encoder.load_state_dict(self.__get_keys(ckpt, 'encoder'), strict=False)
        self.decoder.load_state_dict(self.__get_keys(ckpt, 'decoder'), strict=True)
        self.__load_latent_avg(ckpt)
    else:
        encoder_ckpt = self.__get_encoder_checkpoint()
        self.encoder.load_state_dict(encoder_ckpt, strict=False)
        print(f'Loading decoder weights from pretrained path: {self.opts.stylegan_weights}')
        ckpt = torch.load(self.opts.stylegan_weights)
        self.decoder.load_state_dict(ckpt['g_ema'], strict=True)
        self.__load_latent_avg(ckpt, repeat=self.n_styles)
```

For encoders initialized with pretrained weights, the function adapts the input layer weights to handle different input channel counts (e.g., 6 channels for iterative refinement instead of the standard 3 RGB channels).

Sources: [models/psp.py:40-54](), [models/psp.py:104-134]()

## 6. Comparison with e4e Encoder

While the pSp and e4e encoders share many similarities in their implementation, they have different properties and use cases:

| Feature | pSp Encoder | e4e Encoder |
|---------|-------------|-------------|
| Primary focus | Image reconstruction quality | Editability of latent codes |
| Encoder types | BackboneEncoder, ResNetBackboneEncoder | ProgressiveBackboneEncoder, ResNetProgressiveBackboneEncoder |
| Progressive training | No | Yes |
| Delta regularization | No | Yes |
| W-Discriminator | No | Yes |

The pSp Encoder generally produces higher-quality reconstructions, while the e4e Encoder produces latent codes that are more suitable for semantic editing operations.

Sources: [models/psp.py:1-142](), [models/e4e.py:1-138](), [README.md:63-86]()

## 7. Applications

The pSp Encoder is used in various applications within the ReStyle framework:

1. **Face encoding**: Inverting face images into the StyleGAN latent space
2. **Car encoding**: Encoding car images for manipulation
3. **Church encoding**: Encoding architectural images
4. **Animal encoding**: Working with animal images (e.g., AFHQ Wild dataset)
5. **Toonification**: When used with encoder bootstrapping for cross-domain translation

The pSp Encoder is particularly effective for applications where reconstruction quality is the primary concern, while the e4e Encoder is preferred for applications requiring extensive editing operations.

Sources: [README.md:63-77](), [README.md:337-369]()

---

# Page: e4e Encoder

# e4e Encoder

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [models/e4e.py](models/e4e.py)
- [models/encoders/restyle_e4e_encoders.py](models/encoders/restyle_e4e_encoders.py)
- [models/mtcnn/mtcnn_pytorch/src/detector.py](models/mtcnn/mtcnn_pytorch/src/detector.py)
- [models/psp.py](models/psp.py)
- [notebooks/animations_playground.ipynb](notebooks/animations_playground.ipynb)

</details>



The e4e (Encoder for Editing) encoder is a specialized component of the ReStyle framework designed to transform input images into StyleGAN latent codes with a focus on editability. Unlike the pSp encoder (see [pSp Encoder](#3.1)), which prioritizes reconstruction quality, e4e generates latent codes that are more suitable for downstream editing operations while maintaining reasonable reconstruction quality.

## Overview

The e4e encoder implements a progressive training scheme that gradually unveils the latent space representation, ensuring that the generated latent codes remain closer to StyleGAN's native latent space (W space) while still providing the expressiveness needed for accurate reconstruction (W+ space).

```mermaid
graph TD
    subgraph "e4e Encoder Architecture"
        A["Input Image"] --> B["Backbone Network"]
        B --> C["Feature Maps"]
        C --> D["GradualStyleBlock"]
        D --> E["Initial W0"]
        E --> F["Delta Learning"]
        F --> G["W+ Latent Code"]
        G --> H["StyleGAN Generator"]
        H --> I["Output Image"]
    end

    subgraph "Progressive Training"
        J["Stage 0: W Training"] --> K["Stage 1: Delta1 Training"]
        K --> L["Stage 2: Delta2 Training"]
        L --> M["..."]
        M --> N["Stage 17: Delta17 Training"]
        N --> O["Stage 18: Inference"]
    end
```

Sources: [models/e4e.py](), [models/encoders/restyle_e4e_encoders.py:1-30]()

## Architecture Variants

The e4e encoder offers two architectural variants based on the domain:

1. **ProgressiveBackboneEncoder**: Uses an IR-SE50 backbone for the human facial domain
2. **ResNetProgressiveBackboneEncoder**: Uses a ResNet34 backbone for non-facial domains (cars, churches, horses, wild animals)

```mermaid
classDiagram
    class e4e {
        +encoder
        +decoder
        +latent_avg
        +set_encoder()
        +load_weights()
        +forward()
    }
    
    class ProgressiveBackboneEncoder {
        +input_layer
        +body
        +styles[n_styles]
        +progressive_stage
        +set_progressive_stage()
        +forward()
    }
    
    class ResNetProgressiveBackboneEncoder {
        +conv1
        +bn1
        +relu
        +body
        +styles[n_styles]
        +progressive_stage
        +set_progressive_stage()
        +forward()
    }
    
    class ProgressiveStage {
        <<enumeration>>
        WTraining
        Delta1Training
        ...
        Delta17Training
        Inference
    }
    
    e4e --> ProgressiveBackboneEncoder: uses for facial domains
    e4e --> ResNetProgressiveBackboneEncoder: uses for non-facial domains
    ProgressiveBackboneEncoder --> ProgressiveStage: tracks current stage
    ResNetProgressiveBackboneEncoder --> ProgressiveStage: tracks current stage
```

Sources: [models/e4e.py:13-42](), [models/encoders/restyle_e4e_encoders.py:10-149]()

## Progressive Training Mechanism

A key innovation in e4e is its progressive training mechanism, which ensures the latent codes remain more editable by gradually introducing complexity. This is implemented through the `ProgressiveStage` enum and controlled delta learning.

### Progressive Stages

The training progresses through multiple stages:

1. **WTraining (Stage 0)**: Initial stage where only the basic latent representation is learned
2. **Delta1Training-Delta17Training (Stages 1-17)**: Progressively adds delta values to different parts of the latent code
3. **Inference (Stage 18)**: Final stage used during inference

```mermaid
flowchart LR
    subgraph "Progressive Training Flow"
        A["Input Image"] --> B["Feature Extraction"]
        B --> C["Generate W0"]
        C --> D["Apply Progressive Deltas"]
        D --> E["Final W+ Latent"]
        
        F["Progressive Stage Value"] --> D
    end
```

Sources: [models/encoders/restyle_e4e_encoders.py:10-29]()

### Delta Learning

The delta learning approach introduces gradual modifications to the latent space:

1. Encoder first generates a base latent code (w0)
2. This base code is repeated to create an initial W+ latent code
3. Depending on the current progressive stage, learned deltas are added to specific dimensions

```mermaid
graph TD
    subgraph "Delta Learning Process"
        A["Extract Features"] --> B["Compute w0"]
        B --> C["Repeat w0 to All Style Layers"]
        C --> D["Current Stage = ?"]
        D --> |"Stage 0 (WTraining)"| E["Use Only w0"]
        D --> |"Stage 1+ (DeltaTraining)"| F["Add Deltas Up to Current Stage"]
        E --> G["Final W+ Latent"]
        F --> G
    end
```

Sources: [models/encoders/restyle_e4e_encoders.py:75-89](), [models/encoders/restyle_e4e_encoders.py:134-149]()

## Implementation Details

### ProgressiveBackboneEncoder

This encoder variant is specialized for facial domain applications:

- Uses IR-SE50 backbone architecture
- Input layer accepts variable number of channels (3 for standard RGB, 6 for ReStyle iterations)
- Feature extraction through a series of bottleneck IR or bottleneck IR-SE blocks
- Extracts styles using `GradualStyleBlock` modules from final feature maps

```python
# Simplified code structure
def forward(self, x):
    x = self.input_layer(x)
    x = self.body(x)
    
    # Get initial w0 from first map2style layer
    w0 = self.styles[0](x)
    w = w0.repeat(self.style_count, 1, 1).permute(1, 0, 2)
    
    # Learn the deltas up to the current stage
    stage = self.progressive_stage.value
    for i in range(1, min(stage + 1, self.style_count)):
        delta_i = self.styles[i](x)
        w[:, i] += delta_i
    return w
```

Sources: [models/encoders/restyle_e4e_encoders.py:32-89]()

### ResNetProgressiveBackboneEncoder

This encoder variant is used for non-facial domains:

- Based on ResNet34 architecture
- Uses pretrained weights from ImageNet
- Same delta learning approach as the facial domain encoder
- Different initial layers (conv1, bn1, relu) compared to the facial encoder

Sources: [models/encoders/restyle_e4e_encoders.py:92-149]()

## Integration with ReStyle Framework

The e4e encoder is designed to work within the ReStyle framework, which implements iterative refinement through residual learning:

1. Initial latent code is predicted from the input image
2. Output image is generated and concatenated with the original input
3. Encoder predicts a residual correction to the latent code
4. Process repeats for a fixed number of iterations (typically 5)

```mermaid
graph TD
    subgraph "ReStyle with e4e"
        A["Input Image"] --> B["e4e Encoder"]
        B --> C["Initial Latent W+"]
        C --> D["StyleGAN Generator"]
        D --> E["Output Image"]
        
        F["Concat Input + Output"] --> G["e4e Encoder (Iteration 2+)"]
        G --> H["Residual Latent"]
        H --> I["Updated Latent W+"]
        I --> J["StyleGAN Generator"]
        J --> K["Refined Output"]
        
        E --> F
        K --> F
    end
```

Sources: [models/e4e.py:51-64]()

## Training Configuration

Training e4e with ReStyle requires specific parameters that differentiate it from pSp training:

| Parameter | Value | Description |
|-----------|-------|-------------|
| encoder_type | ProgressiveBackboneEncoder/ResNetProgressiveBackboneEncoder | Backbone architecture based on domain |
| delta_norm_lambda | 0.0002 | Regularization weight for delta magnitude |
| use_w_pool | True | Use latent code pool for training |
| w_discriminator_lambda | 0.1 | Weight for latent discriminator loss |
| progressive_start | 20000 | Training iteration to start progressive training |
| progressive_step_every | 2000 | Iterations between advancing progressive stages |

Sources: [README.md:180-202]()

## Usage in Applications

The e4e encoder is particularly valuable for image editing applications due to its more disentangled latent representation:

1. **Semantic Editing**: Better supports attribute manipulation (age, pose, smile)
2. **Style Mixing**: Enables more controlled style transfers
3. **Toonification**: Used in encoder bootstrapping for domain translation

```mermaid
graph LR
    subgraph "e4e Applications"
        A["Real Image"] --> B["e4e Encoder"]
        B --> C["W+ Latent"]
        C --> D["Editing Operations"]
        D --> E["StyleGAN Generator"]
        E --> F["Edited Image"]
        
        D --> |"Age"| E
        D --> |"Pose"| E
        D --> |"Smile"| E
    end
```

Sources: [README.md:307-335]()

## Relationship to Other Components

The e4e encoder works in conjunction with other components in the ReStyle framework:

- **StyleGAN Generator**: Decodes the latent code into an output image
- **ResidualLearning**: Uses previous outputs to refine latent estimation
- **LatentDiscriminator**: Helps constrain latent codes to be more editable
- **DeltaRegularization**: Prevents latent codes from deviating too far from W space

Sources: [models/e4e.py:51-91]()

---

# Page: Training Pipeline

# Training Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [models/mtcnn/mtcnn_pytorch/src/first_stage.py](models/mtcnn/mtcnn_pytorch/src/first_stage.py)
- [options/train_options.py](options/train_options.py)
- [training/coach_restyle_e4e.py](training/coach_restyle_e4e.py)
- [training/coach_restyle_psp.py](training/coach_restyle_psp.py)

</details>



The Training Pipeline is the core process for training the ReStyle encoder models for StyleGAN inversion. This document describes the training workflow, configuration options, and key components used during the training process. For information about inference and using trained models, see [Inference](#5), and for details about the model architectures, see [Model Architecture](#3).

## Overview

The ReStyle training pipeline implements an iterative refinement approach for StyleGAN inversion. The system supports training two types of encoder architectures:

1. ReStyle applied to pSp (Pixel2Style2Pixel)
2. ReStyle applied to e4e (Encoder for Editing)

Each has a dedicated coach that manages the training process with specific optimization strategies.

```mermaid
flowchart TD
    subgraph "ReStyle Training Pipeline"
        A["Training Data"] --> B["Coach"]
        B --> C["Loss Calculation"]
        C --> D["Model Update"]
        D --> E["Validation"]
        E --> B
        
        B --> F["Model Checkpoints"]
        B --> G["TensorBoard Logging"]
        
        subgraph "Coach Types"
            H["coach_restyle_psp.py"]
            I["coach_restyle_e4e.py"]
        end
        
        subgraph "Iterative Refinement"
            J["Average Latent (First Iteration)"] --> K["Forward Pass"]
            K --> L["Previous Output (Next Iteration)"]
            L --> K
        end
    end
```

Sources: [training/coach_restyle_psp.py:21-322](), [training/coach_restyle_e4e.py:24-515](), [README.md:109-218]()

## Coach Architecture

The Coach is the central component that manages the training process. There are two implementations:

1. **ReStyle-pSp Coach**: A simpler implementation focused on basic iterative refinement
2. **ReStyle-e4e Coach**: Extends the basic coach with progressive training and adversarial components

```mermaid
classDiagram
    class Coach {
        +net
        +optimizer
        +train_dataset
        +test_dataset
        +loss_functions
        +train()
        +validate()
        +checkpoint_me()
        +calc_loss()
        +perform_train_iteration_on_batch()
    }
    
    class pSpCoach {
        +perform_train_iteration_on_batch()
        +configure_optimizers()
    }
    
    class e4eCoach {
        +discriminator
        +discriminator_optimizer
        +train_discriminator()
        +check_for_progressive_training_update()
        +perform_train_iteration_on_batch()
        +configure_optimizers()
    }
    
    Coach <|-- pSpCoach
    Coach <|-- e4eCoach
```

Sources: [training/coach_restyle_psp.py:21-30](), [training/coach_restyle_e4e.py:24-34]()

## Training Process

The training process consists of the following key steps:

1. **Initialization**: Set up model, optimizer, datasets, and logging
2. **Training Loop**: Process batches until max_steps is reached
3. **Iteration**: Perform multiple forward passes per batch with iterative refinement
4. **Validation**: Periodically validate on test data
5. **Checkpointing**: Save model at regular intervals and when best performance is achieved

### Iterative Refinement Workflow

The core innovation of ReStyle is its iterative refinement mechanism, which is implemented during the training process:

```mermaid
sequenceDiagram
    participant Input as "Input Image"
    participant Encoder as "ReStyle Encoder"
    participant Generator as "StyleGAN Generator"
    
    Note over Input,Generator: Iteration 1
    Input->>Encoder: Input Image + Average Image
    Encoder->>Encoder: Compute Latent Code
    Encoder->>Generator: Generate Output Image
    
    Note over Input,Generator: Iterations 2...N
    Input->>Encoder: Input Image + Previous Output
    Encoder->>Encoder: Refine Latent Code
    Encoder->>Generator: Generate Refined Output
    
    Note over Input,Generator: Loss Calculation (After Each Iteration)
    Generator->>Encoder: Calculate Losses
    Encoder->>Encoder: Backward Pass
```

Sources: [training/coach_restyle_psp.py:89-113](), [training/coach_restyle_e4e.py:122-146]()

### Training Loop Implementation

The main training loop handles batch processing, optimization, logging, and checkpointing:

```mermaid
flowchart TD
    A["Start Training"] --> B["Load Batch"]
    B --> C["Zero Gradients"]
    C --> D["Perform Iterations on Batch"]
    D --> E["Optimizer Step"]
    E --> F{"Logging Interval?"}
    F -->|Yes| G["Log Images & Metrics"]
    F -->|No| H{"Validation Interval?"}
    G --> H
    H -->|Yes| I["Validate Model"]
    H -->|No| J{"Save Interval?"}
    I --> K{"Best Model?"}
    K -->|Yes| L["Save Best Checkpoint"]
    K -->|No| J
    J -->|Yes| M["Save Regular Checkpoint"]
    J -->|No| N{"Max Steps?"}
    L --> N
    M --> N
    N -->|Yes| O["End Training"]
    N -->|No| P["Increment Step"]
    P --> B
```

Sources: [training/coach_restyle_psp.py:115-154](), [training/coach_restyle_e4e.py:148-195]()

## Loss Functions

The training pipeline uses several loss functions that can be configured through command-line arguments:

| Loss Type | Flag | Purpose | Applicable To |
|-----------|------|---------|---------------|
| LPIPS Loss | `--lpips_lambda` | Perceptual similarity | Both |
| ID Loss | `--id_lambda` | Identity preservation for faces | Both |
| L2 Loss | `--l2_lambda` | Pixel-wise reconstruction | Both |
| W-Norm Loss | `--w_norm_lambda` | Latent space regularization | pSp |
| MoCo Loss | `--moco_lambda` | Feature similarity for non-faces | Both |
| Discriminator Loss | `--w_discriminator_lambda` | Adversarial loss | e4e |
| Delta Regularization | `--delta_norm_lambda` | Control latent space distortion | e4e |

Sources: [training/coach_restyle_psp.py:243-271](), [training/coach_restyle_e4e.py:299-335](), [options/train_options.py:43-52]()

## Progressive Training (e4e Only)

The e4e variant implements progressive training, where the complexity of the latent space representation increases during training:

```mermaid
flowchart LR
    subgraph "Progressive Training Stages"
        A["Stage 0: Single w"] --> B["Stage 1: Two w's"]
        B --> C["Stage 2: Four w's"]
        C --> D["..."]
        D --> E["Stage N: Full w+ Space"]
    end
    
    F["Progressive Steps Config"] --> G["Check for Stage Update"]
    G --> H{"Update Needed?"}
    H -->|Yes| I["Update Encoder Stage"]
    H -->|No| J["Continue Training"]
    
    K["Delta Regularization"] --> L["Control Latent Space Distortion"]
```

Sources: [training/coach_restyle_e4e.py:420-433](), [README.md:195-202]()

## Adversarial Training (e4e Only)

The e4e variant includes an adversarial component with a latent code discriminator:

```mermaid
flowchart TD
    A["Encoder Output (W)"] --> B["Latent Discriminator"]
    B --> C["Adversarial Loss"]
    
    D["Random Latent (Z)"] --> E["StyleGAN Mapping Network"]
    E --> F["Real Latent (W)"]
    F --> B
    
    G["Latent Codes Pool"] --> H["Query for Real/Fake Latents"]
    H --> B
    
    subgraph "Discriminator Training"
        I["Train Discriminator"] --> J["R1 Regularization"]
    end
```

Sources: [training/coach_restyle_e4e.py:440-515](), [README.md:195-202]()

## Training Configuration

Training is configured using command-line arguments defined in `options/train_options.py`. Key configuration parameters include:

| Parameter | Purpose | Default |
|-----------|---------|---------|
| `--exp_dir` | Output directory | Required |
| `--dataset_type` | Type of dataset | ffhq_encode |
| `--encoder_type` | Type of encoder | BackboneEncoder |
| `--batch_size` | Training batch size | 4 |
| `--learning_rate` | Optimizer learning rate | 0.0001 |
| `--optim_name` | Optimizer (adam or ranger) | ranger |
| `--n_iters_per_batch` | Iterations per batch | 5 |
| `--max_steps` | Maximum training steps | 500000 |
| `--val_interval` | Validation frequency | 1000 |
| `--save_interval` | Checkpoint frequency | None |

Complete training commands for different scenarios are provided in the README:

### pSp Training Example:
```
python scripts/train_restyle_psp.py \
--dataset_type=ffhq_encode \
--encoder_type=BackboneEncoder \
--exp_dir=experiment/restyle_psp_ffhq_encode \
--workers=8 \
--batch_size=8 \
--test_batch_size=8 \
--test_workers=8 \
--val_interval=5000 \
--save_interval=10000 \
--start_from_latent_avg \
--lpips_lambda=0.8 \
--l2_lambda=1 \
--w_norm_lambda=0 \
--id_lambda=0.1 \
--input_nc=6 \
--n_iters_per_batch=5 \
--output_size=1024 \
--stylegan_weights=pretrained_models/stylegan2-ffhq-config-f.pt
```

### e4e Training Example:
```
python scripts/train_restyle_e4e.py \
--dataset_type ffhq_encode \
--encoder_type ProgressiveBackboneEncoder \
--exp_dir=experiment/restyle_e4e_ffhq_encode \
--workers=8 \
--batch_size=8 \
--test_batch_size=8 \
--test_workers=8 \
--start_from_latent_avg \
--lpips_lambda=0.8 \
--l2_lambda=1 \
--delta_norm_lambda 0.0002 \
--id_lambda 0.1 \
--use_w_pool \
--w_discriminator_lambda 0.1 \
--progressive_start 20000 \
--progressive_step_every 2000 \
--input_nc 6 \
--n_iters_per_batch=5 \
--output_size 1024 \
--stylegan_weights=pretrained_models/stylegan2-ffhq-config-f.pt
```

Sources: [options/train_options.py:1-78](), [README.md:154-217]()

## Domain-Specific Configuration

The training pipeline has specific configurations depending on the domain:

1. **Human Facial Domain (FFHQ)**:
   - Uses IRSE-50 backbone via `BackboneEncoder` or `ProgressiveBackboneEncoder`
   - Uses ID loss for identity preservation (`--id_lambda=0.1`)

2. **Non-Facial Domains (Cars, Churches, etc.)**:
   - Uses ResNet34 backbone via `ResNetBackboneEncoder` or `ResNetProgressiveBackboneEncoder`
   - Uses MoCo-based similarity loss (`--moco_lambda=0.5`, `--id_lambda=0`)

Sources: [README.md:206-216]()

## Training Outputs and Monitoring

During training, the following outputs are generated:

1. **Checkpoints**: Saved to `{exp_dir}/checkpoints/`
   - Regular checkpoints at specified intervals
   - Best model based on validation loss

2. **TensorBoard Logs**: Saved to `{exp_dir}/logs/`
   - Loss metrics
   - Sample image reconstructions showing iterative refinement

3. **Sample Outputs**: Visualizations of the training process
   - Input images
   - Target ground truth images
   - Iterative outputs showing progressive improvement

Sources: [training/coach_restyle_psp.py:177-199](), [training/coach_restyle_e4e.py:218-254](), [training/coach_restyle_psp.py:282-314](), [training/coach_restyle_e4e.py:371-403]()

## Validation Process

The validation process evaluates the model on the test dataset:

1. Run the same iterative refinement process as training
2. Calculate all loss metrics without backpropagation
3. Log validation metrics and sample outputs
4. Compare validation loss with best model so far
5. Save checkpoint if new best model is found

Sources: [training/coach_restyle_psp.py:155-200](), [training/coach_restyle_e4e.py:196-254]()

By properly configuring the training pipeline parameters, users can adapt the ReStyle framework to different domains and scenarios, balancing reconstruction quality with editability of the resulting latent codes.

---

# Page: Training Configuration

# Training Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/data_configs.py](configs/data_configs.py)
- [configs/paths_config.py](configs/paths_config.py)
- [configs/transforms_config.py](configs/transforms_config.py)
- [models/mtcnn/mtcnn_pytorch/src/first_stage.py](models/mtcnn/mtcnn_pytorch/src/first_stage.py)
- [options/train_options.py](options/train_options.py)

</details>



This document details the configuration options and parameters for training the ReStyle encoder models. It covers command-line arguments, dataset configuration, transforms, and path settings that control the training process. For information about the loss functions used during training, see [Loss Functions](#4.2).

## Configuration Components Overview

The ReStyle training configuration consists of several components that control different aspects of the training process:

```mermaid
flowchart TD
    A["TrainOptions"] --> B["Command Line Arguments"]
    B --> C["General Setup"]
    B --> D["Batch Size & Dataloader"]
    B --> E["Optimizer Settings"]
    B --> F["Loss Weights"]
    B --> G["Checkpoint Paths"]
    B --> H["Logging Intervals"]
    B --> I["Iterative Encoding Settings"]
    
    J["paths_config.py"] --> K["Dataset Paths"]
    J --> L["Model Paths"]
    
    M["data_configs.py"] --> N["Dataset Mappings"]
    N --> O["Transform Config"]
    N --> K
    
    O --> P["Image Transforms"]
    
    subgraph "Training Process"
        Q["Training Coach"]
    end
    
    C --> Q
    D --> Q
    E --> Q
    F --> Q
    G --> Q
    H --> Q
    I --> Q
    K --> Q
    L --> Q
    P --> Q
```

Sources: [options/train_options.py:1-78](), [configs/paths_config.py:1-34](), [configs/data_configs.py:1-48](), [configs/transforms_config.py:1-62]()

## Command-Line Arguments

The training configuration is primarily controlled through command-line arguments defined in the `TrainOptions` class. These arguments are categorized as follows:

### General Setup

| Parameter | Default | Description |
|-----------|---------|-------------|
| `exp_dir` | N/A | Path to experiment output directory |
| `dataset_type` | `ffhq_encode` | Type of dataset/experiment to run |
| `encoder_type` | `BackboneEncoder` | Encoder architecture to use |
| `input_nc` | 6 | Number of input channels (6 for ReStyle as it concatenates input and output) |
| `output_size` | 1024 | Output size of generator |

Sources: [options/train_options.py:10-20]()

### Batch Size and DataLoader Configuration

| Parameter | Default | Description |
|-----------|---------|-------------|
| `batch_size` | 4 | Batch size for training |
| `test_batch_size` | 2 | Batch size for testing and inference |
| `workers` | 4 | Number of train dataloader workers |
| `test_workers` | 2 | Number of test/inference dataloader workers |

Sources: [options/train_options.py:22-30]()

### Optimizer Settings

| Parameter | Default | Description |
|-----------|---------|-------------|
| `learning_rate` | 0.0001 | Optimizer learning rate |
| `optim_name` | `ranger` | Optimizer to use (supports 'ranger' and other PyTorch optimizers) |
| `train_decoder` | `False` | Whether to train the decoder (StyleGAN) model |
| `start_from_latent_avg` | `False` | Whether to add average latent vector to generate codes from encoder |

Sources: [options/train_options.py:32-40]()

### Loss Function Weights

| Parameter | Default | Description |
|-----------|---------|-------------|
| `lpips_lambda` | 0 | LPIPS loss multiplier factor |
| `id_lambda` | 0 | ID loss multiplier factor |
| `l2_lambda` | 0 | L2 loss multiplier factor |
| `w_norm_lambda` | 0 | W-norm loss multiplier factor |
| `moco_lambda` | 0 | Moco feature loss multiplier factor |

Sources: [options/train_options.py:42-52]()

### Paths and Checkpoints

| Parameter | Default | Description |
|-----------|---------|-------------|
| `stylegan_weights` | `None` | Path to StyleGAN model weights |
| `checkpoint_path` | `None` | Path to ReStyle model checkpoint for resuming training |

Sources: [options/train_options.py:54-58]()

### Logging and Validation Intervals

| Parameter | Default | Description |
|-----------|---------|-------------|
| `max_steps` | 500000 | Maximum number of training steps |
| `image_interval` | 100 | Interval for logging train images during training |
| `board_interval` | 50 | Interval for logging metrics to tensorboard |
| `val_interval` | 1000 | Validation interval |
| `save_interval` | `None` | Model checkpoint interval |

Sources: [options/train_options.py:60-70]()

### Iterative Encoding Settings

| Parameter | Default | Description |
|-----------|---------|-------------|
| `n_iters_per_batch` | 5 | Number of forward passes per batch during training |

Sources: [options/train_options.py:72-74]()

## Dataset Configuration

The dataset configuration in ReStyle is managed through the `data_configs.py` file, which defines the `DATASETS` dictionary mapping dataset types to their configurations:

```mermaid
flowchart TD
    A["DATASETS Dictionary"] --> B["ffhq_encode"]
    A --> C["cars_encode"]
    A --> D["church_encode"]
    A --> E["horse_encode"]
    A --> F["afhq_wild_encode"]
    A --> G["toonify"]
    
    subgraph "Dataset Configuration"
        H["transforms"]
        I["train_source_root"]
        J["train_target_root"]
        K["test_source_root"]
        L["test_target_root"]
    end
    
    B --> H
    B --> I
    B --> J
    B --> K
    B --> L
```

Each dataset entry contains:
- `transforms`: The transformation class to apply to dataset images
- `train_source_root`: Path to training source images
- `train_target_root`: Path to training target images
- `test_source_root`: Path to testing source images
- `test_target_root`: Path to testing target images

Sources: [configs/data_configs.py:4-48]()

## Path Configuration

Path configuration is managed through `paths_config.py`, which defines two main dictionaries:

1. `dataset_paths`: Specifies paths to different dataset directories
2. `model_paths`: Specifies paths to pretrained model weights

### Important Model Paths

| Model | Path |
|-------|------|
| `ir_se50` | `pretrained_models/model_ir_se50.pth` |
| `resnet34` | `pretrained_models/resnet34-333f7ec4.pth` |
| `stylegan_ffhq` | `pretrained_models/stylegan2-ffhq-config-f.pt` |
| `stylegan_cars` | `pretrained_models/stylegan2-car-config-f.pt` |
| `stylegan_church` | `pretrained_models/stylegan2-church-config-f.pt` |
| `stylegan_horse` | `pretrained_models/stylegan2-horse-config-f.pt` |
| `stylegan_ada_wild` | `pretrained_models/afhqwild.pt` |
| `stylegan_toonify` | `pretrained_models/ffhq_cartoon_blended.pt` |
| `moco` | `pretrained_models/moco_v2_800ep_pretrain.pt` |

Sources: [configs/paths_config.py:1-34]()

## Transforms Configuration

Image transformations for different datasets are defined in `transforms_config.py` through specialized classes that inherit from the abstract `TransformsConfig` class:

```mermaid
flowchart TD
    A["TransformsConfig"] --> B["EncodeTransforms"]
    A --> C["CarsEncodeTransforms"]
    
    B --> D["get_transforms()"]
    C --> E["get_transforms()"]
    
    subgraph "Transform Dictionary"
        F["transform_gt_train"]
        G["transform_source"]
        H["transform_test"]
        I["transform_inference"]
    end
    
    D --> F
    D --> G
    D --> H
    D --> I
    
    E --> F
    E --> G
    E --> H
    E --> I
```

Each transformation class defines four types of transforms:
- `transform_gt_train`: Transforms for ground-truth images during training
- `transform_source`: Transforms for source images (usually None in ReStyle)
- `transform_test`: Transforms for test images
- `transform_inference`: Transforms for inference images

Sources: [configs/transforms_config.py:1-62]()

## Training Process Flow

The following diagram illustrates how the configuration parameters influence the training process:

```mermaid
flowchart TD
    A["Parse TrainOptions"] --> B["Load Dataset based on dataset_type"]
    B --> C["Apply Transforms from transforms_config"]
    C --> D["Create DataLoader with batch_size & workers"]
    D --> E["Initialize Model with encoder_type"]
    E --> F["Load StyleGAN weights"]
    F --> G["Set Up Optimizer with learning_rate & optim_name"]
    G --> H["Configure Loss Functions with loss lambdas"]
    H --> I["Training Loop (max_steps iterations)"]
    I --> J["Forward Pass with n_iters_per_batch iterations"]
    J --> K["Compute Losses"]
    K --> L["Backward Pass & Optimizer Step"]
    L --> M["Log to Tensorboard every board_interval steps"]
    M --> N["Save Images every image_interval steps"]
    N --> O["Validate every val_interval steps"]
    O --> P["Save Checkpoint every save_interval steps"]
    P --> Q{"Continue Training?"}
    Q -->|"Yes"| I
    Q -->|"No"| R["End Training"]
```

Sources: [options/train_options.py:1-78]()

## Domain-Specific Configuration

ReStyle supports training on multiple domains with specific configurations for each:

| Domain | Resolution | Special Transforms | StyleGAN Model |
|--------|------------|-------------------|----------------|
| Faces (FFHQ) | 256×256 | Regular transforms | `stylegan_ffhq` |
| Cars | 192×256 | Car-specific transforms | `stylegan_cars` |
| Churches | 256×256 | Regular transforms | `stylegan_church` |
| Horses | 256×256 | Regular transforms | `stylegan_horse` |
| AFHQ Wild | 256×256 | Regular transforms | `stylegan_ada_wild` |

Sources: [configs/data_configs.py:4-48](), [configs/transforms_config.py:15-62](), [configs/paths_config.py:18-26]()

## Example Configuration

Below is an example configuration for training a ReStyle model on the FFHQ dataset:

```
python scripts/train.py \
  --exp_dir=experiments/restyle_psp_ffhq \
  --dataset_type=ffhq_encode \
  --encoder_type=BackboneEncoder \
  --batch_size=8 \
  --workers=8 \
  --learning_rate=0.0001 \
  --optim_name=ranger \
  --lpips_lambda=0.8 \
  --id_lambda=0.1 \
  --l2_lambda=1.0 \
  --w_norm_lambda=0.005 \
  --start_from_latent_avg \
  --max_steps=500000 \
  --image_interval=100 \
  --board_interval=50 \
  --val_interval=1000 \
  --save_interval=10000 \
  --n_iters_per_batch=5
```

This configuration:
1. Sets up an experiment directory for saving results
2. Uses the FFHQ dataset
3. Uses the BackboneEncoder architecture
4. Sets batch size and worker threads
5. Configures optimizer settings
6. Sets loss function weights
7. Enables starting from the latent average
8. Configures training intervals
9. Sets 5 iterative refinement steps per batch

---

# Page: Loss Functions

# Loss Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [criteria/id_loss.py](criteria/id_loss.py)
- [criteria/lpips/__init__.py](criteria/lpips/__init__.py)
- [training/coach_restyle_e4e.py](training/coach_restyle_e4e.py)
- [training/coach_restyle_psp.py](training/coach_restyle_psp.py)

</details>



This page documents the loss functions used in the ReStyle framework for training the encoders. Loss functions are critical components in the training pipeline as they guide the optimization process toward generating high-quality and editable latent representations. For information about the training pipeline as a whole, see [Training Pipeline](#4).

## Overview of Loss Functions

The ReStyle framework employs multiple loss functions to balance reconstruction quality with latent space properties. Each loss targets different aspects of the encoder's performance, from pixel-level accuracy to identity preservation and latent space structure.

```mermaid
flowchart LR
    A["Input & Output Images"] --> B["Perceptual Losses"]
    A --> C["Pixel-Level Losses"]
    D["Generated Latents"] --> E["Latent Regularization"]
    D --> F["Adversarial Losses"]
    
    subgraph "Perceptual Losses"
        B1["ID Loss"]
        B2["LPIPS Loss"]
        B3["MoCo Loss"]
    end
    
    subgraph "Pixel-Level Losses"
        C1["L2 Loss (MSE)"]
    end
    
    subgraph "Latent Regularization"
        E1["W-Norm Loss"]
        E2["Delta Regularization Loss"]
    end
    
    subgraph "Adversarial Losses"
        F1["W-Discriminator Loss"]
    end
    
    B --> B1 & B2 & B3
    C --> C1
    E --> E1 & E2
    F --> F1
```

*Diagram: Loss Function Categories in ReStyle*

Sources: [training/coach_restyle_e4e.py:299-335](), [training/coach_restyle_psp.py:243-271]()

## Common Loss Functions

Both the pSp and e4e encoders utilize the following core loss functions:

### L2 Loss (MSE)

The L2 loss measures the pixel-level mean squared error between the generated image and the target image.

```python
loss_l2 = F.mse_loss(y_hat, y)
```

This loss encourages the encoder to produce images that closely match the target image at the pixel level.

Sources: [training/coach_restyle_e4e.py:321-323](), [training/coach_restyle_psp.py:252-255]()

### LPIPS Loss

The Learned Perceptual Image Patch Similarity (LPIPS) loss measures perceptual differences between images using a pretrained network (AlexNet).

```mermaid
flowchart LR
    A["Generated Image"] --> B["AlexNet Features"]
    C["Target Image"] --> D["AlexNet Features"] 
    B --- E["Feature Distance"]
    D --- E
    E --> F["LPIPS Loss"]
```

*Diagram: LPIPS Loss Calculation*

LPIPS loss produces results that better align with human perception compared to simple pixel-level metrics like MSE.

Sources: [training/coach_restyle_e4e.py:55-56](), [training/coach_restyle_e4e.py:324-327](), [training/coach_restyle_psp.py:53-54](), [training/coach_restyle_psp.py:256-259]()

### ID Loss

The ID loss uses a pretrained face recognition network (ArcFace) to ensure that the generated face maintains the same identity as the target face.

```mermaid
flowchart LR
    A["Input Image"] --> B["Face Recognition\nNetwork"]
    C["Generated Image"] --> B
    D["Target Image"] --> B
    B --> E["Feature Vectors"]
    E --> F["Cosine Similarity"]
    F --> G["ID Loss"]
```

*Diagram: ID Loss Calculation Process*

The ID loss is calculated by:
1. Extracting feature vectors from the input, generated, and target images using a pretrained ArcFace network
2. Computing cosine similarity between these feature vectors
3. Minimizing the negative similarity between the generated and target images

Sources: [training/coach_restyle_e4e.py:57-58](), [training/coach_restyle_e4e.py:315-319](), [training/coach_restyle_psp.py:54-55](), [training/coach_restyle_psp.py:247-251](), [criteria/id_loss.py:7-44]()

### MoCo Loss

The Momentum Contrast (MoCo) loss is an alternative to the ID loss and uses contrastive learning to measure feature similarity.

```python
if self.opts.moco_lambda > 0:
    loss_moco, sim_improvement, id_logs = self.moco_loss(y_hat, y, x)
```

The framework ensures that only one of ID loss or MoCo loss is active at a time:

```python
if self.opts.id_lambda > 0 and self.opts.moco_lambda > 0:
    raise ValueError('Both ID and MoCo loss have lambdas > 0! Please select only one to have non-zero lambda!')
```

Sources: [training/coach_restyle_e4e.py:52-60](), [training/coach_restyle_e4e.py:328-332](), [training/coach_restyle_psp.py:49-60](), [training/coach_restyle_psp.py:264-268]()

## Encoder-Specific Loss Functions

Some loss functions are specific to either the pSp or e4e encoder, reflecting their different optimization objectives.

### pSp-Specific: W-Norm Loss

The W-Norm loss encourages the generated latent codes to stay close to the average latent code of StyleGAN.

```python
if self.opts.w_norm_lambda > 0:
    loss_w_norm = self.w_norm_loss(latent, self.net.latent_avg)
```

This loss promotes better editability by keeping latent codes in the well-behaved regions of the StyleGAN latent space.

Sources: [training/coach_restyle_psp.py:56-57](), [training/coach_restyle_psp.py:260-263]()

### e4e-Specific: Adversarial Loss

The e4e encoder uses an adversarial loss with a latent code discriminator to ensure that the generated latent codes are similar to those that would be sampled from StyleGAN's latent space.

```mermaid
flowchart TD
    A["StyleGAN Latent\nSampling"] --> B["Real Latent W"]
    C["Input Image"] --> D["Encoder"] --> E["Generated Latent W"]
    
    B --> F["Discriminator"]
    E --> F
    F --> G["Real/Fake Prediction"]
    G --> H["Adversarial Loss"]
```

*Diagram: Adversarial Loss in e4e Encoder*

The discriminator is trained to distinguish between real latent codes sampled from StyleGAN and those generated by the encoder.

Sources: [training/coach_restyle_e4e.py:66-70](), [training/coach_restyle_e4e.py:305-307](), [training/coach_restyle_e4e.py:337-347]()

### e4e-Specific: Delta Regularization Loss

As part of e4e's progressive training strategy, a delta regularization loss is applied to control the differences between latent codes at different layers:

```python
if self.opts.progressive_steps and self.net.encoder.progressive_stage.value != 18:
    total_delta_loss = self.compute_delta_regularization_loss(latent, loss_dict)
```

This loss encourages a disentangled latent space that's more suitable for editing tasks.

Sources: [training/coach_restyle_e4e.py:310-312](), [training/coach_restyle_e4e.py:349-360]()

## Loss Function Configuration and Weighting

Each loss function has a corresponding lambda parameter that controls its weight in the total loss:

| Loss Function | Config Parameter | Default Value | Purpose |
|---------------|------------------|--------------|---------|
| L2 Loss | `l2_lambda` | Varies | Pixel-level reconstruction accuracy |
| LPIPS Loss | `lpips_lambda` | Varies | Perceptual similarity |
| ID Loss | `id_lambda` | Varies | Identity preservation |
| MoCo Loss | `moco_lambda` | 0 | Alternative to ID loss |
| W-Norm Loss | `w_norm_lambda` | Varies (pSp only) | Latent space regularization |
| Adversarial Loss | `w_discriminator_lambda` | Varies (e4e only) | Latent distribution alignment |
| Delta Regularization | `delta_norm_lambda` | Varies (e4e only) | Progressive training control |

The final loss is a weighted sum of all active loss components:

```
Total Loss = l2_lambda * L2_Loss + lpips_lambda * LPIPS_Loss + id_lambda * ID_Loss + 
             moco_lambda * MoCo_Loss + w_norm_lambda * W_Norm_Loss + 
             w_discriminator_lambda * Adversarial_Loss + delta_norm_lambda * Delta_Loss
```

Sources: [training/coach_restyle_e4e.py:299-335](), [training/coach_restyle_psp.py:243-271]()

## Loss Functions in the Training Process

During training, loss functions are calculated for each iteration and batch, driving the optimization process:

```mermaid
flowchart TD
    A["Input Image"] --> B["Forward Pass"]
    B --> C["Generated Image\nand Latent Code"]
    C --> D["Calculate Losses"]
    D --> E["Compute Gradients"]
    E --> F["Update Encoder Weights"]
    D --> G["Log Metrics and Images"]
    
    subgraph "Loss Calculation"
        D1["L2 Loss"]
        D2["LPIPS Loss"]
        D3["ID/MoCo Loss"]
        D4["Encoder-Specific Losses"]
        D --> D1 & D2 & D3 & D4
        D1 & D2 & D3 & D4 --> D5["Weighted Sum"]
    end
```

*Diagram: Loss Functions in Training Loop*

For both e4e and pSp encoders, the loss calculation happens within the `calc_loss` method in their respective coach classes:

```python
def calc_loss(self, x, y, y_hat, latent):
    loss_dict = {}
    loss = 0.0
    id_logs = None
    
    # Apply all relevant loss functions with their weights
    # ...
    
    loss_dict['loss'] = float(loss)
    return loss, loss_dict, id_logs
```

Sources: [training/coach_restyle_e4e.py:107-140](), [training/coach_restyle_psp.py:107-113](), [training/coach_restyle_e4e.py:299-335](), [training/coach_restyle_psp.py:243-271]()

## Optimization Strategy

The ReStyle framework combines these multiple loss functions in a carefully balanced way to achieve two main objectives:

1. **High-quality image reconstruction**: Using pixel-level and perceptual losses (L2, LPIPS, ID/MoCo)
2. **Latent space properties for editing**: Using regularization and adversarial losses (W-Norm, Delta Regularization, Adversarial)

This dual focus enables the encoders to produce latent codes that not only reconstruct the input images faithfully but also facilitate subsequent editing operations in the StyleGAN latent space.

Sources: [training/coach_restyle_e4e.py:21-24](), [training/coach_restyle_psp.py:21-24]()

---

# Page: Inference

# Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [cog.yaml](cog.yaml)
- [predict.py](predict.py)
- [utils/inference_utils.py](utils/inference_utils.py)

</details>



This page documents the inference process for the ReStyle encoder system. It covers how to use pre-trained models to encode images into StyleGAN latent representations, with a focus on the iterative refinement mechanism that defines ReStyle. For training information, see [Training Pipeline](#4).

## Overview of Inference Process

The ReStyle inference process transforms an input image into a latent code that, when passed through a StyleGAN generator, produces a reconstructed image that closely resembles the input. What distinguishes ReStyle from other encoders is its iterative refinement approach, which progressively improves the latent code through multiple steps.

### Core Inference Flow

```mermaid
flowchart LR
    A["Input Image"] --> B["Preprocessing"]
    B --> C["Iterative Refinement Loop"]
    C --> D["Final Latent Code"]
    D --> E["StyleGAN Generator"]
    E --> F["Output Image"]
    
    subgraph "Iterative Refinement"
        G["Input + Average/Previous"] --> H["Encoder Forward Pass"]
        H --> I["Update Latent"]
        I --> J["Generate New Output"]
        J --> G
    end
    
    C -.-> G
```

Sources: [utils/inference_utils.py:16-50](), [predict.py:82-138]()

## Iterative Refinement Mechanism

The key innovation of ReStyle is its iterative refinement process. Instead of predicting the final latent code in a single pass, ReStyle uses a feedback loop where each iteration's output becomes part of the next iteration's input.

### Iterative Refinement Flow

```mermaid
sequenceDiagram
    participant Input as "Input Image"
    participant Encoder as "ReStyle Encoder"
    participant Generator as "StyleGAN Generator"
    
    Note over Input,Generator: First Iteration
    Input->>Encoder: Input Image + Average Image
    Encoder->>Generator: Initial Latent Prediction
    Generator->>Encoder: Generated Output
    
    Note over Input,Generator: Subsequent Iterations
    Input->>Encoder: Input Image + Previous Output
    Encoder->>Generator: Refined Latent Prediction
    Generator->>Encoder: Improved Output
    
    Note over Input,Generator: Process repeats for n_iters_per_batch
```

Sources: [utils/inference_utils.py:16-50]()

### Technical Details of Refinement

The `run_on_batch` function is the core implementation of the iterative refinement process:

1. **First Iteration**: The input image is concatenated with an average image (representing the "average" face or object for the domain)
2. **Subsequent Iterations**: The input image is concatenated with the previous iteration's output
3. **For Each Iteration**:
   - Feed the concatenated input to the encoder
   - Get a new latent code prediction
   - Generate a new output image using StyleGAN
   - Store the intermediate results
   - Resize the output for the next iteration (if applicable)

Sources: [utils/inference_utils.py:16-50]()

## Running Inference

### Basic Inference

To run inference on images using a pre-trained ReStyle model:

```mermaid
flowchart TD
    A["Load Pre-trained Model"] --> B["Prepare Input Image"]
    B --> C["Create Average Image"]
    C --> D["Run Iterative Inference"]
    D --> E["Post-process Results"]
    
    subgraph "run_on_batch Function"
        F["Initialize Variables"] --> G["Loop Through Iterations"]
        G --> H["Concatenate Input with Previous Output"]
        H --> I["Forward Pass Through Encoder"]
        I --> J["Store Intermediate Results"]
        J --> G
    end
    
    D -.-> F
```

Sources: [predict.py:82-138](), [utils/inference_utils.py:16-50]()

### Command-Line Inference

The repository provides scripts for running inference on batches of images. The main script is `scripts/inference_iterative.py`, which can be used as follows:

1. **Basic Inference**: Saves each iteration's outputs in separate sub-directories
2. **Step-by-Step Inference**: Using `scripts/inference_iterative_save_coupled.py` to save all steps side-by-side for easy comparison

Sources: [README.md:229-280]()

## Advanced Inference Techniques

### Encoder Bootstrapping

ReStyle supports an encoder bootstrapping technique where two separately trained encoders are used in sequence to perform cross-domain translation, such as toonification.

```mermaid
flowchart LR
    A["Input Image"] --> B["FFHQ Encoder"]
    B --> C["Intermediate Latent Code"]
    C --> D["Toon Encoder"]
    D --> E["Final Latent Code"]
    E --> F["Toon Generator"]
    F --> G["Toonified Output"]
```

Sources: [predict.py:144-204](), [README.md:337-371]()

### Image Editing with Inference

ReStyle, particularly when combined with e4e (encoder for editing), supports semantic image editing by manipulating the inverted latent codes.

```mermaid
flowchart TD
    A["Input Image"] --> B["ReStyle Encoder"]
    B --> C["W+ Latent Code"]
    C --> D["Edit Latent Code"]
    D --> E["StyleGAN Generator"]
    E --> F["Edited Output"]
    
    C --> G["Age Edit"]
    C --> H["Pose Edit"]
    C --> I["Smile Edit"]
    
    G --> D
    H --> D
    I --> D
```

Sources: [README.md:308-335]()

## Technical Implementation

### Key Function: run_on_batch

The core function for inference is `run_on_batch` in [utils/inference_utils.py:16-50](). It takes the following parameters:

- `inputs`: Batch of input images
- `net`: The ReStyle encoder network (either pSp or e4e based)
- `opts`: Options containing configuration settings
- `avg_image`: The average image for the domain

The function returns:
- `results_batch`: Dictionary with intermediate outputs for each step
- `results_latent`: Dictionary with latent codes for each step

This function implements the iterative refinement loop:

1. For the first iteration, it concatenates inputs with the average image
2. For subsequent iterations, it concatenates inputs with the previous output
3. For each iteration, it runs a forward pass through the network and stores the results

Sources: [utils/inference_utils.py:16-50]()

### Input Processing and Transformations

Different domains require specific preprocessing:

| Domain | Resolution | Transformation |
|--------|------------|----------------|
| Faces  | 256x256    | Alignment using MTCNN/dlib |
| Cars   | 192x256    | No alignment needed |
| Church | 256x256    | No alignment needed |
| Horses | 256x256    | No alignment needed |

For face images, alignment is a crucial preprocessing step:

```mermaid
flowchart LR
    A["Original Image"] --> B["Face Detection"]
    B --> C["Landmark Detection"]
    C --> D["Affine Transformation"]
    D --> E["Aligned Face"]
```

Sources: [predict.py:206-215]()

### Output Formats

The inference process generates several outputs:

1. **Reconstructed Images**: The visual result of the StyleGAN-generated images
2. **Latent Codes**: The W+ space latent representations that can be used for editing
3. **Intermediate Results**: The progressive improvements across iterations

Sources: [utils/inference_utils.py:40-42](), [predict.py:232-247]()

## Common Usage Patterns

### Standard Inference

```
python scripts/inference_iterative.py \
--exp_dir=/path/to/experiment \
--checkpoint_path=experiment/checkpoints/best_model.pt \
--data_path=/path/to/test_data \
--test_batch_size=4 \
--test_workers=4 \
--n_iters_per_batch=5
```

### Step-by-Step Visual Inference

```
python scripts/inference_iterative_save_coupled.py \
--exp_dir=/path/to/experiment \
--checkpoint_path=experiment/checkpoints/best_model.pt \
--data_path=/path/to/test_data \
--test_batch_size=4 \
--test_workers=4 \
--n_iters_per_batch=5
```

### Encoder Bootstrapping (e.g., Toonification)

```
python scripts/encoder_bootstrapping_inference.py \
--exp_dir=/path/to/experiment \
--model_1_checkpoint_path=/path/to/restyle_psp_ffhq_encode.pt \
--model_2_checkpoint_path=/path/to/restyle_psp_toonify.pt \
--data_path=/path/to/test_data \
--test_batch_size=4 \
--test_workers=4 \
--n_iters_per_batch=1
```

Sources: [README.md:229-371]()

## Parameter Tuning

### Number of Iterations

The `n_iters_per_batch` parameter controls how many refinement steps are performed:

- **Face Domain**: 5 iterations typically provides good results
- **Toonification**: 1-2 iterations is usually sufficient
- **Other Domains**: 3-5 iterations is a good starting point

More iterations generally improve reconstruction quality but increase inference time.

Sources: [predict.py:55-66]()

## Integration with Downstream Tasks

The latent codes produced by ReStyle can be used for various downstream tasks:

1. **Image Manipulation**: Editing semantic attributes (age, pose, expression)
2. **Latent Space Interpolation**: Creating smooth animations between images
3. **Style Mixing**: Combining attributes from different images

Sources: [README.md:308-335]()

---

# Page: Iterative Inference

# Iterative Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/inference_iterative.py](scripts/inference_iterative.py)
- [scripts/inference_iterative_save_coupled.py](scripts/inference_iterative_save_coupled.py)
- [utils/inference_utils.py](utils/inference_utils.py)

</details>



This document explains the iterative inference mechanism implemented in the ReStyle encoder framework. The iterative inference process is a key innovation of ReStyle that gradually refines latent code predictions through multiple forward passes, resulting in higher quality image reconstructions compared to direct one-shot encoding methods. For information about encoder bootstrapping, which can be used in conjunction with iterative inference, see [Encoder Bootstrapping](#5.2).

## Concept and Purpose

ReStyle's iterative inference approach addresses a fundamental challenge in StyleGAN inversion: accurately mapping real images to the StyleGAN latent space. Instead of attempting to predict the final latent code in a single forward pass, ReStyle employs an iterative refinement process that progressively improves the latent code estimation through multiple iterations.

```mermaid
flowchart TD
    A["Input Image"] --> B["Iteration 1"]
    B --> C["Iteration 2"]
    C --> D["Iteration 3"]
    D --> E["..."]
    E --> F["Final Latent Code W+"]
    F --> G["StyleGAN Generator"]
    G --> H["Reconstructed Image"]
    
    subgraph "Refinement Process"
        I["Initial Prediction"] --> J["Residual Learning"]
        J --> K["Updated Prediction"]
        K --> L["Further Refinement"]
    end
```

Sources: [scripts/inference_iterative.py](), [utils/inference_utils.py]()

## Implementation Architecture

The iterative inference mechanism builds on either the pSp or e4e encoder architecture, adding the ability to refine latent codes over multiple iterations. Each iteration uses information from both the input image and the previous iteration's output.

```mermaid
flowchart LR
    A["Input Image"] --> B1["Concatenate Inputs"]
    C1["Average Image \n(First Iteration)"] --> B1
    
    B1 --> D1["Encoder Forward Pass"]
    D1 --> E1["Latent Code W+"]
    E1 --> F1["StyleGAN Generator"]
    F1 --> G1["Output Image (Iter 1)"]
    
    A --> B2["Concatenate Inputs"]
    G1 --> B2
    
    B2 --> D2["Encoder Forward Pass"]
    D2 --> E2["Updated Latent Code W+"]
    E2 --> F2["StyleGAN Generator"]
    F2 --> G2["Output Image (Iter 2)"]
    
    G2 -...-> Gn["Final Output Image"]
    
    style A fill:#f9f9f9,stroke:#333,stroke-width:2px
    style G1 fill:#f9f9f9,stroke:#333,stroke-width:2px
    style G2 fill:#f9f9f9,stroke:#333,stroke-width:2px
    style Gn fill:#f9f9f9,stroke:#333,stroke-width:2px
```

Sources: [utils/inference_utils.py:16-50]()

## Core Implementation: run_on_batch

The iterative inference process is implemented in the `run_on_batch` function, which performs the following steps:

1. Initialize empty results containers
2. For the first iteration:
   - Concatenate input images with the average StyleGAN image
3. For subsequent iterations:
   - Concatenate input images with the previous iteration's output
4. Run the encoder forward pass to predict latent codes
5. Generate output images using the StyleGAN generator
6. Process and store the intermediate results
7. Resize outputs for the next iteration
8. Repeat for the specified number of iterations

```mermaid
sequenceDiagram
    participant Input as "Input Image"
    participant Encoder as "ReStyle Encoder"
    participant Generator as "StyleGAN Generator"
    participant Buffer as "Results Buffer"
    
    Note over Encoder: First Iteration (i=0)
    Input ->> Encoder: Input Image
    Encoder ->> Encoder: Concatenate with Average Image
    Encoder ->> Generator: Predict Initial Latent Code
    Generator ->> Buffer: Generate Output Image
    
    Note over Encoder: Subsequent Iterations (i>0)
    Input ->> Encoder: Input Image
    Buffer ->> Encoder: Previous Output Image
    Encoder ->> Encoder: Concatenate Input + Previous Output
    Encoder ->> Generator: Predict Updated Latent Code
    Generator ->> Buffer: Generate Refined Output Image
    
    Note over Encoder: Repeat for N iterations
```

Sources: [utils/inference_utils.py:16-50]()

### Key Implementation Details

The `run_on_batch` function handles the core iterative inference logic:

```python
def run_on_batch(inputs, net, opts, avg_image):
    y_hat, latent = None, None
    results_batch = {idx: [] for idx in range(inputs.shape[0])}
    results_latent = {idx: [] for idx in range(inputs.shape[0])}
    for iter in range(opts.n_iters_per_batch):
        if iter == 0:
            avg_image_for_batch = avg_image.unsqueeze(0).repeat(inputs.shape[0], 1, 1, 1)
            x_input = torch.cat([inputs, avg_image_for_batch], dim=1)
        else:
            x_input = torch.cat([inputs, y_hat], dim=1)

        y_hat, latent = net.forward(x_input,
                                    latent=latent,
                                    randomize_noise=False,
                                    return_latents=True,
                                    resize=opts.resize_outputs)
        
        # Store intermediate results...
        # Resize output for next iteration...
```

Sources: [utils/inference_utils.py:16-50]()

## Average Image Initialization

The first iteration of the refinement process uses the average image generated from the StyleGAN's average latent code as a starting point. This gives the encoder a reasonable initial guess to work from.

```mermaid
flowchart LR
    A["net.latent_avg"] --> B["StyleGAN Generator"]
    B --> C["Average Image"]
    C --> D["First Iteration Input"]
    
    style A fill:#f9f9f9,stroke:#333,stroke-width:2px
    style C fill:#f9f9f9,stroke:#333,stroke-width:2px
```

Sources: [utils/inference_utils.py:4-13]()

The average image is generated using the `get_average_image` function:

```python
def get_average_image(net, opts):
    avg_image = net(net.latent_avg.unsqueeze(0),
                    input_code=True,
                    randomize_noise=False,
                    return_latents=False,
                    average_code=True)[0]
    avg_image = avg_image.to('cuda').float().detach()
    # Dataset-specific processing...
    return avg_image
```

Sources: [utils/inference_utils.py:4-13]()

## Running Inference with Multiple Iterations

The inference process is handled by two main scripts:

1. `inference_iterative.py` - Runs iterative inference and saves each iteration's output separately
2. `inference_iterative_save_coupled.py` - Runs iterative inference and saves results in a side-by-side format

The main workflow in both scripts follows these steps:

1. Parse command-line options
2. Load the pre-trained model checkpoint
3. Set up the inference dataset and dataloader
4. Obtain the average image
5. Process each batch:
   - Run iterative inference via `run_on_batch`
   - Store the results at each iteration
   - Track timing information
6. Save the outputs and statistics

Sources: [scripts/inference_iterative.py:23-107](), [scripts/inference_iterative_save_coupled.py:24-104]()

## Configuration Parameters

The iterative inference process can be configured with the following key parameters:

| Parameter | Description | Default | Location |
|-----------|-------------|---------|----------|
| `n_iters_per_batch` | Number of refinement iterations | 5 | Test options |
| `resize_outputs` | Whether to resize outputs between iterations | False | Test options |
| `test_batch_size` | Batch size for inference | 2 | Test options |
| `checkpoint_path` | Path to the model checkpoint | Required | Test options |
| `data_path` | Path to test images | Required | Test options |
| `test_workers` | Number of worker threads for data loading | 2 | Test options |

Sources: [scripts/inference_iterative.py:23-34]()

## Output Storage and Visualization

The inference process saves outputs in two possible formats:

1. **Individual outputs**: Each iteration's output is saved in a separate directory
2. **Coupled visualization**: All iterations are combined into a single side-by-side image

```mermaid
flowchart TD
    A["run_on_batch()"] --> B["results_batch"]
    A --> C["results_latent"]
    
    B --> D["Save Images"]
    C --> E["Save Latents"]
    
    D --> F["Individual Directories\n/0/, /1/, /2/, ..."]
    D --> G["Side-by-Side\nCoupled Visualization"]
    E --> H["latents.npy"]
    
    style A fill:#f9f9f9,stroke:#333,stroke-width:2px
    style B fill:#f9f9f9,stroke:#333,stroke-width:2px
    style C fill:#f9f9f9,stroke:#333,stroke-width:2px
```

Sources: [scripts/inference_iterative.py:80-92](), [scripts/inference_iterative_save_coupled.py:80-91]()

## Performance Tracking

The inference scripts track the runtime performance:

```python
tic = time.time()
result_batch, result_latents = run_on_batch(input_cuda, net, opts, avg_image)
toc = time.time()
global_time.append(toc - tic)
```

At the end of inference, the average runtime and standard deviation are computed and saved:

```python
result_str = 'Runtime {:.4f}+-{:.4f}'.format(np.mean(global_time), np.std(global_time))
```

Sources: [scripts/inference_iterative.py:75-100]()

## Dataset-Specific Adaptations

The inference process includes special handling for certain datasets:

1. For car images (`dataset_type == "cars_encode"`):
   - Different resizing dimensions (256x192 instead of 256x256)
   - Image cropping to focus on relevant portions

2. For face datasets:
   - Uses a face pooling layer for consistent resizing

Sources: [utils/inference_utils.py:38-48]()

## Practical Usage Example

To run iterative inference on a set of images:

```bash
python scripts/inference_iterative.py \
  --exp_dir=experiments/my_experiment \
  --checkpoint_path=experiments/my_experiment/checkpoints/best_model.pt \
  --data_path=data/test_images \
  --test_batch_size=4 \
  --n_iters_per_batch=5
```

For side-by-side visualization:

```bash
python scripts/inference_iterative_save_coupled.py \
  --exp_dir=experiments/my_experiment \
  --checkpoint_path=experiments/my_experiment/checkpoints/best_model.pt \
  --data_path=data/test_images \
  --n_iters_per_batch=5
```

Sources: [scripts/inference_iterative.py](), [scripts/inference_iterative_save_coupled.py]()

---

# Page: Encoder Bootstrapping

# Encoder Bootstrapping

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [scripts/encoder_bootstrapping_inference.py](scripts/encoder_bootstrapping_inference.py)

</details>



## Overview

Encoder Bootstrapping is a technique implemented in the ReStyle system that enables cross-domain image translation without requiring paired training data. It works by leveraging two separate encoder models trained on different domains to perform sequential processing of an input image. This technique is particularly effective for transformations like image toonification, where direct paired supervision is difficult to obtain.

For details on the iterative inference process used in conjunction with this technique, see [Iterative Inference](#5.1).

Sources: [README.md:337-371]()

## Architecture and Flow

Encoder bootstrapping combines two separate encoder models in a sequential pipeline. The first encoder provides an initial latent code in domain A, which is then further processed by the second encoder to produce a latent code in domain B.

```mermaid
flowchart LR
    subgraph "Encoder Bootstrapping Pipeline"
        A["Input Image"] --> B["First Encoder (Domain A)"]
        B --> C["Initial Latent Code"]
        C --> D["First Generated Image"]
        D --> E["Second Encoder (Domain B)"]
        A --> E
        E --> F["Final Latent Code"]
        F --> G["Final Generated Output"]
    end

    style B stroke-width:2px
    style E stroke-width:2px
```

Sources: [scripts/encoder_bootstrapping_inference.py:113-141]()

The key architectural components include:
- Two separate encoder models (e.g., pSp or e4e)
- A shared StyleGAN generator that both encoders are trained to utilize
- A concatenation mechanism that combines the original input with intermediate outputs

```mermaid
flowchart TD
    subgraph "Implementation Components"
        A["run_on_batch() Function"] --> B["Stage 1: Initialization"]
        A --> C["Stage 2: Translation"]
        
        B --> D["net1.forward()"]
        C --> E["net2.forward()"]
        
        D --> F["Initial Latent Code"]
        F --> G["Initial Generated Image"]
        
        G --> H["Concatenate with Input"]
        H --> E
        
        E --> I["Final Latent Code"]
        I --> J["Final Generated Image"]
    end
    
    style A stroke-width:2px
    style D stroke-width:2px
    style E stroke-width:2px
```

Sources: [scripts/encoder_bootstrapping_inference.py:113-141]()

## Implementation Details

The encoder bootstrapping implementation consists of several key components:

1. **Model Loading**: Two separate encoder models are loaded with their respective weights.
2. **Average Image Initialization**: The first encoder uses an average image for initialization, similar to the standard ReStyle approach.
3. **Two-Stage Processing**:
   - Stage 1: The first encoder generates an initial latent code and reconstruction
   - Stage 2: The second encoder refines this into the target domain

### Core Function

The core implementation is in the `run_on_batch` function:

```
def run_on_batch(inputs, net1, net2, opts, avg_image):
    # Initialize using the first net with average image
    avg_image_for_batch = avg_image.unsqueeze(0).repeat(inputs.shape[0], 1, 1, 1)
    x_input = torch.cat([inputs, avg_image_for_batch], dim=1)
    y_hat, latent = net1.forward(x_input, latent=None, randomize_noise=False, return_latents=True)
    
    # Iteratively translate using the second net
    for iter in range(opts.n_iters_per_batch):
        x_input = torch.cat([inputs, y_hat], dim=1)
        y_hat, latent = net2.forward(x_input, latent=latent, randomize_noise=False, return_latents=True)
```

This function handles:
- Initial latent code generation using the first model
- Iterative refinement using the second model
- Storing intermediate results for visualization

Sources: [scripts/encoder_bootstrapping_inference.py:113-141]()

## Data Flow Diagram

```mermaid
sequenceDiagram
    participant Input as "Input Image"
    participant Net1 as "First Encoder (net1)"
    participant Net2 as "Second Encoder (net2)"
    participant StyleGAN as "StyleGAN Generator"
    participant Output as "Output Image"
    
    Input->>Net1: Concatenate with average image
    Net1->>StyleGAN: Generate latent code
    StyleGAN->>Net1: Return initial reconstruction
    Net1->>Net2: Pass latent code
    Input->>Net2: Concatenate with initial reconstruction
    Net2->>StyleGAN: Generate refined latent code
    StyleGAN->>Output: Generate final image
    
    Note over Net1,Net2: One or more iterations per encoder
```

Sources: [scripts/encoder_bootstrapping_inference.py:113-141]()

## Use Case: Toonification

The primary application of encoder bootstrapping in the ReStyle system is for image toonification, where:
- First encoder: Trained on the FFHQ dataset (realistic faces)
- Second encoder: Trained on a toonified StyleGAN domain
- No paired data is used during training

This approach enables translating real face images to stylized cartoon versions without requiring paired examples of real and toonified faces.

| Component | Model | Description |
|-----------|-------|-------------|
| First Encoder | ReStyle + pSp (FFHQ) | Encodes real face images into the FFHQ StyleGAN latent space |
| Second Encoder | ReStyle + pSp (Toonify) | Encodes from FFHQ latent space to toonified domain |
| Generator | Toonify Generator | StyleGAN2 model that can generate toonified faces |

Sources: [README.md:345-356]()

## Running Inference

To perform inference using encoder bootstrapping:

1. Load two pre-trained models (typically FFHQ and toonified domain)
2. Run the encoder bootstrapping inference script
3. The output shows a step-by-step progression from input to toonified result

### Example Usage

The script `encoder_bootstrapping_inference.py` can be used as follows:

```bash
python scripts/encoder_bootstrapping_inference.py \
--exp_dir=/path/to/experiment \
--model_1_checkpoint_path=/path/to/restyle_psp_ffhq_encode.pt \
--model_2_checkpoint_path=/path/to/restyle_psp_toonify.pt \
--data_path=/path/to/test_data \
--n_iters_per_batch=1
```

The script will:
1. Load both encoder models
2. Process input images through the two-stage pipeline
3. Save the step-by-step outputs side-by-side for visualization

Sources: [scripts/encoder_bootstrapping_inference.py:26-145](), [README.md:357-370]()

## Technical Implementation Details

```mermaid
classDiagram
    class EncoderBootstrapping {
        +run()
        +run_on_batch(inputs, net1, net2, opts, avg_image)
    }
    
    class pSp {
        +forward(x, latent, return_latents)
        +face_pool(images)
    }
    
    class e4e {
        +forward(x, latent, return_latents)
        +face_pool(images)
    }
    
    class StyleGAN2Generator {
        +forward(styles, noise)
    }
    
    EncoderBootstrapping --> pSp : uses as net1/net2
    EncoderBootstrapping --> e4e : uses as net1/net2
    pSp --> StyleGAN2Generator : uses
    e4e --> StyleGAN2Generator : uses
```

Key implementation notes:
- Both encoders can be either pSp or e4e architecture
- The input to the second encoder is the concatenation of the original input and the output of the first encoder
- Typically one iteration per encoder is sufficient for good results
- Both encoders are trained separately and only combined during inference

Sources: [scripts/encoder_bootstrapping_inference.py:26-56]()

## Comparison to Other Approaches

| Approach | Pros | Cons |
|----------|------|------|
| Encoder Bootstrapping | • No paired data needed<br>• Leverages existing pre-trained models<br>• Step-by-step refinement | • Requires two separate pre-trained models<br>• May not preserve all details | 
| CycleGAN | • No paired data needed<br>• End-to-end training | • Limited resolution<br>• Less control over style transfer |
| Paired Training | • Potentially more accurate<br>• Single model | • Requires paired data<br>• Domain-specific |

Sources: [README.md:345-356]()

---

# Page: Applications

# Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [cog.yaml](cog.yaml)
- [predict.py](predict.py)

</details>



This document provides an overview of the primary applications of the ReStyle encoder system and their implementation details. ReStyle enables various image manipulation tasks through its iterative refinement approach to StyleGAN inversion. For technical details about the model architecture itself, see [Model Architecture](#3).

## 1. Image Inversion

Image inversion is the core application of the ReStyle system, which converts real images into StyleGAN's latent space for further manipulation. Unlike traditional one-shot encoding methods, ReStyle uses an iterative refinement process to achieve higher-quality inversions.

The inversion process follows these steps:

```mermaid
flowchart LR
    A["Input Image"] --> B["Face Alignment (if faces)"]
    B --> C["Initial Average Latent"]
    C --> D["Iterative Refinement Loop"]
    
    subgraph "Refinement Process"
        D --> |"Iteration 1"| E["Concat Input + Average Image"]
        E --> F["Encoder Forward Pass"]
        F --> G["Update Latent"]
        G --> H["StyleGAN Generation"]
        H --> |"Next Iteration"| I["Concat Input + Previous Output"]
        I --> F
    end
    
    D --> J["Final Latent Code"]
    J --> K["Final Output Image"]
```

Sources: [predict.py:117-126](), [README.md:229-240]()

The inversion functionality is implemented across two main inference methods:

1. **Standard inference**: For inverting images to their corresponding latent codes
2. **Step-by-step inference**: For visualizing the progressive refinement process

These inference modes can be run using the provided scripts:

```mermaid
flowchart TD
    A["inference_iterative.py"] -->|"Standard Inference"| B["run_on_batch()"]
    C["inference_iterative_save_coupled.py"] -->|"Visualization"| B
    B --> D["ReStyle Encoder"]
    D --> E["StyleGAN Generator"]
    
    F["Input Parameters"] --> G{{"n_iters_per_batch"}}
    G --> B
```

Sources: [README.md:229-280](), [predict.py:82-142]()

## 2. Image Editing

ReStyle enables powerful semantic image editing capabilities by leveraging the disentangled latent space of StyleGAN. Once an image is inverted into the latent space, various edits can be applied by manipulating the latent code along specific directions.

The editing workflow:

```mermaid
flowchart LR
    A["Input Image"] --> B["ReStyle Inversion"]
    B --> C["Latent Code W+"]
    C --> D["Latent Manipulation"]
    D --> E["StyleGAN Generation"]
    E --> F["Edited Image"]
    
    subgraph "Edit Directions"
        G["Age"]
        H["Pose"]
        I["Smile"]
    end
    
    G --> D
    H --> D
    I --> D
```

Sources: [README.md:308-335]()

The system implements editing functionality specifically for the facial domain using directions obtained via InterFaceGAN. The editing directions supported include:

| Direction | Description |
|-----------|-------------|
| Age | Modifies perceived age of the subject |
| Pose | Adjusts the head pose/orientation |
| Smile | Adds or removes smile expression |

The editing functionality is particularly effective when using the `e4e` encoder variant, which is designed to produce more editable latent codes.

Sources: [README.md:316-335]()

## 3. Toonification via Encoder Bootstrapping

A unique application of ReStyle is image toonification, which transforms real face photographs into stylized cartoon versions. This is achieved through a technique called "encoder bootstrapping," which requires no paired training data.

```mermaid
flowchart TD
    A["Input Image"] --> B["Face Alignment"]
    B --> C["FFHQ Domain Encoder"]
    C --> D["Initial Latent Code"]
    D --> E["Toon Domain Encoder"]
    E --> F["Refined Latent Code"]
    F --> G["Toon StyleGAN Generator"]
    G --> H["Toonified Image"]
```

Sources: [README.md:337-370](), [predict.py:144-204]()

The implementation details include:

1. A standard FFHQ-trained ReStyle encoder first inverts the image
2. The resulting latent code is then passed to a toon-domain encoder
3. The toon-domain encoder refines the latent to suit the toon generator
4. The toon StyleGAN generator produces the final toonified image

This process is implemented in the `encoder_bootstrapping_inference.py` script and can be used through the `run_toonify_bootstrapping` method in the predictor:

```mermaid
flowchart TD
    A["Predictor"] --> |"toonify request"| B["run_toonify_bootstrapping()"]
    B --> C["load_models()"]
    C --> D["net_ffhq"]
    C --> E["net_toonify"]
    D --> F["run_on_batch()"]
    E --> F
    F --> G["StyleGAN Generation"]
    G --> H["Output Image"]
```

Sources: [predict.py:144-204](), [README.md:344-370]()

## 4. Animation Generation

ReStyle supports creating smooth animations by interpolating between latent codes of different images. This allows for seamless transitions between different faces or objects.

```mermaid
flowchart LR
    A["Source Image"] --> B["ReStyle Inversion"]
    C["Target Image"] --> D["ReStyle Inversion"]
    B --> E["Source Latent Code"]
    D --> F["Target Latent Code"]
    E --> G["Latent Space Interpolation"]
    F --> G
    G --> H["Frame Generation"]
    H --> I["Animation Sequence"]
```

Sources: [README.md:12-13](), [README.md:225-227]()

The animation functionality is provided through a dedicated Colab notebook (`animations_playground.ipynb`), which:

1. Inverts source and target images to their latent representations
2. Creates interpolation frames by linearly combining the latent codes
3. Generates output frames using StyleGAN
4. Combines frames into a smooth animation

This application showcases the quality of ReStyle's inversion by demonstrating smooth transitions between real images.

Sources: [README.md:12-13](), [README.md:225-227]()

## 5. Domain-Specific Applications

The ReStyle framework has been applied across various domains beyond facial images:

| Domain | Model Variant | Application Examples |
|--------|---------------|---------------------|
| FFHQ Faces | ReStyle-pSp, ReStyle-e4e | Facial editing, toonification, animation |
| Cars | ReStyle-pSp, ReStyle-e4e | Car design modification, style transfer |
| Churches | ReStyle-pSp, ReStyle-e4e | Architectural style transfer |
| AFHQ Wild | ReStyle-pSp, ReStyle-e4e | Animal image manipulation |
| Horses | ReStyle-e4e | Horse appearance editing |

Each domain has pre-trained models available and specific applications leveraging the unique characteristics of that domain.

Sources: [README.md:63-86](), [predict.py:19-33]()

## Implementation Details

The applications are implemented through a combination of scripts and notebooks:

1. **Inference Scripts**:
   - `inference_iterative.py` - Standard inference for inversion
   - `inference_iterative_save_coupled.py` - Visualization of iterative refinement
   - `inference_editing.py` - For semantic editing operations
   - `encoder_bootstrapping_inference.py` - For toonification via bootstrapping

2. **Notebooks**:
   - `inference_playground.ipynb` - Interactive exploration of inversion capabilities
   - `animations_playground.ipynb` - For creating animation sequences

3. **Predictor Interface**:
   - `predict.py` - Provides a unified interface for the various applications

The implementation allows for configuration of the number of iterative refinement steps, choice of encoder architecture (pSp or e4e), and domain-specific settings.

Sources: [predict.py:54-81](), [README.md:219-227]()

---

# Page: Image Editing

# Image Editing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [editing/inference_editing.py](editing/inference_editing.py)
- [editing/interfacegan_directions/age.pt](editing/interfacegan_directions/age.pt)
- [editing/interfacegan_directions/smile.pt](editing/interfacegan_directions/smile.pt)
- [editing/latent_editor.py](editing/latent_editor.py)

</details>



## Purpose and Scope

This document describes the image editing capabilities of the ReStyle encoder system. It covers the semantic editing of images after they have been inverted into StyleGAN's latent space using the ReStyle framework. For information about the inversion process itself, see [Inference](#5) and [Iterative Inference](#5.1).

## Editing Process Overview

The ReStyle framework enables semantic image editing by first accurately inverting real images into the latent space of StyleGAN and then applying controlled modifications along semantically meaningful directions in that latent space.

```mermaid
flowchart LR
    A["Input Image"] --> B["ReStyle Encoder"]
    B --> C["W+ Latent Code"]
    C --> D["LatentEditor"]
    D --> E["Edited Latent Code"]
    E --> F["StyleGAN Generator"]
    F --> G["Edited Image"]
    
    H["Direction Vectors"] -->|"age, smile, pose"| D
```

Sources: [editing/inference_editing.py:126-137](), [editing/latent_editor.py:5-33]()

## Supported Edit Directions

The system currently supports three primary edit directions for facial images:

1. **Age**: Controls the perceived age of the person 
2. **Smile**: Adjusts the facial expression to add or remove a smile
3. **Pose**: Modifies the head orientation and rotation

These directions are implemented as learned vectors in the W+ latent space of StyleGAN, derived through the InterfaceGAN approach.

```mermaid
graph TD
    subgraph "Latent Space Manipulation"
        A["W+ Latent Code"] --> B["Original Image"]
        A -->|"+age direction × factor"| C["Older"]
        A -->|"-age direction × factor"| D["Younger"]
        A -->|"+smile direction × factor"| E["Smiling"]
        A -->|"-smile direction × factor"| F["Not Smiling"]
        A -->|"+pose direction × factor"| G["Rotated Head"]
        A -->|"-pose direction × factor"| H["Opposite Rotation"]
    end
```

Sources: [editing/latent_editor.py:8-13](), [editing/interfacegan_directions/age.pt](), [editing/interfacegan_directions/smile.pt]()

## Editing Implementation

### LatentEditor Class

The core component for image editing is the `LatentEditor` class, which:

1. Loads pre-trained direction vectors
2. Applies these directions to latent codes with controllable intensity
3. Generates edited images using StyleGAN

```mermaid
classDiagram
    class LatentEditor {
        +stylegan_generator
        +interfacegan_directions
        +__init__(stylegan_generator)
        +apply_interfacegan(latents, direction, factor, factor_range)
        -_latents_to_image(all_latents)
    }
    
    LatentEditor -- StyleGAN : uses for generation
    LatentEditor -- InterfaceGANDirections : loads
```

The editing process works by adding a scaled direction vector to the original latent code:

```
edited_latent = original_latent + factor * direction_vector
```

Where `factor` controls the edit intensity and can be positive or negative.

Sources: [editing/latent_editor.py:15-26]()

### Editing Pipeline

The complete editing pipeline consists of these steps:

```mermaid
sequenceDiagram
    participant Input as "Input Image"
    participant Encoder as "ReStyle-e4e Encoder"
    participant Editor as "LatentEditor"
    participant Generator as "StyleGAN Generator"
    participant Output as "Edited Images"
    
    Input->>Encoder: Iterative Inversion
    Encoder->>Editor: W+ Latent Code
    Editor->>Editor: Apply Direction with Factor Range
    Editor->>Generator: Generate from Modified Latents
    Generator->>Output: Edited Images
```

During the editing process, a range of factor values can be applied to create variations with different edit intensities.

Sources: [editing/inference_editing.py:67-83](), [editing/inference_editing.py:126-145]()

## Using the Editing Script

The system provides the `inference_editing.py` script for performing image edits:

```
python editing/inference_editing.py \
--exp_dir=/path/to/experiment \
--checkpoint_path=/path/to/e4e_ffhq_encoder.pt \
--data_path=/path/to/test_data \
--test_batch_size=4 \
--test_workers=4 \
--n_iters_per_batch=5 \
--edit_directions=age,smile,pose \
--factor_ranges=5,5,5
```

Key parameters:

| Parameter | Description |
|-----------|-------------|
| `--exp_dir` | Directory for saving results |
| `--checkpoint_path` | Path to the ReStyle-e4e model |
| `--data_path` | Path to images for editing |
| `--n_iters_per_batch` | Number of refinement iterations |
| `--edit_directions` | Comma-separated list of edit directions |
| `--factor_ranges` | Comma-separated list of factor ranges (±) |

The script will save editing results in the specified experiment directory under `editing_results/[direction_name]` and combined results under `editing_coupled/`.

Sources: [editing/inference_editing.py:23-32](), [editing/inference_editing.py:35-45]()

## Limitations

- The current implementation only supports editing in the **facial domain** (FFHQ dataset)
- Only works with the **ReStyle-e4e** model (not ReStyle-pSp)
- Limited to three predefined edit directions (age, smile, pose)

## Output Format

For each input image, the script creates visualization strips showing:

1. **Original image**
2. **Inversion result** (before editing)
3. **Edited results** with factors ranging from -N to +N

This allows for easy visualization of the editing effect and strength.

```mermaid
graph TD
    subgraph "Output Format"
        A["Input Image"] --- B["Inversion"]
        B --- C["Edit -5"]
        C --- D["Edit -4"]
        D --- E["..."]
        E --- F["Edit +4"]
        F --- G["Edit +5"]
    end
```

Sources: [editing/inference_editing.py:94-113]()

## Implementation Details

The `edit_batch` function handles the core editing functionality:

1. Performs inversion on a batch of input images using `get_inversions_on_batch`
2. Applies each requested edit direction with the specified factor range using `apply_interfacegan`
3. Organizes the results by sample and edit direction

The results are stored in a nested dictionary structure where:
- The outer keys are sample indices
- Each sample contains its inversion and edits for each direction
- Each edit direction contains a list of edited images across the factor range

Sources: [editing/inference_editing.py:126-137](), [editing/latent_editor.py:15-26]()

## Related Systems

Image editing is part of ReStyle's broader capabilities, including:
- Image inversion (see [Inference](#5) and [Iterative Inference](#5.1)) 
- Animation through latent space interpolation (see [Animations](#6.2))
- Toonification using encoder bootstrapping (see [Toonification](#6.3))

---

# Page: Animations

# Animations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [models/e4e.py](models/e4e.py)
- [models/psp.py](models/psp.py)
- [notebooks/animations_playground.ipynb](notebooks/animations_playground.ipynb)

</details>



This page describes the animation capabilities of the ReStyle encoder system, focusing on the methodology for generating smooth transitions between images using latent space interpolation. The animation functionality allows users to create visually compelling transitional videos by leveraging the StyleGAN latent space learned by the ReStyle encoder.

## Overview of Animation System

The animation system in ReStyle enables the generation of smooth transitions between multiple images by interpolating their latent representations in the StyleGAN latent space. The system first encodes input images into their respective latent codes using the ReStyle iterative refinement process, then performs weighted interpolation between consecutive latent vectors to create transition frames.

```mermaid
flowchart TD
    subgraph "Animation Generation Process"
        A["Input Images"] --> B["Image Alignment (Optional)"]
        B --> C["ReStyle Encoder"]
        C --> D["Latent Codes"]
        D --> E["Latent Space Interpolation"]
        E --> F["StyleGAN Generator"]
        F --> G["Output Animation Frames"]
        G --> H["Video Compilation"]
    end
```

Sources: [notebooks/animations_playground.ipynb:34-102](), [README.md:221-226]()

## Technical Implementation

The animation system consists of several key components working together to produce smooth transitions:

1. **Encoder Model Selection** - Either pSp or e4e encoder is used based on the domain
2. **Latent Vector Extraction** - Input images are encoded into the W+ latent space
3. **Interpolation Mechanism** - Linear interpolation between latent vectors
4. **Frame Generation** - StyleGAN generates frames from interpolated latent codes
5. **Video Compilation** - Frames are combined into a video file

```mermaid
sequenceDiagram
    participant User
    participant Encoder as "ReStyle Encoder"
    participant Interpolator as "Latent Interpolator"
    participant Generator as "StyleGAN Generator"
    participant VideoCompiler as "Video Compiler"
    
    User->>Encoder: Input images
    Encoder->>Encoder: Iterative refinement
    Encoder->>Interpolator: W+ latent vectors
    Interpolator->>Interpolator: Calculate weighted average vectors
    Interpolator->>Generator: Interpolated latent vectors
    Generator->>VideoCompiler: Generated image frames
    VideoCompiler->>User: Final animation file
```

Sources: [notebooks/animations_playground.ipynb:390-423](), [notebooks/animations_playground.ipynb:580-615]()

### Key Components and Functions

The animation system is primarily implemented in the animations_playground.ipynb notebook and relies on several key functions:

| Component | Function | Purpose |
|-----------|----------|---------|
| Latent Extraction | `run_on_batch_to_vecs` | Extracts W+ latent vectors from input images |
| Latent Interpolation | `get_result_from_vecs` | Interpolates between latent vectors with a weight parameter |
| Frame Generation | StyleGAN generator | Transforms latent codes to images |
| Video Creation | `generate_mp4` | Compiles frames into an MP4 file |

Sources: [notebooks/animations_playground.ipynb:390-423]()

## Interpolation Mechanism

The core of the animation system is the latent space interpolation mechanism. This is implemented in the `get_result_from_vecs` function which creates weighted combinations of latent vectors:

```mermaid
graph LR
    A["Latent A"] --> C["Weighted Sum:
    α × Latent B + (1-α) × Latent A"]
    B["Latent B"] --> C
    C --> D["StyleGAN Generator"]
    D --> E["Output Image"]
    
    style C fill:#f9f9f9,stroke:#333,stroke-width:1px
```

The interpolation parameter α ranges from 0 to 1, controlling the transition from the source image (α=0) to the target image (α=1). For smooth animations, the system generates frames using a sequence of α values that gradually change from 0 to 1.

Sources: [notebooks/animations_playground.ipynb:402-413](), [notebooks/animations_playground.ipynb:580-615]()

## Model Interaction

The animation system interacts with the core ReStyle models (pSp or e4e) to handle the encoding and decoding processes:

```mermaid
graph TD
    subgraph "Code Components"
        A["animations_playground.ipynb"] --> B["pSp/e4e Model"]
        B --> C["models/psp.py or models/e4e.py"]
        C --> D["StyleGAN Generator"]
        A --> E["run_on_batch function"]
        E --> F["utils/inference_utils.py"]
    end
    
    subgraph "Data Flow"
        Input["Input Image"] --> Encoder["Encoder (pSp/e4e)"]
        Encoder --> WPlus["W+ Latent Code"]
        WPlus --> Interpolator["Latent Interpolator"]
        Interpolator --> InterpWPlus["Interpolated W+ Code"]
        InterpWPlus --> Generator["StyleGAN Generator"]
        Generator --> Output["Output Frame"]
    end
```

The core models provide the interface for converting between the image space and the latent space:

1. The `forward` method in both [models/psp.py:55-95]() and [models/e4e.py:51-91]() handles the transformation from latent codes to images
2. The `run_on_batch_to_vecs` function processes input images through the encoder to obtain latent vectors
3. The animation process calls `get_result_from_vecs` to generate intermediate frames using these latent vectors

Sources: [models/psp.py:51-95](), [models/e4e.py:51-91](), [notebooks/animations_playground.ipynb:400-413]()

## Practical Animation Workflow

To create animations with the ReStyle system:

1. **Input Preparation**: Select 2+ images for animation (optionally align face images)
2. **Encoder Selection**: Choose the appropriate encoder based on the domain
3. **Latent Extraction**: Encode input images to W+ latent vectors
4. **Transition Configuration**: Set number of transition frames (`n_transition`)
5. **Interpolation**: Generate interpolated frames between each consecutive image pair
6. **Video Compilation**: Compile frames into a video with specified fps

```mermaid
graph TD
    A["Select Images"] --> B["Choose Encoder:
    - pSp (most domains)
    - e4e (horses)"]
    B --> C["Optional: Align Faces"]
    C --> D["Extract Latent Vectors"]
    D --> E["Configure Interpolation:
    - Number of frames
    - Transition style"]
    E --> F["Generate Frames"]
    F --> G["Compile Video"]
    
    style D fill:#f9f9f9,stroke:#333,stroke-width:1px
    style F fill:#f9f9f9,stroke:#333,stroke-width:1px
```

During frame generation, the system creates a visual effect where the top portion of the target image gradually replaces the source image, alongside the main interpolated output.

Sources: [notebooks/animations_playground.ipynb:566-615](), [notebooks/animations_playground.ipynb:623-632]()

## Domain-Specific Considerations

Different domains require specific configurations for optimal animation results:

| Domain | Recommended Encoder | Resolution | Special Handling |
|--------|---------------------|------------|------------------|
| Human Faces (FFHQ) | pSp | 1024×1024 | Optional face alignment |
| Cars | pSp | 512×384 | Specific cropping at coordinates 64:448 |
| Churches | pSp | 256×256 | None |
| Horses | e4e | 256×256 | None |
| AFHQ Wild | pSp | 512×512 | None |
| Toonify | pSp | 1024×1024 | Optional face alignment |

The animation system handles these differences automatically based on the selected experiment type.

Sources: [notebooks/animations_playground.ipynb:213-259](), [notebooks/animations_playground.ipynb:460-462](), [notebooks/animations_playground.ipynb:610-612]()

## Animation Customization

The following parameters can be adjusted to customize the animation output:

| Parameter | Description | Default | Effect |
|-----------|-------------|---------|--------|
| `n_transition` | Number of frames in transition | 25 | Higher values create smoother transitions |
| `fps` | Frames per second | 15 | Controls animation speed |
| `alpha_vals` | Interpolation weights | [0...1] | Can be adjusted for non-linear transitions |
| `SIZE` | Output resolution | Domain-specific | Controls output resolution |
| `up_to_row` | Transition row | Based on alpha | Controls visual split effect |

Sources: [notebooks/animations_playground.ipynb:581-614](), [notebooks/animations_playground.ipynb:625-626]()

The animation system represents a powerful application of the ReStyle encoder, leveraging the latent space learned by StyleGAN to create smooth visual transitions between images. For more information about the general inference process, see [Inference](#5) and for details about the iterative refinement mechanism, see [Iterative Inference](#5.1).

---

# Page: Toonification

# Toonification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [cog.yaml](cog.yaml)
- [predict.py](predict.py)
- [scripts/encoder_bootstrapping_inference.py](scripts/encoder_bootstrapping_inference.py)

</details>



## Purpose and Overview

This document describes the Toonification application of the ReStyle encoder system. Toonification refers to the process of transforming real human face images into stylized, cartoon-like versions while preserving identity and key facial features. This page explains how Toonification is implemented using the encoder bootstrapping technique, which models are required, and how to run the system.

For information about other applications like general image editing, see [Image Editing](#6.1), and for animation generation using latent space interpolation, see [Animations](#6.2).

## Toonification Architecture

Toonification in the ReStyle system uses an innovative technique called "encoder bootstrapping" which doesn't require paired training data (real images paired with their cartoon versions). Instead, it leverages two separately trained models to perform the translation between domains.

```mermaid
flowchart LR
    subgraph "Encoder Bootstrapping Process"
        A["Input Image"] --> B["Face Alignment"]
        B --> C["First Model (FFHQ-based)"]
        C --> D["Initial Latent Code"]
        C --> E["Initial Output Image"]
        E --> F["Second Model (Toon-based)"]
        F --> G["Refined Latent Code"]
        F --> H["Toonified Output"]
    end
```

Sources: [README.md:337-356](), [scripts/encoder_bootstrapping_inference.py:113-141]()

### Key Components

The toonification system relies on three main components:

1. **FFHQ-based Encoder**: A ReStyle model trained on the FFHQ dataset of real human faces
2. **Toon-based Encoder**: A ReStyle model trained for the image toonification task
3. **Toonify Generator**: A StyleGAN generator capable of producing toonified images

```mermaid
flowchart TD
    subgraph "Toonification System Components"
        A["Real Face Images"] --> B["FFHQ-ReStyle Encoder"]
        B --> C["Latent Space"]
        C --> D["Toonify-ReStyle Encoder"]
        D --> E["Toonified Output Images"]
        
        F["StyleGAN Toonify Generator"] --> E
    end
```

Sources: [README.md:348-352](), [predict.py:144-204]()

## Technical Implementation

The toonification process is implemented through a two-step encoder bootstrapping technique:

1. **Initialization Phase**: The input image is first processed by the FFHQ-based encoder to obtain an initial latent code and generated image
2. **Translation Phase**: The generated image and latent code are then fed into the Toon-based encoder to produce the final toonified result

```mermaid
sequenceDiagram
    participant I as Input Image
    participant A as Face Alignment
    participant F as FFHQ Encoder
    participant T as Toonify Encoder
    participant O as Output Image
    
    I->>A: Raw image
    A->>F: Aligned face
    F->>F: Average image concatenation
    F->>T: Initial latent + Generated image
    T->>T: Process combined input
    T->>O: Generate toonified result
```

Sources: [scripts/encoder_bootstrapping_inference.py:113-141](), [predict.py:144-204]()

### Detailed Process Flow

The detailed technical implementation of the toonification process follows these steps:

1. **Image Preparation**:
   - Input face image is aligned using face landmarks detection
   - Image is transformed to the required format (256x256 resolution, normalized)

2. **Initial Encoding**:
   - The FFHQ-based encoder processes the input image concatenated with the average face image
   - This produces an initial latent code and a reconstructed face image

3. **Iterative Refinement**:
   - The Toon-based encoder takes the original input and the generated image from the first encoder
   - It produces a refined latent code and a toonified version of the input
   - This step can be repeated for multiple iterations (though 1-2 iterations are typically sufficient)

4. **Output Generation**:
   - The final toonified image is produced from the last iteration

```mermaid
flowchart TD
    subgraph "Toonification Implementation Details"
        A["Input Image"] --> B["run_alignment"]
        B --> C["default_transforms"]
        C --> D["run_toonify_bootstrapping"]
        
        subgraph "FFHQ Encoder (net_ffhq)"
            E["Concatenate input & avg_image"]
            F["Forward pass"]
            G["Get latent & output"]
        end
        
        subgraph "Toonify Encoder (net_toonify)"
            H["Concatenate input & previous output"]
            I["Forward pass"]
            J["Get refined latent & output"]
        end
        
        D --> E
        E --> F
        F --> G
        G --> H
        H --> I
        I --> J
        J --> K["Final toonified image"]
    end
```

Sources: [predict.py:144-204](), [scripts/encoder_bootstrapping_inference.py:113-141]()

## Required Models

To run the toonification process, three pretrained models are required:

| Model | Purpose | Location |
|-------|---------|----------|
| FFHQ - ReStyle + pSp | Initial encoding of real faces | `pretrained_models/restyle_psp_ffhq_encode.pt` |
| Toonify - ReStyle + pSp | Toonification translation | `pretrained_models/restyle_psp_toonify.pt` |
| Toonify Generator | StyleGAN model for toon domain | Used inside the toonify encoder |

Note that the ReStyle toonify model is trained using only real images with **no paired data**. This is an important advantage of the encoder bootstrapping technique, as it doesn't require paired datasets of real and toonified images.

Sources: [README.md:348-352](), [predict.py:25-33]()

## Running Toonification

### Command-Line Interface

To run toonification using the encoder bootstrapping technique via the command line:

```
python scripts/encoder_bootstrapping_inference.py \
--exp_dir=/path/to/experiment \
--model_1_checkpoint_path=/path/to/restyle_psp_ffhq_encode.pt \
--model_2_checkpoint_path=/path/to/restyle_psp_toonify.pt \
--data_path=/path/to/test_data \
--test_batch_size=4 \
--test_workers=4 \
--n_iters_per_batch=1  # one step for each encoder is typically good
```

The script will output the results as side-by-side images showing:
1. The intermediate output from the FFHQ encoder (left)
2. The final toonified output from the Toonify encoder (middle)
3. The original input image (right)

Sources: [README.md:357-370]()

### Using the Predictor Interface

The codebase also provides a Predictor interface that simplifies running toonification:

```python
predictor = Predictor()
predictor.predict(
    input="path/to/image.jpg",
    encoding_type="toonify",
    num_iterations=1,
    display_intermediate_results=False
)
```

For toonification, 1-2 iterations are typically recommended, as opposed to 5 iterations for regular face encoding.

Sources: [predict.py:54-80](), [predict.py:144-204]()

## Implementation Details

### Key Functions

The core toonification functionality is implemented in these key functions:

1. `run_toonify_bootstrapping` in [predict.py:144-204](): Handles the complete toonification process
2. `run_on_batch` in [scripts/encoder_bootstrapping_inference.py:113-141](): Implements the two-step encoder bootstrapping technique

### Face Alignment

Before toonification, the system performs face alignment to ensure optimal results:

```python
aligned_image = align_face(filepath=image_path, predictor=shape_predictor)
```

This alignment step uses facial landmarks detection to standardize the face position and is critical for high-quality toonification results.

Sources: [predict.py:206-215]()

## Technical Limitations

1. **Face Detection Dependency**: The toonification process requires successful face detection and alignment. If a face cannot be detected in the input image, the system will raise an error.

2. **Single-Face Processing**: The current implementation is designed to process one face at a time. For images with multiple faces, separate processing of each face is required.

3. **Computation Requirements**: Running the full encoder bootstrapping pipeline requires substantial GPU resources due to the use of two separate StyleGAN-based encoders.

## Conclusion

Toonification in the ReStyle encoder system demonstrates an innovative application of the encoder bootstrapping technique, allowing for high-quality domain translation between real faces and cartoon-like styles without requiring paired training data. The two-step process leverages separately trained models to achieve impressive stylization results while preserving facial identity and key features.

Sources: [README.md:337-356](), [predict.py:144-204](), [scripts/encoder_bootstrapping_inference.py:113-141]()

---

# Page: Utilities & Preprocessing

# Utilities & Preprocessing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/calc_id_loss_parallel.py](scripts/calc_id_loss_parallel.py)
- [scripts/calc_losses_on_images.py](scripts/calc_losses_on_images.py)
- [utils/inference_utils.py](utils/inference_utils.py)
- [utils/model_utils.py](utils/model_utils.py)

</details>



This page documents the utility functions and preprocessing steps used throughout the ReStyle framework. These components provide critical support for model inference, data preparation, and evaluation. For detailed information about face alignment techniques, see [Face Alignment](#7.1). For evaluation metrics implementation details, see [Evaluation Metrics](#7.2).

## Overview

The ReStyle framework includes several utility modules that handle common operations required for both training and inference. These utilities can be categorized into:

1. Inference utilities - Functions that support the iterative refinement process
2. Model utilities - Constants and mappings to identify model types and manage layers
3. Preprocessing utilities - Functions for image preparation and transformation

```mermaid
flowchart TD
    subgraph "Utilities & Preprocessing"
        A["Inference Utilities"] --> A1["get_average_image()"]
        A --> A2["run_on_batch()"]
        
        B["Model Utilities"] --> B1["ENCODER_TYPES Mapping"]
        B --> B2["RESNET_MAPPING"]
        
        C["Preprocessing"] --> C1["Image Transforms"]
        C --> C2["Face Alignment"]
        
        D["Evaluation Utilities"] --> D1["LPIPS Loss Calculation"]
        D --> D2["Identity Score Calculation"]
        D --> D3["L2 Loss Calculation"]
    end
```

Sources: [utils/inference_utils.py](), [utils/model_utils.py](), [scripts/calc_losses_on_images.py](), [scripts/calc_id_loss_parallel.py]()

## Inference Utilities

The inference utilities in ReStyle implement the core iterative refinement process that distinguishes the framework from single-pass encoders.

### Average Image Generation

The `get_average_image` function retrieves the average image from a pre-trained generator using the model's latent average. This average image serves as the initial input for the iterative refinement process.

```mermaid
flowchart LR
    A["get_average_image()"] --> B["Input: net, opts"]
    B --> C["Generate image from latent_avg"]
    C --> D["Crop if cars dataset"]
    D --> E["Return avg_image"]
```

Sources: [utils/inference_utils.py:4-13]()

The function handles dataset-specific cropping for the cars dataset, where it crops the image to dimensions [32:224, :] to focus on the relevant parts of the image.

### Iterative Refinement Process

The `run_on_batch` function implements the iterative refinement process central to ReStyle's approach. This function:

1. Takes input images and a trained model
2. Initializes with the average image in the first iteration
3. Concatenates the original input with previous output for subsequent iterations
4. Collects results and latents for each iteration

```mermaid
flowchart TD
    A["run_on_batch()"] --> B["Inputs: inputs, net, opts, avg_image"]
    B --> C{"First iteration?"}
    C -->|"Yes"| D["Concatenate inputs with avg_image"]
    C -->|"No"| E["Concatenate inputs with previous output (y_hat)"]
    D --> F["Forward pass through network"]
    E --> F
    F --> G["Handle dataset-specific cropping"]
    G --> H["Store results in results_batch and results_latent"]
    H --> I["Resize output for next iteration"]
    I --> J{"More iterations?"}
    J -->|"Yes"| C
    J -->|"No"| K["Return results_batch, results_latent"]
```

Sources: [utils/inference_utils.py:16-50]()

Key implementation details:
- The function iterates for `opts.n_iters_per_batch` iterations
- For the first iteration, it concatenates input images with the average image
- For subsequent iterations, it concatenates input images with the previous output
- Dataset-specific handling for the cars dataset includes custom cropping
- Outputs are resized using either AdaptiveAvgPool2d (for cars) or face_pool (for faces) before the next iteration

## Model Utilities

The model utilities module provides constants and mappings that help identify model types and manage layer representations across the framework.

### Encoder Type Identification

The `ENCODER_TYPES` dictionary maps encoder architecture names to their respective framework types (pSp or e4e). This mapping is primarily used during inference to determine the appropriate encoder approach.

| Framework | Encoder Architecture Types |
|-----------|----------------------------|
| pSp | GradualStyleEncoder, ResNetGradualStyleEncoder, BackboneEncoder, ResNetBackboneEncoder |
| e4e | ProgressiveBackboneEncoder, ResNetProgressiveBackboneEncoder |

Sources: [utils/model_utils.py:1-5]()

### ResNet Layer Mapping

The `RESNET_MAPPING` dictionary provides a mapping between standard ResNet layer names and the custom body module names used in the encoder implementation. This mapping facilitates loading pre-trained weights from standard ResNet models into the custom encoder architecture.

```
Standard ResNet → ReStyle Encoder
'layer1.0' → 'body.0'
'layer2.0' → 'body.3'
'layer3.0' → 'body.7'
'layer4.0' → 'body.13'
```

Sources: [utils/model_utils.py:7-24]()

## Preprocessing Pipeline

The preprocessing pipeline handles image preparation for both training and inference. This includes transformations, alignment, and dataset-specific adjustments.

```mermaid
flowchart LR
    A["Input Image"] --> B["Face Alignment (MTCNN)"]
    B --> C["Resize (256x256)"]
    C --> D["ToTensor()"]
    D --> E["Normalize ([0.5, 0.5, 0.5], [0.5, 0.5, 0.5])"]
    E --> F["Processed Image"]
    
    subgraph "Dataset-Specific Processing"
        G["Cars Dataset"] --> H["Crop to specific dimensions"]
        I["Faces Dataset"] --> J["Apply face_pool"]
    end
```

Sources: [scripts/calc_losses_on_images.py:43-45](), [scripts/calc_id_loss_parallel.py:34-37](), [utils/inference_utils.py:45-48]()

Common preprocessing steps include:
1. Face alignment (for face datasets) using MTCNN
2. Resizing images to a standard size (typically 256×256)
3. Converting to tensors and normalizing with mean [0.5, 0.5, 0.5] and std [0.5, 0.5, 0.5]
4. Dataset-specific transformations:
   - For cars: Custom cropping to dimensions [32:224, :] or [64:448, :]
   - For faces: Applying face_pool (a pooling operation specific to face images)

## Evaluation Utilities

ReStyle includes several utilities for evaluating model performance. These utilities calculate various metrics between generated images and ground truth images.

### Loss Calculation Utilities

The framework provides scripts for calculating perceptual losses (LPIPS) and pixel-wise losses (L2) between output images and ground truth images.

```mermaid
flowchart TD
    A["Evaluation Script"] --> B["Load Dataset (GTResDataset)"]
    B --> C["Choose Loss Function"]
    C -->|"LPIPS"| D["LPIPS Loss (alex network)"]
    C -->|"L2"| E["MSE Loss"]
    D --> F["Calculate Loss for Each Image"]
    E --> F
    F --> G["Compute Statistics (mean, std)"]
    G --> H["Save Results"]
```

Sources: [scripts/calc_losses_on_images.py]()

### Identity Score Calculation

For face-related tasks, the framework includes utilities to calculate identity preservation scores using a pre-trained facial recognition model (IR_101) and face alignment with MTCNN.

```mermaid
flowchart TD
    A["Identity Evaluation"] --> B["Load Models"]
    B --> B1["IR_101 (FaceNet)"]
    B --> B2["MTCNN"]
    B --> C["Process Images in Parallel"]
    C --> D["For Each Image Pair:"]
    D --> E["Align faces with MTCNN"]
    E --> F["Extract identity embeddings"]
    F --> G["Calculate cosine similarity"]
    G --> H["Aggregate Scores"]
    H --> I["Compute Statistics"]
    I --> J["Save Results"]
```

Sources: [scripts/calc_id_loss_parallel.py]()

Key implementation details:
- Uses multiprocessing for efficient evaluation across multiple image pairs
- Leverages MTCNN for consistent face alignment
- Calculates identity scores using the dot product of facial embeddings
- Outputs both individual scores and summary statistics (mean and standard deviation)

## Data Structures and Formats

The utility functions in ReStyle operate on several common data structures:

| Data Structure | Description | Used In |
|----------------|-------------|---------|
| Latent Codes | Tensor representing W or W+ latent space vectors | `run_on_batch`, `get_average_image` |
| Image Tensors | NCHW-format tensors with normalized pixel values [-1,1] | All preprocessing and inference utilities |
| Batch Results | Dictionary mapping image indices to lists of outputs | `run_on_batch` |
| Score Dictionaries | Dictionary mapping image filenames to metric scores | Evaluation utilities |

Sources: [utils/inference_utils.py](), [scripts/calc_losses_on_images.py](), [scripts/calc_id_loss_parallel.py]()

## Integration with Main Pipeline

The utilities and preprocessing components integrate with the main ReStyle pipeline during both training and inference:

```mermaid
flowchart TD
    subgraph "Inference Pipeline"
        A["Input Image"] --> B["Preprocessing"]
        B --> C["get_average_image()"]
        C --> D["run_on_batch()"]
        D --> E["Iterative Refinement"]
        E --> F["Final Output"]
    end
    
    subgraph "Evaluation Pipeline"
        G["Output Images"] --> H["Ground Truth Images"]
        G --> I["Evaluation Utilities"]
        H --> I
        I --> J["LPIPS/L2 Calculation"]
        I --> K["Identity Score Calculation"]
        J --> L["Performance Metrics"]
        K --> L
    end
```

Sources: [utils/inference_utils.py](), [scripts/calc_losses_on_images.py](), [scripts/calc_id_loss_parallel.py]()

During inference, the utilities handle:
1. Initial preprocessing of input images
2. Generating the average image as a starting point
3. Managing the iterative refinement process
4. Post-processing outputs for visualization or further processing

During evaluation, the utilities:
1. Load generated outputs and ground truth images
2. Calculate various metrics to assess model performance
3. Aggregate and save statistics for analysis

---

# Page: Face Alignment

# Face Alignment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/align_faces_parallel.py](scripts/align_faces_parallel.py)

</details>



## Purpose and Scope

This document explains the face alignment preprocessing step used in the ReStyle encoder system. Face alignment is a crucial preprocessing technique that standardizes facial images by normalizing their position, orientation, and scale. This standardization ensures consistent results when processing faces through the encoder models for StyleGAN inversion tasks.

For information about general preprocessing and utilities, see [Utilities & Preprocessing](#7).

## Overview of Face Alignment

Face alignment in the ReStyle framework transforms input face images to a standardized position and orientation based on facial landmarks. This process is essential for achieving optimal results with face-based encoder models like pSp and e4e.

```mermaid
flowchart TD
    A["Input Image"] --> B["Face Detection"]
    B --> C["Landmark Extraction"]
    C --> D["Calculate Reference Vectors"]
    D --> E["Determine Crop Boundaries"]
    E --> F["Apply Transformations"]
    F --> G["Output Aligned Image"]
    
    style A stroke-width:2px
    style G stroke-width:2px
```

Sources: [scripts/align_faces_parallel.py:57-140]()

## Implementation Details

The face alignment implementation is primarily contained in the `align_faces_parallel.py` script, which provides functionality for aligning facial images in preparation for StyleGAN inversion. The implementation is based on the method used in the FFHQ dataset (Flickr-Faces-HQ) by NVIDIA.

### Dependencies

The alignment process requires the following dependencies:
- dlib (for face detection and landmark prediction)
- PIL (Python Imaging Library)
- NumPy and SciPy (for numerical processing)
- A pre-trained shape predictor model for facial landmark detection

Sources: [scripts/align_faces_parallel.py:9-15]()

### Facial Landmark Detection

The process begins by detecting 68 facial landmarks using dlib's shape predictor.

```mermaid
graph TD
    subgraph "Landmark Detection"
        A["Input Image"] --> B["dlib.get_frontal_face_detector()"]
        B --> C["Detect Faces"]
        C --> D["Apply Shape Predictor"]
        D --> E["Extract 68 Landmarks"]
    end
    
    subgraph "Landmark Groups"
        E --> F["lm_chin (0-16)"]
        E --> G["lm_eyebrow_left (17-21)"]
        E --> H["lm_eyebrow_right (22-26)"]
        E --> I["lm_nose (27-30)"]
        E --> J["lm_nostrils (31-35)"]
        E --> K["lm_eye_left (36-41)"]
        E --> L["lm_eye_right (42-47)"]
        E --> M["lm_mouth_outer (48-59)"]
        E --> N["lm_mouth_inner (60-67)"]
    end
```

Sources: [scripts/align_faces_parallel.py:33-54](), [scripts/align_faces_parallel.py:65-73]()

### Alignment Process

The alignment process involves several key steps:

1. **Calculate Reference Vectors**:
   - Eye centers (average of eye landmarks)
   - Eye-to-eye vector (direction from left eye to right eye)
   - Eye-to-mouth vector (direction from eye center to mouth center)

2. **Determine Crop Rectangle**:
   - Compute an oriented rectangle based on the facial geometry
   - Scale the rectangle based on facial proportions

3. **Transform the Image**:
   - Apply shrinking if needed
   - Crop the image to the determined boundaries
   - Apply padding if necessary
   - Transform to a standard size and orientation

```mermaid
flowchart TD
    A["Input Image"] --> B["Get Landmarks"]
    B --> C["Calculate Eye and Mouth Centers"]
    C --> D["Compute Eye-to-Eye and Eye-to-Mouth Vectors"]
    D --> E["Determine Oriented Crop Rectangle"]
    E --> F["Apply Shrinking (if needed)"]
    F --> G["Crop Image"]
    G --> H["Apply Padding (if needed)"]
    H --> I["Final Transformation"]
    I --> J["Output Aligned Image"]
```

Sources: [scripts/align_faces_parallel.py:75-138]()

### Key Functions

The alignment process is implemented through these main functions:

| Function | Purpose | Key Parameters |
|----------|---------|----------------|
| `get_landmark(filepath, predictor)` | Detects facial landmarks | `filepath`: Path to image, `predictor`: dlib shape predictor |
| `align_face(filepath, predictor, output_size, transform_size)` | Performs complete alignment | `output_size`: Final image size, `transform_size`: Size for transformation |
| `extract_on_paths(file_paths)` | Processes multiple images | `file_paths`: List of (input_path, output_path) tuples |
| `run(args)` | Main function for parallel processing | `args`: Contains configuration settings |

Sources: [scripts/align_faces_parallel.py:33-202]()

## Technical Implementation Details

### Landmark-Based Transformation

The transformation process uses facial landmarks to standardize face position and orientation:

```mermaid
graph TD
    subgraph "Key Reference Points"
        A["eye_left (average of left eye landmarks)"]
        B["eye_right (average of right eye landmarks)"]
        C["eye_avg (midpoint between eyes)"]
        D["mouth_avg (midpoint of mouth corners)"]
    end
    
    subgraph "Key Vectors"
        E["eye_to_eye = eye_right - eye_left"]
        F["eye_to_mouth = mouth_avg - eye_avg"]
        G["x = eye_to_eye - rotated(eye_to_mouth)"]
        H["y = perpendicular to x"]
    end
    
    subgraph "Transformation"
        I["quad = corners of oriented rectangle"]
        J["Transform using PIL.Image.QUAD"]
        K["Resize to output_size"]
    end
    
    A --> C
    B --> C
    A --> E
    B --> E
    C --> F
    D --> F
    E --> G
    G --> H
    G --> I
    H --> I
    I --> J
    J --> K
```

Sources: [scripts/align_faces_parallel.py:75-90](), [scripts/align_faces_parallel.py:134-137]()

### Parallel Processing Implementation

For efficient processing of multiple images, the script implements a parallel processing approach:

```mermaid
flowchart TD
    A["Input Directory"] --> B["Scan for Images"]
    B --> C["Create File Path Pairs"]
    C --> D["Split into Chunks"]
    D --> E["Create Process Pool"]
    E --> F["Map extract_on_paths to Chunks"]
    
    subgraph "extract_on_paths (per process)"
        G["Load Shape Predictor"] --> H["Process Images"]
        H --> I["Align Face"]
        I --> J["Save Result"]
    end
    
    F --> G
```

Sources: [scripts/align_faces_parallel.py:143-200]()

## Usage in ReStyle Framework

In the ReStyle framework, face alignment is a crucial preprocessing step that ensures consistent input for the encoder models. Properly aligned faces allow the encoders to:

1. Learn more effective feature representations
2. Generate more accurate StyleGAN latent codes
3. Produce higher-quality reconstructions and manipulations

The alignment process is typically run as a preprocessing step before training or inference:

```
python scripts/align_faces_parallel.py --num_threads 8 --root_path /path/to/unaligned_images
```

This command will process all images in the specified directory and create aligned versions in a new directory with a `_crops` suffix.

Sources: [scripts/align_faces_parallel.py:169-205]()

## Common Issues and Troubleshooting

- **Face Detection Failures**: The alignment process requires at least one detectable face in the image. If no face is detected, the process raises an exception.
- **Multiple Faces**: When multiple faces are detected, only the first detected face is processed.
- **Memory Usage**: Processing high-resolution images in parallel can consume significant memory. Adjust the `num_threads` parameter based on your system capabilities.

Sources: [scripts/align_faces_parallel.py:39-47](), [scripts/align_faces_parallel.py:164-165]()

## Integration with Other Components

The face alignment process integrates with other components of the ReStyle system as follows:

```mermaid
graph TD
    A["Raw Face Images"] --> B["Face Alignment"]
    B --> C["Aligned Face Dataset"]
    C --> D["Training Pipeline"]
    C --> E["Inference Scripts"]
    
    D --> F["pSp Encoder Training"]
    D --> G["e4e Encoder Training"]
    
    E --> H["ReStyle Iterative Refinement"]
    E --> I["Image Editing Applications"]
    E --> J["Toonification"]
```

The aligned face images serve as standardized inputs for both training encoders and performing inference with trained models.

Sources: [scripts/align_faces_parallel.py:1-7]()

---

# Page: Evaluation Metrics

# Evaluation Metrics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document outlines the evaluation metrics used in the ReStyle encoder system for quantitatively assessing the performance of image inversion models. It covers both the metrics used during training and those applied during post-training evaluation. For information about the training pipeline itself, see [Training Pipeline](#4).

## Overview of Evaluation Metrics

The ReStyle framework employs several complementary metrics to comprehensively evaluate the quality of image inversions across different domains. These metrics measure various aspects of reconstruction fidelity and feature preservation.

```mermaid
flowchart TD
    subgraph "Evaluation Metrics"
        A["Reconstruction<br>Metrics"] --> B["LPIPS Loss"]
        A --> C["L2 Loss"]
        D["Identity<br>Preservation<br>Metrics"] --> E["ID Loss<br>(Facial Domain)"]
        D --> F["MoCo Loss<br>(Non-Facial Domains)"]
    end
    
    B --> G["Lower is better"]
    C --> G
    E --> G
    F --> G
```

Sources: [README.md:285-304]()

## Primary Evaluation Metrics

### Reconstruction Metrics

These metrics measure how accurately the model reconstructs the input image.

| Metric | Description | Domain | Implementation |
|--------|-------------|--------|----------------|
| LPIPS Loss | Perceptual similarity metric based on deep features | All domains | `scripts/calc_losses_on_images.py` |
| L2 Loss | Pixel-wise mean squared error | All domains | `scripts/calc_losses_on_images.py` |

#### LPIPS (Learned Perceptual Image Patch Similarity)

LPIPS is a perceptual metric that measures the similarity between two images based on their feature representations in a pre-trained network. It better corresponds to human perception of image similarity than pixel-based metrics like L2.

```mermaid
flowchart LR
    A["Input Image"] --> B["Feature<br>Extractor"]
    C["Generated Image"] --> D["Feature<br>Extractor"]
    B --> E["Feature Maps A"]
    D --> F["Feature Maps B"]
    E --> G["Compute<br>Feature<br>Distance"]
    F --> G
    G --> H["LPIPS Score"]
```

Sources: [README.md:285-291]()

#### L2 Loss

L2 loss computes the mean squared error between the pixel values of the original and reconstructed images. While less perceptually accurate than LPIPS, it provides a straightforward measure of pixel-level reconstruction accuracy.

```mermaid
flowchart LR
    A["Input Image"] --> B["Pixel Values A"]
    C["Generated Image"] --> D["Pixel Values B"]
    B --> E["Compute<br>Squared<br>Difference"]
    D --> E
    E --> F["Mean<br>Across<br>Pixels"] --> G["L2 Score"]
```

Sources: [README.md:292-298]()

### Identity Preservation Metrics

These metrics specifically evaluate how well identity-related features are preserved in the reconstructed images.

#### ID Loss

For the human facial domain, ID loss measures the cosine similarity between identity features extracted by a pre-trained face recognition network (IR-SE50). This ensures that facial identity is preserved during reconstruction.

```mermaid
flowchart LR
    A["Input Face"] --> B["IR-SE50<br>Backbone"]
    C["Reconstructed Face"] --> D["IR-SE50<br>Backbone"]
    B --> E["Identity Features A"]
    D --> F["Identity Features B"]
    E --> G["Compute<br>Cosine<br>Similarity"]
    F --> G
    G --> H["ID Similarity<br>Score"]
```

Sources: [README.md:299-304]()

#### MoCo-based Similarity Loss

For non-facial domains, ReStyle uses a MoCo-based similarity loss that leverages a self-supervised model (ResNet-50 trained with MoCOv2) to ensure feature consistency between input and reconstructed images.

Sources: [README.md:214-216]()

## Evaluation Implementation Details

The codebase provides specific scripts for computing evaluation metrics on output images:

```mermaid
flowchart TD
    subgraph "Evaluation Scripts"
        A["scripts/calc_losses_on_images.py"] --> B["LPIPS Calculation"]
        A --> C["L2 Calculation"]
        D["scripts/calc_id_loss_parallel.py"] --> E["ID Loss Calculation"]
    end
    
    B --> F["Ground Truth<br>Image Directory"]
    B --> G["Output Image<br>Directory"]
    C --> F
    C --> G
    E --> F
    E --> G
    
    F --> H["Traverse Directories<br>& Calculate Metrics"]
    G --> H
    H --> I["Print Results<br>Per Step"]
```

Sources: [README.md:282-307]()

### Computation Process

1. The metrics computation scripts take two main parameters:
   - `--output_path`: Path to the directory containing inference results
   - `--gt_path`: Path to the directory containing ground truth images

2. For iterative inference results, the scripts traverse through each sub-directory (representing each iteration step) to compute metrics for progressively refined outputs.

3. Results are typically reported for each step, allowing evaluation of how reconstruction quality improves with additional refinement iterations.

## Usage Examples

### Computing LPIPS Loss

```
python scripts/calc_losses_on_images.py \
--mode lpips \
--output_path=/path/to/experiment/inference_results \
--gt_path=/path/to/test_images
```

### Computing L2 Loss

```
python scripts/calc_losses_on_images.py \
--mode l2 \
--output_path=/path/to/experiment/inference_results \
--gt_path=/path/to/test_images
```

### Computing ID Loss (Facial Domain)

```
python scripts/calc_id_loss_parallel.py \
--output_path=/path/to/experiment/inference_results \
--gt_path=/path/to/test_images
```

Sources: [README.md:285-304]()

## Auxiliary Models for Metrics Computation

Several pre-trained models are used for computing various metrics:

| Model | Purpose | Download Path |
|-------|---------|--------------|
| IR-SE50 | ID loss computation for facial domain | [IR-SE50 Model](https://drive.google.com/file/d/1KW7bjndL3QG3sxBbZxreGHigcCCpsDgn/view) |
| MoCov2 (ResNet-50) | MoCo-based loss for non-facial domains | [MoCov2 Model](https://drive.google.com/file/d/18rLcNGdteX5LwT7sv_F7HWr12HpVEzVe/view) |
| CurricularFace | ID similarity metric computation | [CurricularFace Backbone](https://drive.google.com/file/d/1f4IwVa2-Bn9vWLwB-bUwm53U_MlvinAj/view) |
| MTCNN | Face detection for ID metrics | [MTCNN](https://drive.google.com/file/d/1tJ7ih-wbCO6zc3JhI_1ZGjmwXKKaPlja/view) |

Sources: [README.md:97-102]()

## Relationship to Training Losses

While evaluation metrics focus on post-training assessment, many of the same metrics are used as loss functions during training. The training process uses a weighted combination of these losses:

```mermaid
flowchart TD
    subgraph "Training Loss Components"
        A["Total Loss"] --> B["LPIPS Loss<br>(lpips_lambda)"]
        A --> C["L2 Loss<br>(l2_lambda)"]
        A --> D["ID Loss<br>(id_lambda)<br>or<br>MoCo Loss<br>(moco_lambda)"]
        A --> E["W-Norm Loss<br>(w_norm_lambda)"]
        A --> F["Delta Norm Loss<br>(delta_norm_lambda)<br>(e4e only)"]
        A --> G["W-Discriminator Loss<br>(w_discriminator_lambda)<br>(e4e only)"]
    end
```

Sources: [README.md:156-202]()

## Notes on Metric Selection

- For facial domains, use the ID loss (`id_lambda=0.1`)
- For non-facial domains, use the MoCo-based similarity loss (`id_lambda=0` and `moco_lambda=0.5`)
- These metrics cannot be set simultaneously (`id_lambda` and `moco_lambda` cannot both be active)

Sources: [README.md:214-216]()