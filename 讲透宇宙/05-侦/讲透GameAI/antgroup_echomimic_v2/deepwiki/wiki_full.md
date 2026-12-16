# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- configs/prompts/infer_acc.yaml

</details>



This document provides an introduction to EchoMimicV2, an audio-driven animation system for generating semi-body human animations. This overview explains the system's purpose, key components, and high-level functionality to help users understand what EchoMimicV2 does and how it works.

For detailed installation instructions, see [Installation and Setup](#2). For usage guides, see [Usage Guide](#4).

## What is EchoMimicV2?

EchoMimicV2 is an advanced AI system developed by Ant Group that generates realistic semi-body (upper body) human animations synchronized with audio input. It builds upon EchoMimicV1, which focused on portrait animations, by extending capabilities to include semi-body animations with improved motion quality and expressiveness.

The system takes three main inputs:
- A reference image (the person to animate)
- An audio file (speech that drives the animation)
- Pose data (guiding the movement patterns)

From these inputs, EchoMimicV2 produces a video where the person from the reference image appears to be speaking the audio with natural body movements.

## System Architecture

### High-Level Architecture

```mermaid
graph TD
    subgraph "Input"
        A["Reference Image"] --> D
        B["Audio File"] --> E
        C["Pose Data/Video"] --> F
    end
    
    subgraph "Processing"
        D["Image Processing"]
        E["Audio Processing"]
        F["Pose Extraction"]
        G["EchoMimicV2Pipeline"]
        
        D --> G
        E --> G
        F --> G
    end
    
    subgraph "Models"
        H["VAE"]
        I["Reference UNet"]
        J["Denoising UNet"]
        K["Motion Module"]
        L["Pose Encoder"]
        M["Audio Processor (Whisper)"]
        
        H --> G
        I --> G
        J --> G
        K --> J
        L --> G
        M --> G
    end
    
    subgraph "Output"
        G --> N["Generated Animation"]
    end
```

Sources: [README.md:11-41]()

### Core Components

```mermaid
graph TD
    A["EchoMimicV2Pipeline"] --> B["VAE"]
    A --> C["Reference UNet"]
    A --> D["Denoising UNet"]
    A --> E["Pose Encoder"]
    A --> F["Audio Processor"]
    
    subgraph "UNet Architecture"
        C --> G["UNet2DConditionModel"]
        D --> G
        
        G --> H["Down Blocks"]
        G --> I["Mid Block"]
        G --> J["Up Blocks"]
        
        H --> K["CrossAttnDownBlock2D"]
        H --> L["DownBlock2D"]
        
        I --> M["UNetMidBlock2DCrossAttn"]
        
        J --> N["CrossAttnUpBlock2D"]
        J --> O["UpBlock2D"]
    end
    
    D --> P["Motion Module"]
```

Sources: [configs/prompts/infer_acc.yaml:5-9]()

## Inference Pipeline

The following sequence diagram illustrates how EchoMimicV2 processes inputs to generate animations:

```mermaid
sequenceDiagram
    participant User
    participant Script as infer_acc.py
    participant Pipeline as EchoMimicV2Pipeline
    participant VAE
    participant RefUNet as Reference UNet
    participant Audio as Audio Processor
    participant Pose as Pose Encoder
    participant DenoiseUNet as Denoising UNet
    
    User->>Script: Run with config
    Script->>Script: Load models
    Script->>Script: Prepare test case
    
    Script->>Pipeline: Call with ref_image, audio, pose
    
    Pipeline->>VAE: Encode reference image
    VAE-->>Pipeline: Latent representation
    
    Pipeline->>RefUNet: Process with reference image (t=0)
    RefUNet-->>Pipeline: Store attention weights
    
    Pipeline->>Audio: Extract audio features
    Audio-->>Pipeline: Audio conditioning features
    
    Pipeline->>Pose: Encode pose data
    Pose-->>Pipeline: Pose features
    
    Pipeline->>Pipeline: Initialize noise
    
    loop For each timestep
        Pipeline->>Pipeline: Select context frames
        Pipeline->>DenoiseUNet: Predict noise with conditions
        DenoiseUNet-->>Pipeline: Noise prediction
        Pipeline->>Pipeline: Update latents with scheduler
    end
    
    Pipeline->>VAE: Decode final latents
    VAE-->>Pipeline: Output frames
    
    Pipeline-->>Script: Return video frames
    Script->>Script: Save video with audio
    Script-->>User: Final animation
```

Sources: [README.md:219-223]()

## Key Features

1. **Audio-driven animation**: Generates realistic movements synchronized with speech
2. **Reference image preservation**: Maintains the identity and appearance of the person in the reference image
3. **Pose-guided synthesis**: Uses pose data to guide natural movements
4. **Multi-language support**: Works with both English and Mandarin Chinese audio inputs
5. **Accelerated inference**: Offers standard and accelerated inference options (up to 9x speedup)

## Usage Options

EchoMimicV2 provides three main entry points:

| Entry Point | File | Description | Usage |
|-------------|------|-------------|-------|
| Gradio UI | `app.py` | Web interface for interactive use | `python app.py` |
| Standard Inference | `infer.py` | Command-line inference | `python infer.py --config='./configs/prompts/infer.yaml'` |
| Accelerated Inference | `infer_acc.py` | Faster inference (9x speedup) | `python infer_acc.py --config='./configs/prompts/infer_acc.yaml'` |

Sources: [README.md:214-226]()

## Required Models

EchoMimicV2 uses several pretrained models:

```
./pretrained_weights/
├── denoising_unet.pth        # Main diffusion model
├── reference_unet.pth        # Reference image processing
├── motion_module.pth         # Motion enhancement
├── pose_encoder.pth          # Pose encoding
├── sd-vae-ft-mse             # VAE for image encoding/decoding
│   └── ...
└── audio_processor
    └── tiny.pt               # Whisper model for audio processing
```

Sources: [README.md:196-212]()

## System Requirements

- CUDA >= 11.7
- Python 3.8/3.10/3.11
- Compatible GPUs: A100 (80G) / RTX4090D (24G) / V100 (16G)
- Various Python dependencies (PyTorch, xformers, etc.)

Sources: [README.md:162-164]()

## Further Reading

- For pipeline component details, see [Pipeline Components](#3.1)
- For UNet model architecture, see [UNet Models](#3.2)
- For pose detection and processing, see [Pose Detection and Processing](#3.3)
- For audio processing details, see [Audio Processing](#3.5)
- For information about the EMTD dataset used for training, see [EMTD Dataset](#6)

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- configs/prompts/infer_acc.yaml
- requirements.txt

</details>



This document provides comprehensive instructions for installing and setting up EchoMimicV2, an audio-driven animation system designed to generate semi-body human animations from audio input. It covers system requirements, installation methods, model setup, and verification procedures to ensure a successful deployment.

For information about using the system after installation, see [Usage Guide](#4).

## System Requirements

Before beginning the installation process, ensure your system meets the following requirements:

| Component | Requirement |
|-----------|-------------|
| Operating System | Linux (Tested on Centos 7.2/Ubuntu 22.04) |
| CUDA | Version ≥ 11.7 |
| Python | Version 3.8 / 3.10 / 3.11 (3.10 recommended) |
| GPU | A100(80G) / RTX4090D (24G) / V100(16G) or equivalent |
| Storage | ~10GB for code and pretrained models |

Sources: [README.md:162-164]()

## Installation Methods

EchoMimicV2 offers two installation methods: automatic installation using a provided script, and manual installation for users who prefer more control over the setup process.

```mermaid
flowchart TD
    A["Select Installation Method"]
    A --> B["Automatic Installation"]
    A --> C["Manual Installation"]
    
    B --> D["Run linux_setup.sh"]
    
    C --> E["Clone Repository"]
    E --> F["Create Python Environment"]
    F --> G["Install Dependencies"]
    G --> H["Download Models"]
    
    D --> I["Verify Installation"]
    H --> I
```

Sources: [README.md:140-152]()

### Automatic Installation

1. Clone the repository:
   ```bash
   git clone https://github.com/antgroup/echomimic_v2
   cd echomimic_v2
   ```

2. Run the automatic setup script:
   ```bash
   sh linux_setup.sh
   ```

Sources: [README.md:140-152]()

### Manual Installation

1. Clone the repository:
   ```bash
   git clone https://github.com/antgroup/echomimic_v2
   cd echomimic_v2
   ```

2. Create and activate a conda environment (recommended):
   ```bash
   conda create -n echomimic python=3.10
   conda activate echomimic
   ```

3. Install required packages:
   ```bash
   pip install pip -U
   pip install torch==2.5.1 torchvision==0.20.1 torchaudio==2.5.1 xformers==0.0.28.post3 --index-url https://download.pytorch.org/whl/cu124
   pip install torchao --index-url https://download.pytorch.org/whl/nightly/cu124
   pip install -r requirements.txt
   pip install --no-deps facenet_pytorch==2.6.0
   ```

4. Download and set up ffmpeg-static:
   ```bash
   # Download and decompress ffmpeg-static from https://www.johnvansickle.com/ffmpeg/old-releases/ffmpeg-4.4-amd64-static.tar.xz
   export FFMPEG_PATH=/path/to/ffmpeg-4.4-amd64-static
   ```

Sources: [README.md:154-186](), [requirements.txt:1-37]()

## Downloading Pretrained Models

EchoMimicV2 requires several pretrained models to function properly. These models can be downloaded from Hugging Face using Git LFS.

```mermaid
flowchart TD
    A["Pretrained Models Setup"]
    A --> B["Install Git LFS"]
    B --> C["Clone Model Repository"]
    
    C --> D["pretrained_weights/"]
    
    D --> E["denoising_unet.pth"]
    D --> F["reference_unet.pth"]
    D --> G["motion_module.pth"]
    D --> H["pose_encoder.pth"]
    
    D --> I["sd-vae-ft-mse/"]
    D --> J["audio_processor/"]
    
    J --> K["tiny.pt (Whisper)"]
```

Follow these steps to download the pretrained models:

1. Install Git LFS if not already installed:
   ```bash
   git lfs install
   ```

2. Clone the model repository:
   ```bash
   git clone https://huggingface.co/BadToBest/EchoMimicV2 pretrained_weights
   ```

The downloaded models will be organized in the following directory structure:

```
./pretrained_weights/
├── denoising_unet.pth         # Main EchoMimicV2 checkpoint
├── reference_unet.pth         # Main EchoMimicV2 checkpoint
├── motion_module.pth          # Main EchoMimicV2 checkpoint
├── pose_encoder.pth           # Main EchoMimicV2 checkpoint
├── sd-vae-ft-mse              # VAE model directory
│   └── ...
└── audio_processor            # Audio processing models
    └── tiny.pt                # Whisper model
```

Sources: [README.md:188-212](), [configs/prompts/infer_acc.yaml:1-14]()

## Verifying the Installation

After completing the installation and model setup, you can verify that everything is working correctly by running one of the provided inference scripts.

### Using the Gradio UI

The Gradio user interface provides a convenient way to interact with EchoMimicV2:

```bash
python app.py
```

### Running Standard Inference

To run the standard inference pipeline:

```bash
python infer.py --config='./configs/prompts/infer.yaml'
```

### Running Accelerated Inference

For faster inference (approximately 9x speedup):

```bash
python infer_acc.py --config='./configs/prompts/infer_acc.yaml'
```

The accelerated version can generate 120 frames in approximately 50 seconds on an A100 GPU, compared to 7 minutes with the standard version.

Sources: [README.md:213-226](), [configs/prompts/infer_acc.yaml:1-41]()

## Environment Variables and Configurations

EchoMimicV2 uses several environment variables and configuration files that should be properly set up.

### Environment Variables

- `FFMPEG_PATH`: Path to the ffmpeg-static directory
  ```bash
  export FFMPEG_PATH=/path/to/ffmpeg-4.4-amd64-static
  ```

### Configuration Files

The main configuration files are located in the `configs/` directory:

- `configs/prompts/infer.yaml`: Configuration for standard inference
- `configs/prompts/infer_acc.yaml`: Configuration for accelerated inference
- `configs/inference/inference_v2.yaml`: General inference parameters

The inference configuration file specifies model paths and test cases:

```yaml
pretrained_base_model_path: "./pretrained_weights/sd-image-variations-diffusers"
pretrained_vae_path: "./pretrained_weights/sd-vae-ft-mse"

denoising_unet_path: './pretrained_weights/denoising_unet_acc.pth'
reference_unet_path: "./pretrained_weights/reference_unet.pth"
pose_encoder_path: "./pretrained_weights/pose_encoder.pth"
motion_module_path: './pretrained_weights/motion_module_acc.pth'

audio_model_path: "./pretrained_weights/audio_processor/tiny.pt"
inference_config: "./configs/inference/inference_v2.yaml"
weight_dtype: 'fp16'
```

Sources: [configs/prompts/infer_acc.yaml:1-14]()

## Dependency Structure

EchoMimicV2 has multiple dependencies that work together during installation. The following diagram illustrates the key dependencies and their relationships:

```mermaid
graph TD
    subgraph "Core Dependencies"
        A["PyTorch (2.5.1)"]
        B["Diffusers (0.31.0)"]
        C["Transformers (>=4.46.3)"]
        D["Xformers (0.0.28.post3)"]
        E["TorchAO"]
        F["ONNX Runtime (1.20.1)"]
    end
    
    subgraph "Audio Processing"
        G["Whisper (tiny.pt)"]
        H["SoundFile"]
        I["ffmpeg-python"]
    end
    
    subgraph "Image Processing"
        J["OpenCV (4.10.0.84)"]
        K["Pillow (10.2.x)"]
        L["Scikit-image (0.24.0)"]
    end
    
    subgraph "Animation Components"
        M["Motion Module"]
        N["Pose Encoder"]
        O["Denoising UNet"]
        P["Reference UNet"]
        Q["VAE"]
    end
    
    subgraph "UI Components"
        R["Gradio (app.py)"]
        S["Gradio Client (1.4.3)"]
    end
    
    A --> B
    A --> C
    A --> D
    A --> E
    C --> G
    
    B --> O
    B --> P
    B --> Q
    
    F --> N
    H --> G
    I --> R
    
    J --> L
    K --> L
    
    O --> M
```

Sources: [requirements.txt:1-37](), [configs/prompts/infer_acc.yaml:1-14]()

## Troubleshooting

Here are solutions to common installation issues:

### Git LFS Issues

If you encounter problems with Git LFS when downloading models:

1. Ensure Git LFS is installed:
   ```bash
   git lfs install
   ```

2. If downloading fails with Git LFS errors, you can try downloading directly from the Hugging Face web interface.

### CUDA Compatibility Issues

If you encounter CUDA-related errors:

1. Verify your CUDA version:
   ```bash
   nvcc --version
   ```

2. Make sure you're installing PyTorch with the correct CUDA version:
   ```bash
   pip install torch==2.5.1 torchvision==0.20.1 torchaudio==2.5.1 --index-url https://download.pytorch.org/whl/cu<your-cuda-version>
   ```

### Out of Memory Errors

If you encounter GPU out of memory errors:

1. Try using the accelerated inference version which is more memory-efficient:
   ```bash
   python infer_acc.py --config='./configs/prompts/infer_acc.yaml'
   ```

2. Adjust the batch size or model precision in the configuration files.

For more troubleshooting information, refer to the discussions section on GitHub:
- English: https://github.com/antgroup/echomimic_v2/discussions/53
- Chinese: https://github.com/antgroup/echomimic_v2/discussions/40

Sources: [README.md:24-26]()

## Next Steps

After completing the installation, you may want to:

1. Generate your first animation using the [Usage Guide](#4)
2. Learn about the [System Architecture](#3) to understand how EchoMimicV2 works
3. Prepare your own reference images and audio using the [Data Preparation](#5) guide

Sources: [README.md:213-226]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- configs/prompts/infer_acc.yaml
- src/pipelines/pipeline_echomimicv2_acc.py

</details>



This document provides a comprehensive overview of the EchoMimicV2 system architecture, explaining its major components and how they interact to generate audio-driven semi-body human animations. For specific details on pipeline components, see [Pipeline Components](#3.1), and for usage instructions, see [Usage Guide](#4).

## 1. System Overview

EchoMimicV2 is an audio-driven animation system that generates realistic human animations synchronized with input audio. The system takes three primary inputs:

1. A reference image (static image of the person to animate)
2. An audio file (speech that drives the animation)
3. Pose data (defining the body movements)

These inputs are processed through several specialized neural models to produce a coherent animated video output.

```mermaid
graph TD
    subgraph "Input"
        RefImage["Reference Image"]
        Audio["Audio File"]
        Pose["Pose Data"]
    end

    subgraph "Processing Pipeline"
        Pipeline["EchoMimicV2Pipeline"]
    end

    subgraph "Core Models"
        VAE["VAE Encoder/Decoder"]
        RefUNet["Reference UNet"]
        DenoiseUNet["Denoising UNet"]
        MotionModule["Motion Module"]
        PoseEncoder["Pose Encoder"]
        AudioGuider["Audio Guider"]
    end

    subgraph "Output"
        Animation["Generated Animation"]
    end

    RefImage --> Pipeline
    Audio --> AudioGuider
    AudioGuider --> Pipeline
    Pose --> PoseEncoder
    PoseEncoder --> Pipeline

    Pipeline --> VAE
    Pipeline --> RefUNet
    Pipeline --> DenoiseUNet
    DenoiseUNet --> MotionModule

    Pipeline --> Animation
```

Sources: [README.md:29-44](), [src/pipelines/pipeline_echomimicv2_acc.py:34-73]()

## 2. Core Components Architecture

EchoMimicV2 consists of several key components that work together in a diffusion-based generation process:

```mermaid
graph TD
    subgraph "EchoMimicV2Pipeline"
        direction TB
        RefImgProc["Reference Image Processing"]
        AudioProc["Audio Processing"]
        PoseProc["Pose Processing"]
        Diffusion["Diffusion Process"]
        Decode["Latent Decoding"]
    end

    subgraph "Models"
        VAE["VAE\n(Encode/Decode Images)"]
        RefUNet["Reference UNet\n(Process Reference Image)"]
        DenoiseUNet["Denoising UNet\n(Diffusion Model)"]
        MotionModule["Motion Module\n(Temporal Consistency)"]
        PoseEncoder["Pose Encoder\n(Process Pose Data)"]
        AudioGuider["Audio Guider\n(Process Audio Data)"]
    end

    RefImgProc --> VAE
    RefImgProc --> RefUNet
    
    AudioProc --> AudioGuider
    
    PoseProc --> PoseEncoder
    
    Diffusion --> DenoiseUNet
    DenoiseUNet --> MotionModule
    
    Decode --> VAE
```

Sources: [src/pipelines/pipeline_echomimicv2_acc.py:34-73](), [configs/prompts/infer_acc.yaml:1-14]()

### 2.1 EchoMimicV2Pipeline

The `EchoMimicV2Pipeline` class serves as the central orchestrator for the entire generation process. It coordinates the flow of data between different models and implements the diffusion process.

Key responsibilities:
- Coordinate data flow between models
- Implement the denoising diffusion process
- Manage reference attention control
- Handle context scheduling for processing video frames

```mermaid
classDiagram
    class EchoMimicV2Pipeline {
        +vae
        +reference_unet
        +denoising_unet
        +audio_guider
        +pose_encoder
        +scheduler
        +__call__(ref_image, audio_path, poses_tensor, ...)
        -decode_latents(latents)
        -prepare_latents(...)
        -interpolate_latents(...)
    }
    
    EchoMimicV2Pipeline --> "1" VAE
    EchoMimicV2Pipeline --> "1" ReferenceUNet
    EchoMimicV2Pipeline --> "1" DenoisingUNet
    EchoMimicV2Pipeline --> "1" AudioGuider
    EchoMimicV2Pipeline --> "1" PoseEncoder
    EchoMimicV2Pipeline --> "1" Scheduler
    EchoMimicV2Pipeline --> "1" ReferenceAttentionControl
```

Sources: [src/pipelines/pipeline_echomimicv2_acc.py:34-73](), [src/pipelines/pipeline_echomimicv2_acc.py:302-521]()

### 2.2 Model Components

#### VAE Encoder/Decoder

The Variational Autoencoder (VAE) is responsible for:
- Encoding reference images into latent space
- Decoding generated latents back into pixel space for the final video

#### Reference UNet

The Reference UNet processes the reference image to extract appearance information. Key features:
- Captures the person's appearance details from the reference image
- Produces attention maps used to guide the generation process
- Integrates with the Reference Attention Control mechanism

#### Denoising UNet with Motion Module

The Denoising UNet is the core diffusion model that gradually transforms random noise into meaningful content:
- Takes noise and conditioning information as input
- Utilizes attention maps from the Reference UNet
- Incorporates pose and audio features
- Works with the Motion Module to ensure temporal consistency

#### Pose Encoder and Detector

These components handle the pose data:
- Pose Detector extracts pose information from videos
- Pose Encoder transforms raw pose data into features for the generation process

#### Audio Guider/Processor

The Audio Guider processes audio input:
- Extracts features from audio using the Whisper model
- Segments features into chunks that align with video frames
- Provides audio conditioning for the diffusion process

Sources: [src/pipelines/pipeline_echomimicv2_acc.py:34-73](), [configs/prompts/infer_acc.yaml:1-14]()

## 3. Data Flow and Processing

### 3.1 Reference Image Processing

```mermaid
sequenceDiagram
    participant P as Pipeline
    participant IP as ImageProcessor
    participant VAE
    participant RU as ReferenceUNet
    participant RAC as ReferenceAttentionControl

    P->>IP: preprocess(ref_image)
    IP-->>P: ref_image_tensor
    P->>VAE: encode(ref_image_tensor)
    VAE-->>P: ref_image_latents
    P->>RU: forward(ref_image_latents, t=0)
    RU-->>RAC: store attention maps
    RAC-->>P: attention control ready
```

Sources: [src/pipelines/pipeline_echomimicv2_acc.py:385-394](), [src/pipelines/pipeline_echomimicv2_acc.py:426-434]()

### 3.2 Audio Processing

```mermaid
sequenceDiagram
    participant P as Pipeline
    participant AG as AudioGuider

    P->>AG: audio2feat(audio_path)
    AG-->>P: whisper_feature
    P->>AG: feature2chunks(whisper_feature, fps)
    AG-->>P: whisper_chunks
    P->>P: prepare audio_fea_final tensor
```

Sources: [src/pipelines/pipeline_echomimicv2_acc.py:360-364]()

### 3.3 Pose Processing

```mermaid
sequenceDiagram
    participant P as Pipeline
    participant PE as PoseEncoder

    P->>P: load poses_tensor from input
    P->>PE: forward(poses_tensor)
    PE-->>P: pose_encoder_tensor
```

Sources: [src/pipelines/pipeline_echomimicv2_acc.py:381]()

### 3.4 Diffusion Process

The diffusion process is the core of the generation pipeline, gradually transforming random noise into the desired output:

```mermaid
flowchart TD
    subgraph "Diffusion Loop"
        Init["Initialize Random Noise"]
        ContextSelect["Select Context Frames"]
        DenoiseStep["Denoise Step"]
        GuidanceStep["Apply Guidance"]
        UpdateLatents["Update Latents"]
    end

    Init --> ContextSelect
    ContextSelect --> DenoiseStep
    DenoiseStep --> GuidanceStep
    GuidanceStep --> UpdateLatents
    UpdateLatents -->|Next Timestep| ContextSelect
    UpdateLatents -->|Complete| Decode["Decode Latents to Frames"]
```

Key aspects of the diffusion process:
1. Initialize random noise as starting point
2. For each timestep in the diffusion schedule:
   - Select context frames based on the context scheduling strategy
   - Apply the denoising UNet to predict noise
   - Apply classifier-free guidance if enabled
   - Update latents using the scheduler
3. Optionally interpolate latents for smoother results
4. Decode final latents to video frames using the VAE

Sources: [src/pipelines/pipeline_echomimicv2_acc.py:410-507]()

## 4. Inference Architecture

The system offers two primary inference paths: standard and accelerated.

```mermaid
graph TD
    subgraph "Entry Points"
        InferStd["infer.py\n(Standard Inference)"]
        InferAcc["infer_acc.py\n(Accelerated Inference)"]
        GradioApp["app.py\n(Gradio UI)"]
    end

    subgraph "Pipeline Configuration"
        ConfigStd["Standard Pipeline Configuration"]
        ConfigAcc["Accelerated Pipeline Configuration"]
    end

    subgraph "Models"
        StdModels["Standard Models"]
        AccModels["Accelerated Models"]
    end

    InferStd --> ConfigStd
    InferAcc --> ConfigAcc
    GradioApp --> ConfigStd
    
    ConfigStd --> StdModels
    ConfigAcc --> AccModels
    
    StdModels --> Pipeline
    AccModels --> Pipeline
    
    Pipeline --> Output["Generated Animation"]
```

### 4.1 Standard vs. Accelerated Inference

The accelerated inference path offers significantly faster generation (approximately 9x speedup):

| Inference Mode | Processing Time (120 frames) | Models Used |
|----------------|------------------------------|-------------|
| Standard       | ~7 minutes (A100 GPU)        | Standard models |
| Accelerated    | ~50 seconds (A100 GPU)       | Optimized models with acceleration techniques |

The accelerated pipeline uses:
- Optimized model weights (`denoising_unet_acc.pth`, `motion_module_acc.pth`)
- Enhanced latent preparation and processing
- Improved context handling and noise prediction strategies

Sources: [README.md:36-37](), [configs/prompts/infer_acc.yaml:5-8](), [src/pipelines/pipeline_echomimicv2_acc.py:369-379]()

## 5. Key System Processes

### 5.1 Denoising Loop

At the heart of the EchoMimicV2 system is the denoising diffusion process:

```mermaid
sequenceDiagram
    participant P as Pipeline
    participant S as Scheduler
    participant DU as DenoisingUNet
    participant RAC as ReferenceAttentionControl

    P->>S: set_timesteps(num_inference_steps)
    S-->>P: timesteps
    
    loop For each timestep t
        P->>P: Select context frames
        P->>P: Prepare latent_model_input
        P->>P: Prepare audio_latents and pose_latents
        P->>S: scale_model_input(latent_model_input, t)
        S-->>P: scaled_input
        P->>DU: forward(scaled_input, t, audio_cond_fea, face_musk_fea)
        DU->>RAC: Apply reference attention
        DU-->>P: noise_prediction
        P->>P: Process noise prediction
        P->>S: step(noise_pred, t, latents)
        S-->>P: updated_latents
    end
```

Sources: [src/pipelines/pipeline_echomimicv2_acc.py:410-505]()

### 5.2 Context Scheduling

The system uses context scheduling to manage processing of video frames:

```mermaid
flowchart TD
    CS["Context Scheduler"]
    CQ["Context Queue"]
    
    CS -->|"Generate frame indices"| CQ
    
    subgraph "Strategies"
        US["Uniform\n(Evenly spaced frames)"]
        LS["Linear\n(Linearly increasing context)"]
        ES["Exponential\n(Exponentially growing context)"]
    end
    
    CS --> US
    CS --> LS
    CS --> ES
```

The context scheduler determines which frames to process in each denoising step, allowing for efficient processing of the entire video sequence. The default strategy is uniform scheduling.

Sources: [src/pipelines/pipeline_echomimicv2_acc.py:395-408](), [src/pipelines/context.py]() (implied from code references)

## 6. Integration with Weights and Models

EchoMimicV2 integrates several pre-trained models:

| Component | Model File | Purpose |
|-----------|------------|---------|
| Denoising UNet | `denoising_unet.pth` / `denoising_unet_acc.pth` | Core diffusion model |
| Reference UNet | `reference_unet.pth` | Process reference image |
| Motion Module | `motion_module.pth` / `motion_module_acc.pth` | Ensure temporal consistency |
| Pose Encoder | `pose_encoder.pth` | Process pose data |
| VAE | `sd-vae-ft-mse` | Image encoding/decoding |
| Audio Processor | `audio_processor/tiny.pt` (Whisper) | Extract audio features |

The system uses these pre-trained weights to enable high-quality generation without requiring retraining.

Sources: [configs/prompts/infer_acc.yaml:1-14](), [README.md:197-211]()

## Summary

The EchoMimicV2 system architecture represents a sophisticated approach to audio-driven animation generation. By combining specialized neural models for image processing, audio processing, and pose handling within a diffusion-based pipeline, the system achieves high-quality, realistic animations synchronized with input audio. The architecture supports both standard and accelerated inference paths, providing flexibility for different use cases and computational resources.

---

# Page: Pipeline Components

# Pipeline Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- infer_acc.py
- src/pipelines/pipeline_echomimicv2_acc.py

</details>



This document details the core pipeline components of the EchoMimicV2 system, focusing on how the `EchoMimicV2Pipeline` orchestrates various modules to generate audio-driven human animations. For information about the overall system architecture, see [System Architecture](#3).

## Overview

The EchoMimicV2 pipeline coordinates specialized AI models to transform a reference image, audio input, and pose data into a coherent animated video. It forms the central processing unit of the system, managing data flow between components and executing the diffusion-based generation process.

Sources: [src/pipelines/pipeline_echomimicv2_acc.py:34-73]()

## Pipeline Architecture

```mermaid
graph TD
    subgraph "EchoMimicV2Pipeline"
        A["__call__()"] --> B["prepare_latents()"]
        A --> C["reference_unet() with RefAttentionControl"]
        A --> D["audio_guider.audio2feat()"]
        A --> E["pose_encoder()"]
        
        F["Inference Loop"] --> G["denoising_unet()"]
        F --> H["scheduler.step()"]
        
        I["Post-processing"] --> J["interpolate_latents()"]
        I --> K["decode_latents()"]
        
        A --> F
        F --> I
    end
    
    subgraph "Pipeline Components"
        VAE["VAE Encoder/Decoder"]
        RefUNet["Reference UNet"]
        DenoiseUNet["Denoising UNet"]
        AudioGuider["Audio Guider"]
        PoseEnc["Pose Encoder"]
        Scheduler["Diffusion Scheduler"]
    end
    
    VAE <--> K
    VAE <--> B
    RefUNet <--> C
    DenoiseUNet <--> G
    AudioGuider <--> D
    PoseEnc <--> E
    Scheduler <--> H
```

The EchoMimicV2Pipeline integrates multiple specialized components to transform inputs into animated videos. The pipeline is instantiated with pre-loaded models and orchestrates data flow between them during the generation process.

Sources: [src/pipelines/pipeline_echomimicv2_acc.py:34-73](), [infer_acc.py:142-151]()

## Core Components

### 1. Component Registration

The pipeline registers the following modules during initialization:

```python
self.register_modules(
    vae=vae,
    reference_unet=reference_unet,
    denoising_unet=denoising_unet,
    audio_guider=audio_guider,
    pose_encoder=pose_encoder,
    scheduler=scheduler,
    # Additional optional components
    image_proj_model=image_proj_model,
    tokenizer=tokenizer,
    text_encoder=text_encoder,
)
```

Sources: [src/pipelines/pipeline_echomimicv2_acc.py:57-68]()

### 2. VAE (Variational Autoencoder)

- **Purpose**: Encodes reference images into latent space and decodes generated latents back into pixel space
- **Methods**:
  - `encode()`: Converts reference images to latent representations
  - `decode()`: Converts generated latents back to images

The `vae_scale_factor` (typically 8) defines the ratio between pixel and latent resolutions.

Sources: [src/pipelines/pipeline_echomimicv2_acc.py:69-72](), [src/pipelines/pipeline_echomimicv2_acc.py:105-117]()

### 3. Reference UNet

- **Purpose**: Processes reference images to extract style and appearance information
- **Key Feature**: Works in conjunction with `ReferenceAttentionControl` to capture and transfer reference image details

The reference UNet is called once at the beginning of the inference process (timestep 0) to capture attention weights from the reference image.

Sources: [src/pipelines/pipeline_echomimicv2_acc.py:345-358](), [src/pipelines/pipeline_echomimicv2_acc.py:427-434]()

### 4. Denoising UNet

- **Purpose**: Performs the core diffusion process to generate animations
- **Inputs**: 
  - Noisy latents
  - Timestep
  - Audio features
  - Pose features
  - Reference image attention (via `ReferenceAttentionControl`)

This component performs the iterative denoising process, conditioning the generation on audio and pose information.

Sources: [src/pipelines/pipeline_echomimicv2_acc.py:472-479]()

### 5. Audio Guider

- **Purpose**: Processes audio inputs into feature representations usable by the model
- **Methods**:
  - `audio2feat()`: Converts audio file to feature array
  - `feature2chunks()`: Segments audio features into frame-aligned chunks

The audio features provide the primary driving signal for character animation.

Sources: [src/pipelines/pipeline_echomimicv2_acc.py:360-364]()

### 6. Pose Encoder

- **Purpose**: Encodes pose data into features that can guide character positioning
- **Input**: Tensor of pose keypoints
- **Output**: Encoded pose features for conditioning the generation process

Pose data helps maintain consistent character positioning and movement.

Sources: [infer_acc.py:128-130](), [src/pipelines/pipeline_echomimicv2_acc.py:381]()

### 7. Scheduler

- **Purpose**: Manages the diffusion process timesteps and noise calculation
- **Common Choices**: DDIMScheduler, EulerDiscreteScheduler, etc.
- **Methods**:
  - `set_timesteps()`: Prepares timestep sequence for inference
  - `step()`: Updates latents at each denoising step

The scheduler controls the precise mechanics of the diffusion process.

Sources: [src/pipelines/pipeline_echomimicv2_acc.py:339-341](), [src/pipelines/pipeline_echomimicv2_acc.py:497-499]()

## Pipeline Workflow

```mermaid
sequenceDiagram
    participant Client as "infer_acc.py"
    participant Pipeline as "EchoMimicV2Pipeline"
    participant VAE as "VAE"
    participant RefUNet as "Reference UNet"
    participant AudioGuider as "Audio Guider"
    participant PoseEncoder as "Pose Encoder"
    participant DenoiseUNet as "Denoising UNet"
    participant Scheduler as "Diffusion Scheduler"
    
    Client->>Pipeline: __call__(ref_image, audio_path, poses_tensor)
    
    Pipeline->>Scheduler: set_timesteps(num_inference_steps)
    
    Pipeline->>VAE: encode(ref_image)
    VAE-->>Pipeline: ref_image_latents
    
    Pipeline->>RefUNet: Process ref_image_latents
    RefUNet-->>Pipeline: Store attention weights
    
    Pipeline->>AudioGuider: audio2feat(audio_path)
    AudioGuider-->>Pipeline: whisper_feature
    Pipeline->>AudioGuider: feature2chunks(whisper_feature)
    AudioGuider-->>Pipeline: whisper_chunks
    
    Pipeline->>Pipeline: prepare_latents_smooth()
    
    Pipeline->>PoseEncoder: encode(poses_tensor)
    PoseEncoder-->>Pipeline: pose_encoder_tensor
    
    loop For each timestep
        Pipeline->>Pipeline: Select context frames
        
        Pipeline->>DenoiseUNet: Process with conditions
        DenoiseUNet-->>Pipeline: noise_prediction
        
        Pipeline->>Scheduler: step(noise_pred, timestep, latents)
        Scheduler-->>Pipeline: Updated latents
    end
    
    opt interpolation_factor > 0
        Pipeline->>Pipeline: interpolate_latents()
    end
    
    Pipeline->>VAE: decode_latents(final_latents)
    VAE-->>Pipeline: frames
    
    Pipeline-->>Client: EchoMimicV2PipelineOutput(videos=frames)
```

Sources: [src/pipelines/pipeline_echomimicv2_acc.py:302-521]()

## Key Pipeline Processes

### 1. Initialization and Input Processing

The pipeline begins by preparing inputs:
- Reference image is encoded into latent space via VAE
- Audio is processed into features using the audio guider
- Pose tensor is encoded via the pose encoder
- Initial noise latents are generated

Sources: [src/pipelines/pipeline_echomimicv2_acc.py:335-382]()

### 2. Reference Image Processing

Reference image processing is a one-time operation at the start:
```python
# Forward reference image
if t_i == 0:
    self.reference_unet(
        ref_image_latents,
        torch.zeros_like(t),
        encoder_hidden_states=None,
        return_dict=False,
    )
    reference_control_reader.update(reference_control_writer, do_classifier_free_guidance=do_classifier_free_guidance)
```

This captures reference image style information through the attention mechanism.

Sources: [src/pipelines/pipeline_echomimicv2_acc.py:427-434]()

### 3. Context Frame Selection

The pipeline employs a context-based generation approach:

```mermaid
graph TD
    subgraph "Context Selection Strategy"
        A["context_scheduler()"] --> B["context_queue"]
        B --> C["Select frames for current step"]
        C --> D["Process in batches"]
    end
    
    E["latent_model_input"] --> F["Select latents for context frames"]
    G["audio_latents_cond"] --> H["Select audio for context frames"]
    I["pose_latents_cond"] --> J["Select pose for context frames"]
    
    C --> E
    C --> G
    C --> I
```

Rather than processing all frames at once, the pipeline works with smaller context windows of frames, enabling more efficient generation of longer sequences.

Sources: [src/pipelines/pipeline_echomimicv2_acc.py:395-409](), [src/pipelines/pipeline_echomimicv2_acc.py:448-465]()

### 4. Diffusion Process

The core diffusion loop:
1. Select context frames
2. Process each context batch with the denoising UNet
3. Apply classifier-free guidance if enabled
4. Update latents with scheduler
5. Repeat for all timesteps

Key diffusion calculations:
```python
# Predict noise and update latents
pred = self.denoising_unet(
    latent_model_input,
    t,
    encoder_hidden_states=None,
    audio_cond_fea=audio_latents if do_classifier_free_guidance else audio_latents_cond,
    face_musk_fea=pose_latents if do_classifier_free_guidance else pose_latents_cond,
    return_dict=False,
)[0]

# Apply guidance (optional)
if do_classifier_free_guidance:
    noise_pred_uncond, noise_pred_text = (noise_pred / counter).chunk(2)
    noise_pred = noise_pred_uncond + guidance_scale * (
        noise_pred_text - noise_pred_uncond
    )
else:
    noise_pred = noise_pred / counter

# Update latents
latents = self.scheduler.step(
    noise_pred, t, latents, **extra_step_kwargs
).prev_sample
```

Sources: [src/pipelines/pipeline_echomimicv2_acc.py:472-499]()

### 5. Post-Processing

After the diffusion process:
1. Optional latent interpolation to increase frame rate
2. Decoding latents to pixel space via VAE
3. Converting to output format (tensor or numpy array)

Sources: [src/pipelines/pipeline_echomimicv2_acc.py:509-521]()

## Pipeline Configuration in Inference

The pipeline is typically configured and instantiated in the `infer_acc.py` script:

```python
pipe = EchoMimicV2Pipeline(
    vae=vae,
    reference_unet=reference_unet,
    denoising_unet=denoising_unet,
    audio_guider=audio_processor,
    pose_encoder=pose_net,
    scheduler=scheduler,
)
```

This connects all the pre-loaded models into a unified pipeline that can be called to generate animations.

Sources: [infer_acc.py:142-151]()

## Pipeline Input/Output Interface

The main entry point is the `__call__` method which accepts:

- **Required Inputs**:
  - `ref_image`: Reference image of the person to animate
  - `audio_path`: Path to the audio file driving the animation
  - `poses_tensor`: Tensor of pose keypoints to guide positioning
  
- **Key Parameters**:
  - `width/height`: Output resolution
  - `video_length`: Number of frames to generate
  - `num_inference_steps`: Controls generation quality/speed tradeoff
  - `guidance_scale`: Controls adherence to conditioning (higher = stronger guidance)
  - `context_frames`: Number of frames to process simultaneously
  - `context_overlap`: Overlap between consecutive context windows
  - `interpolation_factor`: Optional upsampling factor for frame rate

- **Output**:
  - `EchoMimicV2PipelineOutput` containing the generated video frames

Sources: [src/pipelines/pipeline_echomimicv2_acc.py:302-330](), [src/pipelines/pipeline_echomimicv2_acc.py:30-32]()

This documentation covers the core pipeline components of EchoMimicV2, detailing how they work together to generate audio-driven animations. For information about specific components like UNet models or pose detection, refer to their dedicated sections in the wiki.

---

# Page: UNet Models

# UNet Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- configs/prompts/infer_acc.yaml
- src/models/transformer_2d.py
- src/models/unet_2d_blocks.py
- src/models/unet_2d_condition.py

</details>



This page documents the UNet models that form the backbone of the image generation process in EchoMimicV2. We'll explore the architecture, components, and functionality of these models, particularly focusing on the `UNet2DConditionModel` and related blocks that enable the generation of audio-driven animations. For information about the overall pipeline that uses these models, see [Pipeline Components](#3.1).

## Overview of UNet Models in EchoMimicV2

EchoMimicV2 utilizes two specialized UNet models:

1. **Reference UNet**: Processes the reference image at the beginning of the pipeline, storing attention weights that guide the animation generation.
2. **Denoising UNet**: Performs the iterative denoising process that generates the animated frames, guided by audio and pose conditioning.

These models share the same underlying architecture based on `UNet2DConditionModel` but are trained for different purposes within the system.

Sources: [src/models/unet_2d_condition.py:65-763]()

## UNet2DConditionModel Architecture

The `UNet2DConditionModel` is a conditional 2D UNet that processes noisy input samples along with conditional information to generate high-quality outputs. It follows the classic U-shaped architecture with additional attention mechanisms.

```mermaid
graph TD
    subgraph "UNet2DConditionModel"
        direction TB
        Input["Input Sample"] --> ConvIn["conv_in"]
        Time["Timestep"] --> TimeEmbed["time_embedding"]
        
        ConvIn --> DownBlocks["down_blocks"]
        TimeEmbed --> DownBlocks
        
        DownBlocks --> MidBlock["mid_block"]
        TimeEmbed --> MidBlock
        
        MidBlock --> UpBlocks["up_blocks"]
        TimeEmbed --> UpBlocks
        DownBlocks --"Skip Connections"--> UpBlocks
        
        UpBlocks --> Output["Output Sample"]
        
        Cond["encoder_hidden_states"] --"Cross Attention"--> DownBlocks
        Cond --"Cross Attention"--> MidBlock
        Cond --"Cross Attention"--> UpBlocks
    end
```

The architecture consists of:

- **Input Processing**: Converts input samples through a convolutional layer (`conv_in`)
- **Time Embedding**: Processes timestep information for time-conditional generation
- **Down Blocks**: Series of downsampling blocks that extract features at different scales
- **Mid Block**: Central block that processes features at the lowest resolution
- **Up Blocks**: Series of upsampling blocks that reconstruct the output at higher resolutions
- **Skip Connections**: Connect corresponding down and up blocks to preserve spatial information
- **Conditional Integration**: Encoder hidden states (from audio, pose, etc.) are incorporated through cross-attention

Sources: [src/models/unet_2d_condition.py:65-763]()

## Block Types and Components

```mermaid
classDiagram
    class UNet2DConditionModel {
        +down_blocks
        +mid_block
        +up_blocks
        +forward()
    }
    
    class DownBlock2D {
        +resnets
        +downsamplers
        +forward()
    }
    
    class CrossAttnDownBlock2D {
        +resnets
        +attentions
        +downsamplers
        +forward()
    }
    
    class UNetMidBlock2DCrossAttn {
        +attentions
        +resnets
        +forward()
    }
    
    class UNetMidBlock2D {
        +attentions
        +resnets
        +forward()
    }
    
    class UpBlock2D {
        +resnets
        +upsamplers
        +forward()
    }
    
    class CrossAttnUpBlock2D {
        +resnets
        +attentions
        +upsamplers
        +forward()
    }
    
    class Transformer2DModel {
        +transformer_blocks
        +forward()
    }
    
    UNet2DConditionModel *-- DownBlock2D: contains
    UNet2DConditionModel *-- CrossAttnDownBlock2D: contains
    UNet2DConditionModel *-- UNetMidBlock2DCrossAttn: contains
    UNet2DConditionModel *-- UNetMidBlock2D: contains
    UNet2DConditionModel *-- UpBlock2D: contains
    UNet2DConditionModel *-- CrossAttnUpBlock2D: contains
    
    CrossAttnDownBlock2D *-- Transformer2DModel: uses
    UNetMidBlock2DCrossAttn *-- Transformer2DModel: uses
    CrossAttnUpBlock2D *-- Transformer2DModel: uses
```

### Down Blocks

Down blocks process and progressively downsample the input features. EchoMimicV2 uses two types:

1. **DownBlock2D**: Basic downsampling block containing ResNet blocks and optionally a downsampler.
2. **CrossAttnDownBlock2D**: Extends the basic block with cross-attention capabilities, allowing the model to condition on external inputs (like audio features).

Each block contains:
- **ResNet blocks**: For feature processing
- **Downsampling layers**: To reduce spatial dimensions
- **(For CrossAttnDownBlock2D)** Transformer blocks: To apply cross-attention with conditional inputs

Sources: [src/models/unet_2d_blocks.py:21-184](), [src/models/unet_2d_blocks.py:511-680](), [src/models/unet_2d_blocks.py:682-777]()

### Mid Blocks

Mid blocks process features at the bottleneck of the U-shaped architecture:

1. **UNetMidBlock2D**: Basic mid block with ResNet layers and optional self-attention.
2. **UNetMidBlock2DCrossAttn**: Enhanced mid block with cross-attention capabilities, allowing integration of conditional information at the bottleneck.

These blocks maintain the spatial dimensions while enriching the feature representation.

Sources: [src/models/unet_2d_blocks.py:224-353](), [src/models/unet_2d_blocks.py:357-508]()

### Up Blocks

Up blocks progressively upsample the processed features back to the original resolution:

1. **UpBlock2D**: Basic upsampling block with ResNet blocks and upsampling layers.
2. **CrossAttnUpBlock2D**: Extends the basic block with cross-attention for conditional generation.

Each block contains:
- **ResNet blocks**: For feature processing
- **Upsampling layers**: To increase spatial dimensions
- **(For CrossAttnUpBlock2D)** Transformer blocks: To apply cross-attention with conditional inputs

Up blocks incorporate skip connections from corresponding down blocks, preserving spatial information that would otherwise be lost during downsampling.

Sources: [src/models/unet_2d_blocks.py:780-959](), [src/models/unet_2d_blocks.py:963-1075]()

## Transformer Integration

One of the key features of the UNet architecture in EchoMimicV2 is the integration of transformer blocks for cross-attention.

```mermaid
flowchart TD
    subgraph "Cross-Attention Flow"
        direction TB
        UNet["UNet2DConditionModel"] --> CrossAttnBlock["CrossAttnDownBlock2D/\nCrossAttnUpBlock2D"]
        CrossAttnBlock --> Attn["Transformer2DModel"]
        Attn --> TransBlock["BasicTransformerBlock"]
        TransBlock --> SelfAttn["Self-Attention"]
        TransBlock --> CrossAttn["Cross-Attention"]
        
        HiddenStates["Hidden States\n(Image Features)"] --> SelfAttn
        CondStates["Encoder Hidden States\n(Audio/Pose Features)"] --> CrossAttn
        
        SelfAttn --> FF1["Feed Forward"]
        CrossAttn --> FF2["Feed Forward"]
        
        FF1 --> Output["Output Features"]
        FF2 --> Output
    end
```

The transformer integration works as follows:

1. **Transformer2DModel**: This component is embedded within the cross-attention blocks. It processes 2D feature maps by reshaping them into sequences for transformer processing.

2. **BasicTransformerBlock**: Within the Transformer2DModel, one or more BasicTransformerBlocks apply:
   - Self-attention: To capture relationships within the image features
   - Cross-attention: To incorporate conditional information (audio, pose) into the generation process
   - Feed-forward networks: For further feature transformation

3. **Attention Mechanisms**: The transformers use multiple attention heads to parallelize attention computation and capture diverse relationships in the data.

This transformer integration allows the UNet to effectively condition the generation process on external inputs, which is crucial for audio-driven animation.

Sources: [src/models/transformer_2d.py:33-397]()

## Reference UNet vs. Denoising UNet

EchoMimicV2 uses two distinct UNet models with the same underlying architecture:

### Reference UNet

- **Purpose**: Processes the reference image to extract appearance information
- **Operation**: Applied once at the beginning of the pipeline (t=0)
- **Output**: Produces attention weights that guide the denoising process
- **Configuration**: Configured as specified in `reference_unet.pth`

### Denoising UNet

- **Purpose**: Generates animated frames through iterative denoising
- **Operation**: Applied repeatedly during the diffusion process
- **Input Conditioning**:
  - Reference image (via attention from Reference UNet)
  - Audio features (from audio processor)
  - Pose features (from pose encoder)
- **Configuration**: Configured as specified in `denoising_unet.pth` or `denoising_unet_acc.pth` for accelerated inference

The two UNets work in tandem: the Reference UNet captures appearance information from the reference image, while the Denoising UNet uses this information to generate frames that maintain the appearance while following the audio and pose conditions.

Sources: [configs/prompts/infer_acc.yaml:1-42]()

## Data Flow Through UNet Models

```mermaid
sequenceDiagram
    participant RefImg as "Reference Image"
    participant RefUNet as "Reference UNet"
    participant Audio as "Audio Features"
    participant Pose as "Pose Features"
    participant DenUNet as "Denoising UNet"
    participant Output as "Generated Frames"
    
    RefImg->>RefUNet: Process at t=0
    RefUNet-->>RefUNet: Store attention weights
    
    loop For each denoising step
        Audio->>DenUNet: Condition on audio
        Pose->>DenUNet: Condition on pose
        RefUNet-->>DenUNet: Inject reference attention weights
        DenUNet->>DenUNet: Predict noise
        DenUNet->>DenUNet: Update latents
    end
    
    DenUNet->>Output: Decode final latents
```

The data flow through the UNet models in EchoMimicV2 follows these steps:

1. **Reference Processing**:
   - The reference image is processed by the Reference UNet
   - Attention weights from this process are stored for later use

2. **Denoising Process**:
   - Starting from random noise, the Denoising UNet iteratively refines the latent representation
   - Each step is conditioned on:
     - Audio features extracted from the input audio
     - Pose features from the pose encoder
     - Reference image information via cross-attention
   - The model predicts noise at each step, which is used to update the latent representation

3. **Output Generation**:
   - After the denoising iterations, the final latent representation is decoded to produce the animated frames

This approach allows EchoMimicV2 to generate animations that maintain the appearance of the reference image while matching the audio and pose inputs.

Sources: [configs/prompts/infer_acc.yaml:1-42]()

## Implementation Details

### Model Initialization and Configuration

The UNet models in EchoMimicV2 are loaded from pre-trained weights:

```yaml
denoising_unet_path: './pretrained_weights/denoising_unet_acc.pth'
reference_unet_path: "./pretrained_weights/reference_unet.pth"
```

These weights are loaded into instances of `UNet2DConditionModel`, which are then used in the pipeline.

### Forward Pass

The forward pass through the `UNet2DConditionModel` follows this general flow:

1. Input processing through `conv_in`
2. Timestep embedding
3. Conditional embedding processing (if applicable)
4. Feature extraction through down blocks
5. Feature processing in the mid block
6. Feature reconstruction through up blocks with skip connections
7. Final output generation

### Attention Processors

The UNet models use attention processors to compute attention weights. These can be customized or swapped out to implement features like:
- Reference image attention control
- Optimized attention computation
- Custom attention mechanisms

The flexibility in attention processing is key to how EchoMimicV2 achieves its high-quality animations.

Sources: [src/models/unet_2d_condition.py:673-762]()

## Integration with Other Components

The UNet models are central to the EchoMimicV2 pipeline but work closely with other components:

- **VAE**: Encodes the reference image into a latent space that the UNets operate in, and decodes the final latents back to pixel space
- **Pose Encoder**: Provides pose features that condition the Denoising UNet
- **Audio Processor**: Extracts audio features that condition the Denoising UNet
- **Motion Module**: Enhances the Denoising UNet to better handle temporal consistency

This integration creates a cohesive system where the UNet models can generate high-quality, audio-driven animations that maintain the appearance of the reference image while following the provided pose and audio conditions.

Sources: [configs/prompts/infer_acc.yaml:1-42]()

---

# Page: Pose Detection and Processing

# Pose Detection and Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/models/dwpose/dwpose_detector.py
- src/models/dwpose/preprocess.py
- src/models/dwpose/util.py
- src/models/dwpose/wholebody.py

</details>



This document explains the pose detection and processing system within EchoMimicV2, which is responsible for extracting human pose information from images and videos. This system serves as a critical component that provides spatial conditioning for the audio-driven animation pipeline, ensuring that generated animations maintain realistic and consistent body movements.

For information about how this pose data is integrated with the UNet models, see [UNet Models](#3.2). For audio processing details, see [Audio Processing](#3.5).

## Core Components

The pose detection and processing system consists of several key components that work together to extract and process human pose information.

### DWposeDetector

The `DWposeDetector` class serves as the main interface for pose detection in the system:

```mermaid
classDiagram
    class DWposeDetector {
        +__init__(model_det, model_pose, device)
        +__call__(oriImg)
        +release_memory()
    }
```

The `DWposeDetector` takes two ONNX models as input:
- A detection model (YOLOX) for human detection
- A pose model (DW-LL_UCOCO) for pose estimation

When called with an image, it processes the image and returns structured pose data containing body, face, and hand keypoints along with their confidence scores.

Sources: [src/models/dwpose/dwpose_detector.py:11-62]()

### Wholebody

The `Wholebody` class handles the actual pose detection process using ONNX Runtime:

```mermaid
classDiagram
    class Wholebody {
        +__init__(model_det, model_pose, device)
        +__call__(oriImg)
    }
```

The `Wholebody` class:
1. Runs inference with the detection model to identify humans in images
2. Uses the pose model to estimate keypoints for each detected human
3. Processes the results to create a structured representation of human poses
4. Computes a neck joint and rearranges keypoints to match a specific format

Sources: [src/models/dwpose/wholebody.py:8-55]()

### Utility Functions

The system includes several utility functions for visualizing pose data:

- `draw_bodypose`: Visualizes body keypoints and their connections
- `draw_handpose`: Visualizes hand keypoints and their connections
- `draw_facepose`: Visualizes facial landmarks
- `draw_pose`: Combines all visualizations into a comprehensive pose representation

Sources: [src/models/dwpose/util.py:14-169]()

## Pose Detection Pipeline

The pose detection process follows a structured pipeline:

```mermaid
graph TD
    A["Input Image"] --> B["DWposeDetector.__call__"]
    B --> C["Wholebody.__call__"]
    C --> D["inference_detector"]
    C --> E["inference_pose"]
    D --> F["Human Detection Results"]
    F --> E
    E --> G["Keypoints & Scores"]
    G --> H["Process Keypoints"]
    H --> I["Compute Neck Joint"]
    I --> J["Rearrange Keypoints"]
    J --> K["Normalize Coordinates"]
    K --> L["Return Structured Pose Data"]
```

1. An input image is passed to the `DWposeDetector.__call__` method
2. The `Wholebody` class processes the image using the detection and pose models
3. Keypoints are extracted for body joints, facial landmarks, and hands
4. A neck joint is computed by averaging specific keypoints
5. Keypoints are rearranged to match a specific order
6. Coordinates are normalized to the range [0,1] by dividing by image dimensions
7. The structured pose data is returned

Sources: [src/models/dwpose/dwpose_detector.py:30-62](), [src/models/dwpose/wholebody.py:22-55]()

## Pose Data Structure

The pose data returned by the `DWposeDetector` has the following structure:

```mermaid
classDiagram
    class PoseData {
        +bodies: Dictionary
        +faces: Array
        +hands: Array
        +faces_score: Array
        +hands_score: Array
    }
    
    class Bodies {
        +candidate: Array[18, 2]
        +subset: Array
        +score: Array[18]
    }
    
    PoseData --> Bodies
```

The structure contains:
- `bodies`: Body keypoints information
  - `candidate`: Array of 18 keypoints (x,y coordinates normalized to [0,1])
  - `subset`: Array of keypoint indices forming limbs
  - `score`: Confidence scores for each keypoint
- `faces`: Array of face landmarks (normalized coordinates)
- `hands`: Array of hand keypoints (normalized coordinates)
- `faces_score`: Confidence scores for face landmarks
- `hands_score`: Confidence scores for hand keypoints

Sources: [src/models/dwpose/dwpose_detector.py:59-61]()

## Video Processing

### Video Pose Extraction

The system provides functions to extract pose information from videos:

#### get_video_pose

This function extracts poses from each frame of a video:
1. Reads the video using `decord.VideoReader`
2. Samples frames at a specified stride
3. Detects poses in each sampled frame
4. Returns the detected poses along with frame dimensions

Sources: [src/models/dwpose/preprocess.py:74-90]()

#### get_video_pose_with_refimg

This function extracts poses from a video and aligns them with a reference image pose:

```mermaid
graph TD
    A["Reference Image"] --> B["DWposeDetector"]
    B --> C["Reference Pose"]
    D["Input Video"] --> E["Video Frame Extraction"]
    E --> F["DWposeDetector (per frame)"]
    F --> G["Video Frame Poses"]
    C --> H["Extract Reference Keypoints"]
    G --> I["Extract Video Keypoints"]
    H --> J["Compute Linear Transformation"]
    I --> J
    J --> K["Apply Transformation to Video Poses"]
    K --> L["Draw Poses (draw_pose)"]
    L --> M["Aligned Pose Sequence"]
```

The process involves:
1. Extracting pose from the reference image
2. Identifying key reference points
3. Extracting poses from video frames
4. Computing a linear transformation (scaling and translation) using `np.polyfit`
5. Applying the transformation to align video poses with the reference pose
6. Visualizing the aligned poses

This alignment ensures consistency between the reference image and generated animations.

Sources: [src/models/dwpose/preprocess.py:9-58]()

## Pose Visualization

The system provides comprehensive visualization for detected poses through the `draw_pose` function:

```mermaid
graph TD
    A["Pose Data"] --> B["Extract Components"]
    B --> C["Create Canvas"]
    C --> D["draw_bodypose"]
    D --> E["draw_handpose"]
    E --> F["draw_facepose"]
    F --> G["Convert to RGB & Resize"]
    G --> H["Return Visualization"]
```

The visualization process:
1. Creates an empty canvas
2. Draws body pose using `draw_bodypose`
   - Visualizes limbs as lines with colors based on a predefined sequence
   - Draws joint points as circles
3. Draws hand pose using `draw_handpose`
   - Visualizes hand connections with colors based on edge index
   - Draws hand keypoints as small circles
4. Draws face pose using `draw_facepose`
   - Visualizes facial landmarks as dots
5. Converts the canvas to RGB format and resizes it to match the original dimensions

The visualization uses confidence scores to adjust the visibility of the drawn elements.

Sources: [src/models/dwpose/util.py:137-169]()

## Integration with EchoMimicV2

The pose detection and processing system integrates with the broader EchoMimicV2 pipeline:

```mermaid
graph TD
    A["Reference Image"] --> B["DWposeDetector"]
    B --> C["Reference Pose"]
    D["Input Video"] --> E["get_video_pose_with_refimg"]
    E --> F["Aligned Pose Sequence"]
    F --> G["EchoMimicV2Pipeline"]
    C --> G
    H["Audio Data"] --> G
    G --> I["Generated Animation"]
```

This integration ensures that:
1. Poses are extracted from reference images and input videos
2. Pose sequences are aligned with the reference image
3. The aligned poses provide spatial conditioning for the animation generation
4. The animation pipeline uses this information to create movements synchronized with audio

## Usage

An example of using the pose detection system:

```python
# Initialize the detector
detector = DWposeDetector(
    model_det="path_to_yolox_l.onnx",
    model_pose="path_to_dw-ll_ucoco_384.onnx",
    device="cuda"
)

# Detect pose in a single image
image = cv2.imread("image.jpg")
pose_data = detector(image)

# Visualize pose
height, width, _ = image.shape
pose_img = draw_pose(pose_data, height, width)

# Process poses from a video with reference image alignment
aligned_poses = get_video_pose_with_refimg(
    video_path="video.mp4",
    ref_image=reference_image,
    sample_stride=1
)
```

Sources: [src/models/dwpose/dwpose_detector.py:64-67](), [src/models/dwpose/preprocess.py:9-24]()

---

# Page: ONNX Models Integration

# ONNX Models Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/models/dwpose/onnxdet.py
- src/models/dwpose/onnxpose.py

</details>



This document details how ONNX (Open Neural Network Exchange) models are integrated into the EchoMimicV2 system for efficient inference in pose detection and processing. The page focuses on the implementation of ONNX runtime models for human detection and pose estimation, which are critical components in the animation generation pipeline.

For information about the broader pose detection system, see [Pose Detection and Processing](#3.3).

## 1. ONNX Runtime Overview

EchoMimicV2 leverages ONNX Runtime for accelerated inference of deep learning models in the pose detection pipeline. ONNX provides a standardized format for representing deep learning models that enables interoperability between different frameworks and optimization for inference.

In the context of EchoMimicV2, ONNX models are used for:
1. Human detection - Identifying human subjects in input images
2. Pose estimation - Extracting keypoint coordinates for detected humans

This integration enables efficient processing on various hardware configurations without framework-specific dependencies.

## 2. ONNX Models Architecture

The ONNX integration in EchoMimicV2 follows a two-stage pipeline for pose detection:

```mermaid
flowchart TD
    subgraph "ONNX Detection and Pose Estimation Pipeline"
        A["Input Image"] --> B["Human Detection"]
        B --> C["Bounding Box Extraction"]
        C --> D["Pose Estimation"]
        D --> E["Keypoints & Scores"]
        
        subgraph "Detection Model (ONNX)"
            B --> B1["Preprocess"]
            B1 --> B2["ONNX Inference"]
            B2 --> B3["Postprocess & NMS"]
            B3 --> C
        end
        
        subgraph "Pose Model (ONNX)"
            D --> D1["Preprocess"]
            D1 --> D2["ONNX Inference"]
            D2 --> D3["Postprocess & SimCC Decode"]
            D3 --> E
        end
    end
    
    E --> F["Animation Pipeline"]
```

This architecture separates the detection and pose estimation tasks into discrete models, optimizing each for its specific function. The models work sequentially, with the detection model identifying human subjects and the pose model extracting precise keypoint locations.

Sources: [src/models/dwpose/onnxdet.py](), [src/models/dwpose/onnxpose.py]()

## 3. Detection Model Integration

The detection model identifies human subjects in input images and generates bounding boxes.

### 3.1 Model Input/Output Specification

The detection model accepts preprocessed images and outputs predictions that are processed to extract bounding boxes:

```mermaid
sequenceDiagram
    participant I as "Input Image"
    participant P as "Preprocess"
    participant M as "ONNX Detection Session"
    participant PP as "Postprocess"
    participant O as "Output Bounding Boxes"
    
    I->>P: Raw image
    Note over P: Resize & normalize to 640x640
    P->>M: Preprocessed image tensor
    M->>PP: Raw predictions
    Note over PP: Apply NMS & filtering
    PP->>O: Human bounding boxes
```

### 3.2 Implementation Details

The detection pipeline is implemented in the `inference_detector` function which orchestrates the entire process:

```
1. Preprocess input image
2. Run ONNX inference
3. Post-process outputs
4. Apply NMS and filtering
```

The model uses YOLOv8-like architecture, with the following key components:

| Component | Description |
|-----------|-------------|
| Preprocessing | Resizes image, maintains aspect ratio with padding ([onnxdet.py:98-114]()), input size (640,640) |
| Inference | Runs model using ONNXRuntime session ([onnxdet.py:122-123]()) |
| Post-processing | Converts model outputs to bounding box format ([onnxdet.py:124-134]()) |
| NMS | Filters overlapping detections ([onnxdet.py:5-41](), [onnxdet.py:43-74]()) |
| Filtering | Selects human detections with confidence > 0.3 ([onnxdet.py:135-143]()) |

Sources: [src/models/dwpose/onnxdet.py:98-145]()

## 4. Pose Estimation Model Integration

After detecting human subjects, the pose estimation model extracts keypoint coordinates for each detected person.

### 4.1 Model Input/Output Specification

The pose model processes cropped human regions and outputs keypoint coordinates:

```mermaid
sequenceDiagram
    participant BB as "Bounding Boxes"
    participant I as "Input Image"
    participant P as "Preprocess"
    participant M as "ONNX Pose Session"
    participant PP as "Postprocess"
    participant K as "Keypoints & Scores"
    
    BB->>P: Regions of interest
    I->>P: Full image
    Note over P: Affine transform & normalize
    P->>M: Multiple processed image regions
    M->>PP: SimCC x/y representations
    Note over PP: Decode coordinates & rescale
    PP->>K: Body keypoint coordinates
```

### 4.2 Implementation Details

The pose estimation pipeline is implemented in the `inference_pose` function:

```
1. Preprocess image regions based on detection bounding boxes
2. Run ONNX inference on each region
3. Decode SimCC representations to keypoint coordinates
4. Transform coordinates back to original image space
```

The model uses RTMPose-like architecture with the following key components:

| Component | Description |
|-----------|-------------|
| Preprocessing | Performs affine transformation on detected regions ([onnxpose.py:7-49]()), with input size typically (192,256) |
| Inference | Processes each region through ONNX Runtime ([onnxpose.py:52-77]()) |
| SimCC Decoding | Converts model outputs to keypoint coordinates using Simple Coordinate Classification ([onnxpose.py:333-350]()) |
| Coordinate Transformation | Maps keypoints back to original image coordinates ([onnxpose.py:80-112]()) |

Sources: [src/models/dwpose/onnxpose.py:353-375]()

## 5. Implementation Details

### 5.1 SimCC Decoding

The pose estimation model uses SimCC (Simple Coordinate Classification) for keypoint localization:

```mermaid
flowchart TD
    A["SimCC Outputs"] --> B["X-axis distribution"]
    A --> C["Y-axis distribution"]
    B --> D["Find maximum response locations"]
    C --> D
    D --> E["Apply split ratio scaling"]
    E --> F["Final keypoint coordinates"]
```

SimCC decoding produces both keypoint coordinates and confidence scores by finding the maximum response in the x and y distributions separately. The split ratio parameter (default: 2.0) is used to scale the coordinate predictions to the correct range.

Sources: [src/models/dwpose/onnxpose.py:288-350]()

### 5.2 Coordinate Transformations

Several coordinate transformations are used in the pose estimation pipeline:

1. **Bounding Box to Center/Scale**: Converts detection boxes to center point and scale format ([onnxpose.py:115-146]())
2. **Affine Transformation**: Warps image regions to standardized input size ([onnxpose.py:255-285]())
3. **Inverse Mapping**: Projects keypoints from model space back to original image coordinates ([onnxpose.py:80-112]())

These transformations ensure consistent model inputs and properly positioned outputs.

Sources: [src/models/dwpose/onnxpose.py:115-285]()

## 6. Integration with Main Pipeline

The ONNX models are integrated with the DWposeDetector class and used within the broader EchoMimicV2 animation pipeline:

```mermaid
flowchart TD
    subgraph "Animation Pipeline"
        A["Input Image/Video"] --> B["DWposeDetector"]
        B --> C["Pose Features"]
        D["Audio Features"] --> E["EchoMimicV2Pipeline"]
        C --> E
        F["Reference Image"] --> E
        E --> G["Generated Animation"]
    end
    
    subgraph "DWposeDetector"
        B --> H["ONNX Detection Model"]
        H --> I["ONNX Pose Model"]
        I --> J["Keypoint Format Conversion"]
        J --> C
    end
```

The ONNX-powered pose detection serves as a crucial input to the animation generation process, providing the spatial configuration of the human body which the audio features will animate.

Sources: [src/models/dwpose/onnxdet.py](), [src/models/dwpose/onnxpose.py]()

## 7. Performance Considerations

ONNX model integration provides several performance benefits:

1. **Framework Independence**: Models run consistently regardless of the original training framework
2. **Optimization**: ONNX Runtime applies various optimizations for efficient inference
3. **Hardware Acceleration**: Automatic utilization of available hardware accelerators

For best performance:
- Ensure the latest ONNX Runtime version is installed
- Process batches of images when possible rather than individual frames
- Consider quantization of ONNX models for further acceleration

The two-stage design also allows optimizing each model independently based on its specific requirements.

Sources: [src/models/dwpose/onnxdet.py](), [src/models/dwpose/onnxpose.py]()

---

# Page: Audio Processing

# Audio Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- configs/prompts/infer_acc.yaml
- src/pipelines/pipeline_echomimicv2_acc.py

</details>



This document details the audio processing component of the EchoMimicV2 system, which plays a crucial role in generating realistic, audio-synchronized human animations. The audio processing system extracts meaningful features from input audio that serve as conditioning signals for the animation pipeline.

## Overview

The audio processing component transforms raw audio input into feature representations that drive the motion and expressiveness of the generated animations. This component ensures that the animation's movements are synchronized with speech patterns, emphasizing important audio moments with appropriate gestures and expressions.

```mermaid
flowchart TB
    subgraph "Audio Processing Pipeline"
        AudioInput["Audio Input (.wav)"]
        WhisperModel["Whisper Model"]
        AudioFeatExtraction["audio2feat()"]
        AudioChunking["feature2chunks()"]
        SyncedFeatures["Synchronized Audio Features"]
        
        AudioInput --> AudioFeatExtraction
        AudioFeatExtraction --> AudioChunking
        WhisperModel --> AudioFeatExtraction
        AudioChunking --> SyncedFeatures
    end
    
    subgraph "Animation Pipeline"
        SyncedFeatures --> DenoiseUNet["Denoising UNet"]
        PoseEncoder["Pose Encoder"] --> DenoiseUNet
        ReferenceImage["Reference Image"] --> VAE["VAE Encoder"]
        VAE --> RefUNet["Reference UNet"]
        RefUNet --> AttentionControl["Attention Control"]
        AttentionControl --> DenoiseUNet
        DenoiseUNet --> GeneratedFrames["Generated Animation Frames"]
    end
    
    classDef system fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class "Audio Processing Pipeline" system;
    class "Animation Pipeline" system;
```

Sources: [src/pipelines/pipeline_echomimicv2_acc.py:360-364]()

## Audio Feature Extraction

EchoMimicV2 uses the Whisper model for extracting audio features. Whisper is a robust speech recognition model that can extract meaningful representations from speech in multiple languages, including English and Chinese.

### Whisper Model Integration

The system uses a pre-trained Whisper model (typically the "tiny" variant) to extract features from the input audio. The model processes the entire audio file to create a feature array that captures the acoustic patterns and linguistic content.

```mermaid
sequenceDiagram
    participant Audio as "Audio File"
    participant Guider as "audio_guider"
    participant Whisper as "Whisper Model"
    participant Pipeline as "EchoMimicV2Pipeline"
    participant UNet as "Denoising UNet"
    
    Audio->>Guider: Load audio
    Guider->>Whisper: Process audio
    Whisper->>Guider: Return feature representation
    Guider->>Guider: audio2feat()
    Guider->>Guider: feature2chunks(fps=25)
    Guider->>Pipeline: audio_fea_final
    Pipeline->>UNet: Condition generation with audio features
```

Sources: [src/pipelines/pipeline_echomimicv2_acc.py:360-364](), [configs/prompts/infer_acc.yaml:13-14]()

### Feature Processing and Chunking

After extracting the features with Whisper, the system processes them as follows:

1. The `audio2feat()` method transforms the raw audio into a feature array
2. The `feature2chunks()` method divides this array into frame-aligned chunks based on the target FPS
3. The chunked features are converted to tensor format and prepared for integration with the diffusion model

This process ensures that audio features are properly aligned with the animation frames, allowing for precise synchronization between speech and motion.

## Audio-Animation Integration

### Audio Conditioning in the Diffusion Process

During the diffusion process, audio features are used as conditioning signals alongside pose information:

1. For each diffusion timestep, relevant audio features are selected based on the current context frames
2. These features are fed into the denoising UNet model as conditional inputs
3. The model uses these features to guide the generation of animation frames that match the audio's timing and characteristics

```mermaid
flowchart TD
    subgraph "Audio Processing and Integration"
        AudioInput["Audio Input"] --> AudioGuider["audio_guider"]
        AudioGuider --> |"audio2feat()"| WhisperFeatures["Whisper Features"]
        WhisperFeatures --> |"feature2chunks(fps)"| AudioChunks["Audio Feature Chunks"]
        AudioChunks --> AudioTensor["audio_fea_final Tensor"]
    end
    
    subgraph "Diffusion Process"
        InitLatents["Initial Latents"]
        Timesteps["Diffusion Timesteps"]
        ContextFrames["Context Frames Selection"]
        AudioTensor --> |"Select per context"| AudioContext["Audio Features for Context"]
        PoseEncoder["pose_encoder_tensor"] --> |"Select per context"| PoseContext["Pose Features for Context"]
        
        InitLatents --> DenoiseStep["Denoising Step"]
        Timesteps --> DenoiseStep
        ContextFrames --> DenoiseStep
        AudioContext --> DenoiseStep
        PoseContext --> DenoiseStep
        
        DenoiseStep --> UpdatedLatents["Updated Latents"]
        UpdatedLatents --> |"Next timestep"| DenoiseStep
        UpdatedLatents --> |"Final timestep"| FinalLatents["Final Latents"]
        FinalLatents --> |"VAE Decoding"| VideoFrames["Animation Frames"]
    end
    
    classDef process fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class "Audio Processing and Integration" process;
    class "Diffusion Process" process;
```

Sources: [src/pipelines/pipeline_echomimicv2_acc.py:460-464](), [src/pipelines/pipeline_echomimicv2_acc.py:472-479]()

### Audio-Frame Synchronization

EchoMimicV2 handles audio-frame synchronization through several mechanisms:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `fps` | Frames per second of the output video | 25 |
| `audio_sample_rate` | Sample rate of the input audio | 16000 |
| `audio_margin` | Margin time in seconds for audio processing | 2 |
| `video_length` | Number of frames to generate (limited by audio length) | - |

The system ensures synchronization by:
- Converting audio features to match the target frame rate using `feature2chunks(fps=fps)`
- Limiting the video length to match the available audio frames: `video_length = min(video_length, audio_frame_num)`
- Using a context scheduler to sample appropriate audio features during the diffusion process

Sources: [src/pipelines/pipeline_echomimicv2_acc.py:327-328](), [src/pipelines/pipeline_echomimicv2_acc.py:366]()

## Technical Implementation Details

### Audio Feature Tensor Format

The audio features extracted from Whisper are structured as follows:

1. The raw features from `audio2feat()` are a numpy array containing temporal encodings of speech
2. These features are chunked into frame-aligned segments with `feature2chunks()`
3. The final tensor format is: `[batch_size, frames, feature_dimensions]`
4. This tensor is used directly as conditioning for the diffusion model

### Audio Feature Integration in the Denoising Process

During the denoising process, audio features are processed alongside pose data:

```python
# For each context batch:
audio_latents_cond = torch.cat([audio_fea_final[:, c] for c in new_context]).to(device)
audio_latents = torch.cat([torch.zeros_like(audio_latents_cond), audio_latents_cond], 0)

# Feed into the denoising UNet
pred = self.denoising_unet(
    latent_model_input,
    t,
    encoder_hidden_states=None,
    audio_cond_fea=audio_latents if do_classifier_free_guidance else audio_latents_cond,
    face_musk_fea=pose_latents if do_classifier_free_guidance else pose_latents_cond,
    return_dict=False,
)[0]
```

The UNet model uses these audio features as conditioning input through a cross-attention mechanism, allowing the model to generate frames that respond to the audio patterns.

Sources: [src/pipelines/pipeline_echomimicv2_acc.py:461-478]()

## Supported Audio Formats and Languages

EchoMimicV2 supports:
- Common audio formats like WAV files
- Multiple languages including English and Chinese
- Various speech patterns and voice types

The Whisper model's language understanding capabilities allow the system to extract meaningful features even from different languages and speaking styles, making the animation system versatile across cultural contexts.

Sources: [README.md:102-136]()

## Audio Processing Configuration

The audio processing component requires several configuration parameters that can be set in the configuration files:

| Configuration | Description | Example Path |
|---------------|-------------|-------------|
| `audio_model_path` | Path to the Whisper model | "./pretrained_weights/audio_processor/tiny.pt" |
| `audio_mapper_path` | Path to the audio feature mapper (if used) | "./pretrained_weights/audio_mapper-50000.pth" |
| `auido_guider_path` | Path to additional audio guiding models | "./pretrained_weights/wav2vec2-base-960h" |

Sources: [configs/prompts/infer_acc.yaml:10-14]()

## Pipeline Integration

The audio processing component is fully integrated into the EchoMimicV2Pipeline class, making it a core part of the animation generation process. This tight integration allows for efficient coupling between audio features and animation frames, resulting in natural-looking animations that respond appropriately to speech patterns.

```mermaid
classDiagram
    class EchoMimicV2Pipeline {
        +vae
        +reference_unet
        +denoising_unet
        +audio_guider
        +pose_encoder
        +scheduler
        +__call__(ref_image, audio_path, poses_tensor, ...)
        -decode_latents(latents)
        -prepare_latents(...)
    }
    
    class AudioGuider {
        +audio2feat(audio_path)
        +feature2chunks(feature_array, fps)
    }
    
    class DenosingUNet {
        +forward(latent_model_input, t, encoder_hidden_states, audio_cond_fea, face_musk_fea, ...)
    }
    
    EchoMimicV2Pipeline --> AudioGuider: uses
    EchoMimicV2Pipeline --> DenosingUNet: feeds audio features to
```

Sources: [src/pipelines/pipeline_echomimicv2_acc.py:34-69]()

For more information about how the EchoMimicV2 pipeline orchestrates the entire generation process, see [Pipeline Components](#3.1).

---

# Page: Usage Guide

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- configs/prompts/infer_acc.yaml

</details>



This guide provides detailed instructions on how to use EchoMimicV2 for generating audio-driven semi-body human animations. It covers the various inference methods available in the system, including standard inference, accelerated inference, and the Gradio web interface. For installation instructions, please refer to [Installation and Setup](#2).

## Overview of Usage Process

EchoMimicV2 generates animated videos by combining three key inputs:
1. A reference image (the person to be animated)
2. An audio file (speech that drives the animation)
3. Pose data (to guide the motion)

The system processes these inputs through a specialized pipeline to produce a realistic animation of the person speaking and moving according to the audio.

```mermaid
flowchart LR
    subgraph "Inputs"
        A["Reference Image"] 
        B["Audio File"]
        C["Pose Data"]
    end
    
    subgraph "EchoMimicV2"
        D["Processing Pipeline"]
    end
    
    subgraph "Output"
        E["Animated Video"]
    end
    
    A --> D
    B --> D
    C --> D
    D --> E
```

Sources: [README.md:212-221]()

## Input Requirements

### Reference Images
Reference images should be high-quality portraits of a person from approximately waist or chest up, ideally with a neutral background. The system works best with clear, front-facing images.

### Audio Files
EchoMimicV2 supports various audio formats (WAV, MP3, etc.). The system has been trained on both English and Mandarin Chinese audio, but may work with other languages as well.

### Pose Data
Pose data can be provided as a sequence of pose keypoints extracted from an existing video. This guides the motion of the animated character.

## Inference Methods

EchoMimicV2 offers three main methods for generating animations:

| Method | Script | Speed | Memory Usage | Interface |
|--------|--------|-------|--------------|-----------|
| Standard Inference | infer.py | Normal | Standard | Command-line |
| Accelerated Inference | infer_acc.py | ~9x faster | Standard | Command-line |
| Gradio UI | app.py | Normal | Standard | Web browser |

Sources: [README.md:213-225]()

### Configuration Files

All inference methods use configuration files to specify model paths and test cases. These are YAML files located in the `configs/` directory.

```mermaid
graph TD
    subgraph "Configuration Files"
        A["configs/prompts/infer.yaml"]
        B["configs/prompts/infer_acc.yaml"]
        C["configs/inference/inference_v2.yaml"]
    end
    
    subgraph "Inference Scripts"
        D["infer.py"]
        E["infer_acc.py"]
        F["app.py"]
    end
    
    A --> D
    B --> E
    C --> D
    C --> E
    A -.-> F
    B -.-> F
```

Sources: [configs/prompts/infer_acc.yaml:1-14]()

## Using Standard Inference

The standard inference pipeline provides the basic functionality of EchoMimicV2 and is suitable for most use cases.

### Command

```bash
python infer.py --config='./configs/prompts/infer.yaml'
```

### Configuration

The configuration file (`infer.yaml`) specifies:
- Paths to pretrained models
- Input test cases (reference images, audio files, and pose data)
- Inference parameters

For more details on standard inference configuration, see [Standard Inference](#4.1).

Sources: [README.md:220-221]()

## Using Accelerated Inference

The accelerated inference pipeline provides significantly faster generation (approximately 9x speed improvement) compared to the standard pipeline.

### Command

```bash
python infer_acc.py --config='./configs/prompts/infer_acc.yaml'
```

### Configuration

The accelerated inference configuration file (`infer_acc.yaml`) includes:
- Paths to optimized models
- Weight data type (fp16 for faster computation)
- Test cases for generation

For detailed information on accelerated inference, see [Accelerated Inference](#4.2).

Sources: [README.md:223-225](), [configs/prompts/infer_acc.yaml:1-42]()

## Using the Gradio UI

The Gradio web interface provides a user-friendly way to interact with EchoMimicV2 without needing to edit configuration files.

### Command

```bash
python app.py
```

This will start a local web server, and the UI can be accessed through a web browser.

### Interface Components

The Gradio UI allows users to:
- Upload a reference image
- Upload an audio file
- Select or upload pose data
- Configure generation parameters
- Generate and preview the animation

For more information on using the Gradio UI, see [Gradio UI](#4.3).

Sources: [README.md:216-217]()

## Test Case Configuration

Test cases are specified in the configuration files and consist of a reference image path paired with audio and pose data:

```mermaid
graph TD
    subgraph "Test Case Structure"
        A["Reference Image Path"] --> B["Audio File Path"]
        A --> C["Pose Data Directory"]
    end
```

Example from configuration file:

```yaml
test_cases:
  "./assets/halfbody_demo/refimag/natural_bk_openhand/0014.png":
    - "./assets/halfbody_demo/audio/chinese/echomimicv2_woman.wav"
    - "./assets/halfbody_demo/pose/01/"
```

Sources: [configs/prompts/infer_acc.yaml:17-42]()

## Inference Pipeline Flow

The following diagram illustrates the flow of data through the inference pipeline:

```mermaid
sequenceDiagram
    participant User
    participant InferScript as "Inference Script"
    participant Pipeline as "EchoMimicV2Pipeline"
    participant OutputGen as "Output Generator"
    
    User->>InferScript: Run with config
    InferScript->>Pipeline: Process reference image
    InferScript->>Pipeline: Process audio file
    InferScript->>Pipeline: Process pose data
    
    Pipeline->>Pipeline: Initialize pipeline components
    
    loop For each test case
        Pipeline->>Pipeline: Generate animation frames
        Pipeline->>OutputGen: Create video
        OutputGen->>OutputGen: Add audio to video
        OutputGen->>User: Return final animation
    end
```

Sources: [README.md:218-225]()

## Example Workflow

A typical workflow for using EchoMimicV2 involves:

1. **Prepare Inputs**:
   - Select or create a reference image of the person to animate
   - Prepare an audio file with the desired speech
   - Select or extract pose data to guide the motion

2. **Choose Inference Method**:
   - Use standard inference for high-quality output
   - Use accelerated inference for faster generation
   - Use the Gradio UI for interactive experimentation

3. **Configure and Run**:
   - Edit the appropriate configuration file or use the UI
   - Run the selected inference script
   - Wait for generation to complete

4. **Review Output**:
   - The final animation will be saved as a video file with the original audio

For more detailed information on specific aspects of using EchoMimicV2, please refer to the following pages:
- [Standard Inference](#4.1) - Detailed guide on using the standard inference pipeline
- [Accelerated Inference](#4.2) - Information on the faster inference options
- [Gradio UI](#4.3) - Guide to using the web interface
- [Data Preparation](#5) - Detailed instructions on preparing input data

---

# Page: Standard Inference

# Standard Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- configs/prompts/infer_acc.yaml

</details>



## Introduction

Standard Inference in EchoMimicV2 refers to the process of generating audio-driven semi-body human animations using the main inference pipeline implemented in `infer.py`. This document explains how to configure and run standard inference, detailing the underlying pipeline that processes reference images, audio files, and pose data to create animated videos.

For faster generation with potential quality trade-offs, see [Accelerated Inference](#4.2).

## Prerequisites

Before running standard inference, ensure:
- EchoMimicV2 is properly installed (as detailed in [Installation and Setup](#2))
- Required pretrained weights are downloaded
- Input files (reference images, audio, pose data) are prepared (as detailed in [Data Preparation](#5))

## Configuration

Standard inference uses a YAML configuration file to specify model paths and test cases. The configuration file structure follows this pattern:

```yaml
pretrained_base_model_path: "./pretrained_weights/sd-image-variations-diffusers"
pretrained_vae_path: "./pretrained_weights/sd-vae-ft-mse"

denoising_unet_path: './pretrained_weights/denoising_unet.pth'
reference_unet_path: "./pretrained_weights/reference_unet.pth"
pose_encoder_path: "./pretrained_weights/pose_encoder.pth"
motion_module_path: './pretrained_weights/motion_module.pth'

audio_model_path: "./pretrained_weights/audio_processor/tiny.pt"
inference_config: "./configs/inference/inference_v2.yaml"
weight_dtype: 'fp16'

test_cases:
  "./path/to/reference/image.png":
    - "./path/to/audio/file.wav"
    - "./path/to/pose/directory/"
```

Key configuration elements:
- **Model paths**: Locations of all required pretrained weights
- **Test cases**: Mapping of reference images to corresponding audio files and pose directories
- **Inference settings**: Additional parameters like weight data type

Sources: [README.md:218-221](). The exact configuration file isn't provided but we can infer its structure from the repository.

## Running Inference

To run standard inference:

```bash
python infer.py --config='./configs/prompts/infer.yaml'
```

This command loads the specified configuration, processes each test case, and generates animated videos saved to the output directory.

Sources: [README.md:218-221]()

## Standard Inference Pipeline

### Configuration and Model Architecture

The following diagram illustrates the structure of the configuration file and how it maps to the models used in the standard inference pipeline:

```mermaid
graph TD
    A["infer.py ConfigLoader"] --> B["Model Paths"]
    A --> C["Test Cases"]
    A --> D["Inference Settings"]
    
    B --> E["VAE Model"]
    B --> F["Reference UNet"]
    B --> G["Denoising UNet"]
    B --> H["Motion Module"]
    B --> I["Pose Encoder"]
    B --> J["Audio Processor"]
    
    C --> K["Reference Image Path"]
    C --> L["Audio File Path"]
    C --> M["Pose Directory Path"]
    
    D --> N["Weight Dtype"]
    D --> O["Inference Config"]
```

Sources: [README.md:191-212]()

### Inference Process Flow

The following sequence diagram shows the flow of operations during standard inference:

```mermaid
sequenceDiagram
    participant User
    participant Infer as "infer.py"
    participant Config as "ConfigLoader"
    participant Pipeline as "EchoMimicV2Pipeline"
    participant VAE as "VAEModel"
    participant RefUNet as "ReferenceUNetModel"
    participant DenoiseUNet as "DenoisingUNetModel"
    participant Audio as "WhisperModel"
    participant Pose as "PoseEncoderModel"
    
    User->>Infer: "Run with config path"
    Infer->>Config: "Load configuration"
    Infer->>VAE: "Load VAE model"
    Infer->>RefUNet: "Load Reference UNet"
    Infer->>DenoiseUNet: "Load Denoising UNet"
    Infer->>Audio: "Load Audio Processor"
    Infer->>Pose: "Load Pose Encoder"
    Infer->>Pipeline: "Initialize pipeline"
    
    loop "For each test case"
        Infer->>Pipeline: "Process reference image"
        Pipeline->>VAE: "Encode reference image"
        VAE-->>Pipeline: "Return latent"
        Pipeline->>RefUNet: "Process reference latent"
        RefUNet-->>Pipeline: "Return features"
        
        Infer->>Pipeline: "Process audio file"
        Pipeline->>Audio: "Extract audio features"
        Audio-->>Pipeline: "Return features"
        
        Infer->>Pipeline: "Process pose data"
        Pipeline->>Pose: "Encode pose data"
        Pose-->>Pipeline: "Return features"
        
        Pipeline->>DenoiseUNet: "Run diffusion process"
        DenoiseUNet-->>Pipeline: "Return generated latents"
        
        Pipeline->>VAE: "Decode generated latents"
        VAE-->>Pipeline: "Return frames"
        
        Pipeline->>Infer: "Return generated frames"
        Infer->>User: "Save video with audio"
    end
```

Sources: [README.md:218-221]()

### Data Processing Flow

The following diagram shows how data flows through the standard inference pipeline:

```mermaid
graph TD
    A["Reference Image"] --> D["Image Processor"]
    B["Audio File"] --> E["Audio Processor"]
    C["Pose Directory"] --> F["Pose Processor"]
    
    D --> G["VAE.encode"]
    E --> H["Whisper.extract_features"]
    F --> I["PoseEncoder.encode"]
    
    G --> J["EchoMimicV2Pipeline"]
    H --> J
    I --> J
    
    J --> K["Diffusion Process"]
    K --> L["VAE.decode"]
    L --> M["Generated Animation"]
```

Sources: [README.md:191-212](), [README.md:218-221]()

## Pipeline Components

### Model Loading
The standard inference process begins by loading these key models:

- **VAE**: Encodes reference images into latent space and decodes generated latents back into pixel space
- **Reference UNet**: Processes the reference image to extract style and appearance features
- **Denoising UNet**: Performs the diffusion process guided by multiple conditioning signals
- **Motion Module**: Enhances the UNet to handle temporal information across frames
- **Pose Encoder**: Processes pose keypoints data to guide the animation's movements
- **Audio Processor (Whisper model)**: Extracts audio features that drive the animation

Sources: [README.md:191-212]()

### Input Processing
For each test case in the configuration:

1. **Reference Image Processing**:
   - The reference image is loaded, preprocessed, and encoded into latent space using the VAE
   - The Reference UNet processes this latent to extract style information

2. **Audio Processing**:
   - The audio file is loaded and processed using the Whisper model
   - Features are extracted and chunked to correspond with video frames

3. **Pose Processing**:
   - Pose data is loaded from the specified directory
   - The Pose Encoder transforms this data into features that guide the animation's movement

### Diffusion Process
The core generation process follows these steps:

1. Initialize latent noise
2. Iteratively denoise the latents using the Denoising UNet, guided by:
   - Reference image style features (via cross-attention mechanisms)
   - Audio features that synchronize the animation with speech
   - Pose features that determine body movement

### Video Generation
Finally:

1. The generated latent frames are decoded by the VAE
2. Frames are post-processed for quality enhancement
3. The final video is saved with the original audio

## Performance Considerations

The standard inference process typically takes approximately 7 minutes to generate 120 frames on an A100 GPU. This represents the baseline performance of EchoMimicV2.

Sources: [README.md:36-37]()

## Comparison with Accelerated Inference

| Feature | Standard Inference | Accelerated Inference |
|---------|-------------------|----------------------|
| Entry Point | `infer.py` | `infer_acc.py` |
| Configuration | `infer.yaml` | `infer_acc.yaml` |
| Models | Standard models | Optimized models (`denoising_unet_acc.pth`, `motion_module_acc.pth`) |
| Generation Time (120 frames) | ~7 minutes (A100) | ~50 seconds (A100) |
| Speed Improvement | Baseline | ~9x faster |
| Command | `python infer.py --config='./configs/prompts/infer.yaml'` | `python infer_acc.py --config='./configs/prompts/infer_acc.yaml'` |

Sources: [README.md:36-37](), [configs/prompts/infer_acc.yaml:5-8]()

For applications requiring faster generation, see [Accelerated Inference](#4.2) which trades some quality for significantly improved performance.

---

# Page: Accelerated Inference

# Accelerated Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- configs/prompts/infer_acc.yaml
- infer_acc.py
- src/pipelines/pipeline_echomimicv2_acc.py

</details>



The Accelerated Inference module in EchoMimicV2 provides significant performance improvements for generating audio-driven human animations. This page explains how to use the accelerated pipeline, which can improve inference speed by approximately 9x (from ~7 minutes to ~50 seconds for 120 frames on an A100 GPU) compared to the standard inference approach covered in [Standard Inference](#4.1).

## Overview

The acceleration is achieved through several optimizations in the diffusion pipeline, including context-based frame processing, specialized model architectures, and optimized diffusion scheduling. The accelerated pipeline maintains visual quality while drastically reducing inference time.

```mermaid
flowchart TD
    subgraph "Accelerated Inference Pipeline"
        A["infer_acc.py"] --> B["EchoMimicV2Pipeline"]
        B --> C["Context Frame Processing"]
        B --> D["Optimized Diffusion Steps"]
        B --> E["Latent Space Optimizations"]
        C --> F["Final Animation"]
        D --> F
        E --> F
    end

    subgraph "Model Components"
        G["denoising_unet_acc.pth"] --> B
        H["motion_module_acc.pth"] --> B
        I["reference_unet.pth"] --> B
        J["pose_encoder.pth"] --> B
        K["VAE"] --> B
        L["Audio Processor"] --> B
    end

    subgraph "Inputs"
        M["Reference Image"] --> A
        N["Audio File"] --> A
        O["Pose Data"] --> A
        P["Configuration (infer_acc.yaml)"] --> A
    end
```

Sources: [infer_acc.py:1-248](), [src/pipelines/pipeline_echomimicv2_acc.py:1-522](), [configs/prompts/infer_acc.yaml:1-42]()

## Usage

To use the accelerated inference pipeline, you need to:

1. Ensure you have downloaded the accelerated model weights
2. Prepare your reference image, audio file, and pose data
3. Run the accelerated inference script with the appropriate configuration

### Running Accelerated Inference

```bash
python infer_acc.py --config='./configs/prompts/infer_acc.yaml'
```

You can also customize various parameters directly through command line arguments:

```bash
python infer_acc.py --config='./configs/prompts/infer_acc.yaml' \
                    --steps 6 \
                    --context_frames 12 \
                    --context_overlap 3 \
                    --W 768 --H 768 \
                    --cfg 1.0
```

Sources: [infer_acc.py:38-66](), [README.md:223-226]()

### Key Parameters

| Parameter | Description | Default | Recommendation |
|-----------|-------------|---------|---------------|
| `steps` | Number of diffusion steps | 6 | Lower values are faster, but may affect quality |
| `context_frames` | Number of frames to process together | 12 | Larger values use more memory but may improve temporal coherence |
| `context_overlap` | Overlap between context windows | 3 | Higher values improve transitions between segments |
| `cfg` | Classifier-free guidance scale | 1.0 | Controls adherence to conditioning |
| `W`, `H` | Width and height of output | 768, 768 | Lower resolution is faster |
| `L` | Maximum length of generated video | 240 | Adjust based on audio length |

Sources: [infer_acc.py:38-66](), [configs/prompts/infer_acc.yaml:1-42]()

## Accelerated Pipeline Architecture

The accelerated inference pipeline utilizes several optimization techniques to achieve its performance improvements:

```mermaid
sequenceDiagram
    participant User
    participant Script as "infer_acc.py"
    participant Pipeline as "EchoMimicV2Pipeline"
    participant Models as "Accelerated Models"
    participant Scheduler as "DDIMScheduler"

    User->>Script: Run with config
    Script->>Pipeline: Initialize pipeline
    Pipeline->>Models: Load optimized models
    Note over Models: denoising_unet_acc.pth<br>motion_module_acc.pth
    
    Script->>Pipeline: Process inputs
    Pipeline->>Pipeline: Encode reference image
    Pipeline->>Pipeline: Extract audio features
    Pipeline->>Pipeline: Encode pose data
    
    Pipeline->>Pipeline: Initialize latents with prepare_latents_smooth
    
    loop For each timestep
        Pipeline->>Pipeline: Select context frames
        Note over Pipeline: Context-based frame processing
        Pipeline->>Models: Predict noise
        Models->>Pipeline: Return prediction
        Pipeline->>Scheduler: Update latents
        Scheduler->>Pipeline: Return updated latents
    end
    
    Pipeline->>Pipeline: Decode latents to frames
    Pipeline->>Script: Return video frames
    Script->>User: Save final animation with audio
```

Sources: [src/pipelines/pipeline_echomimicv2_acc.py:302-521](), [infer_acc.py:69-244]()

## Acceleration Techniques

### 1. Context Window Processing

Rather than processing the entire video sequence at once, the accelerated pipeline processes frames in overlapping context windows. This significantly reduces memory requirements and allows for parallel processing.

```mermaid
graph TD
    subgraph "Context Window Processing"
        A["Full Video Sequence"] --> B["Context Window 1"]
        A --> C["Context Window 2"]
        A --> D["Context Window 3"]
        A --> E["..."]
        
        B --> F["Parallel Processing"]
        C --> F
        D --> F
        E --> F
        
        F --> G["Merge Results"]
        G --> H["Final Video"]
    end
```

The context window size is controlled by the `context_frames` parameter (default: 12) and the overlap between windows is set by `context_overlap` (default: 3).

Sources: [src/pipelines/pipeline_echomimicv2_acc.py:395-407](), [src/pipelines/pipeline_echomimicv2_acc.py:438-488]()

### 2. Optimized Latent Initialization

The accelerated pipeline uses a specialized method `prepare_latents_smooth` that creates more stable initial latents:

```mermaid
graph TD
    subgraph "Latent Initialization"
        A["Random Noise Generation"] --> B["Clamp Values<br>-1.5 to 1.5"]
        B --> C["Scale by Scheduler<br>Noise Sigma"]
        C --> D["Optimized Initial Latents"]
    end
```

The clamping of values helps create a more constrained initial noise distribution that converges faster during the diffusion process.

Sources: [src/pipelines/pipeline_echomimicv2_acc.py:213-253](), [src/pipelines/pipeline_echomimicv2_acc.py:369-379]()

### 3. Reduced Diffusion Steps

The accelerated pipeline uses significantly fewer diffusion steps (default: 6) compared to the standard pipeline, which typically uses 25-50 steps.

```mermaid
graph LR
    subgraph "Standard vs Accelerated Steps"
        A["Standard Pipeline<br>25-50 steps"] --> B["Each Step<br>Full Processing"]
        
        C["Accelerated Pipeline<br>6 steps"] --> D["Each Step<br>Optimized Processing"]
        
        B --> E["Standard Output"]
        D --> F["Accelerated Output"]
    end
```

Despite using fewer steps, the quality is maintained through specialized optimization techniques such as pseudo-velocity processing.

Sources: [configs/prompts/infer_acc.yaml:1-42](), [infer_acc.py:52](), [src/pipelines/pipeline_echomimicv2_acc.py:481-484]()

### 4. Pseudo-Velocity Processing

The accelerated pipeline implements custom step functions that use velocity-based predictions to improve convergence:

```mermaid
graph TD
    subgraph "Pseudo-Velocity Processing"
        A["Model Prediction"] --> B["origin_by_velocity_and_sample"]
        B --> C["Calculate X Prediction"]
        C --> D["psuedo_velocity_wrt_noisy_and_timestep"]
        D --> E["Optimized Noise Prediction"]
    end
```

This technique focuses on modeling the velocity in latent space rather than direct noise prediction, which allows for better results with fewer steps.

Sources: [src/pipelines/pipeline_echomimicv2_acc.py:481-484](), [src/pipelines/step_func:1-50]()

## Accelerated Model Files

The accelerated pipeline uses specialized model weights that are optimized for faster inference:

| Model File | Purpose | Standard Counterpart |
|------------|---------|----------------------|
| `denoising_unet_acc.pth` | Accelerated UNet for denoising | `denoising_unet.pth` |
| `motion_module_acc.pth` | Accelerated motion module | `motion_module.pth` |
| `reference_unet.pth` | Reference image processing (same as standard) | `reference_unet.pth` |
| `pose_encoder.pth` | Pose encoding (same as standard) | `pose_encoder.pth` |

These specialized models are structurally optimized for the reduced step inference process.

Sources: [configs/prompts/infer_acc.yaml:5-8](), [infer_acc.py:102-125]()

## Using the Accelerated Gradio UI

There's also a dedicated Gradio UI for the accelerated version of EchoMimicV2:

```bash
python app_acc.py
```

This provides a web interface to run accelerated inference with customizable parameters.

Sources: [README.md:36]()

## Performance Comparison

The accelerated inference pipeline achieves approximately 9x speedup compared to the standard inference pipeline:

| Pipeline | Time for 120 Frames (A100 GPU) | Quality |
|----------|-------------------------------|---------|
| Standard | ~7 minutes | Baseline |
| Accelerated | ~50 seconds | Comparable to standard |

This significant performance improvement makes EchoMimicV2 much more practical for generating longer animations or iterative testing.

Sources: [README.md:37]()

## Configuration

The accelerated inference pipeline uses a dedicated configuration file located at `configs/prompts/infer_acc.yaml`. This file specifies the paths to the accelerated model weights and other configuration parameters.

Key differences in the configuration compared to standard inference:

1. Uses the accelerated model weights (`denoising_unet_acc.pth` and `motion_module_acc.pth`)
2. Designed for lower step counts (typically 6 steps instead of 25+)
3. Optimized for context-based processing

Sources: [configs/prompts/infer_acc.yaml:1-42]()

## Best Practices

1. **Memory Management**: If you encounter CUDA out-of-memory errors, try:
   - Reducing the `context_frames` parameter
   - Decreasing the width and height
   - Processing shorter videos

2. **Quality Optimization**:
   - Increase `steps` for better quality (at the cost of speed)
   - Increase `context_overlap` for smoother transitions between segments
   - Adjust `cfg` to control the balance between audio-following and pose-following

3. **Speed Optimization**:
   - Decrease `steps` for faster processing
   - Use a smaller output resolution
   - Consider using half-precision (`fp16` weight type)

Sources: [infer_acc.py:38-66](), [configs/prompts/infer_acc.yaml:1-42]()

---

# Page: Gradio UI

# Gradio UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- configs/prompts/infer_acc.yaml

</details>



## Purpose and Overview

The Gradio UI component of EchoMimicV2 provides a user-friendly web interface for generating audio-driven human animations without requiring command-line expertise. This interface allows users to easily upload reference images, audio files, and pose data, then generate animations using the EchoMimicV2 pipeline. 

There are two Gradio interfaces available:
- Standard version (`app.py`) - The original implementation
- Accelerated version (`app_acc.py`) - A faster version using optimized models

For information about running EchoMimicV2 via command line, see [Standard Inference](#4.1) and [Accelerated Inference](#4.2).

Sources: [README.md:40-41](), [README.md:36-37]()

## Launching the Gradio Interface

### Standard Version

To launch the standard Gradio UI:

```bash
python app.py
```

After launching, the interface will be accessible at http://localhost:7860 by default.

### Accelerated Version

To launch the accelerated Gradio UI (9x faster generation):

```bash
python app_acc.py
```

The accelerated version uses optimized models to significantly reduce generation time (from ~7mins to ~50s for 120 frames on an A100 GPU).

Sources: [README.md:214-217](), [README.md:36-37]()

## System Architecture

### Gradio UI Integration with EchoMimicV2

```mermaid
graph TD
    subgraph "Gradio Interface"
        A["app.py/app_acc.py"] --> B["GradioUI"]
        B -->|"Input Processing"| C["InputProcessor"]
        C -->|"Validate & Prepare"| D["EchoMimicPipeline"]
    end
    
    subgraph "EchoMimicV2 Core System"
        D -->|"Process"| E["RefUNet"]
        D -->|"Process"| F["DenoiseUNet"]
        D -->|"Process"| G["VAE"]
        D -->|"Process"| H["PoseEncoder"]
        D -->|"Process"| I["AudioProcessor"]
        
        E --> J["DiffusionProcess"]
        F --> J
        G --> J
        H --> J
        I --> J
        
        J -->|"Generate"| K["OutputFrames"]
    end
    
    subgraph "Result Handling"
        K -->|"Return"| L["VideoGenerator"]
        L -->|"Display"| M["ResultDisplay"]
        M --> B
    end
```

The Gradio UI acts as a front-end wrapper around the EchoMimicV2 pipeline. It collects user inputs through a web interface, validates and processes them, then passes them to the core pipeline components. The results are then displayed back in the interface for the user to preview and download.

Sources: [README.md:36-40]()

## Interface Components and Workflow

### User Interaction Flow

```mermaid
sequenceDiagram
    participant User
    participant UI as "Gradio UI"
    participant Pipeline as "EchoMimicV2Pipeline"
    participant Models as "ML Models"
    
    User->>UI: Upload reference image
    User->>UI: Upload audio file
    User->>UI: Upload/select pose data
    User->>UI: Configure settings
    User->>UI: Click "Generate"
    
    UI->>Pipeline: Forward inputs & settings
    Pipeline->>Models: Load models
    Models-->>Pipeline: Models loaded
    
    Pipeline->>Pipeline: Process reference image
    Pipeline->>Pipeline: Process audio
    Pipeline->>Pipeline: Process pose data
    Pipeline->>Pipeline: Run diffusion process
    
    Pipeline-->>UI: Return generated frames
    UI->>UI: Compile frames with audio
    UI-->>User: Display animation
    UI-->>User: Provide download option
```

The user provides three essential inputs: a reference image, an audio file, and pose data. The UI passes these inputs to the EchoMimicV2 pipeline, which processes them using various models and returns generated frames. The UI then compiles these frames with the original audio to create the final animation.

Sources: [README.md:214-226](), [configs/prompts/infer_acc.yaml:17-41]()

## Interface Layout and Features

The Gradio UI consists of several key sections:

### Input Section
- Reference image upload area
- Audio file upload area
- Pose data selection (folder upload or built-in examples)
- Configuration settings (if applicable)

### Processing Section
- Generate button
- Progress indicator
- Processing status messages

### Output Section
- Generated animation player
- Download button for saving the result
- Generation metrics (processing time, etc.)

### Component Structure

```mermaid
graph TD
    subgraph "Gradio UI Structure"
        A["Main Interface"] --> B["Input Components"]
        A --> C["Processing Components"]
        A --> D["Output Components"]
        
        B --> E["Reference Image Upload"]
        B --> F["Audio File Upload"]
        B --> G["Pose Data Selection"]
        B --> H["Configuration Options"]
        
        C --> I["Generation Controls"]
        C --> J["Status Indicators"]
        
        D --> K["Video Player"]
        D --> L["Download Button"]
        D --> M["Metrics Display"]
    end
```

Sources: [README.md:40-41]()

## Configuration Options

The Gradio UI uses the same underlying configuration structure as the command-line interface, with sensible defaults set for most parameters. Key configurable aspects include:

1. **Model Paths**: Paths to pretrained models (denoising_unet, reference_unet, pose_encoder, etc.)
2. **Weight Data Type**: Precision setting (e.g., fp16)
3. **Output Settings**: Frame rate, resolution, etc.

The accelerated version (`app_acc.py`) uses optimized models for faster generation:
- `denoising_unet_acc.pth` instead of `denoising_unet.pth`
- `motion_module_acc.pth` instead of `motion_module.pth`

Sources: [configs/prompts/infer_acc.yaml:1-14]()

## Example Usage

A typical workflow in the Gradio UI follows these steps:

1. Upload a reference image (or select from examples)
2. Upload an audio file (or select from examples)
3. Upload pose data or select a pose folder from examples
4. Click the "Generate" button
5. Wait for processing to complete
6. Preview the generated animation
7. Download the result if desired

The interface provides clear instructions and examples to guide users through each step of the process.

## Technical Implementation

The Gradio UI is implemented using the [Gradio](https://gradio.app/) Python library, which provides a simple way to create web interfaces for machine learning models. The interface is defined in `app.py` (standard version) and `app_acc.py` (accelerated version) and connects to the EchoMimicV2 pipeline defined elsewhere in the codebase.

The implementation handles:
1. File uploads and validation
2. Parameter settings and validation
3. Integration with the EchoMimicV2 pipeline
4. Processing status updates
5. Result display and download

## Performance Considerations

- The standard version (`app.py`) provides full functionality but may take longer for generation
- The accelerated version (`app_acc.py`) uses optimized models to significantly reduce generation time
- Memory usage depends on the size of the input files and generation settings
- For best performance, a GPU with at least 16GB of VRAM is recommended (V100, RTX4090D, or A100)

Sources: [README.md:36-37](), [README.md:163-164]()

## Troubleshooting

Common issues when using the Gradio UI:

1. **Memory errors**: If you encounter CUDA out of memory errors, try reducing image dimensions or using a GPU with more VRAM
2. **File format issues**: Ensure your reference image is in a supported format (PNG/JPG), audio files are in WAV format, and pose data is correctly structured
3. **Model path errors**: Make sure all the pretrained models are downloaded and the paths in the configuration are correct
4. **Generation hangs**: For very long generations, the Gradio interface might appear unresponsive; check system resources and logs

For more specific issues, refer to the project's GitHub discussions:
- English: [Common Problems](https://github.com/antgroup/echomimic_v2/discussions/53)
- Chinese: [常见问题汇总](https://github.com/antgroup/echomimic_v2/discussions/40)

Sources: [README.md:25-26]()

---

# Page: Data Preparation

# Data Preparation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- configs/prompts/infer_acc.yaml
- src/models/dwpose/preprocess.py

</details>



## Introduction

This document provides comprehensive guidance on preparing input data for the EchoMimicV2 system. Proper data preparation is critical for generating high-quality audio-driven animations. We'll cover the three essential input data types: reference images, audio files, and pose data, explaining how to prepare and align them for optimal results. For information about the EMTD dataset used for training and evaluation, see [EMTD Dataset](#6).

## Data Flow Overview

The following diagram illustrates how the three main data types are processed in the EchoMimicV2 pipeline:

```mermaid
graph TD
    A["Reference Image\n(PNG/JPEG)"] --> D["Image Processing"]
    B["Audio File\n(WAV/MP3)"] --> E["Audio Processing"]
    C["Video/Pose Data"] --> F["Pose Extraction/Processing"]
    
    D --> G["VAE Encoding"]
    E --> H["Whisper Model Feature Extraction"]
    F --> I["Pose Processing"]
    
    I --> J["get_video_pose_with_refimg"]
    D --> J
    
    G --> K["EchoMimicV2Pipeline"]
    H --> K
    J --> K
    
    K --> L["Generated Animation"]
```

Sources: [README.md:140-146]()

## Required Data Types

### Reference Image
- **Format**: PNG or JPEG
- **Resolution**: Minimum 512×512 pixels recommended
- **Content**: Clear facial features, neutral expression, semi-body (waist-up) view
- **Location**: Sample images in `assets/halfbody_demo/refimag/`

### Audio File
- **Format**: WAV (preferred) or MP3
- **Quality**: Clear audio with minimal background noise
- **Language**: English and Mandarin Chinese well-supported
- **Location**: Sample audio in `assets/halfbody_demo/audio/`

### Pose Data
- **Source**: Extracted from videos or use provided samples
- **Format**: Sequence of keypoints for body, face, and hands
- **Location**: Sample pose data in `assets/halfbody_demo/pose/`

## Reference Image Preparation

The reference image serves as the visual foundation for the animated character. For optimal results:

- Use high-resolution images with clear facial features
- Choose images with neutral expressions or a natural pose
- Ensure good lighting and minimal background distractions
- Frame the image to show the person from the waist up (for semi-body animations)
- Standard sizes of 512×512 pixels or larger work best

The reference image will be processed by the VAE encoder component before being used in the animation pipeline.

Sources: [README.md:18-20](), [configs/prompts/infer_acc.yaml:17-41]()

## Audio Preparation

Audio files drive the lip movements and facial expressions in the animation:

1. **Quality Requirements**:
   - Use clear audio with minimal background noise
   - Ensure consistent volume levels for natural animation
   - Properly articulated speech provides better lip-sync results

2. **Processing Pipeline**:
   - The system uses the Whisper model (`audio_processor/tiny.pt`) to extract audio features
   - These features are synchronized with the animation frames
   - Features directly influence facial expressions and lip movements

3. **Language Support**:
   - Both English and Mandarin Chinese are well-supported
   - Sample files for both languages are provided in the repository:
     - English samples: `assets/halfbody_demo/audio/english/`
     - Chinese samples: `assets/halfbody_demo/audio/chinese/`

Sources: [README.md:59-67](), [README.md:103-138](), [configs/prompts/infer_acc.yaml:14]()

## Pose Data Preparation

Pose data provides the body movements for the animation. There are two main approaches:

### Using Provided Pose Data

For quick testing, use the sample pose data provided in the repository:

1. Browse the available pose sequences in `assets/halfbody_demo/pose/`
2. Select a sequence that suits your animation needs
3. Reference the pose directory in your configuration file

### Extracting Custom Pose Data

To extract pose data from your own videos:

1. **Video Requirements**:
   - Clear visibility of the person's body movements
   - Stable lighting and minimal background distractions
   - Movements that match the intended animation style

2. **Pose Extraction Process**:

```mermaid
graph TD
    A["Input Video"] --> B["decord.VideoReader"]
    B --> C["Frame Extraction"]
    C --> D["dwpose_detector"]
    
    D --> E["Body Keypoint Detection"]
    D --> F["Face Landmark Detection"]
    D --> G["Hand Keypoint Detection"]
    
    E --> H["Pose Data Structure"]
    F --> H
    G --> H
    
    I["Reference Image"] --> J["Reference Pose Extraction"]
    
    H --> K["get_video_pose_with_refimg"]
    J --> K
    
    K --> L["Scale and Align Pose"]
    L --> M["draw_pose Visualization"]
    L --> N["Final Pose Sequence"]
```

The system uses the `dwpose_detector` from the `src/models/dwpose` module. Key functions include:

- `get_video_pose_with_refimg`: Extracts and aligns pose data with a reference image
- `get_image_pose`: Extracts pose data from a single image
- `get_video_pose`: Extracts pose data from a video without alignment

Sources: [src/models/dwpose/preprocess.py:9-58](), [src/models/dwpose/preprocess.py:75-91]()

## Pose-Reference Alignment

Proper alignment between the reference image and pose data is crucial for realistic animations:

### Alignment Process

```mermaid
sequenceDiagram
    participant RefImg as "Reference Image"
    participant Video as "Input Video"
    participant Processor as "get_video_pose_with_refimg"
    participant Output as "Aligned Pose Sequence"
    
    RefImg->>Processor: Extract reference keypoints
    Note over Processor: ref_keypoint_id = [0, 1, 2, 5, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17]
    Video->>Processor: Extract frames with decord.VideoReader
    Processor->>Processor: Apply dwpose_detector to each frame
    
    Processor->>Processor: Calculate scale parameters (ax, ay)
    Processor->>Processor: Calculate translation parameters (bx, by)
    
    loop For each detected pose
        Processor->>Processor: Apply transformation: pose * a + b
        Processor->>Processor: Visualize with draw_pose
    end
    
    Processor->>Output: Return transformed pose sequence
```

### Technical Implementation

The alignment process in `get_video_pose_with_refimg` [src/models/dwpose/preprocess.py:9-58]() performs these key steps:

1. **Extract reference keypoints**:
   - Select specific keypoints from the reference image pose
   - These serve as anchors for the alignment

2. **Process video frames**:
   - Extract frames using `decord.VideoReader`
   - Detect pose in each frame using `dwpose_detector`

3. **Calculate transformation parameters**:
   - Compute scale factors (`ax`, `ay`) using polynomial fitting
   - Determine translation parameters (`bx`, `by`) to match positions

4. **Apply transformation**:
   - Transform each detected pose using the calculated parameters
   - Apply the same transformation to face and hand keypoints

5. **Visualize results**:
   - Generate pose visualization using `draw_pose` function
   - Return the aligned pose sequence

Sources: [src/models/dwpose/preprocess.py:9-58]()

## Configuration for Inference

After preparing your data, configure the inference process using YAML files:

### Configuration Structure

The system uses a test case structure where each reference image is associated with an audio file and a pose directory:

```yaml
test_cases:
  "<reference_image_path>":
    - "<audio_file_path>"
    - "<pose_directory_path>"
```

### Example Configuration

From `configs/prompts/infer_acc.yaml`:

```yaml
test_cases:
  "./assets/halfbody_demo/refimag/natural_bk_openhand/0014.png":
    - "./assets/halfbody_demo/audio/chinese/echomimicv2_woman.wav"
    - "./assets/halfbody_demo/pose/01/"
  "./assets/halfbody_demo/refimag/natural_bk_openhand/0077.png":
    - "./assets/halfbody_demo/audio/chinese/ultraman.wav"
    - "./assets/halfbody_demo/pose/ultraman/"
```

This configuration specifies two test cases, each with a different reference image, audio file, and pose directory.

Sources: [configs/prompts/infer_acc.yaml:17-41]()

## Tools for Data Preparation

The repository includes several tools to assist with data preparation:

### Jupyter Notebook Demo

A Jupyter notebook (`demo.ipynb`) is provided to demonstrate the process of:
- Aligning reference images with pose data
- Extracting pose from driving videos
- Generating animations

Run this notebook to understand the data preparation workflow.

### Gradio UI

For interactive data preparation and testing:

1. Standard version:
   ```bash
   python app.py
   ```

2. Accelerated version:
   ```bash
   python app_acc.py
   ```

The UI allows you to upload and test your reference images, audio files, and pose data without editing configuration files.

Sources: [README.md:38](), [README.md:214-216](), [README.md:36]()

## Troubleshooting Common Issues

| Issue | Problem | Solution |
|-------|---------|----------|
| Reference Image Quality | Blurry or low-detail animation | Use higher-resolution images with clear facial features |
| Pose Misalignment | Body parts in wrong positions | Check alignment between reference image and pose data |
| Audio Synchronization | Lip movements don't match speech | Ensure clean audio with clear articulation |
| Animation Jerkiness | Sudden or unrealistic movements | Use smoother pose sequences or increase frame sampling |
| Missing Body Parts | Hands or face not animated correctly | Verify that the pose data contains all required keypoints |

For more detailed troubleshooting help, refer to:
- [English Common Problems](https://github.com/antgroup/echomimic_v2/discussions/53)
- [Chinese Common Problems](https://github.com/antgroup/echomimic_v2/discussions/40)

Sources: [README.md:25-26]()

## EMTD Dataset Processing

If you're using the EMTD dataset for testing or training, the repository provides scripts for downloading and processing:

1. Download the dataset:
   ```bash
   python ./EMTD_dataset/download.py
   ```

2. Slice the dataset:
   ```bash
   bash ./EMTD_dataset/slice.sh
   ```

3. Process the dataset:
   ```bash
   python ./EMTD_dataset/preprocess.py
   ```

These steps prepare the EMTD dataset for use with EchoMimicV2. For more details about the dataset itself, see [EMTD Dataset](#6).

Sources: [README.md:229-240]()

---

# Page: EMTD Dataset

# EMTD Dataset

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- EMTD_dataset/ref_imgs_by_FLUX/.gitkeep
- EMTD_dataset/ref_imgs_by_FLUX/man/.gitkeep
- README.md
- configs/prompts/infer_acc.yaml

</details>



## Purpose and Scope

The EMTD (EchoMimic Training Dataset) dataset is a specialized collection of data used for training and evaluating the EchoMimicV2 system, which generates audio-driven human animations. This document covers the dataset's structure, acquisition process, and usage within the EchoMimicV2 framework. For specific information about reference images organization and usage within the dataset, see [Reference Images](#6.1).

## Dataset Overview

EMTD is a comprehensive dataset designed specifically for training audio-driven animation models. It contains:

- Reference images of human subjects in various poses and backgrounds
- Audio samples in both English and Chinese languages
- Pose data to guide animation motion
- Processing scripts for dataset preparation

This dataset enables the EchoMimicV2 system to learn the relationships between audio inputs and corresponding human animations, allowing for the generation of expressive, synchronized movements.

Sources: [README.md:229-240]()

## Dataset Structure

The EMTD dataset is organized in a structured manner to facilitate efficient processing and usage.

```mermaid
graph TD
    subgraph "EMTD_dataset"
        A["download.py"] --- B["slice.sh"]
        B --- C["preprocess.py"]
        
        D["ref_imgs_by_FLUX/"] --- E["man/"]
        D --- F["other_categories/"]
    end
```

**Dataset File Organization**

The dataset consists of:

1. **Reference Images**: Stored in the `ref_imgs_by_FLUX` directory, categorized by subject type (e.g., "man")
2. **Audio Samples**: Audio files in various languages used to drive the animation
3. **Pose Data**: Motion information that guides the animation generation
4. **Processing Scripts**: Tools for downloading, slicing, and preprocessing the dataset

Sources: [EMTD_dataset/ref_imgs_by_FLUX/.gitkeep](), [EMTD_dataset/ref_imgs_by_FLUX/man/.gitkeep](), [README.md:229-240]()

## Acquisition Process

The dataset can be acquired and prepared for use with EchoMimicV2 by following a three-step process:

```mermaid
flowchart LR
    A["download.py"] -->|"Downloads raw dataset"| B["slice.sh"]
    B -->|"Segments data into\nmanageable chunks"| C["preprocess.py"]
    C -->|"Prepares final dataset\nfor model training"| D["Processed EMTD Dataset"]
```

**Dataset Acquisition Workflow**

1. **Download**: Use the download script to obtain the raw dataset files
   ```bash
   python ./EMTD_dataset/download.py
   ```

2. **Slice**: Segment the dataset into manageable chunks using the slice script
   ```bash
   bash ./EMTD_dataset/slice.sh
   ```

3. **Preprocess**: Process the raw data into the format required by EchoMimicV2
   ```bash
   python ./EMTD_dataset/preprocess.py
   ```

These steps prepare the dataset for use in training and evaluation workflows.

Sources: [README.md:229-240]()

## Integration with EchoMimicV2

The EMTD dataset is tightly integrated with the EchoMimicV2 system's architecture and workflow:

```mermaid
graph TD
    subgraph "EMTD_dataset"
        A["Reference Images"] 
        B["Audio Samples"]
        C["Pose Data"]
    end
    
    subgraph "EchoMimicV2Pipeline"
        D["VAE Encoder"]
        E["Reference UNet"]
        F["Audio Processor"]
        G["Pose Encoder"]
        H["Denoising UNet"]
        
        D --> E
        F --> H
        G --> H
        E --> H
    end
    
    A --> D
    B --> F
    C --> G
    
    H --> I["Generated Animation"]
```

**Dataset Integration Flow**

- **Reference Images**: Input to the VAE Encoder to provide appearance information
- **Audio Samples**: Processed by the Audio Processor (Whisper model) to extract features that drive animation
- **Pose Data**: Encoded by the Pose Encoder to guide the motion in generated animations

This integration allows EchoMimicV2 to generate animations that maintain the appearance of the reference image while exhibiting motion that corresponds to the audio input and follows the provided pose guidance.

Sources: [README.md:229-240](), [configs/prompts/infer_acc.yaml:17-41]()

## Usage in Training and Inference

The EMTD dataset is used for both training the EchoMimicV2 models and providing test cases for inference. The dataset components are organized to facilitate easy access during these workflows.

**Inference Examples**:

The `infer_acc.yaml` configuration file demonstrates how reference images, audio files, and pose data from the dataset are used together during inference:

```yaml
test_cases:
  "./assets/halfbody_demo/refimag/natural_bk_openhand/0014.png":
    - "./assets/halfbody_demo/audio/chinese/echomimicv2_woman.wav"
    - "./assets/halfbody_demo/pose/01/"
  "./assets/halfbody_demo/refimag/natural_bk_openhand/0077.png":
    - "./assets/halfbody_demo/audio/chinese/ultraman.wav"
    - "./assets/halfbody_demo/pose/ultraman/"
```

Each test case consists of:
1. A reference image path
2. Associated audio file path
3. Corresponding pose data directory path

This format enables systematic testing and evaluation of the model's performance on diverse inputs.

Sources: [configs/prompts/infer_acc.yaml:17-41]()

## Conclusion

The EMTD dataset is a critical component of the EchoMimicV2 system, providing the necessary data for training models to generate audio-driven human animations. Through its structured organization and comprehensive processing scripts, it enables effective model training and evaluation. The dataset's components—reference images, audio samples, and pose data—work together to create expressive, synchronized animations that maintain the appearance of the reference subject while responding appropriately to audio inputs.

For more details on reference images specifically, please refer to the [Reference Images](#6.1) page.

---

# Page: Reference Images

# Reference Images

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- EMTD_dataset/ref_imgs_by_FLUX/.gitkeep
- EMTD_dataset/ref_imgs_by_FLUX/man/.gitkeep
- EMTD_dataset/ref_imgs_by_FLUX/man/0001.png
- EMTD_dataset/ref_imgs_by_FLUX/man/0003.png

</details>



This document explains the organization and usage of reference images within the EMTD dataset for the EchoMimicV2 system. Reference images provide the visual foundation for animation generation, defining the appearance of the character to be animated.

## Organization in EMTD Dataset

In the EMTD dataset, reference images are organized in a structured directory hierarchy:

```
EMTD_dataset/
└── ref_imgs_by_FLUX/
    └── man/
```

This structure suggests categorization of reference images, with "man" being one identified category. The name "ref_imgs_by_FLUX" may indicate these images were processed or curated using a system or methodology called FLUX.

```mermaid
graph TD
    A["EMTD_dataset"] --> B["ref_imgs_by_FLUX"]
    B --> C["man"]
    B --> D["(potentially other categories)"]
```

Sources: [EMTD_dataset/ref_imgs_by_FLUX/.gitkeep](), [EMTD_dataset/ref_imgs_by_FLUX/man/.gitkeep]()

## Role in Animation Generation

Reference images serve as an essential input to the EchoMimicV2 system, providing the visual template for the character to be animated. They define the appearance characteristics (facial features, body proportions, clothing) that should be maintained throughout the generated animation.

```mermaid
graph LR
    A["Reference Image"] --> |"Provides"| F["Visual Appearance"]
    B["Audio Input"] --> |"Provides"| G["Speech Content/Timing"]
    C["Pose Data"] --> |"Provides"| H["Movement/Gestures"]
    
    F --> D["EchoMimicV2Pipeline"]
    G --> D
    H --> D
    
    D --> E["Generated Animation"]
```

## Processing Pipeline

Within the EchoMimicV2 system, reference images undergo a specific technical processing pipeline:

```mermaid
graph TD
    A["Reference Image"] --> B["PIL Image Loading"]
    B --> C["Image Preprocessing"]
    C --> D["VAE Encoding"]
    D --> E["Latent Representation"]
    E --> F["Reference UNet Processing (t=0)"]
    F --> G["Attention Weights Extraction"]
    G --> H["Reference Attention Control"]
    H --> I["Guides Denoising UNet"]
    I --> J["Generated Animation"]
```

1. **Image Acquisition**: A reference image is selected from the EMTD dataset or provided by the user.
2. **Initial Processing**: The image is loaded using PIL and preprocessed (resized, normalized).
3. **Latent Encoding**: The image is encoded into a latent representation using a Variational Autoencoder (VAE).
4. **Feature Extraction**: The Reference UNet processes this latent representation at timestep 0 to extract attention weights.
5. **Animation Guidance**: These attention weights guide the Denoising UNet during the diffusion process.

This processing ensures that visual characteristics from the reference image transfer effectively to the generated animation.

## Integration with Other Components

Reference images work in concert with audio and pose data to create a complete animation:

| Input | Contribution | Processing Component |
|-------|--------------|----------------------|
| Reference Image | Visual appearance | VAE + Reference UNet |
| Audio | Speech content and timing | Audio Processor/Whisper |
| Pose | Body movement and gestures | Pose Encoder |

The EchoMimicV2Pipeline integrates these components to generate an animation that:
- Visually resembles the subject in the reference image
- Speaks according to the provided audio
- Moves according to the pose data

For more details on how these components interact, see [System Architecture](#3) and [Pipeline Components](#3.1).

## Usage in Inference

When running the EchoMimicV2 system, users specify a reference image as one of the required inputs. This can be done through any of the system's entry points:

- Standard inference script (`infer.py`)
- Accelerated inference script (`infer_acc.py`)
- Gradio web interface (`app.py`)

The system loads the specified reference image and processes it through the pipeline described above to generate an animation that maintains the visual characteristics of the reference while being driven by the audio and pose inputs.

## Technical Requirements

For optimal results, reference images should ideally:
- Clearly show the subject's face and upper body
- Have good lighting and contrast
- Be free from significant occlusions
- Have a neutral or minimal background
- Be of sufficient resolution for feature extraction

These characteristics enable the system to better capture and maintain visual identity throughout the animation process.