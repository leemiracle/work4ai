# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md

</details>



This document provides a comprehensive introduction to MuseTalk, a real-time high-fidelity video dubbing system for creating lip-synchronized videos. For installation instructions, see [Installation and Setup](#2), and for technical model details, see [Model Architecture](#3).

## What is MuseTalk?

MuseTalk is an audio-driven talking face generation system developed by Lyra Lab at Tencent Music Entertainment Group. It modifies facial regions in videos or images to match input audio, creating realistic lip-synchronized results with the following key capabilities:

- High-resolution face generation (256×256 pixels)
- Real-time inference (30+ fps on NVIDIA Tesla V100)
- Multi-language audio support (Chinese, English, Japanese, etc.)
- Configurable face alignment through bbox_shift parameter
- Available in two versions: MuseTalk 1.0 and the enhanced MuseTalk 1.5

Unlike traditional diffusion-based approaches, MuseTalk operates directly in the latent space with a single-step generation process, making it significantly faster while maintaining high quality.

Sources: [README.md:1-37]()

## System Architecture

```mermaid
graph TD
    subgraph "User Interface Layer"
        CLI["inference.sh (CLI)"] --> NormalInf["scripts/inference.py"]
        CLI --> RealInf["scripts/realtime_inference.py"]
        WebUI["app.py (Gradio)"] --> RealInf
    end
    
    subgraph "Core Processing Layer"
        NormalInf --> FacePipeline["Face Processing Pipeline"]
        NormalInf --> AudioPipeline["Audio Processing Pipeline"]
        NormalInf --> ModelInference["Model Inference"]
        NormalInf --> PostProcessing["Post-Processing"]
        
        RealInf --> FacePipeline
        RealInf --> AudioPipeline
        RealInf --> ModelInference
        RealInf --> PostProcessing
        RealInf --> AvatarPrep["Avatar Preparation"]
    end
    
    subgraph "Model Components"
        ModelInference --> VAE["ft-mse-vae (models/sd-vae)"]
        ModelInference --> UNet["MuseTalk UNet (models/musetalk*)"]
        AudioPipeline --> Whisper["whisper-tiny (models/whisper)"]
        PostProcessing --> SyncNet["syncnet (models/syncnet)"]
    end
    
    subgraph "Utility Components"
        FacePipeline --> FaceDetect["S3FD Face Detection"]
        FacePipeline --> DWPose["DWPose (models/dwpose)"] 
        PostProcessing --> FaceParse["BiSeNet Face Parsing (models/face-parse-bisent)"]
        PostProcessing --> Blending["Face Blending Module"]
    end
```

The system is organized into several layers, from user interfaces through processing pipelines to model components. Users interact with the system through either a command-line interface (inference.sh) or a web-based Gradio interface (app.py). The core processing layer handles face detection, audio feature extraction, model inference, and post-processing.

Sources: [README.md:29-50](), [README.md:138-186]()

## Inference Pipeline

```mermaid
flowchart LR
    subgraph "Input"
        Video["Reference Video/Image"]
        Audio["Driving Audio"]
    end
    
    subgraph "Face Processing"
        Video --> FaceDetect["S3FD Face Detection"]
        FaceDetect --> Landmarks["DWPose Landmarks"]
        Landmarks --> FaceCrop["Face Cropping (256×256)"]
        FaceCrop --> VAEEncode["VAE Encoding"]
    end
    
    subgraph "Audio Processing"
        Audio --> WhisperFeats["Whisper Audio Features"]
    end
    
    subgraph "Generation"
        VAEEncode --> |"Face Latents"| UNetModel["MuseTalk UNet"]
        WhisperFeats --> UNetModel
        UNetModel --> |"Generated Latents"| VAEDecode["VAE Decoding"]
        VAEDecode --> GenFaces["Generated Face Frames"]
    end
    
    subgraph "Post-Processing"
        GenFaces --> FaceParsing["Face Parsing"]
        FaceParsing --> BlendMasks["Blending Masks"]
        BlendMasks --> ImageBlend["Image Blending"]
        Video --> ImageBlend
        ImageBlend --> FinalFrames["Final Frames"]
        FinalFrames --> VideoGen["Video Generation"]
        Audio --> VideoGen
        VideoGen --> Output["Final Lip-Synced Video"]
    end
```

This diagram illustrates the data flow during the inference process. The system processes a reference video/image to detect and crop faces, which are then encoded into latent representations. In parallel, it extracts audio features from the driving audio. The UNet model combines these inputs to generate new face images with synchronized lip movements. Finally, the generated faces are blended with the original frames using face parsing masks to create the final output video.

Sources: [README.md:47-49]()

## Version Differences

MuseTalk is available in two versions with significant differences in quality and performance:

| Feature | MuseTalk 1.0 | MuseTalk 1.5 (Recommended) |
|---------|-------------|---------------------------|
| Model File | `models/musetalk/pytorch_model.bin` | `models/musetalkV15/unet.pth` |
| Loss Functions | Basic L1 Loss | Enhanced (Perceptual + GAN + Sync) |
| Training Approach | Single-stage | Two-stage with spatio-temporal sampling |
| Blending | Standard | Enhanced with configurable cheeks |
| Visual Quality | Good | Superior clarity and identity preservation |
| Lip-sync Accuracy | Good | Improved precision |

The 1.5 version represents a significant improvement over the 1.0 version through integrated training with perceptual loss, GAN loss, and sync loss, which collectively boost overall performance.

Sources: [README.md:23-27](), [README.md:101-123]()

## Inference Modes

MuseTalk offers two main modes of operation:

### Normal Inference Mode
- Processes entire videos in batch mode
- Configuration file: `configs/inference/test.yaml`
- Usage:
  ```bash
  # Linux
  sh inference.sh v1.5 normal
  
  # Windows
  python -m scripts.inference --inference_config configs\inference\test.yaml --result_dir results\test --unet_model_path models\musetalkV15\unet.pth --unet_config models\musetalkV15\musetalk.json --version v15
  ```

### Real-time Inference Mode
- Optimized for streaming/interactive applications
- Requires an initial avatar preparation step
- Configuration file: `configs/inference/realtime.yaml`
- Usage:
  ```bash
  # Linux
  sh inference.sh v1.5 realtime
  
  # Windows
  python -m scripts.realtime_inference --inference_config configs\inference\realtime.yaml --result_dir results\realtime --unet_model_path models\musetalkV15\unet.pth --unet_config models\musetalkV15\musetalk.json --version v15 --fps 25
  ```

The real-time mode includes an avatar preparation phase that pre-computes certain aspects of the reference face, enabling faster subsequent processing.

Sources: [README.md:257-332]()

## User Interfaces

### Command Line Interface
The primary interface is through the `inference.sh` script, which supports both normal and real-time inference modes with customizable parameters.

### Gradio Web Interface
MuseTalk includes a user-friendly web interface implemented through Gradio in `app.py`. This interface allows:
- Interactive parameter adjustment
- First-frame preview for parameter optimization
- Real-time inference execution
- Visual progress tracking

Launch with:
```bash
python app.py --use_float16 --ffmpeg_path /path/to/ffmpeg
```

Sources: [README.md:333-343]()

## Parameter Tuning

A key parameter to adjust for optimal results is `bbox_shift`, which controls the face region positioning:
- Positive values: Increase mouth openness (shift toward lower half of face)
- Negative values: Decrease mouth openness (shift toward upper half of face)

This parameter significantly affects the quality of lip synchronization and should be adjusted based on the specific facial characteristics in the reference video.

Sources: [README.md:499-508]()

## Integration Capabilities

MuseTalk can be combined with other video generation systems like MuseV to create a complete virtual human solution. A typical workflow would involve:
1. Generate a base video using MuseV (text-to-video, image-to-video, or pose-to-video)
2. Apply MuseTalk to add synchronized lip movements to the generated video

Sources: [README.md:511-513]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- README.md
- download_weights.bat
- download_weights.sh
- requirements.txt

</details>



This page provides instructions for setting up and installing the MuseTalk system, a real-time high-fidelity video dubbing solution. This guide covers environment preparation, dependency installation, model weights download, and verification of the installation. For information on using the system after installation, please refer to [Inference Modes](#4) and [User Interfaces](#5).

## System Requirements

Before beginning the installation, ensure your system meets the following requirements:

| Component | Requirement |
|-----------|-------------|
| Python | 3.10 (recommended) |
| CUDA | 11.7+ |
| GPU | NVIDIA GPU with at least 4GB VRAM (8GB+ recommended) |
| Storage | At least 10GB free space for models and dependencies |
| OS | Linux or Windows |

Sources: [README.md:151-156]()

## Installation Workflow

```mermaid
flowchart TB
    Start["Begin Installation"] --> CondaEnv["Create Conda Environment"]
    CondaEnv --> PyTorch["Install PyTorch 2.0.1"]
    PyTorch --> Dependencies["Install Python Dependencies"]
    Dependencies --> MMLabPackages["Install MMLab Packages"]
    MMLabPackages --> FFmpeg["Set Up FFmpeg"]
    FFmpeg --> DownloadWeights["Download Model Weights"]
    DownloadWeights --> Verify["Verify Installation"]
    Verify --> End["Installation Complete"]
    
    subgraph "Weight Download Options"
        DownloadScripts["Use Download Scripts\n(download_weights.sh/.bat)"]
        ManualDownload["Download Manually\nfrom HuggingFace"]
    end
    
    DownloadWeights --- DownloadScripts
    DownloadWeights --- ManualDownload
```

This diagram shows the complete installation process from environment setup to model weights download.

Sources: [README.md:147-229]()

## Environment Setup

### Python Environment

Create and activate a conda environment for MuseTalk:

```bash
conda create -n MuseTalk python==3.10
conda activate MuseTalk
```

### PyTorch Installation

Install PyTorch 2.0.1 using one of the following methods:

| Method | Command |
|--------|---------|
| pip | `pip install torch==2.0.1 torchvision==0.15.2 torchaudio==2.0.2 --index-url https://download.pytorch.org/whl/cu118` |
| conda | `conda install pytorch==2.0.1 torchvision==0.15.2 torchaudio==2.0.2 pytorch-cuda=11.8 -c pytorch -c nvidia` |

Sources: [README.md:153-167]()

### Python Dependencies

Install the required Python packages using pip:

```bash
pip install -r requirements.txt
```

The `requirements.txt` file includes the following key dependencies:

- diffusers (v0.30.2)
- accelerate (v0.28.0)
- numpy (v1.23.5)
- tensorflow (v2.12.0)
- opencv-python (v4.9.0.80)
- transformers (v4.39.2)
- librosa (v0.11.0)
- gradio (v5.24.0)
- ffmpeg-python and moviepy

Sources: [README.md:169-174](), [requirements.txt:1-21]()

### MMLab Packages Installation

Install the MMLab ecosystem packages required for face detection and pose estimation:

```bash
pip install --no-cache-dir -U openmim
mim install mmengine
mim install "mmcv==2.0.1"
mim install "mmdet==3.1.0"
mim install "mmpose==1.1.0"
```

Sources: [README.md:176-185]()

### FFmpeg Setup

FFmpeg is required for video processing. Set up FFmpeg based on your operating system:

#### For Linux:

1. Download FFmpeg from the [official releases](https://github.com/BtbN/FFmpeg-Builds/releases)
2. Configure the path to FFmpeg:

```bash
export FFMPEG_PATH=/path/to/ffmpeg
# Example:
export FFMPEG_PATH=/musetalk/ffmpeg-4.4-amd64-static
```

#### For Windows:

1. Download FFmpeg from the [official releases](https://github.com/BtbN/FFmpeg-Builds/releases)
2. Add the `ffmpeg-xxx\bin` directory to your system's PATH environment variable
3. Verify the installation by running:

```bash
ffmpeg -version
```

Sources: [README.md:187-200]()

## Model Weights

MuseTalk requires several pretrained model weights to function correctly. The system uses a combination of proprietary models and third-party open-source models.

### Model Components and Relationships

```mermaid
graph TD
    subgraph "MuseTalk System"
        VAE["sd-vae-ft-mse\n(Image Encoding/Decoding)"]
        UNetv1["MuseTalk 1.0\n(pytorch_model.bin)"]
        UNetv15["MuseTalk 1.5\n(unet.pth)"]
        Whisper["whisper-tiny\n(Audio Feature Extraction)"]
        SyncNet["latentsync_syncnet.pt\n(Sync Evaluation)"]
        DWPose["dw-ll_ucoco_384.pth\n(Pose Detection)"]
        FaceParse["79999_iter.pth\n(Face Parsing)"]
        ResNet["resnet18-5c106cde.pth\n(Feature Extraction)"]
    end
    
    UNetv1 --> VAE
    UNetv15 --> VAE
    UNetv1 --> Whisper
    UNetv15 --> Whisper
    FaceParse --> ResNet
    
    subgraph "External APIs"
        FFmpegAPI["FFmpeg\n(Video Processing)"]
    end
    
    FFmpegAPI -.-> "MuseTalk System"
```

This diagram shows the relationship between different model components in the MuseTalk system.

Sources: [README.md:221-255]()

### Downloading Model Weights

You can download weights in two ways:

#### Option 1: Using Automated Download Scripts

For Linux:
```bash
sh ./download_weights.sh
```

For Windows:
```batch
download_weights.bat
```

The scripts will automatically download all required model weights from their respective sources and place them in the correct directory structure.

Sources: [download_weights.sh:1-37](), [download_weights.bat:1-45](), [README.md:202-218]()

#### Option 2: Manual Download

You can also download the weights manually from the following sources:

1. MuseTalk models: [HuggingFace Repository](https://huggingface.co/TMElyralab/MuseTalk/tree/main)
2. Third-party models:
   - SD VAE: [stabilityai/sd-vae-ft-mse](https://huggingface.co/stabilityai/sd-vae-ft-mse/tree/main)
   - Whisper: [openai/whisper-tiny](https://huggingface.co/openai/whisper-tiny/tree/main)
   - DWPose: [yzd-v/DWPose](https://huggingface.co/yzd-v/DWPose/tree/main)
   - SyncNet: [ByteDance/LatentSync](https://huggingface.co/ByteDance/LatentSync/tree/main)
   - Face-Parse-Bisent: [Google Drive](https://drive.google.com/file/d/154JgKpzCPW82qINcVieuPH3fZ2e0P812/view)
   - ResNet18: [PyTorch Models](https://download.pytorch.org/models/resnet18-5c106cde.pth)

Sources: [README.md:220-229]()

### Model Directory Structure

After downloading all the required weights, your `models` directory should have the following structure:

```
./models/
├── musetalk                  # MuseTalk 1.0
│   ├── musetalk.json
│   └── pytorch_model.bin
├── musetalkV15               # MuseTalk 1.5
│   ├── musetalk.json
│   └── unet.pth
├── syncnet
│   └── latentsync_syncnet.pt
├── dwpose
│   └── dw-ll_ucoco_384.pth
├── face-parse-bisent
│   ├── 79999_iter.pth
│   └── resnet18-5c106cde.pth
├── sd-vae-ft-mse
│   ├── config.json
│   └── diffusion_pytorch_model.bin
└── whisper
    ├── config.json
    ├── pytorch_model.bin
    └── preprocessor_config.json
```

Sources: [README.md:232-254]()

## Verifying the Installation

To verify that the installation was successful, you can run a basic inference test:

### For Linux:

```bash
# For MuseTalk 1.5
sh inference.sh v1.5 normal
```

### For Windows:

```bash
# For MuseTalk 1.5
python -m scripts.inference --inference_config configs\inference\test.yaml --result_dir results\test --unet_model_path models\musetalkV15\unet.pth --unet_config models\musetalkV15\musetalk.json --version v15 --ffmpeg_path <path_to_ffmpeg>\bin
```

If the inference process runs without errors and generates an output video, your installation is successful.

Sources: [README.md:274-294]()

## Troubleshooting Common Issues

| Issue | Solution |
|-------|----------|
| FFmpeg not found | Ensure the `ffmpeg_path` is correctly set and the binary is executable |
| CUDA out of memory | Try enabling `--use_float16` flag for reduced VRAM usage |
| Model file not found | Check that all models are downloaded and placed in the correct directories |
| ImportError for a Python package | Verify all dependencies are installed with `pip install -r requirements.txt` |
| Low fps in real-time inference | Ensure you have a powerful enough GPU (NVIDIA V100 or better recommended for 30+ fps) |

## Next Steps

After completing the installation, you can:

1. Explore [Normal Inference](#4.1) for batch processing videos
2. Try [Real-time Inference](#4.2) for streaming applications
3. Use the [Gradio Web Interface](#5.2) for an interactive experience

For training your own MuseTalk model, see the [Training](#6) section.

Sources: [README.md:256-343]()

---

# Page: Model Architecture

# Model Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- musetalk/models/unet.py
- musetalk/utils/utils.py
- musetalk/whisper/audio2feature.py
- scripts/preprocess.py

</details>



This page documents the technical architecture of the MuseTalk model and its key components. MuseTalk is a real-time high-fidelity video dubbing system that modifies facial expressions according to input audio. For installation instructions, see [Installation and Setup](#2), and for inference modes, see [Inference Modes](#4).

## Overview

MuseTalk uses a unique architecture that borrows concepts from diffusion models but is fundamentally different in operation. While utilizing a UNet structure similar to Stable Diffusion, MuseTalk is **not** a diffusion model—it performs single-step inpainting in the latent space without iterative denoising.

```mermaid
graph TD
    subgraph "MuseTalk System Architecture"
        Audio["Audio Input"] --> AudioProc["Whisper Audio Processing"]
        Video["Reference Video"] --> FaceDetect["Face Detection"]
        
        FaceDetect --> FaceCrop["Face Cropping"]
        FaceCrop --> VAEEncode["VAE Encoder"]
        
        AudioProc --> AudioFeats["Audio Features"]
        VAEEncode --> ImageLatents["Image Latents"]
        
        AudioFeats --> UNet["UNet Model"]
        ImageLatents --> UNet
        
        UNet --> PredLatents["Predicted Latents"]
        PredLatents --> VAEDecode["VAE Decoder"]
        
        VAEDecode --> GenFace["Generated Face"]
        GenFace --> Blending["Image Blending"]
        Video --> Blending
        
        Blending --> OutputVideo["Output Video"]
    end
```

Sources: [README.md:48-51]()

## Core Components

The architecture consists of four primary components that work together to transform audio input into synchronized facial movements:

### 1. UNet Model

The UNet model is the central component responsible for mapping audio features to facial movements in latent space.

- **Architecture Source**: Based on `UNet2DConditionModel` from the diffusers library
- **Model Configuration**: Loaded from a JSON configuration file
- **Key Feature**: Cross-attention mechanism to fuse audio and image features
- **Operational Mode**: Unlike typical diffusion models that use iterative denoising, MuseTalk performs a direct mapping in a single step

```mermaid
classDiagram
    class UNet {
        +UNet2DConditionModel model
        +PositionalEncoding pe
        +device
        +__init__(unet_config, model_path, use_float16, device)
    }
    
    class PositionalEncoding {
        +pe buffer
        +__init__(d_model, max_len)
        +forward(x)
    }
    
    UNet --> PositionalEncoding : uses
```

Sources: [musetalk/models/unet.py:12-28](), [musetalk/models/unet.py:29-52]()

### 2. VAE (Variational Autoencoder)

The VAE handles encoding image frames to the latent space and decoding generated latents back to images:

- **Model**: Uses `ft-mse-vae` 
- **Role**: Converts between pixel space and latent space
- **State**: Frozen during training (weights not updated)
- **Operations**:
  - Encoding: Compresses face images into compact latent representations
  - Decoding: Reconstructs images from generated latents

Sources: [musetalk/utils/utils.py:15-31](), [README.md:48-49]()

### 3. Audio Processing (Whisper)

The audio processing component extracts meaningful features from the input audio:

- **Model**: Uses `whisper-tiny` 
- **Function**: Extracts temporal audio features aligned with video frames
- **Implementation**: Processes audio in chunks and aligns them with video frames
- **Key Methods**:
  - `audio2feat`: Converts audio files to feature arrays
  - `get_sliced_feature`: Extracts relevant audio features for specific video frames
  - `feature2chunks`: Organizes audio features into frame-aligned chunks

Sources: [musetalk/whisper/audio2feature.py:9-95](), [README.md:48-49]()

### 4. Positional Encoding

The positional encoding adds temporal information to the model:

- **Purpose**: Provides temporal context to the model
- **Implementation**: Sine and cosine functions at different frequencies
- **Function**: Helps the model understand sequential relationships

Sources: [musetalk/models/unet.py:12-28]()

## Data Flow Architecture

The following diagram illustrates how data flows through the system during inference:

```mermaid
flowchart TD
    subgraph "Input Processing"
        A["Reference Video"] --> FD["Face Detection"]
        FD --> FL["Facial Landmarks"]
        FL --> BB["Bounding Box"]
        A --> FR["Frame Extraction"]
        
        DA["Driving Audio"] --> WP["Whisper Processing"]
        WP --> AF["Audio Features"]
    end
    
    subgraph "Latent Processing"
        BB --> FC["Face Cropping"]
        FC --> VE["VAE Encoding"]
        VE --> IL["Input Latents"]
        
        AF --> AU["Audio Feature Chunks"]
        
        IL --> UM["UNet Model"]
        AU --> UM
        
        UM --> PL["Predicted Latents"]
        PL --> VD["VAE Decoding"]
        VD --> GF["Generated Faces"]
    end
    
    subgraph "Output Generation"
        GF --> BC["Blending & Compositing"]
        FR --> BC
        FL --> BC
        
        BC --> FV["Final Video"]
        DA --> FV
    end
```

Sources: [musetalk/utils/utils.py:49-75](), [musetalk/utils/utils.py:140-175]()

## Detailed Pipeline

### Audio Feature Extraction

The audio feature extraction process transforms input audio into feature representations compatible with the UNet model:

1. The input audio is processed through the Whisper model to extract embeddings
2. These embeddings are organized into chunks aligned with video frames
3. For each video frame, corresponding audio features are selected based on timing

```mermaid
sequenceDiagram
    participant A as "Audio File"
    participant W as "Whisper Model"
    participant F as "Feature Array"
    participant C as "Chunked Features"
    
    A->>W: transcribe(audio_path)
    W->>F: Extract encoder_embeddings
    F->>F: Concatenate segment embeddings
    F->>C: get_sliced_feature(frame_idx)
    C->>C: Align with video timing
```

Sources: [musetalk/whisper/audio2feature.py:16-79](), [musetalk/whisper/audio2feature.py:97-110]()

### Image Processing

The image processing pipeline handles the transformation of input video frames to latent representations and back:

1. Face detection extracts facial regions from input frames
2. The VAE encoder compresses these regions into latent space
3. The UNet model combines these latents with audio features
4. The VAE decoder reconstructs the modified faces
5. The generated faces are blended back into the original frames

```mermaid
sequenceDiagram
    participant V as "Video Frames"
    participant F as "Face Detection"
    participant E as "VAE Encoder"
    participant U as "UNet"
    participant D as "VAE Decoder"
    participant B as "Blending"
    
    V->>F: Detect faces
    F->>E: Crop faces
    E->>U: Encode to latents
    U->>U: Process with audio features
    U->>D: Generate new latents
    D->>B: Decode to images
    V->>B: Original frames
    B->>B: Blend generated faces
```

Sources: [musetalk/utils/utils.py:140-175]()

## Technical Implementation

The actual inference implementation involves several steps working together:

1. **Model Loading**:
```python
vae, unet, pe = load_all_model(
    unet_model_path=unet_model_path,
    vae_type=vae_type,
    unet_config=unet_config,
    device=device
)
```

2. **Data Generator**:
   The `datagen` function in [musetalk/utils/utils.py:49-75]() creates batches of whisper chunks and VAE-encoded latents for processing.

3. **Prediction Process**:
   The core prediction happens in the `get_image_pred` function in [musetalk/utils/utils.py:140-175]() where:
   - Input frames are encoded to latent space
   - The UNet processes these latents with audio features
   - The VAE decodes the predicted latents back to images

4. **Synchronization**:
   For temporal consistency, the system uses positional encoding to maintain the relationship between audio and visual elements.

Sources: [musetalk/utils/utils.py:15-31](), [musetalk/utils/utils.py:49-75](), [musetalk/utils/utils.py:140-175]()

## Version Differences

MuseTalk has two primary versions with architectural differences:

| Feature | MuseTalk 1.0 | MuseTalk 1.5 |
|---------|-------------|-------------|
| Model File | pytorch_model.bin | unet.pth |
| Loss Functions | Basic L1 Loss | Enhanced (Perceptual + GAN + Sync) |
| Training Strategy | Single-stage | Two-stage training |
| Sampling Approach | Standard | Spatio-temporal data sampling |

The architecture remains consistent across versions, but MuseTalk 1.5 introduces improvements to the training methodology and loss functions, resulting in better visual quality and lip-sync accuracy.

Sources: [README.md:23-27]()

## Implementation Notes

- The model operates directly in latent space rather than pixel space for efficiency
- Unlike diffusion models, MuseTalk does not use a noise scheduling approach
- Audio features are synchronized with video frames through precise timing calculations
- The model requires a face detection preprocessing step to identify the regions to modify

This architecture enables real-time performance (30fps+ on an NVIDIA Tesla V100) while maintaining high-quality lip synchronization.

Sources: [README.md:48-51](), [README.md:33-34]()

---

# Page: Audio Processing Components

# Audio Processing Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- musetalk/utils/audio_processor.py

</details>



## Purpose and Scope

This document details the audio processing pipeline in the MuseTalk system, focusing on how audio inputs are processed, transformed, and prepared for the UNet model to enable high-fidelity lip synchronization. The audio processing components handle feature extraction using the Whisper model and prepare the temporal alignment between audio features and video frames.

For information about face detection and processing, see [Face Processing Components](#3.2). For details on how the processed audio features are used during inference, see [Inference Modes](#4).

## Audio Processor Overview

The MuseTalk system processes audio through the `AudioProcessor` class, which handles audio loading, feature extraction, and temporal alignment. The audio processing pipeline is critical for extracting meaningful speech features that drive the lip movement generation.

```mermaid
flowchart TD
    A["Audio Input (.wav)"] --> B["AudioProcessor"]
    B --> C["Load Audio (librosa)"]
    C --> D["Split into 30s Segments"]
    D --> E["Feature Extraction (Whisper)"]
    E --> F["Encoder Hidden States"]
    F --> G["Temporal Alignment"]
    G --> H["Frame-aligned Audio Features"]
    H --> I["UNet Model Input"]

    classDef component font-weight:bold;
    class B,E component;
```

Sources: [musetalk/utils/audio_processor.py:11-14]()

## Audio Processor Components

The `AudioProcessor` is initialized with a path to the Whisper feature extractor. By default, it uses the "openai/whisper-tiny" model, which offers a good balance between performance and computational efficiency.

```mermaid
classDiagram
    class AudioProcessor {
        +feature_extractor
        +__init__(feature_extractor_path)
        +get_audio_feature(wav_path, start_index, weight_dtype)
        +get_whisper_chunk(whisper_input_features, device, weight_dtype, whisper, librosa_length, fps, audio_padding_length_left, audio_padding_length_right)
    }

    class WhisperFeatureExtractor {
        +from_pretrained()
        +__call__()
    }

    class WhisperModel {
        +encoder()
    }

    AudioProcessor --> WhisperFeatureExtractor : uses
    AudioProcessor --> WhisperModel : processes with
```

Sources: [musetalk/utils/audio_processor.py:11-35]()

## Audio Feature Extraction Process

The audio feature extraction process involves several steps:

1. **Loading the audio file**: The system uses librosa to load the audio file at a 16kHz sampling rate, which is the required input format for the Whisper model.

2. **Segmenting the audio**: For long audio files, the processor splits the audio into 30-second segments to handle them efficiently.

3. **Feature extraction**: Each segment is processed using the Whisper feature extractor to obtain input features suitable for the Whisper encoder.

4. **Type conversion**: Features are optionally converted to a specific weight datatype for compatibility with the model's weights.

```mermaid
sequenceDiagram
    participant AP as "AudioProcessor"
    participant LB as "Librosa"
    participant FE as "Feature Extractor"
    
    Note over AP: get_audio_feature method
    AP->>LB: load(wav_path, sr=16000)
    LB-->>AP: audio_data, sampling_rate
    AP->>AP: Split into 30s segments
    loop For each segment
        AP->>FE: __call__(segment, return_tensors="pt")
        FE-->>AP: input_features
        AP->>AP: Convert to weight_dtype if needed
        AP->>AP: Append to features list
    end
    AP-->>AP: Return features and audio length
```

Sources: [musetalk/utils/audio_processor.py:15-35]()

## Whisper Integration

The MuseTalk system leverages the Whisper model's encoder to extract rich audio features that capture the semantic and phonetic aspects of speech. The integration process is handled by the `get_whisper_chunk` method:

1. The preprocessed audio features are passed to the Whisper encoder
2. The encoder extracts hidden states across different layers
3. These hidden states are stacked to create a multi-dimensional representation of audio features
4. Features from multiple 30-second segments are concatenated if necessary

This approach allows the system to capture both low-level acoustic properties and high-level semantic information from the speech signal.

```mermaid
flowchart TD
    A["Whisper Input Features"] --> B["Transfer to Device/Weight Type"]
    B --> C["Pass through Whisper Encoder"]
    C --> D["Extract Hidden States"]
    D --> E["Stack Hidden States (dim=2)"]
    E --> F["Concatenate Multiple Segments"]
    F --> G["Trim to Actual Audio Length"]
    G --> H["Add Padding"]
    H --> I["Create Frame-aligned Audio Prompts"]
    I --> J["Reshape for UNet Input"]
    
    subgraph "Whisper Encoder Processing"
        C
        D
        E
    end
    
    subgraph "Temporal Alignment"
        G
        H
        I
    end
```

Sources: [musetalk/utils/audio_processor.py:37-57]()

## Audio-Frame Alignment

One of the most critical aspects of the audio processing pipeline is aligning audio features with video frames. This alignment is essential for achieving accurate lip synchronization. The system handles this through several steps:

1. **Frame rate conversion**: The audio features (extracted at 50Hz) are aligned with video frames (typically at 25fps) using a conversion multiplier.

2. **Temporal padding**: The system adds padding at the beginning and end of the audio features to provide context for each frame.

3. **Feature windowing**: For each video frame, the system extracts a window of audio features centered on the frame's timestamp, with additional context from neighboring frames.

4. **Batch construction**: The aligned features are batched together for efficient processing by the UNet model.

```mermaid
flowchart LR
    subgraph "Input"
        A["Whisper Features<br>(50Hz)"]
        B["Video Frames<br>(25fps)"]
    end
    
    subgraph "Alignment Process"
        C["Calculate Conversion<br>Multiplier"]
        D["Add Temporal<br>Padding"]
        E["Extract Feature<br>Windows for Frames"]
        F["Reshape Audio<br>Prompts"]
    end
    
    subgraph "Output"
        G["Frame-aligned<br>Audio Features"]
    end
    
    A --> C
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
```

Sources: [musetalk/utils/audio_processor.py:58-94]()

## Technical Implementation Details

### Audio Feature Extraction Parameters

The `get_audio_feature` method loads and processes audio files with the following key parameters:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `wav_path` | Path to the input audio file | (Required) |
| `start_index` | Starting index for processing | 0 |
| `weight_dtype` | Data type for the output features | None |

Sources: [musetalk/utils/audio_processor.py:15-35]()

### Whisper Chunk Generation Parameters

The `get_whisper_chunk` method has several parameters that control the alignment and padding behavior:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `whisper_input_features` | Preprocessed audio features | (Required) |
| `device` | Device to run computation on | (Required) |
| `weight_dtype` | Data type for computation | (Required) |
| `whisper` | Whisper model instance | (Required) |
| `librosa_length` | Length of the audio in samples | (Required) |
| `fps` | Video frame rate | 25 |
| `audio_padding_length_left` | Number of context frames to add before each frame | 2 |
| `audio_padding_length_right` | Number of context frames to add after each frame | 2 |

The padding parameters are particularly important as they determine how much temporal context is provided for each frame, which directly impacts the quality of lip synchronization.

Sources: [musetalk/utils/audio_processor.py:37-94]()

## Audio Processing Pipeline Flow

The complete audio processing pipeline involves several transformations from raw audio to model-ready features:

```mermaid
graph TD
    A["Raw Audio <br>(.wav file)"] --> B["Librosa Loading <br>(16kHz)"]
    B --> C["30s Segmentation"]
    C --> D["Whisper Feature <br>Extraction"]
    D --> E["Whisper Encoder <br>Processing"]
    E --> F["Hidden State <br>Extraction"]
    F --> G["Segment <br>Concatenation"]
    G --> H["Temporal Padding"]
    H --> I["Frame Alignment"]
    I --> J["Window Extraction"]
    J --> K["Dimension <br>Rearrangement"]
    K --> L["UNet Input"]
    
    style A fill:white,stroke:black
    style B fill:white,stroke:black
    style C fill:white,stroke:black
    style D fill:white,stroke:black
    style E fill:white,stroke:black
    style F fill:white,stroke:black
    style G fill:white,stroke:black
    style H fill:white,stroke:black
    style I fill:white,stroke:black
    style J fill:white,stroke:black
    style K fill:white,stroke:black
    style L fill:white,stroke:black
```

Sources: [musetalk/utils/audio_processor.py:11-94]()

## Relationship with Other Components

The audio processing components interact with several other parts of the MuseTalk system:

```mermaid
flowchart TD
    A["Audio Files"] --> B["AudioProcessor"]
    B --> C["Whisper Features"]
    C --> D["UNet Model"]
    D --> E["Generated Face Latents"]
    
    F["Reference Video"] --> G["Face Detection"]
    G --> H["Face Landmarks"]
    H --> I["Face Cropping"]
    I --> J["VAE Encoding"]
    J --> K["Face Latents"]
    
    K --> D
    
    subgraph "Audio Processing Components"
        A
        B
        C
    end
    
    subgraph "Face Processing Components"
        F
        G
        H
        I
        J
        K
    end
    
    subgraph "Generation Components"
        D
        E
    end
```

The audio features generated by the `AudioProcessor` are combined with face latents in the UNet model to produce animated face latents that are synchronized with the audio.

Sources: [musetalk/utils/audio_processor.py:11-94]()

## Performance Considerations

The audio processing pipeline includes several optimizations to ensure efficient processing:

1. **Segmentation of long audio**: By processing audio in 30-second chunks, the system can handle arbitrarily long inputs without excessive memory usage.

2. **Batch processing**: Audio features are batched together for efficient GPU utilization.

3. **Minimal model size**: The use of the "whisper-tiny" model balances feature quality with computational efficiency.

4. **Selective hidden state extraction**: Rather than using the full Whisper output, the system extracts specific hidden states that are most relevant for lip synchronization.

These optimizations allow the system to process audio efficiently while maintaining high-quality lip synchronization.

Sources: [musetalk/utils/audio_processor.py:11-94]()

---

# Page: Face Processing Components

# Face Processing Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- assets/BBOX_SHIFT.md
- assets/demo/man/man.png
- assets/demo/musk/musk.png
- assets/demo/sit/sit.jpeg
- entrypoint.sh
- musetalk/utils/face_parsing/__init__.py
- musetalk/utils/preprocessing.py

</details>



This page documents the face processing subsystems in MuseTalk that handle detection, analysis, and segmentation of faces in video frames. These components are crucial for identifying facial regions, extracting landmarks, calculating bounding boxes, and generating masks for face blending. For information about how faces are blended with the original video, see [Image Blending System](#3.3).

## Overview

The face processing pipeline performs several critical functions:

1. Detecting faces in input video frames
2. Extracting facial landmarks for precise positioning
3. Calculating and optimizing face bounding boxes
4. Creating segmentation masks for natural blending

These components bridge the input processing stage with model inference and post-processing, enabling MuseTalk to produce synchronized talking face animations.

```mermaid
flowchart TD
    subgraph "Face Processing Pipeline"
        InputFrame["Input Video Frame"] --> FaceDetection["Face Detection"]
        InputFrame --> PoseEstimation["Pose Estimation"]
        FaceDetection --> InitialBBox["Initial Bounding Box"]
        PoseEstimation --> Landmarks["Facial Landmarks"]
        InitialBBox --> BBoxCalculation["Bounding Box Calculation"]
        Landmarks --> BBoxCalculation
        BBoxCalculation --> FinalBBox["Final Bounding Box"]
        FinalBBox --> FaceCropping["Face Cropping"]
        FaceCropping --> EncodedFace["Encoded Face (to VAE)"]
        InputFrame --> FaceParsing["Face Parsing"]
        FaceParsing --> MaskGeneration["Mask Generation"]
        MaskGeneration --> BlendingMask["Blending Mask (to Blending System)"]
    end
```

Sources: `musetalk/utils/preprocessing.py`, `musetalk/utils/face_parsing/__init__.py`

## Face Detection and Landmark Extraction

### Detection System

The face detection system employs two specialized models working in tandem:

1. **FaceAlignment**: Detects faces and provides initial bounding boxes
2. **DWPose**: Provides detailed pose estimation including facial landmarks

```mermaid
flowchart TD
    Input["Input Frame"] --> FaceDetector["FaceAlignment Model\n(LandmarksType._2D)"]
    Input --> PoseModel["DWPose Model\n(rtmpose-l)"]
    FaceDetector --> FaceBBox["Initial Face Bounding Box"]
    PoseModel --> Keypoints["Whole Body Keypoints"]
    Keypoints --> FaceLandmarks["Face Landmarks\n(indices 23-91)"]
    FaceLandmarks --> LandmarkBBox["Landmark-based Bounding Box"]
    FaceBBox --> BBoxSelection["Bounding Box Selection"]
    LandmarkBBox --> BBoxSelection
    BBoxSelection --> ShiftAdjustment["bbox_shift Adjustment"]
    ShiftAdjustment --> FinalBBox["Final Face Bounding Box"]
    FinalBBox --> FaceCrop["Face Crop"]
```

Sources: `musetalk/utils/preprocessing.py:1-24`, `musetalk/utils/preprocessing.py:41-136`

### Landmark-Based Bounding Box Calculation

The system leverages facial landmarks (particularly points 28, 29, and 30) to calculate an optimal bounding box:

```python
# Calculate upper bound using landmark points and bbox_shift parameter
half_face_coord = face_land_mark[29]
half_face_coord[1] = upperbondrange + half_face_coord[1]  # Apply bbox_shift
half_face_dist = np.max(face_land_mark[:,1]) - half_face_coord[1]
upper_bond = half_face_coord[1] - half_face_dist

# Create final bounding box
f_landmark = (np.min(face_land_mark[:, 0]), int(upper_bond), 
              np.max(face_land_mark[:, 0]), np.max(face_land_mark[:,1]))
```

Key landmarks used:
- Landmark 28: Upper reference point
- Landmark 29: Middle reference point 
- Landmark 30: Lower reference point (closer to mouth)

The bounding box dimensions are determined using:
- **Left**: Minimum x-coordinate of all facial landmarks
- **Right**: Maximum x-coordinate of all facial landmarks
- **Bottom**: Maximum y-coordinate of all facial landmarks
- **Top**: Calculated based on facial proportions and adjusted by bbox_shift

Sources: `musetalk/utils/preprocessing.py:113-123`

### The bbox_shift Parameter

The `bbox_shift` parameter is crucial for controlling how audio features affect face generation:

| Value Range | Effect on Animation |
|-------------|---------------------|
| Negative values (-9 to 0) | Decreases mouth openness, emphasizes facial details |
| Positive values (0 to +9) | Increases mouth openness, enhances lip sync |

During preprocessing, the system automatically analyzes facial landmarks to suggest an appropriate value range:

```
********************************************bbox_shift parameter adjustment**********************************************************
Total frame:「838」 Manually adjust range : [ -9~9 ] , the current value: 0
*************************************************************************************************************************************
```

The bbox_shift parameter directly impacts how much of the face is included in the processing region, which affects how the model balances lip synchronization with overall facial appearance.

Sources: `musetalk/utils/preprocessing.py:118-119`, `assets/BBOX_SHIFT.md:1-26`

## Face Parsing System

The face parsing component segments facial regions to create masks for blending generated faces with original frames.

### BiSeNet Face Parsing Model

The system uses a BiSeNet model specifically trained for facial segmentation:

```mermaid
flowchart TD
    InputFace["Cropped Face"] --> PreProcess["Image Preprocessing\n(resize, normalize)"]
    PreProcess --> BiSeNetModel["BiSeNet Segmentation Model"]
    BiSeNetModel --> RawParsing["Raw Parsing Map\n(facial region labels)"]
    RawParsing --> MaskModeSelection["Mask Mode Selection"]
    MaskModeSelection --> RawMode["Raw Mode\n(face + lips)"]
    MaskModeSelection --> JawMode["Jaw Mode\n(with cheek adjustment)"]
    MaskModeSelection --> NeckMode["Neck Mode\n(includes neck)"]
    
    CheekParams["Cheek Width Parameters\n(left_cheek_width, right_cheek_width)"] --> JawMode
    CustomKernels["Custom Kernels\n(dilation, erosion)"] --> JawMode
    
    RawMode --> BinaryMask["Binary Mask Creation"]
    JawMode --> BinaryMask
    NeckMode --> BinaryMask
    BinaryMask --> FinalMask["Final Parsing Mask"]
```

Sources: `musetalk/utils/face_parsing/__init__.py:7-14`, `musetalk/utils/face_parsing/__init__.py:59-69`

### Mask Modes

The face parsing system offers three mask modes for different blending requirements:

1. **Raw Mode**: Basic face and lips regions (segments 1, 11, 12, 13)
   ```python
   parsing[np.isin(parsing, [1, 11, 12, 13])] = 255
   parsing[np.where(parsing!=255)] = 0
   ```

2. **Jaw Mode**: Face with customized cheek width
   ```python
   face_region = np.isin(parsing, [1])*255
   face_region = face_region.astype(np.uint8)
   original_dilated = cv2.dilate(face_region, self.kernel, iterations=1)
   eroded = cv2.erode(original_dilated, self.cheek_kernel, iterations=2)
   face_region = cv2.bitwise_and(eroded, self.cheek_mask)
   face_region = cv2.bitwise_or(face_region, cv2.bitwise_and(original_dilated, ~self.cheek_mask))
   ```

3. **Neck Mode**: Includes neck area (segments 1, 11, 12, 13, 14)
   ```python
   parsing[np.isin(parsing, [1, 11, 12, 13, 14])] = 255
   parsing[np.where(parsing!=255)] = 0
   ```

Sources: `musetalk/utils/face_parsing/__init__.py:93-108`

### Customizable Cheek Width

The face parsing system allows precise control over cheek width in the blending mask:

```python
def __init__(self, left_cheek_width=80, right_cheek_width=80):
    # ...
    self.cheek_mask = self._create_cheek_mask(left_cheek_width=left_cheek_width, 
                                             right_cheek_width=right_cheek_width)

def _create_cheek_mask(self, left_cheek_width=80, right_cheek_width=80):
    """Create cheek area mask (1/4 area on both sides)"""
    mask = np.zeros((512, 512), dtype=np.uint8)
    center = 512 // 2
    cv2.rectangle(mask, (0, 0), (center - left_cheek_width, 512), 255, -1)    # Left cheek
    cv2.rectangle(mask, (center + right_cheek_width, 0), (512, 512), 255, -1)  # Right cheek
    return mask
```

This allows fine-tuning of blending results for different face shapes:
- `left_cheek_width`: Distance from center to left cheek boundary
- `right_cheek_width`: Distance from center to right cheek boundary

The system also uses specialized kernels for dilation and erosion to create natural face contours in the mask.

Sources: `musetalk/utils/face_parsing/__init__.py:11-49`, `musetalk/utils/face_parsing/__init__.py:51-57`

## Integration with the MuseTalk Pipeline

The face processing components integrate with the broader MuseTalk system, connecting input processing, model inference, and post-processing stages.

```mermaid
flowchart LR
    VideoInput["Input Video"] --> FaceProcessing["Face Processing Components"]
    AudioInput["Input Audio"] --> AudioProcessing["Audio Processing"]
    
    subgraph "Face Processing Components"
        direction TB
        FaceProcessing --> FaceDetection["FaceAlignment Model"]
        FaceProcessing --> PoseEstimation["DWPose Model"]
        FaceDetection --> BBoxCalc["Bounding Box Calculation"]
        PoseEstimation --> LandmarkExtraction["Landmark Extraction"]
        LandmarkExtraction --> BBoxCalc
        BBoxCalc --> FaceCropping["Face Cropping"]
        FaceProcessing --> FaceParsing["BiSeNet Face Parsing"]
        FaceParsing --> MaskGeneration["Blending Mask Generation"]
    end
    
    FaceCropping --> VAEEncoder["VAE Encoder"]
    AudioProcessing --> WhisperModel["Whisper Model"]
    WhisperModel --> AudioFeatures["Audio Features"]
    VAEEncoder --> FaceLatents["Face Latents"]
    
    FaceLatents --> UNetModel["MuseTalk UNet Model"]
    AudioFeatures --> UNetModel
    UNetModel --> GeneratedLatents["Generated Face Latents"]
    GeneratedLatents --> VAEDecoder["VAE Decoder"]
    VAEDecoder --> GeneratedFaces["Generated Faces"]
    
    GeneratedFaces --> ImageBlending["Image Blending System"]
    MaskGeneration --> ImageBlending
    VideoInput --> ImageBlending
    ImageBlending --> OutputVideo["Output Video"]
    AudioInput --> OutputVideo
```

Sources: `musetalk/utils/preprocessing.py`, `musetalk/utils/face_parsing/__init__.py`

### Operation in Different Inference Modes

The face processing components operate differently in the two inference modes:

#### Normal Inference Mode
- Processes all video frames in batch
- Calculates bounding boxes and extracts faces for the entire video
- Generates masks for offline blending

#### Real-time Inference Mode
- Performs avatar preparation to extract facial information
- Uses pre-computed face data for streaming inference
- Creates masks on-the-fly for real-time blending

In both modes, the face processing parameters (`bbox_shift` and cheek width) can be adjusted to optimize results for different faces and scenarios.

Sources: `musetalk/utils/preprocessing.py:43-136`

## Parameter Tuning

For optimal results, the face processing components offer several adjustable parameters:

| Parameter | Purpose | Typical Range | Effect |
|-----------|---------|--------------|--------|
| `bbox_shift` | Adjust upper boundary of face bounding box | -9 to +9 | Controls mouth openness and lip sync |
| `left_cheek_width` | Control left cheek boundary | 50-100 pixels | Affects blending on left cheek |
| `right_cheek_width` | Control right cheek boundary | 50-100 pixels | Affects blending on right cheek |

These parameters can be tuned to achieve better results for different face shapes and animation requirements.

Sources: `musetalk/utils/preprocessing.py:118-119`, `musetalk/utils/face_parsing/__init__.py:11-13`, `assets/BBOX_SHIFT.md:1-26`

---

# Page: Image Blending System

# Image Blending System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- musetalk/utils/blending.py

</details>



The Image Blending System is a critical component in MuseTalk that seamlessly integrates AI-generated facial expressions with original video frames. This system ensures that synthesized facial movements appear natural by creating sophisticated blending masks and applying them to combine generated faces with the original video content.

For information about how faces are detected and landmarks are extracted, which provide inputs to this system, see [Face Processing Components](#3.2).

## System Overview

```mermaid
flowchart TD
    OI["Original Frame"] --> FD["Face Detection"]
    FD --> FB["Face Bounding Box"]
    
    FB --> ECB["Expanded Crop Box"]
    OI --> CR["Cropped Region"]
    ECB --> CR
    
    CR --> FP["Face Parsing"]
    FP --> FM["Face Mask"]
    FM --> BM["Blending Mask"]
    
    GF["Generated Face"] --> BP["Blending Process"]
    BM --> BP
    OI --> BP
    
    BP --> BO["Blended Output Frame"]
```

The blending system takes three primary inputs:
1. Original video frame 
2. Generated face image (produced by the MuseTalk model)
3. Face bounding box coordinates (from face detection)

It then creates a specialized mask using face parsing techniques and applies this mask to blend the generated face seamlessly into the original frame.

Sources: [musetalk/utils/blending.py:35-93]()

## Core Functions

### Crop Box Calculation

The `get_crop_box` function expands the face bounding box to include surrounding context:

```mermaid
flowchart LR
    FB["Face Box\n(x, y, x1, y1)"] --> CT["Calculate Center\n(x_c, y_c)"]
    CT --> DM["Determine Max Dimension\nmax(width, height)"]
    DM --> SC["Scale by Expansion Factor\n(expand parameter)"]
    SC --> CB["Create Expanded Box\n(x_c-s, y_c-s, x_c+s, y_c+s)"]
```

The expanded box ensures that the blending has enough context to create natural transitions between the generated face and the original image.

Sources: [musetalk/utils/blending.py:7-13]()

### Face Segmentation

The `face_seg` function generates a mask for facial features:

```mermaid
flowchart LR
    II["Input Image"] --> FP["Face Parsing Model\n(fp parameter)"]
    FP --> SM["Segmentation Result"]
    SM --> |"If None"| ER["Error: No Person Segment"]
    SM --> |"If Valid"| RS["Resize to Match Input"]
    RS --> OM["Output Mask"]
```

This function uses an external face parsing model to identify which parts of the image correspond to facial features. The resulting mask is essential for determining where to apply the generated face content.

Sources: [musetalk/utils/blending.py:16-32]()

### Main Blending Process

The complete blending operation is performed by the `get_image` function:

```mermaid
flowchart TD
    OI["Original Image"] --> CV1["Convert to PIL"]
    GF["Generated Face"] --> CV2["Convert to PIL"]
    FB["Face Box"] --> CB["Calculate Crop Box\n(get_crop_box)"]
    
    CV1 --> CR["Crop Face Region\n(body.crop)"]
    CB --> CR
    
    CR --> FS["Face Segmentation\n(face_seg)"]
    FS --> MSK["Create Mask for Face Area"]
    MSK --> MOD["Apply Upper Boundary Ratio\n(keep lower face part)"]
    MOD --> BLR["Gaussian Blur Mask\n(smooth edges)"]
    
    CR --> PST["Paste Generated Face"]
    CV1 --> FNL["Final Blending\n(body.paste with mask)"]
    PST --> FNL
    BLR --> FNL
    
    FNL --> CNV["Convert Back to NumPy"]
    CNV --> OUT["Output Blended Image"]
```

This process converts data between NumPy arrays and PIL images, creates and refines masks, and uses PIL's paste operation with an alpha mask to achieve seamless blending.

Sources: [musetalk/utils/blending.py:35-93]()

## Mask Creation Process

The mask creation is a crucial step that determines blending quality:

```mermaid
flowchart TD
    CR["Cropped Face Region"] --> FS["Face Parsing"]
    FS --> SM["Segmentation Mask"]
    SM --> CS["Crop to Face Area"]
    
    CS --> NM["New Empty Mask Image"]
    NM --> PM["Paste Face Mask"]
    
    PM --> UB["Calculate Upper Boundary\n(height * upper_boundary_ratio)"]
    UB --> MM["Modified Mask\n(keeps lower face portion)"]
    
    MM --> GB["Gaussian Blur\n(blur_kernel_size = 5% of image width)"]
    GB --> FM["Final Blending Mask"]
```

Key steps in this process:
1. Create a facial segmentation mask using face parsing
2. Crop the mask to match the detected face area
3. Apply the upper boundary ratio to focus on the lower portion of the face (mouth area)
4. Apply Gaussian blur to ensure smooth transitions at the edges

Sources: [musetalk/utils/blending.py:64-84]()

## Optimized Blending for Video Processing

For efficient processing of video frames, especially in real-time applications, the system provides optimization functions:

```mermaid
flowchart LR
    subgraph "One-time Preparation"
        OI1["Original Image"] --> GPM["get_image_prepare_material"]
        FB["Face Box"] --> GPM
        FP["Face Parsing Model"] --> GPM
        GPM --> MA["Mask Array"]
        GPM --> CB["Crop Box"]
    end
    
    subgraph "Per-Frame Processing"
        OI2["Original Image"] --> GIB["get_image_blending"]
        GF["Generated Face"] --> GIB
        FB2["Face Box"] --> GIB
        MA --> GIB
        CB --> GIB
        GIB --> BO["Blended Output"]
    end
```

This two-step approach significantly improves performance:
1. `get_image_prepare_material`: Handles the computationally intensive mask generation (run once)
2. `get_image_blending`: Performs the actual blending using pre-computed masks (run for each frame)

This optimization is particularly important for real-time inference. For more details on real-time processing, see [Real-time Inference](#4.2).

Sources: [musetalk/utils/blending.py:96-136]()

## Key Parameters

The blending system offers several parameters for fine-tuning:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `expand` | 1.5 | Controls how much to expand the face bounding box. Higher values include more surrounding context. |
| `upper_boundary_ratio` | 0.5 | Determines which portion of the face is included in the blending mask. Lower values focus more on the mouth area. |
| `mode` | "raw" | Specifies the face parsing mode. |
| `blur_kernel_size` | Calculated | Determines the smoothness of mask edges. Calculated as 5-10% of the cropped image width. |

Adjusting these parameters can help optimize the blending for different faces and scenarios. For example, increasing `expand` helps with larger faces, while adjusting `upper_boundary_ratio` can help focus the animation on specific facial areas.

Sources: [musetalk/utils/blending.py:35-49](), [musetalk/utils/blending.py:81-82](), [musetalk/utils/blending.py:134-135]()

## Technical Implementation Details

### Blending Mechanism

The actual blending uses PIL's `paste` operation with the created mask:

```python
# Paste the face onto the cropped region
face_large.paste(face, (x - x_s, y - y_s, x1 - x_s, y1 - y_s))

# Paste the cropped region back to the original image using the mask
body.paste(face_large, crop_box[:2], mask_image)
```

The mask controls the transparency of each pixel during blending, creating smooth transitions between the generated face and the original image.

Sources: [musetalk/utils/blending.py:87-89]()

### Gaussian Blur for Smooth Transitions

The system applies Gaussian blur to the mask edges to ensure natural transitions:

```python
blur_kernel_size = int(0.05 * ori_shape[0] // 2 * 2) + 1
mask_array = cv2.GaussianBlur(np.array(modified_mask_image), (blur_kernel_size, blur_kernel_size), 0)
```

The kernel size is dynamically calculated based on the image dimensions, typically around 5% of the image width. This ensures that the blending appears natural regardless of image resolution.

Sources: [musetalk/utils/blending.py:81-82]()

## Integration with MuseTalk Pipeline

```mermaid
flowchart TD
    AI["Audio Input"] --> WhisperModel["Whisper Model\n(Audio Processing)"]
    WhisperModel --> AudioFeatures["Audio Features"]
    
    VI["Video Input"] --> FaceDetection["Face Detection\n(Face Processing)"]
    FaceDetection --> FaceBox["Face Bounding Box"]
    
    FaceBox --> FaceCrop["Face Cropping"]
    FaceCrop --> VAEEncode["VAE Encoding"]
    
    AudioFeatures --> UNetModel["UNet Model"]
    VAEEncode --> UNetModel
    
    UNetModel --> Latents["Predicted Latents"]
    Latents --> VAEDecode["VAE Decoding"]
    VAEDecode --> GeneratedFace["Generated Face"]
    
    GeneratedFace --> ImageBlending["Image Blending System\n(blending.py)"]
    FaceBox --> ImageBlending
    VI --> ImageBlending
    
    FaceParsing["Face Parsing\n(Face Processing)"] --> ImageBlending
    
    ImageBlending --> OutputVideo["Final Output Video"]
```

The Image Blending System represents the final stage in the MuseTalk pipeline. It receives:
1. Generated face frames from the VAE decoder
2. Face bounding boxes from the face detection component
3. Original video frames from the input video

The system then produces the final output frames with the synthesized facial expressions seamlessly integrated with the original content.

Sources: [musetalk/utils/blending.py:35-93]()

## Summary

The Image Blending System is a sophisticated component that ensures realistic integration of generated facial expressions with original video frames. Through carefully constructed masks and blending techniques, it maintains the natural appearance of the subject while allowing for expressive facial animations driven by audio input.

The system balances quality and performance through:
- Precise face segmentation masks
- Controlled blending using upper boundary ratio
- Smooth transitions via Gaussian blur
- Performance optimizations for video processing

These features make the Image Blending System suitable for both offline video dubbing and interactive real-time applications.

---

# Page: Inference Modes

# Inference Modes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- inference.sh

</details>



MuseTalk provides two distinct inference modes, each designed for different use cases and performance requirements. This page explains how these modes work, their configuration options, command-line usage, and provides guidance on when to use each mode.

For information about the user interfaces that utilize these inference modes, see [User Interfaces](#5).

## Overview of Inference Modes

MuseTalk supports two primary inference modes:

1. **Normal Inference Mode**: Batch processing for high-quality offline dubbing
2. **Real-time Inference Mode**: Streaming processing for interactive applications

```mermaid
flowchart TB
    User["User"] --> InferenceScript["inference.sh"]
    InferenceScript --> VersionCheck{"Version?"}
    VersionCheck -->|"v1.0"| ModelV1["models/musetalk/pytorch_model.bin"]
    VersionCheck -->|"v1.5"| ModelV15["models/musetalkV15/unet.pth"]
    ModelV1 --> ModeCheck{"Mode?"}
    ModelV15 --> ModeCheck
    ModeCheck -->|"normal"| Normal["scripts.inference"]
    ModeCheck -->|"realtime"| Realtime["scripts.realtime_inference"]
    Normal --> TestYAML["configs/inference/test.yaml"]
    Realtime --> RealtimeYAML["configs/inference/realtime.yaml"]
    TestYAML --> NormalOutput["Batch Processed Output"]
    RealtimeYAML --> RealtimeOutput["Real-time Output"]
```

Sources: [inference.sh:1-73]()

## Normal Inference Mode

Normal inference mode processes entire videos in batch, offering high-quality dubbing but requiring complete processing time before results are available. It's ideal for pre-recorded content where real-time performance isn't required.

### Configuration

The normal inference mode uses `configs/inference/test.yaml` for configuration, including:

- `video_path`: Path to the input video, image file, or directory of images
- `audio_path`: Path to the input audio file
- `bbox_shift`: Parameter to adjust mouth openness (positive values increase openness)
- `face_det_batch_size`: Batch size for face detection
- `fs_input_size`: Input size for face segmentation
- `det_face_scale`: Face scale factor for detection

### Normal Inference Workflow

```mermaid
flowchart TB
    Input[/"Input Video & Audio"/] --> scripts_inference["scripts/inference.py"]
    scripts_inference --> face_detector["face_detector.get_landmarks()"]
    scripts_inference --> audio_processor["audio_processor.get_feature()"]
    face_detector --> FaceCropper["Face Cropping"]
    FaceCropper --> vae_encoder["VAEModel.encode()"]
    audio_processor --> whisper_model["WhisperModel.get_feature()"]
    vae_encoder --> unet_model["UNetModel.forward()"]
    whisper_model --> unet_model
    unet_model --> vae_decoder["VAEModel.decode()"]
    vae_decoder --> FaceGenerator["Generated Faces"]
    FaceGenerator --> image_blending["image_blending.blend_images()"]
    face_detector --> image_blending
    Input --> image_blending
    image_blending --> OutputVideo["Final Output Video"]
    audio_processor --> OutputVideo
```

Sources: [README.md:269-320](), [scripts/inference.py]()

### Command-line Usage

For MuseTalk 1.5 (recommended):
```bash
sh inference.sh v1.5 normal
```

For MuseTalk 1.0:
```bash
sh inference.sh v1.0 normal
```

For Windows systems:
```bash
python -m scripts.inference --inference_config configs\inference\test.yaml --result_dir results\test --unet_model_path models\musetalkV15\unet.pth --unet_config models\musetalkV15\musetalk.json --version v15 --ffmpeg_path <path_to_ffmpeg>
```

Sources: [inference.sh:20-55](), [README.md:273-294]()

## Real-time Inference Mode

Real-time inference mode is designed for interactive applications and streaming scenarios. It consists of two phases:

1. **Avatar Preparation**: A one-time process to prepare the reference face
2. **Streaming Inference**: Processing audio input in real-time to generate synchronized face movements

This mode can achieve 30+ FPS on high-end GPUs like NVIDIA Tesla V100.

### Configuration

The real-time inference mode uses `configs/inference/realtime.yaml` for configuration, including:

- `video_path`: Path to the reference video for avatar preparation
- `audio_clips`: Directory containing audio clips for streaming inference
- `preparation`: Boolean flag to enable/disable avatar preparation phase
- `fps`: Frames per second for rendering (default: 25)

### Real-time Inference Workflow

```mermaid
flowchart TB
    subgraph "Avatar Preparation"
        RefVideo["Reference Video"] --> face_detector["face_detector.get_landmarks()"]
        face_detector --> FaceCropper["Face Cropping"]
        FaceCropper --> vae_encoder["VAEModel.encode()"]
        face_detector --> face_parser["face_parsing.get_mask()"]
        face_parser --> BlendMaskGen["Blending Mask Generation"]
        vae_encoder --> SavedLatents["Saved Face Latents"]
        BlendMaskGen --> SavedMasks["Saved Blending Masks"]
    end
    
    subgraph "Real-time Processing"
        AudioInput["Audio Input Stream"] --> audio_processor["audio_processor.get_feature()"]
        audio_processor --> whisper_model["WhisperModel.get_feature()"]
        SavedLatents --> unet_model["UNetModel.forward()"]
        whisper_model --> unet_model
        unet_model --> vae_decoder["VAEModel.decode()"]
        vae_decoder --> FaceGenerator["Generated Faces"]
        FaceGenerator --> image_blending["image_blending.blend_images()"]
        SavedMasks --> image_blending
        image_blending --> RealTimeOutput["Real-time Output"]
    end
```

Sources: [scripts/realtime_inference.py](), [README.md:321-331]()

### Command-line Usage

For MuseTalk 1.5 (recommended):
```bash
sh inference.sh v1.5 realtime
```

For MuseTalk 1.0:
```bash
sh inference.sh v1.0 realtime
```

For faster generation without saving intermediate images:
```bash
python -m scripts.realtime_inference --inference_config configs/inference/realtime.yaml --skip_save_images
```

Sources: [inference.sh:56-70](), [README.md:297-331]()

## Comparison of Inference Modes

| Feature | Normal Inference | Real-time Inference |
|---------|------------------|---------------------|
| Processing Style | Batch processing of entire video | Streaming with pre-prepared avatar |
| Configuration File | configs/inference/test.yaml | configs/inference/realtime.yaml |
| Primary Use Case | High-quality offline dubbing | Live applications requiring immediate response |
| Preparation Step | Not required | Required (one-time avatar preparation) |
| Performance | Processing entire video at once | 30fps+ on NVIDIA Tesla V100 |
| Script | scripts.inference.py | scripts.realtime_inference.py |
| Output Quality | Highest possible quality | Optimized for real-time performance |
| Memory Usage | Higher (processes all frames) | Lower (streaming processing) |

Sources: [README.md:269-331](), [inference.sh:1-73]()

## Performance and Usage Recommendations

### Hardware Requirements

- **Normal Inference**: Any NVIDIA GPU with at least 4GB VRAM (higher VRAM allows larger batch sizes)
- **Real-time Inference**: NVIDIA GPU with at least 8GB VRAM recommended for 30+ FPS

### Best Practices

1. **For Normal Inference**:
   - Use input videos with 25fps (same as model training) for optimal results
   - Adjust `bbox_shift` parameter to fine-tune mouth openness
   - For longer videos, ensure sufficient disk space for intermediate frames

2. **For Real-time Inference**:
   - Always set `preparation` to `True` when processing a new avatar
   - After preparation, set `preparation` to `False` for generating more videos with the same avatar
   - Use `--skip_save_images` flag for better performance if intermediate frames aren't needed

3. **Version Selection**:
   - MuseTalk 1.5 is recommended over 1.0 for better quality in both modes
   - v1.5 integrates perceptual loss, GAN loss, and sync loss for improved results
   - v1.5 uses a two-stage training strategy and spatio-temporal data sampling

Sources: [README.md:23-26](), [README.md:321-331]()

## Web Interface for Real-time Inference

MuseTalk provides a Gradio web interface that primarily uses the real-time inference mode. The web interface allows for:

- Visual parameter adjustment
- First frame generation for parameter tuning before full rendering
- Real-time progress tracking

For more details on using the web interface, see [Gradio Web Interface](#5.2).

Sources: [README.md:332-344](), [app.py]()

---

# Page: Normal Inference

# Normal Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- configs/inference/test.yaml
- inference.sh
- scripts/inference.py

</details>



Normal Inference is the batch processing mode in MuseTalk that generates talking head videos from a reference video and a driving audio file. Unlike real-time inference (see [Real-time Inference](#4.2)), normal inference processes the entire video at once, which allows for higher quality outputs at the expense of immediate interactivity.

## 1. Overview of Normal Inference

Normal inference in MuseTalk follows a pipeline approach where a reference video and a target audio are processed to create a video where the person appears to be speaking the audio content. This mode is suitable for non-interactive applications where processing time is less critical than output quality.

```mermaid
flowchart TD
    subgraph "Input Processing"
        Video["Reference Video"] --> FaceDetect["Face Detection & Landmarks"]
        Audio["Driving Audio"] --> AudioProc["Audio Feature Extraction"]
        FaceDetect --> BBox["Bounding Box Extraction"]
        BBox --> Crop["Face Cropping"]
        AudioProc --> WhisperFeatures["Whisper Features"]
    end

    subgraph "Model Inference"
        Crop --> VAEEncode["VAE Encoding"]
        VAEEncode --> Latents["Face Latents"]
        WhisperFeatures --> BatchProc["Batch Processing"]
        Latents --> BatchProc
        BatchProc --> PredLatents["Predicted Latents"]
        PredLatents --> VAEDecode["VAE Decoding"]
        VAEDecode --> GenFaces["Generated Faces"]
    end

    subgraph "Post-Processing"
        GenFaces --> Blending["Face Blending"]
        BBox --> Blending
        Video --> Frames["Original Frames"]
        Frames --> Blending
        Blending --> OutputFrames["Output Frames"]
        OutputFrames --> VideoGen["Video Generation"]
        Audio --> VideoGen
        VideoGen --> FinalVideo["Final Video"]
    end
```

Sources: [scripts/inference.py:30-249](), [inference.sh:1-72]()

## 2. Configuration and Setup

### 2.1 Required Files

Normal inference requires the following key files:

| Component | File Path | Purpose |
|-----------|-----------|---------|
| Inference Script | `scripts/inference.py` | Main Python script for normal inference |
| Shell Wrapper | `inference.sh` | Command-line interface for running inference |
| Configuration | `configs/inference/test.yaml` | Task configuration for inference |
| UNet Model | Various based on version | Pre-trained model weights |
| VAE Model | Various based on version | For image encoding/decoding |
| Whisper Model | `./models/whisper` | For audio processing |

Sources: [scripts/inference.py:43-67](), [inference.sh:26-62]()

### 2.2 Configuration Format

The inference tasks are defined in a YAML configuration file. Each task specifies a reference video and driving audio path, with optional parameters for adjusting results.

Example configuration (`test.yaml`):

```yaml
task_0:
 video_path: "data/video/yongen.mp4"
 audio_path: "data/audio/yongen.wav"

task_1:
 video_path: "data/video/yongen.mp4"
 audio_path: "data/audio/eng.wav"
 bbox_shift: -7
```

Each task definition can include:
- `video_path`: Path to reference video or image
- `audio_path`: Path to driving audio
- `bbox_shift`: (Optional) Adjustment to bounding box position
- `result_name`: (Optional) Custom name for the output file

Sources: [configs/inference/test.yaml:1-11](), [scripts/inference.py:87-96]()

## 3. Normal Inference Process

```mermaid
sequenceDiagram
    participant Main as "main()"
    participant Load as "load_all_model()"
    participant AudioProc as "AudioProcessor"
    participant FaceParse as "Face Processing"
    participant Inference as "Inference Loop"
    participant Blending as "Image Blending"
    participant Video as "Video Generation"

    Main->>Load: Load models (vae, unet, pe)
    Main->>AudioProc: Process audio features
    AudioProc->>AudioProc: get_audio_feature()
    AudioProc->>AudioProc: get_whisper_chunk()
    Main->>FaceParse: Extract faces & landmarks
    FaceParse->>FaceParse: get_landmark_and_bbox()
    FaceParse->>FaceParse: Crop faces
    FaceParse->>Main: Return coordinates & frames
    Main->>Main: Generate input latents with VAE
    Main->>Inference: Batch process frames
    Inference->>Inference: Run UNet inference
    Inference->>Inference: Decode VAE latents
    Inference->>Main: Return generated frames
    Main->>Blending: Blend generated faces
    Blending->>Blending: get_image()
    Blending->>Main: Return blended frames
    Main->>Video: Generate output video
    Video->>Video: ffmpeg processing
    Video->>Main: Return final video with audio
```

Sources: [scripts/inference.py:30-248]()

### 3.1 Key Processing Steps

1. **Model Loading**: Loads the VAE, UNet, and position embedding models based on the specified version
2. **Audio Processing**: Extracts audio features using Whisper model
3. **Face Detection**: Detects faces and extracts bounding boxes and landmarks
4. **Face Encoding**: Encodes cropped faces into latent representations using VAE
5. **Batch Inference**: Processes frames in batches through the UNet model
6. **Face Generation**: Generates modified faces based on audio features
7. **Blending**: Blends generated faces with original frames
8. **Video Generation**: Assembles final video with audio using FFmpeg

Sources: [scripts/inference.py:42-67](), [scripts/inference.py:137-149](), [scripts/inference.py:156-160](), [scripts/inference.py:166-176](), [scripts/inference.py:183-206](), [scripts/inference.py:210-227](), [scripts/inference.py:230-238]()

## 4. Command Line Usage

The normal inference mode can be invoked using the `inference.sh` script:

```bash
sh inference.sh <version> normal
```

Where `<version>` can be either `v1.0` or `v1.5`.

Example:
```bash
sh inference.sh v1.5 normal
```

This command runs normal inference using MuseTalk v1.5 with the default configuration file (`configs/inference/test.yaml`).

Sources: [inference.sh:1-72]()

## 5. Key Parameters and Options

The normal inference script supports various command-line arguments to customize the process:

```mermaid
graph LR
    subgraph "inference.py Parameters"
        Args["ArgumentParser"] --> Basic["Basic Settings"]
        Args --> Model["Model Settings"]
        Args --> Process["Processing Options"]
        Args --> Output["Output Settings"]
        
        Basic --> |"--gpu_id"| GPU["GPU Selection"]
        Basic --> |"--ffmpeg_path"| FFMPEG["FFmpeg Path"]
        Basic --> |"--inference_config"| Config["Config File"]
        
        Model --> |"--unet_model_path"| UNetPath["UNet Model Path"]
        Model --> |"--vae_type"| VAEType["VAE Type"]
        Model --> |"--whisper_dir"| WhisperDir["Whisper Model Dir"]
        Model --> |"--version"| Version["Model Version"]
        
        Process --> |"--batch_size"| BatchSize["Batch Size"]
        Process --> |"--use_float16"| Float16["Use Float16"]
        Process --> |"--bbox_shift"| BBoxShift["Bounding Box Shift"]
        Process --> |"--extra_margin"| Margin["Extra Margin"]
        
        Output --> |"--result_dir"| ResultDir["Result Directory"]
        Output --> |"--parsing_mode"| ParseMode["Parsing Mode"]
        Output --> |"--left_cheek_width"| LeftCheek["Left Cheek Width"]
        Output --> |"--right_cheek_width"| RightCheek["Right Cheek Width"]
    end
```

Sources: [scripts/inference.py:251-275]()

### 5.1 Critical Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `--inference_config` | `configs/inference/test_img.yaml` | Path to task configuration file |
| `--unet_model_path` | `./models/musetalkV15/unet.pth` | Path to UNet model weights |
| `--result_dir` | `./results` | Directory for output results |
| `--batch_size` | `8` | Batch size for processing frames |
| `--use_float16` | `False` | Enable half-precision for faster inference |
| `--bbox_shift` | `0` | Bounding box adjustment (only for v1.0) |
| `--version` | `v15` | Model version to use (`v1` or `v15`) |

Sources: [scripts/inference.py:251-275]()

### 5.2 Version-Specific Parameters

MuseTalk supports two model versions with different parameters:

| Feature | v1.0 | v1.5 |
|---------|------|------|
| Model File | `pytorch_model.bin` | `unet.pth` |
| Bbox Shift | Configurable per task | Fixed to 0 |
| Blending | Standard blending | Enhanced with configurable cheek widths |
| Face Parsing | Basic parsing | Configurable parsing modes |

Sources: [scripts/inference.py:71-77](), [scripts/inference.py:93-96](), [scripts/inference.py:222-226](), [inference.sh:35-44]()

## 6. Performance Optimization

### 6.1 Batch Processing

Normal inference processes frames in batches to improve performance. The batch size can be adjusted with the `--batch_size` parameter:

```mermaid
graph TD
    subgraph "Batch Processing"
        Input["Input Frames"] --> Split["Split Into Batches"]
        Split --> Batch1["Batch 1"]
        Split --> Batch2["Batch 2"]
        Split --> BatchN["Batch N..."]
        
        Batch1 --> Process["UNet Processing"]
        Batch2 --> Process
        BatchN --> Process
        
        Process --> Combine["Combine Results"]
        Combine --> Output["Output Frames"]
    end
```

Larger batch sizes generally improve performance but require more GPU memory.

Sources: [scripts/inference.py:183-197](), [scripts/inference.py:199-206]()

### 6.2 Float16 Precision

Using half-precision floating point (`--use_float16`) can significantly speed up inference with minimal quality loss:

```python
if args.use_float16:
    pe = pe.half()
    vae.vae = vae.vae.half()
    unet.model = unet.model.half()
```

Sources: [scripts/inference.py:52-56]()

### 6.3 Coordinate Caching

The face detection process can be time-consuming. The system allows saving and reusing face coordinates:

```
--use_saved_coord: Use saved coordinates to save time
--saved_coord: Save coordinates for future use
```

Sources: [scripts/inference.py:151-160](), [scripts/inference.py:268-269]()

## 7. Practical Usage Tips

1. **Multiple Tasks**: Configure multiple tasks in a single YAML file to process them in sequence
2. **Input Types**: The system accepts video files, image files, or directories of images as the reference
3. **Custom Outputs**: Use `result_name` in the configuration to specify custom output names
4. **Face Adjustments**: For v1.0, adjust `bbox_shift` for better face alignment
5. **Blending Control**: For v1.5, adjust cheek width parameters for better blending with original frames

Sources: [scripts/inference.py:79-118](), [scripts/inference.py:120-135](), [scripts/inference.py:271-274]()

---

# Page: Real-time Inference

# Real-time Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- configs/inference/realtime.yaml
- inference.sh
- scripts/realtime_inference.py

</details>



## Purpose and Scope

This document details the real-time inference system in MuseTalk, which enables low-latency audio-driven talking face generation for interactive applications. Unlike normal inference (covered in [Normal Inference](#4.1)), real-time inference involves a two-phase approach: avatar preparation followed by streamlined inference. This architecture allows MuseTalk to achieve real-time performance by pre-computing resource-intensive operations.

## System Overview

Real-time inference in MuseTalk is specifically designed to simulate online chatting scenarios where low latency is essential. It achieves this by performing face detection, landmark extraction, and other preprocessing steps in advance, allowing the system to focus solely on the UNet model and VAE decoder during runtime.

```mermaid
flowchart TD
    subgraph "Real-time Inference System"
        direction LR
        subgraph "Avatar Preparation Phase"
            RefVideo["Reference Video"] --> FaceDetect["Face Detection"]
            FaceDetect --> Landmarks["Landmark Extraction"]
            Landmarks --> Cropping["Face Cropping"]
            Cropping --> VAEEncoding["VAE Encoding"]
            Cropping --> BlendingPrep["Blending Mask Preparation"]
            VAEEncoding --> SaveLatents["Save Latents"]
            BlendingPrep --> SaveMasks["Save Masks"]
        end
        
        subgraph "Inference Phase"
            Audio["Driving Audio"] --> AudioProc["AudioProcessor"]
            AudioProc --> Whisper["Whisper Model"]
            Whisper --> AudioFeatures["Audio Features"]
            
            LoadLatents["Load Saved Latents"] --> UNetModel["UNet Model"]
            AudioFeatures --> UNetModel
            UNetModel --> PredLatents["Predicted Latents"]
            PredLatents --> VAEDecode["VAE Decoding"]
            VAEDecode --> GenFaces["Generated Faces"]
            
            LoadMasks["Load Saved Masks"] --> Blending["Image Blending"]
            GenFaces --> Blending
            Blending --> OutputFrames["Output Frames"]
        end
    end
```

Sources: [scripts/realtime_inference.py:1-409](), [inference.sh:1-73]()

## Avatar Preparation

The avatar preparation phase involves processing a reference video to create all necessary assets for real-time inference. This one-time preprocessing significantly reduces the computational load during real-time generation.

### Avatar Class and Initialization

The `Avatar` class manages both preparation and inference for a specific identity:

```mermaid
classDiagram
    class Avatar {
        +String avatar_id
        +String video_path
        +int bbox_shift
        +String base_path
        +String full_imgs_path
        +String coords_path
        +String latents_out_path
        +String mask_out_path
        +prepare_material()
        +inference(audio_path, out_vid_name, fps, skip_save_images)
        +process_frames(res_frame_queue, video_len, skip_save_images)
    }
```

Sources: [scripts/realtime_inference.py:56-308]()

### Preparation Process

When `preparation` is set to `True`, the system performs the following steps:

1. **Extract Frames**: Converts the reference video into individual frames
2. **Extract Landmarks**: Identifies facial landmarks and bounding boxes
3. **Generate VAE Latents**: Processes face crops through the VAE encoder
4. **Create Blending Masks**: Prepares masks for seamless face compositing
5. **Save Data**: Stores all prepared data for later use

```mermaid
flowchart TD
    Start["Avatar Initialization"] --> CheckPrep{"preparation = True?"}
    CheckPrep -->|Yes| CheckExists{"Avatar exists?"}
    CheckExists -->|No| Create["Create avatar directories"]
    CheckExists -->|Yes| Confirm{"User confirms re-creation?"}
    Confirm -->|Yes| Create
    Confirm -->|No| Load["Load existing avatar data"]
    
    Create --> PrepMaterial["prepare_material()"]
    PrepMaterial --> SaveInfo["Save avatar_info.json"]
    SaveInfo --> ExtractFrames["Extract frames from video"]
    ExtractFrames --> ExtractLandmarks["Extract landmarks and bounding boxes"]
    ExtractLandmarks --> ProcessFrames["Process each frame"]
    
    subgraph "For each frame"
        ProcessFrames --> CropFace["Crop face using bbox"]
        CropFace --> ResizeFace["Resize to 256x256"]
        ResizeFace --> EncodeLatent["Generate VAE latent"]
        CropFace --> CreateMask["Create blending mask"]
    end
    
    ProcessFrames --> SaveData["Save processed data:
    - Latents (latents.pt)
    - Coordinates (coords.pkl)
    - Masks (mask/*.png)
    - Full frames (full_imgs/*.png)"]
```

Sources: [scripts/realtime_inference.py:87-211]()

## Real-time Inference Process

Once an avatar is prepared, the real-time inference process can begin. This process takes an audio clip as input and generates a talking face video synchronized with the audio.

### Audio Processing

The system extracts audio features using the Whisper model and chunks them for batch processing:

```mermaid
flowchart LR
    AudioInput["Audio Input"] --> AudioProcessor["AudioProcessor.get_audio_feature()"]
    AudioProcessor --> WhisperFeatures["whisper_input_features"]
    WhisperFeatures --> WhisperChunking["get_whisper_chunk()"]
    WhisperChunking --> WhisperChunks["whisper_chunks"]
```

Sources: [scripts/realtime_inference.py:243-255]()

### Parallel Processing Architecture

The real-time inference system uses a multi-threaded approach to maximize throughput:

```mermaid
flowchart TD
    subgraph "Main Thread"
        Audio["Audio Processing"] --> GenerationQueue["UNet Generation Queue"]
        GenerationQueue --> BatchProcessing["Batch Processing Loop"]
        BatchProcessing --> PredLatents["Predicted Latents"]
        PredLatents --> VAEDecode["VAE Decoding"]
        VAEDecode --> FrameQueue["res_frame_queue"]
    end
    
    subgraph "Processing Thread"
        FrameQueue --> FrameProcessor["process_frames()"]
        FrameProcessor --> GetOriginalFrame["Get Original Frame"]
        GetOriginalFrame --> GetMask["Get Blending Mask"]
        GetMask --> BlendImages["Blend Generated with Original"]
        BlendImages --> SaveOrDisplay["Save/Display Result"]
    end
```

Sources: [scripts/realtime_inference.py:256-307]()

### Batch Processing Design

The system processes audio chunks in batches to optimize GPU utilization:

1. **Data Generation**: The `datagen` utility creates batches of whisper chunks and latent representations
2. **UNet Inference**: Batches are processed through the UNet model to predict facial expressions
3. **VAE Decoding**: Predicted latents are decoded into image frames
4. **Frame Processing**: Decoded frames are sent to a separate thread for blending and output

Sources: [scripts/realtime_inference.py:264-281]()

## Configuration and Usage

### Command Line Interface

Real-time inference can be initiated through the `inference.sh` script with the following parameters:

```
sh inference.sh <version> realtime
```

Where `<version>` can be either `v1.0` or `v1.5`.

Sources: [inference.sh:1-73]()

### Configuration File

The real-time inference system is configured using a YAML file located at `configs/inference/realtime.yaml`:

```yaml
avatar_id:
  preparation: True/False  # Whether to prepare the avatar or use existing
  bbox_shift: 5            # Face bounding box adjustment (v1.0 only)
  video_path: "path/to/reference/video.mp4"
  audio_clips:             # Audio files to use for lip-syncing
    audio_0: "path/to/audio1.wav"
    audio_1: "path/to/audio2.wav"
```

Sources: [configs/inference/realtime.yaml:1-11]()

### Important Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `--version` | Version of MuseTalk: v1 or v15 | v15 |
| `--fps` | Video frames per second | 25 |
| `--audio_padding_length_left` | Left padding length for audio | 2 |
| `--audio_padding_length_right` | Right padding length for audio | 2 |
| `--batch_size` | Batch size for inference | 20 |
| `--left_cheek_width` | Width of left cheek region (v1.5) | 90 |
| `--right_cheek_width` | Width of right cheek region (v1.5) | 90 |
| `--skip_save_images` | Skip image saving for speed calculation | False |

Sources: [scripts/realtime_inference.py:315-340]()

## Version Differences

MuseTalk has two main versions (v1.0 and v1.5) with some key differences in the real-time inference implementation:

| Feature | v1.0 | v1.5 |
|---------|------|------|
| Model path | `models/musetalk/pytorch_model.bin` | `models/musetalkV15/unet.pth` |
| Face blending | Standard blending | Enhanced blending with configurable cheek widths |
| `bbox_shift` | Configurable per avatar | Fixed at 0 with `extra_margin` parameter |
| Parsing mode | "raw" | Configurable (default: "jaw") |

Sources: [scripts/realtime_inference.py:62-68](), [scripts/realtime_inference.py:377-383](), [scripts/realtime_inference.py:391-394]()

## Performance Considerations

### Optimization Techniques

1. **Pre-processing**: By performing face detection and mask creation in advance, the system reduces runtime computation
2. **Parallel Processing**: Using separate threads for inference and frame processing improves throughput
3. **Batch Processing**: Processing audio chunks in batches optimizes GPU utilization
4. **Mixed Precision**: Models use half-precision (FP16) for faster computation
5. **Optional Image Saving**: The `skip_save_images` flag allows bypassing disk I/O for benchmarking

Sources: [scripts/realtime_inference.py:365-367](), [scripts/realtime_inference.py:261-262](), [scripts/realtime_inference.py:337-340]()

## Integration with Other Components

The real-time inference system integrates with several other components in the MuseTalk architecture:

```mermaid
flowchart TD
    subgraph "Real-time Inference System"
        RealtimeInf["scripts/realtime_inference.py"]
    end
    
    subgraph "User Interfaces"
        CLI["inference.sh"] --> RealtimeInf
        WebUI["app.py Gradio Interface"] --> RealtimeInf
    end
    
    subgraph "Model Components"
        RealtimeInf --> VAE["ft-mse-vae"]
        RealtimeInf --> UNet["MuseTalk UNet"]
        RealtimeInf --> Whisper["whisper-tiny"]
    end
    
    subgraph "Utility Components"
        RealtimeInf --> AudioProc["AudioProcessor"]
        RealtimeInf --> FaceParse["FaceParsing"]
        AudioProc --> Whisper
    end
    
    RealtimeInf -->|uses| Config["realtime.yaml"]
```

Sources: [scripts/realtime_inference.py:14-20](), [inference.sh:53-55]()

## Summary

The real-time inference system in MuseTalk enables low-latency audio-driven talking face generation through a two-phase approach. The avatar preparation phase pre-computes resource-intensive operations, allowing the inference phase to focus solely on the UNet model and VAE decoder. This architecture, combined with parallel processing and batch optimization, enables the system to achieve real-time performance for interactive applications.

For information about non-real-time inference, see [Normal Inference](#4.1).

---

# Page: User Interfaces

# User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- app.py
- inference.sh

</details>



This page documents the user interfaces available in MuseTalk for generating lip-synced videos. MuseTalk provides two primary interfaces: a Command Line Interface (CLI) for batch processing and a Gradio Web Interface for interactive use. For information about the underlying inference modes, see [Inference Modes](#4).

## Interface Overview

MuseTalk offers two distinct interfaces designed for different usage scenarios:

1. **Command Line Interface**: A script-based approach for both normal and real-time inference modes, ideal for batch processing and integration into existing workflows.

2. **Gradio Web Interface**: An interactive web-based UI that provides visual feedback and parameter adjustments in real-time, designed for users who prefer a graphical interface.

### Interface Architecture

```mermaid
graph TD
    User["User"]
    
    subgraph "User Interfaces"
        CLI["Command Line Interface\n(inference.sh)"]
        WebUI["Gradio Web Interface\n(app.py)"]
    end
    
    subgraph "Inference Engines"
        NormalInf["Normal Inference\n(scripts.inference)"]
        RealtimeInf["Realtime Inference\n(scripts.realtime_inference)"]
    end
    
    subgraph "Configuration"
        TestConfig["test.yaml"]
        RealtimeConfig["realtime.yaml"]
    end
    
    subgraph "Core Models"
        UNet["UNet Model"]
        VAE["VAE"]
        Whisper["Whisper"]
        FaceParsing["Face Parsing"]
    end
    
    User --> CLI
    User --> WebUI
    
    CLI --> NormalInf
    CLI --> RealtimeInf
    WebUI --> RealtimeInf
    
    NormalInf --> TestConfig
    RealtimeInf --> RealtimeConfig
    
    NormalInf --> UNet
    NormalInf --> VAE
    NormalInf --> Whisper
    NormalInf --> FaceParsing
    
    RealtimeInf --> UNet
    RealtimeInf --> VAE
    RealtimeInf --> Whisper
    RealtimeInf --> FaceParsing
```

Sources: [inference.sh:1-72](), [app.py:1-570]()

## Command Line Interface

The command line interface is implemented via the `inference.sh` script (or equivalent batch file for Windows). It provides a simple way to run both normal and real-time inference with different versions of the MuseTalk model.

### Usage

```
sh inference.sh <version> <mode>
```

For Windows:
```
inference.sh <version> <mode>
```

### Parameters

| Parameter | Description | Valid Values |
|-----------|-------------|--------------|
| `version` | Model version to use | `v1.0`, `v1.5` |
| `mode` | Inference mode | `normal`, `realtime` |

### Workflow

```mermaid
sequenceDiagram
    participant User
    participant InferenceScript as "inference.sh"
    participant PythonModule as "Python Module"
    participant ConfigFile as "Configuration File"
    participant Models as "MuseTalk Models"
    participant Output as "Output Directory"
    
    User->>InferenceScript: "Run with version and mode"
    Note over InferenceScript: "Validate inputs"
    InferenceScript->>InferenceScript: "Set paths and arguments"
    
    alt Normal Mode
        InferenceScript->>PythonModule: "Run scripts.inference"
        PythonModule->>ConfigFile: "Load test.yaml"
    else Realtime Mode
        InferenceScript->>PythonModule: "Run scripts.realtime_inference"
        PythonModule->>ConfigFile: "Load realtime.yaml"
    end
    
    PythonModule->>Models: "Load model weights"
    PythonModule->>PythonModule: "Process video and audio"
    PythonModule->>PythonModule: "Generate lip-synced frames"
    PythonModule->>Output: "Save results"
    Output->>User: "Final video returned"
```

Sources: [inference.sh:8-72]()

### Examples

#### Normal Inference

**Linux:**
```bash
sh inference.sh v1.5 normal
```

**Windows:**
```batch
python -m scripts.inference --inference_config configs\inference\test.yaml --result_dir results\test --unet_model_path models\musetalkV15\unet.pth --unet_config models\musetalkV15\musetalk.json --version v15 --ffmpeg_path ffmpeg-master-latest-win64-gpl-shared\bin
```

#### Real-time Inference

**Linux:**
```bash
sh inference.sh v1.5 realtime
```

**Windows:**
```batch
python -m scripts.realtime_inference --inference_config configs\inference\realtime.yaml --result_dir results\realtime --unet_model_path models\musetalkV15\unet.pth --unet_config models\musetalkV15\musetalk.json --version v15 --fps 25 --ffmpeg_path ffmpeg-master-latest-win64-gpl-shared\bin
```

Sources: [README.md:271-327](), [inference.sh:50-72]()

## Gradio Web Interface

The Gradio Web Interface provides an interactive environment for users to easily adjust input parameters and visualize results. It's implemented in `app.py` and offers a more user-friendly experience compared to the command line interface.

### Starting the Interface

To launch the Gradio interface:

```bash
python app.py [options]
```

#### Command Line Options

| Option | Description | Default |
|--------|-------------|---------|
| `--ffmpeg_path` | Path to FFmpeg executable | `ffmpeg-master-latest-win64-gpl-shared\bin` |
| `--ip` | IP address to bind to | `127.0.0.1` |
| `--port` | Port to bind to | `7860` |
| `--share` | Create a public link | `False` |
| `--use_float16` | Use half-precision for faster inference | `False` |

Sources: [app.py:400-406](), [app.py:564-570]()

### Interface Components

```mermaid
graph TD
    subgraph "Gradio Web Interface"
        Upload["Upload Section"]
        Parameters["Parameter Controls"]
        Preview["Preview Section"]
        ActionButtons["Action Buttons"]
        Results["Results Section"]
    end
    
    Upload --> |"Contains"| AudioUpload["Audio Upload"]
    Upload --> |"Contains"| VideoUpload["Video Upload"]
    
    Parameters --> |"Contains"| BBoxShift["BBox_shift Slider"]
    Parameters --> |"Contains"| ExtraMargin["Extra Margin Slider"]
    Parameters --> |"Contains"| ParsingMode["Parsing Mode Radio"]
    Parameters --> |"Contains"| CheekWidths["Cheek Width Sliders"]
    
    ActionButtons --> |"Contains"| DebugButton["Test Inpainting Button"]
    ActionButtons --> |"Contains"| GenerateButton["Generate Button"]
    
    Preview --> |"Contains"| DebugImage["Debug Image Display"]
    Preview --> |"Contains"| ParameterInfo["Parameter Information"]
    
    Results --> |"Contains"| OutputVideo["Output Video Player"]
    
    DebugButton --> DebugImage
    DebugButton --> ParameterInfo
    GenerateButton --> OutputVideo
```

Sources: [app.py:479-548]()

### User Workflow

```mermaid
sequenceDiagram
    participant User
    participant GradioUI as "Gradio UI"
    participant DebugProcess as "Debug Inpainting Process"
    participant InferenceProcess as "Full Inference Process"
    participant VideoProcessor as "Video Processor"
    
    User->>GradioUI: "Upload reference video"
    User->>GradioUI: "Upload driving audio"
    GradioUI->>VideoProcessor: "Convert video to 25fps"
    VideoProcessor->>GradioUI: "Return processed video"
    
    User->>GradioUI: "Set parameters (BBox_shift, margins, etc.)"
    User->>GradioUI: "Click 'Test Inpainting'"
    GradioUI->>DebugProcess: "debug_inpainting() function"
    Note over DebugProcess: "Process only first frame"
    DebugProcess->>GradioUI: "Return preview image"
    DebugProcess->>GradioUI: "Return parameter info"
    
    User->>GradioUI: "Adjust parameters if needed"
    User->>GradioUI: "Click 'Generate'"
    GradioUI->>InferenceProcess: "inference() function"
    Note over InferenceProcess: "Process full video"
    InferenceProcess->>GradioUI: "Return output video"
    GradioUI->>User: "Display final result"
```

Sources: [app.py:36-386](), [app.py:522-548]()

### Key Features

1. **Parameter Adjustment**
   - `BBox_shift`: Controls face detection bounding box positioning
   - `Extra Margin`: Adjusts the movement range of the jaw
   - `Parsing Mode`: Selects between "jaw" and "raw" blending modes
   - `Left/Right Cheek Width`: Controls the range of cheek editing

2. **Two-Step Processing**
   - **Test Inpainting**: Processes only the first frame to preview results without generating the full video
   - **Generate**: Processes the entire video with current parameters

3. **Performance Options**
   - `--use_float16` flag enables half-precision computation for faster inference on limited hardware

Sources: [app.py:36-123](), [app.py:184-386](), [app.py:407-417]()

### Interface Implementation

The Gradio interface is built with the following key components:

1. **Model Loading**:
   - Loads VAE, UNet, and position encoding models
   - Initializes audio processor and Whisper model
   - Optionally converts models to half-precision (float16) for faster inference

2. **Processing Functions**:
   - `debug_inpainting()`: Processes only the first frame with current parameters
   - `inference()`: Processes the entire video with full pipeline
   - `check_video()`: Converts input videos to 25fps

3. **UI Layout**:
   - Two columns: controls on left, preview/results on right
   - Input sections for audio and video upload
   - Parameter adjustment sliders and radio buttons
   - Debug and generate buttons
   - Display areas for debug image and final video

Sources: [app.py:391-429](), [app.py:479-548]()

## Interface Selection Guide

| Feature | Command Line Interface | Gradio Web Interface |
|---------|------------------------|----------------------|
| **Best for** | Batch processing, scripts, automation | Interactive adjustment, visual feedback |
| **Learning curve** | Steeper (requires command line knowledge) | Gentle (intuitive visual interface) |
| **Parameter tuning** | Requires multiple runs | Real-time preview with Test Inpainting |
| **Processing modes** | Normal and real-time | Primarily designed for normal mode |
| **Integration** | Easy to integrate in pipelines | Standalone application |
| **Resource usage** | Lower overhead | Additional overhead for web server |

### When to Use Each Interface

- **Use Command Line Interface when:**
  - Processing multiple videos in batch
  - Integrating into automated workflows
  - Working on systems with limited GUI capabilities
  - Maximum performance is required

- **Use Gradio Web Interface when:**
  - Fine-tuning parameters for optimal results
  - Learning the system capabilities
  - Demonstrating the technology to others
  - Visual feedback is important

Sources: [README.md:333-344](), [app.py:478-480]()

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- inference.sh

</details>



This document provides comprehensive information about using the MuseTalk command-line interface (CLI) for audio-driven facial video dubbing. The CLI allows users to run both normal batch inference and real-time inference with different versions of the MuseTalk model. For information about the Gradio web interface, see [Gradio Web Interface](#5.2).

## Overview

The MuseTalk CLI is implemented through the `inference.sh` shell script, which serves as the main entry point for running inference from the command line. This interface allows users to generate lip-synced videos using either MuseTalk v1.0 or v1.5, with support for both normal (batch) and real-time inference modes.

```mermaid
flowchart TD
    User(["User"]) -->|"sh inference.sh v1.x mode"| CLI["inference.sh Script"]
    CLI -->|"Parameters"| ValidateArgs["Argument Validation"]
    ValidateArgs -->|"Valid"| SetConfig["Configuration Selection"]
    ValidateArgs -->|"Invalid"| ExitError["Error & Exit"]
    
    SetConfig -->|"Mode=normal"| TestConfig["test.yaml"]
    SetConfig -->|"Mode=realtime"| RealTimeConfig["realtime.yaml"]
    
    TestConfig --> SetModelPaths["Model Path Selection"]
    RealTimeConfig --> SetModelPaths
    
    SetModelPaths -->|"v1.0"| ModelV1["musetalk/pytorch_model.bin"]
    SetModelPaths -->|"v1.5"| ModelV15["musetalkV15/unet.pth"]
    
    ModelV1 --> PythonCommand["Construct Python Command"]
    ModelV15 --> PythonCommand
    
    PythonCommand -->|"Mode=normal"| NormalScript["scripts.inference"]
    PythonCommand -->|"Mode=realtime"| RealtimeScript["scripts.realtime_inference"]
    
    NormalScript --> OutputVideo["Generated Video"]
    RealtimeScript --> OutputVideo
```

Sources: [inference.sh:1-73]()

## Command Structure and Arguments

The CLI command follows this structure:

```
sh inference.sh <version> <mode>
```

Where:
- `<version>`: Specifies the MuseTalk model version (`v1.0` or `v1.5`)
- `<mode>`: Specifies the inference mode (`normal` or `realtime`)

### Parameter Details

| Parameter | Valid Values | Description |
|-----------|--------------|-------------|
| version   | `v1.0`, `v1.5` | Selects MuseTalk model version (1.5 recommended) |
| mode      | `normal`, `realtime` | Selects between batch processing or real-time inference |

Sources: [inference.sh:9-23]()

## Script Operation Flow

The `inference.sh` script performs the following operations:

1. Validates command-line arguments
2. Sets the appropriate configuration file path based on the mode
3. Sets model paths and configuration based on the version
4. Constructs the Python command with all required parameters
5. Executes the Python script for the selected inference mode

```mermaid
sequenceDiagram
    participant User
    participant Shell as "inference.sh"
    participant Python as "Python Interpreter"
    participant Script as "Inference Script"
    participant Config as "YAML Config"
    participant Model as "MuseTalk Model"
    
    User->>Shell: Run with version & mode
    Shell->>Shell: Validate arguments
    Shell->>Shell: Determine config path
    Shell->>Shell: Set model paths
    Shell->>Shell: Build command arguments
    Shell->>Python: Execute Python script
    Python->>Script: Load script module
    Script->>Config: Load configuration
    Script->>Model: Load model weights
    Script->>Script: Process video/audio
    Script->>User: Return output video
```

Sources: [inference.sh:25-72]()

## Inference Modes

### Normal Inference

Normal inference processes video and audio in batch mode, generating the entire lip-synced video at once. This mode is suitable for high-quality results when real-time performance is not required.

```bash
sh inference.sh v1.5 normal
```

The script uses `configs/inference/test.yaml` for configuration and runs the `scripts.inference` module.

### Real-time Inference

Real-time inference is designed for streaming applications, processing the video frame-by-frame in real-time. This mode can achieve 30fps+ on an NVIDIA Tesla V100.

```bash
sh inference.sh v1.5 realtime
```

The script uses `configs/inference/realtime.yaml` for configuration and runs the `scripts.realtime_inference` module.

Real-time inference has two phases:
1. Avatar preparation (when `preparation=True` in configuration)
2. Streaming inference using prepared avatar data

Sources: [inference.sh:50-68](), [README.md:272-327]()

## Version Differences

The CLI supports two versions of the MuseTalk model:

```mermaid
flowchart LR
    subgraph "MuseTalk Versions"
        V10["MuseTalk v1.0"] ---|"Compared to"| V15["MuseTalk v1.5"]
    end
    
    subgraph "Model Files"
        V10 -->|"Uses"| MF10["pytorch_model.bin"]
        V15 -->|"Uses"| MF15["unet.pth"]
    end
    
    subgraph "Features"
        V10 --> F10["- Basic loss function\n- Standard blending"]
        V15 --> F15["- Enhanced losses (perceptual+GAN+sync)\n- Improved blending with configurable cheeks\n- Two-stage training\n- Spatio-temporal sampling"]
    end
    
    subgraph "Quality"
        F10 --> Q10["Base quality"]
        F15 --> Q15["Higher clarity\nBetter identity preservation\nImproved lip sync"]
    end
```

Sources: [inference.sh:34-48](), [README.md:23-27]()

## Configuration Files

The CLI uses YAML configuration files to set parameters for inference:

### Test Configuration (`configs/inference/test.yaml`)

Used for normal inference mode. Contains settings such as:
- `video_path`: Path to the input video
- `audio_path`: Path to the input audio file
- Various parameters for face detection and processing

### Real-time Configuration (`configs/inference/realtime.yaml`)

Used for real-time inference mode. Contains settings such as:
- `preparation`: Boolean flag indicating whether to prepare a new avatar
- `face_video_path`: Path to the reference face video for avatar preparation
- `audio_clips`: Directory containing audio clips for generating videos

Sources: [inference.sh:25-32](), [README.md:316-327]()

## Python Command Structure

The `inference.sh` script constructs and executes a Python command with appropriate parameters:

### For Normal Inference:

```bash
python -m scripts.inference --inference_config configs/inference/test.yaml \
    --result_dir results/test \
    --unet_model_path models/musetalk*/model_file \
    --unet_config models/musetalk*/musetalk.json \
    --version vX
```

### For Real-time Inference:

```bash
python -m scripts.realtime_inference --inference_config configs/inference/realtime.yaml \
    --result_dir results/realtime \
    --unet_model_path models/musetalk*/model_file \
    --unet_config models/musetalk*/musetalk.json \
    --version vX \
    --fps 25
```

Sources: [inference.sh:57-72]()

## Advanced Usage

### Parameter Customization

While the CLI interface provides a straightforward way to run inference, users can modify parameters by:

1. Editing the YAML configuration files directly
2. Passing additional arguments to the underlying Python script

For example, the `bbox_shift` parameter in MuseTalk 1.0 can significantly affect mouth openness:

```bash
# Running with direct Python command to add bbox_shift parameter
python -m scripts.inference --inference_config configs/inference/test.yaml --bbox_shift -7
```

Positive values increase mouth openness, while negative values decrease it.

### Performance Optimization

For faster real-time inference without saving intermediate images:

```bash
python -m scripts.realtime_inference --inference_config configs/inference/realtime.yaml --skip_save_images
```

Sources: [README.md:499-507](), [README.md:328-331]()

## Troubleshooting

### Invalid Arguments

If you provide invalid arguments, the script will exit with an error message:
```
Usage: inference.sh <version> <mode>
Example: inference.sh v1.0 normal or inference.sh v1.5 realtime
```

### FFmpeg Dependency

The inference scripts require FFmpeg to be installed and accessible. If you encounter FFmpeg-related errors:

1. Check installation: `ffmpeg -version`
2. Install if needed:
   - Windows: Download from ffmpeg-static and add to PATH
   - Linux: `sudo apt-get install ffmpeg`

Sources: [README.md:261-270]()

## Windows Usage

For Windows environments, the `inference.sh` script may not work directly. Instead, use the equivalent Python commands:

```bash
# MuseTalk 1.5 (Normal inference)
python -m scripts.inference --inference_config configs\inference\test.yaml --result_dir results\test --unet_model_path models\musetalkV15\unet.pth --unet_config models\musetalkV15\musetalk.json --version v15 --ffmpeg_path ffmpeg-master-latest-win64-gpl-shared\bin

# MuseTalk 1.5 (Real-time inference)
python -m scripts.realtime_inference --inference_config configs\inference\realtime.yaml --result_dir results\realtime --unet_model_path models\musetalkV15\unet.pth --unet_config models\musetalkV15\musetalk.json --version v15 --fps 25 --ffmpeg_path ffmpeg-master-latest-win64-gpl-shared\bin
```

Be sure to set the `ffmpeg_path` parameter to match your actual FFmpeg installation path.

Sources: [README.md:285-293](), [README.md:307-313]()

---

# Page: Gradio Web Interface

# Gradio Web Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- app.py
- assets/figs/gradio.png
- assets/figs/gradio_2.png

</details>



This document provides technical documentation for the Gradio web interface component of MuseTalk. The Gradio interface serves as the user-friendly frontend for the real-time video dubbing capabilities, allowing users to upload reference videos and driving audio, adjust parameters, and generate dubbed videos through a browser-based interface.

For information about the command-line interface, see [Command Line Interface](#5.1).

## 1. Interface Overview

The MuseTalk Gradio interface provides an interactive web application that exposes the real-time inference functionality, allowing users to:

1. Upload reference videos and driving audio
2. Adjust face detection and blending parameters
3. Test inpainting settings on a single frame
4. Generate dubbed videos with synchronized audio

The interface is implemented in `app.py` and leverages the Gradio framework to create a responsive, browser-based user interface that interacts with the underlying MuseTalk models and pipeline.

```mermaid
flowchart TB
    User["User"] --> WebUI["Gradio Web Interface"]
    
    subgraph "Gradio Components"
        WebUI --> InputSection["Input Section:
        - Reference Video
        - Driving Audio
        - Parameter Controls"]
        
        WebUI --> OutputSection["Output Section:
        - Test Inpainting Result
        - Final Dubbed Video"]
        
        WebUI --> ActionButtons["Action Buttons:
        - Test Inpainting
        - Generate"]
    end
    
    subgraph "Backend Processing"
        InputSection --> TestInpainting["debug_inpainting()"]
        InputSection --> FullInference["inference()"]
        
        TestInpainting --> OutputSection
        FullInference --> OutputSection
    end
    
    subgraph "Core MuseTalk Components"
        TestInpainting --> Models["MuseTalk Models
        - VAE
        - UNet
        - Whisper"]
        
        FullInference --> Models
        FullInference --> Utils["Utility Components
        - Audio Processing
        - Face Detection
        - Image Blending"]
    end
```

Sources: [app.py:476-548]()

## 2. Interface Structure and Components

The Gradio interface is structured as a two-column layout with clearly defined input and output sections.

### 2.1 Input Section

The left column contains all input fields and parameters:

- **Driving Audio**: For uploading the audio file that contains the speech to be synchronized
- **Reference Video**: For uploading the source video with the face to be animated
- **BBox_shift**: Numeric value to adjust facial bounding box detection
- **Extra Margin**: Slider to control the jaw movement range (0-40 pixels)
- **Parsing Mode**: Radio buttons to select between "jaw" and "raw" parsing methods
- **Left/Right Cheek Width**: Sliders to adjust the width of cheek editing (20-160 pixels)
- **Information Text**: Explanatory text about parameter usage
- **Action Buttons**:
  - "Test Inpainting": Tests parameters on the first frame only
  - "Generate": Processes the full video with current parameters

### 2.2 Output Section

The right column displays the results:

- **Test Inpainting Result**: Shows the result of parameter testing on the first frame
- **Parameter Information**: Displays technical details about the current parameter settings
- **Output Video**: Displays the final generated video with synchronized audio

Sources: [app.py:502-520]()

## 3. Data Flow and Processing

The Gradio interface connects user inputs to the MuseTalk processing pipeline through two main function paths: debug inpainting and full inference.

```mermaid
sequenceDiagram
    participant User
    participant Interface as "Gradio Interface"
    participant Debug as "debug_inpainting()"
    participant Inference as "inference()"
    participant Models as "MuseTalk Models"
    participant Utils as "Utility Components"
    
    User->>Interface: Upload reference video
    User->>Interface: Upload driving audio
    User->>Interface: Adjust parameters
    
    alt Test Inpainting
        User->>Interface: Click "Test Inpainting"
        Interface->>Debug: Call with current parameters
        Debug->>Models: Load required models
        Debug->>Utils: Get face landmarks and bbox
        Debug->>Utils: Generate random audio features
        Debug->>Models: Process first frame
        Debug->>Utils: Apply face blending
        Debug->>Interface: Return processed image
        Interface->>User: Display test result
    else Generate Video
        User->>Interface: Click "Generate"
        Interface->>Inference: Call with current parameters
        Inference->>Utils: Extract frames from video
        Inference->>Utils: Extract audio features
        Inference->>Utils: Extract face landmarks
        Inference->>Models: Process frames in batches
        Inference->>Utils: Apply face blending
        Inference->>Utils: Combine with audio
        Inference->>Interface: Return video path
        Interface->>User: Display final video
    end
```

Sources: [app.py:35-123](), [app.py:184-386]()

## 4. Key Functions

### 4.1 Model Initialization

Before the interface is displayed, the application initializes all required models:
- VAE (Variational Auto-Encoder)
- UNet (for audio-driven face generation)
- Whisper (for audio processing)
- Position encoding
- Audio processor

These models are loaded once at startup and used for all subsequent processing requests.

```mermaid
flowchart LR
    Start["Application Start"] --> LoadVAE["Load VAE Model"]
    Start --> LoadUNet["Load UNet Model"]
    Start --> LoadPE["Load Position Encoding"]
    Start --> LoadWhisper["Load Whisper Model"]
    Start --> LoadAP["Initialize Audio Processor"]
    
    LoadVAE --> MoveToDevice["Move Models to Device"]
    LoadUNet --> MoveToDevice
    LoadPE --> MoveToDevice
    LoadWhisper --> MoveToDevice
    
    MoveToDevice --> CheckDataType{"Check use_float16 flag"}
    
    CheckDataType -- "Yes" --> ConvertHalf["Convert Models to Half Precision"]
    CheckDataType -- "No" --> UseFull["Use Full Precision"]
    
    ConvertHalf --> Ready["Models Ready for Inference"]
    UseFull --> Ready
```

Sources: [app.py:390-429]()

### 4.2 Debug Inpainting Function

The `debug_inpainting` function tests face detection and blending parameters on a single frame to help users optimize their settings before processing the full video:

1. Takes input video, bbox_shift, extra_margin, parsing_mode, and cheek width parameters
2. Loads the first frame of the video
3. Detects face and extracts bounding box
4. Generates a random audio feature
5. Processes the frame with the UNet model
6. Applies face blending with the specified parameters
7. Returns the processed image and parameter information

Sources: [app.py:35-123]()

### 4.3 Inference Function

The `inference` function performs the full video processing pipeline:

1. Sets up result directories and extracts frames from the input video
2. Extracts audio features from the input audio
3. Detects faces and extracts landmarks for all frames
4. Processes each frame in batches through the UNet model
5. Applies face blending to each frame
6. Combines the processed frames with the original audio
7. Returns the path to the final video file

Sources: [app.py:184-386]()

### 4.4 Video Preprocessing

The `check_video` function ensures that input videos are converted to a consistent frame rate (25 FPS) before processing:

1. Checks if the video has already been processed
2. Extracts frames from the original video
3. Resamples frames to achieve 25 FPS
4. Creates a new video file with the correct frame rate
5. Returns the path to the preprocessed video

Sources: [app.py:432-472]()

## 5. Parameter Configuration

The interface provides several parameters that can be adjusted to optimize the dubbing results:

| Parameter | Description | Default | Range | Effect |
|-----------|-------------|---------|-------|--------|
| bbox_shift | Adjusts face detection bounding box | 0 | Any number | Higher values shift the box down |
| extra_margin | Controls jaw movement range | 10 | 0-40 | Higher values allow more jaw movement |
| parsing_mode | Face parsing algorithm | "jaw" | "jaw" or "raw" | "jaw" provides more controlled blending |
| left_cheek_width | Width of left cheek editing | 90 | 20-160 | Higher values edit a wider area |
| right_cheek_width | Width of right cheek editing | 90 | 20-160 | Higher values edit a wider area |

These parameters affect the face detection, inpainting, and blending processes. Users are encouraged to test different settings on the first frame using the "Test Inpainting" button before generating the full video.

Sources: [app.py:501-511]()

## 6. Technical Implementation

### 6.1 Gradio Application Structure

The Gradio application is constructed using a `Blocks` object that contains all UI components and their event handlers:

```mermaid
classDiagram
    class GradioApp {
        +Blocks demo
        +Markdown header
        +Row inputOutputRow
        +Column inputColumn
        +Column outputColumn
        +start()
    }
    
    class InputColumn {
        +Audio audio
        +Video video
        +Number bbox_shift
        +Slider extra_margin
        +Radio parsing_mode
        +Slider left_cheek_width
        +Slider right_cheek_width
        +Textbox info
        +Button debug_btn
        +Button generate_btn
    }
    
    class OutputColumn {
        +Image debug_image
        +Textbox debug_info
        +Video output_video
    }
    
    class EventHandlers {
        +video.change(check_video)
        +debug_btn.click(debug_inpainting)
        +generate_btn.click(inference)
    }
    
    GradioApp *-- InputColumn
    GradioApp *-- OutputColumn
    GradioApp *-- EventHandlers
```

Sources: [app.py:477-548]()

### 6.2 Integration with MuseTalk System

The Gradio interface integrates with the core MuseTalk components through direct function calls:

```mermaid
flowchart TB
    subgraph "Gradio Interface"
        app["app.py"]
    end
    
    subgraph "MuseTalk Core Components"
        Blending["musetalk.utils.blending"]
        FaceParsing["musetalk.utils.face_parsing"]
        AudioProcessor["musetalk.utils.audio_processor"]
        Utils["musetalk.utils.utils"]
        Preprocessing["musetalk.utils.preprocessing"]
    end
    
    subgraph "Model Components"
        VAE["VAE Model"]
        UNet["UNet Model"]
        Whisper["Whisper Model"]
        PE["Position Encoding"]
    end
    
    app --> Blending
    app --> FaceParsing
    app --> AudioProcessor
    app --> Utils
    app --> Preprocessing
    
    app --> VAE
    app --> UNet
    app --> Whisper
    app --> PE
    
    Utils --> VAE
    Utils --> UNet
    AudioProcessor --> Whisper
```

The interface calls these components directly:
- `load_all_model`: Loads the VAE, UNet, and position encoding models
- `AudioProcessor`: Processes audio input files and extracts features
- `get_landmark_and_bbox`: Detects faces and extracts bounding boxes
- `get_image`: Handles the face blending process
- `FaceParsing`: Manages face parsing for accurate blending

Sources: [app.py:168-172](), [app.py:390-429]()

### 6.3 FFMPEG Integration

The interface integrates with FFMPEG for video processing:

1. Checks for FFMPEG availability at startup
2. Adds FFMPEG to PATH if specified in command-line arguments
3. Uses FFMPEG through libraries like imageio and moviepy for:
   - Frame extraction
   - Video encoding
   - Audio integration
   - Frame rate conversion

Sources: [app.py:550-562]()

## 7. Usage Flow

The typical usage flow for the Gradio interface is:

1. **Prepare inputs**:
   - Upload a reference video with a clear face
   - Upload a driving audio file with the speech to be synchronized

2. **Test parameters**:
   - Adjust bbox_shift if the face detection is incorrect
   - Adjust extra_margin and cheek width parameters
   - Click "Test Inpainting" to see the effect on the first frame
   - Iterate until the result looks natural

3. **Generate final video**:
   - Click "Generate" to process the entire video
   - Wait for processing to complete
   - View and download the final dubbed video

Sources: [app.py:521-547]()

## 8. Command-Line Options

The Gradio interface accepts several command-line options for customization:

| Option | Description | Default |
|--------|-------------|---------|
| --ffmpeg_path | Path to ffmpeg executable | ffmpeg-master-latest-win64-gpl-shared\bin |
| --ip | IP address to bind the server to | 127.0.0.1 |
| --port | Port to run the server on | 7860 |
| --share | Create a public link for sharing | False (flag) |
| --use_float16 | Use half precision for faster inference | False (flag) |

Sources: [app.py:399-406](), [app.py:565-569]()

## 9. Limitations and Considerations

When using the Gradio web interface, consider the following:

1. **Resource requirements**: The interface loads multiple ML models that require significant GPU memory
2. **Processing time**: Full video processing can take time depending on video length and hardware
3. **Face detection**: The quality of results depends on clear faces in the reference video
4. **Parameter tuning**: Different faces may require different parameter settings for optimal results
5. **Frame rate**: All videos are converted to 25 FPS for processing

Sources: [app.py:432-472]()

---

# Page: Training

# Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- configs/training/gpu.yaml
- configs/training/preprocess.yaml
- configs/training/stage1.yaml
- configs/training/stage2.yaml
- configs/training/syncnet.yaml
- musetalk/utils/utils.py
- scripts/preprocess.py

</details>



This document explains the training pipeline for MuseTalk, a real-time lip-syncing model. It covers data preparation, the two-stage training strategy, and configuration options for optimizing the training process. For information about inference using a trained model, see [Inference Modes](#4) and [Command Line Interface](#5.1).

## 1. Overview of Training Process

MuseTalk employs a two-stage training strategy to achieve a balance between visual quality and lip-sync accuracy. The first stage focuses on visual quality using single frames, while the second stage enhances temporal consistency and lip synchronization across multiple frames.

```mermaid
flowchart TD
    Video["Source Videos"] --> Preprocess["Data Preprocessing"]
    Audio["Audio Files"] --> Preprocess
    
    Preprocess -->|"Processed\nDataset"| Stage1["Stage 1 Training\n(Single-frame focus)"]
    Stage1 -->|"Pretrained\nModel"| Stage2["Stage 2 Training\n(Multi-frame focus)"]
    
    Stage2 --> FinalModel["Final MuseTalk Model"]
    
    subgraph "Stage 1 Components"
        Stage1 --> L1Loss["L1 Loss"]
        Stage1 -.-> VGGLoss["VGG Perceptual Loss"]
    end
    
    subgraph "Stage 2 Components"
        Stage2 --> AllLosses["Combined Losses"]
        AllLosses --> L1Loss2["L1 Loss"]
        AllLosses --> VGGLoss2["VGG Loss"]
        AllLosses --> GANLoss["GAN Loss"]
        AllLosses --> SyncLoss["Sync Loss"]
    end
```

Sources: [configs/training/stage1.yaml](), [configs/training/stage2.yaml]()

## 2. Data Preparation

Before training, you need to prepare your dataset through a preprocessing pipeline that extracts video frames, detects faces, and generates audio features.

```mermaid
flowchart LR
    subgraph "Input Data"
        Videos["Source Videos"]
    end
    
    subgraph "Preprocessing Steps"
        direction TB
        ConvertFPS["Convert to 25 FPS"]
        Segment["Segment into Clips"]
        ExtractAudio["Extract Audio"]
        AnalyzeFaces["Analyze Faces\n(Detection & Landmarks)"]
        GenerateMeta["Generate Metadata"]
        SplitData["Split Train/Val Sets"]
    end
    
    subgraph "Output Data"
        VideoFrames["Video Frames"]
        AudioFeatures["Audio Features"]
        FaceMeta["Face Metadata"]
        TrainList["Training List"]
        ValList["Validation List"]
    end
    
    Videos --> ConvertFPS
    ConvertFPS --> Segment
    Segment --> ExtractAudio
    Segment --> AnalyzeFaces
    AnalyzeFaces --> GenerateMeta
    GenerateMeta --> SplitData
    
    SplitData --> TrainList
    SplitData --> ValList
    ExtractAudio --> AudioFeatures
    AnalyzeFaces --> FaceMeta
    Segment --> VideoFrames
```

Sources: [scripts/preprocess.py:77-325]()

### 2.1 Running the Preprocessing Script

To prepare your dataset, run the preprocessing script with the appropriate configuration:

```bash
python -m scripts.preprocess --config ./configs/training/preprocess.yaml
```

The preprocessing script performs the following operations:

1. **Convert videos to 25 FPS**: Standardizes all videos to the training frame rate
2. **Segment videos**: Splits videos into fixed-length clips (default: 30 seconds)
3. **Extract audio**: Extracts and converts audio to 16kHz WAV format
4. **Analyze faces**: Detects faces and facial landmarks in each frame
5. **Generate metadata**: Creates JSON files with face locations and landmarks
6. **Split data**: Divides the dataset into training and validation sets

Sources: [scripts/preprocess.py:292-325](), [configs/training/preprocess.yaml]()

### 2.2 Preprocessing Configuration

The preprocessing configuration file (`configs/training/preprocess.yaml`) contains essential parameters for data preparation:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `clip_len_second` | Length of each video clip in seconds | 30 |
| `video_root_raw` | Path to source videos | "./dataset/HDTF/source/" |
| `val_list_hdtf` | List of video IDs for validation | [List of IDs] |
| `video_root_25fps` | Output path for 25 FPS videos | "./dataset/HDTF/video_root_25fps/" |
| `video_audio_clip_root` | Output path for video clips and audio | "./dataset/HDTF/video_audio_clip_root/" |
| `meta_root` | Output path for metadata files | "./dataset/HDTF/meta/" |

Sources: [configs/training/preprocess.yaml]()

## 3. Two-Stage Training Process

MuseTalk employs a two-stage training strategy to balance visual quality and lip-sync accuracy. Each stage has different configurations and objectives.

```mermaid
graph TD
    subgraph "Stage 1: Focus on Visual Quality"
        SingleFrame["Single-frame processing\n(n_sample_frames=1)"]
        HighBatch["High batch size\n(train_bs=32)"]
        BasicLoss["Basic L1 loss\n(visual fidelity)"]
    end
    
    subgraph "Stage 2: Focus on Temporal Coherence"
        MultiFrame["Multi-frame processing\n(n_sample_frames=16)"]
        LowBatch["Low batch size\n(train_bs=2)"]
        AdvancedLoss["Advanced losses\n(GAN + Perceptual + Sync)"]
        GradAcc["Gradient accumulation\n(steps=8)"]
    end
    
    Stage1Out["Stage 1 Model\n(unet.pth)"] --> Stage2In["Stage 2 Input\n(random_init_unet=False)"]
    
    SingleFrame --> Stage1Out
    HighBatch --> Stage1Out
    BasicLoss --> Stage1Out
    
    Stage2In --> MultiFrame
    MultiFrame --> Stage2Out["Final Model"]
    LowBatch --> Stage2Out
    AdvancedLoss --> Stage2Out
    GradAcc --> Stage2Out
```

Sources: [configs/training/stage1.yaml](), [configs/training/stage2.yaml]()

### 3.1 Stage 1: Visual Quality Focus

The first training stage emphasizes visual quality by processing single frames with a high batch size.

To start Stage 1 training:

```bash
sh train.sh stage1
```

Key configuration parameters for Stage 1:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `random_init_unet` | True | Start with randomly initialized weights |
| `data.n_sample_frames` | 1 | Process one frame at a time |
| `data.train_bs` | 32 | Larger batch size for stable training |
| `loss_params.l1_loss` | 1.0 | Primary loss for visual quality |
| `loss_params.vgg_loss` | 0.01 | Secondary perceptual loss |
| `loss_params.gan_loss` | 0 | GAN not used in Stage 1 |
| `loss_params.sync_loss` | 0 | Sync not used in Stage 1 |

Sources: [configs/training/stage1.yaml]()

### 3.2 Stage 2: Temporal Consistency Focus

The second stage enhances temporal consistency and lip synchronization by processing multiple consecutive frames and introducing additional loss functions.

To start Stage 2 training:

```bash
sh train.sh stage2
```

Key configuration parameters for Stage 2:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `random_init_unet` | False | Use Stage 1 model as initialization |
| `data.n_sample_frames` | 16 | Process 16 consecutive frames |
| `data.train_bs` | 2 | Smaller batch size due to memory constraints |
| `solver.gradient_accumulation_steps` | 8 | Accumulate gradients to simulate larger batch |
| `loss_params.l1_loss` | 1.0 | Maintain visual quality |
| `loss_params.vgg_loss` | 0.01 | Perceptual loss |
| `loss_params.gan_loss` | 0.01 | Adversarial training for realism |
| `loss_params.sync_loss` | 0.05 | Ensure good lip synchronization |

Sources: [configs/training/stage2.yaml]()

## 4. Loss Functions

MuseTalk uses multiple loss functions to achieve high-quality lip synchronization:

```mermaid
flowchart TD
    subgraph "Training Loss Components"
        L1["L1 Loss\n(Pixel Reconstruction)"]
        VGG["VGG Loss\n(Perceptual Quality)"]
        GAN["GAN Loss\n(Realism)"]
        FM["Feature Matching Loss\n(Stable GAN Training)"]
        Sync["SyncNet Loss\n(Lip Synchronization)"]
    end
    
    Pred["Predicted Frame"] --> L1
    Target["Target Frame"] --> L1
    
    Pred --> VGG
    Target --> VGG
    
    Pred --> GAN
    
    Pred --> FM
    Target --> FM
    
    Pred --> Sync
    Audio["Audio Features"] --> Sync
```

Sources: [configs/training/stage1.yaml:34-42](), [configs/training/stage2.yaml:34-42]()

### 4.1 L1 Loss

L1 loss measures the pixel-wise absolute difference between generated and target frames, ensuring basic visual fidelity. It is used in both training stages.

### 4.2 VGG Perceptual Loss

VGG perceptual loss compares features extracted from multiple layers of a pretrained VGG network, helping to capture semantic and textural similarities beyond pixel-level comparisons.

### 4.3 GAN Loss and Feature Matching

Used in Stage 2, GAN loss employs adversarial training with a discriminator network to improve realism. Feature matching loss compares intermediate features from the discriminator to achieve more stable GAN training.

### 4.4 Sync Loss

Sync loss uses a pretrained SyncNet model to measure the synchronization between generated lip movements and audio features, ensuring accurate lip-sync quality.

Sources: [configs/training/syncnet.yaml]()

## 5. Hardware Requirements and Performance Optimization

Training MuseTalk is computationally intensive, especially for Stage 2. Here are the GPU memory requirements based on testing with NVIDIA H20 GPUs:

### 5.1 Stage 1 Memory Usage

| Batch Size | Gradient Accumulation | Memory per GPU | Recommendation |
|:----------:|:----------------------:|:--------------:|:--------------:|
| 8          | 1                      | ~32GB          |                |
| 16         | 1                      | ~45GB          |                |
| 32         | 1                      | ~74GB          | ✓              |

### 5.2 Stage 2 Memory Usage

| Batch Size | Gradient Accumulation | Memory per GPU | Recommendation |
|:----------:|:----------------------:|:--------------:|:--------------:|
| 1          | 8                      | ~54GB          |                |
| 2          | 2                      | ~80GB          |                |
| 2          | 8                      | ~85GB          | ✓              |

To adjust the GPU configuration for your hardware, modify the `configs/training/gpu.yaml` file:

```yaml
gpu_ids: "0,1,2,3"  # Specify the GPU IDs to use
num_processes: 4     # Should match the number of GPUs
```

If your GPU memory is limited, you can adjust these parameters in the configuration files:

1. **Reduce batch size**: Lower `data.train_bs` and increase `solver.gradient_accumulation_steps`
2. **Reduce frames per sample**: Lower `data.n_sample_frames` in Stage 2
3. **Enable mixed precision**: Set `solver.mixed_precision` to 'fp16' instead of 'fp32'

Sources: [configs/training/gpu.yaml](), [README.md:396-411]()

## 6. Model Checkpoints and Saving

During training, model checkpoints are saved at regular intervals specified by the `checkpointing_steps` parameter (10000 steps for Stage 1, 2000 steps for Stage 2). The training process automatically manages checkpoints and will delete older ones based on the `total_limit` parameter to save disk space.

The final model from Stage 2 will be saved as `unet.pth` which can be used for inference as described in the [Inference Modes](#4) section.

Sources: [musetalk/utils/utils.py:206-243]()

## 7. Troubleshooting and Common Issues

### 7.1 Out of Memory Errors
If you encounter out of memory errors, try:
- Reducing batch size
- Increasing gradient accumulation steps
- Using fewer GPUs with larger memory rather than more GPUs with limited memory
- Enabling gradient checkpointing (already enabled by default)

### 7.2 Training Instability
If training becomes unstable, particularly in Stage 2 with GAN components:
- Reduce the learning rate (`solver.learning_rate`)
- Adjust the loss weights, particularly reducing `loss_params.gan_loss`
- Ensure the Stage 1 model converged properly before starting Stage 2

Sources: [configs/training/stage1.yaml](), [configs/training/stage2.yaml]()

---

# Page: Sample Data and Examples

# Sample Data and Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- data/audio/eng.wav
- data/audio/yongen.wav
- data/video/yongen.mp4

</details>



This page provides an overview of the sample data included in the MuseTalk repository and demonstrates how to use these samples for inference. It covers the available example files, how to run inference on sample data, and how to adjust parameters for optimal results. For information about training with your own data, see [Training](#6).

## Available Sample Data

MuseTalk includes several sample files to help you get started with testing the system without requiring additional downloads.

### Audio Samples

The repository contains sample audio files in the `data/audio` directory:

| File | Description | Duration |
|------|-------------|----------|
| `eng.wav` | English sample audio | ~30 seconds |

### Sample Videos

Example videos are included for testing and demonstration purposes:

| Category | Location | Description |
|----------|----------|-------------|
| Reference Videos | `assets/demo/*/*.png` <br> `assets/demo/*/*.jpeg` | Sample images and videos in various directories |
| Test Cases | Shown in README.md | Multiple examples showing input video, MuseTalk 1.0 output, and MuseTalk 1.5 output |

Sources: [README.md:54-124](). [data/audio/eng.wav](). 

## Sample Data Flow

The following diagram illustrates how sample data flows through the MuseTalk system during inference:

```mermaid
flowchart TD
    subgraph "Input Samples"
        refVideo["Reference Video/Image\n(assets/demo/*/*)"]
        audioSample["Audio Sample\n(data/audio/eng.wav)"]
    end

    subgraph "Inference Process"
        inference["scripts.inference or\nscripts.realtime_inference"]
        
        subgraph "Processing Stages"
            faceDetect["Face Detection & Landmarks"]
            audioProc["Audio Feature Extraction\n(Whisper model)"]
            vaeEncode["VAE Encoding\n(Latent Space)"]
            unetInfer["UNet Inference\n(Audio-driven Generation)"]
            vaeDecode["VAE Decoding\n(Generated Faces)"]
            blending["Image Blending\n(Final Output)"]
        end
    end

    subgraph "Output Results"
        output["Generated Lip-synced Video\n(results/test or results/realtime)"]
    end

    refVideo --> inference
    audioSample --> inference
    
    inference --> faceDetect
    inference --> audioProc
    
    faceDetect --> vaeEncode
    audioProc --> unetInfer
    vaeEncode --> unetInfer
    unetInfer --> vaeDecode
    vaeDecode --> blending
    faceDetect --> blending
    refVideo --> blending
    
    blending --> output
    audioSample --> output
```

Sources: [README.md:138-200]().

## Running Inference with Sample Data

### Basic Command Structure

The inference commands follow this basic structure:

```mermaid
flowchart LR
    subgraph "Command Components"
        script["Inference Script\n(inference.sh)"]
        version["Version\n(v1.0 or v1.5)"]
        mode["Mode\n(normal or realtime)"]
    end
    
    script --> version
    version --> mode
```

Sources: [README.md:257-304]().

### Normal Inference Example

This example demonstrates running normal inference using MuseTalk 1.5 on the sample data:

```bash
# Linux
sh inference.sh v1.5 normal

# Windows
python -m scripts.inference --inference_config configs\inference\test.yaml --result_dir results\test --unet_model_path models\musetalkV15\unet.pth --unet_config models\musetalkV15\musetalk.json --version v15 --ffmpeg_path [path_to_ffmpeg]
```

The script will use the configuration from `configs/inference/test.yaml`, which specifies the input video and audio paths. The output will be saved in the `results/test` directory.

Sources: [README.md:271-293]().

### Real-time Inference Example

To run real-time inference on the sample data:

```bash
# Linux
sh inference.sh v1.5 realtime

# Windows
python -m scripts.realtime_inference --inference_config configs\inference\realtime.yaml --result_dir results\realtime --unet_model_path models\musetalkV15\unet.pth --unet_config models\musetalkV15\musetalk.json --version v15 --fps 25 --ffmpeg_path [path_to_ffmpeg]
```

For faster generation without saving intermediate images:

```bash
python -m scripts.realtime_inference --inference_config configs/inference/realtime.yaml --skip_save_images
```

Sources: [README.md:295-331]().

## Configuration File Structure

The inference configuration files control which sample data is used and how it's processed:

```mermaid
classDiagram
    class "test.yaml" {
        video_path: Input video/image path
        audio_path: Input audio file path
        bbox_shift: Face bounding box adjustment
        other_parameters: Various processing options
    }
    
    class "realtime.yaml" {
        preparation: Boolean (process new avatar)
        video_path: Avatar video/image path
        audio_clips: List of audio files
        other_parameters: Various processing options
    }
```

Sources: [README.md:316-326]().

## Parameter Tuning for Sample Data

### Adjusting `bbox_shift` Parameter

The `bbox_shift` parameter significantly affects lip-syncing results. It controls the face mask region:

| Parameter Value | Effect |
|-----------------|--------|
| Positive values | Increase mouth openness (moves toward lower half) |
| Negative values | Decrease mouth openness (moves toward upper half) |

Example usage:

```bash
python -m scripts.inference --inference_config configs/inference/test.yaml --bbox_shift -7
```

The adjustable range typically falls between -9 and 9, depending on the specific face in the sample.

```mermaid
flowchart TD
    subgraph "bbox_shift Parameter Effect"
        original["Original Bounding Box"]
        
        subgraph "Adjustments"
            direction LR
            negative["Negative values\n(Smaller mouth openness)"]
            zero["Zero\n(Default)"]
            positive["Positive values\n(Larger mouth openness)"]
        end
        
        result["Final Generated Face"]
    end
    
    original --> negative & zero & positive
    negative & zero & positive --> result
```

Sources: [README.md:499-508]().

## Example Test Cases

The repository includes several test cases demonstrating MuseTalk's capabilities. Here are some examples from the README:

| Input Type | Processing | Result |
|------------|------------|--------|
| Static image | Image → MuseV (for video) → MuseTalk | Talking video from still image |
| Video | Video → MuseTalk (audio dubbing) | Lip-synced video with new audio |
| Animated character | Character video → MuseTalk | Animated character with synchronized lip movements |

Each of these examples demonstrates the flexibility of the system with different types of input samples.

```mermaid
flowchart LR
    subgraph "Example Workflow"
        input["Input Samples\n(Various formats)"]
        museV["MuseV\n(Optional for still images)"]
        museTalk["MuseTalk\n(Lip-syncing)"]
        output["Output\n(Synchronized video)"]
    end
    
    input -->|"For still images"| museV
    museV --> museTalk
    input -->|"For videos"| museTalk
    museTalk --> output
```

Sources: [README.md:413-497](), [README.md:511-514]().

## Version Comparison with Sample Data

The repository demonstrates differences between MuseTalk versions 1.0 and 1.5 using the same sample inputs:

| Feature | MuseTalk 1.0 | MuseTalk 1.5 |
|---------|-------------|--------------|
| Model Weight | `models/musetalk/pytorch_model.bin` | `models/musetalkV15/unet.pth` |
| Loss Function | Basic Loss | Enhanced Loss (Perceptual + GAN + Sync) |
| Blending | Standard Blending | Enhanced Blending with Configurable Cheeks |
| Sample Results | Shown in README.md middle column | Shown in README.md right column |

The comparison examples in the README visually demonstrate the improved clarity, identity preservation, and lip-sync accuracy in version 1.5.

Sources: [README.md:23-26](), [README.md:54-124]().

## Gradio Web Interface Examples

The Gradio web interface allows interactive testing with sample data and parameter adjustment:

```mermaid
flowchart TD
    subgraph "Gradio Web Interface Workflow"
        uploadVideo["Upload Reference Video/Image"]
        uploadAudio["Upload Audio File"]
        adjustParams["Adjust Parameters\n(bbox_shift, etc.)"]
        generateFirst["Generate First Frame\n(Parameter Tuning)"]
        generateFull["Generate Full Video"]
        downloadResult["Download Result"]
    end
    
    uploadVideo --> adjustParams
    uploadAudio --> adjustParams
    adjustParams --> generateFirst
    generateFirst -->|"Iterative Tuning"| adjustParams
    adjustParams -->|"Final Parameters"| generateFull
    generateFull --> downloadResult
```

To launch the Gradio interface with the samples:

```bash
python app.py --use_float16 --ffmpeg_path [path_to_ffmpeg]
```

Sources: [README.md:333-342]().

## Combining MuseV and MuseTalk with Sample Data

For complete virtual human generation, you can combine MuseV and MuseTalk:

1. Use MuseV to generate a video from text, image, or pose
2. Apply frame interpolation if needed to increase frame rate
3. Use MuseTalk to generate lip-synced video with your audio

```mermaid
flowchart LR
    subgraph "Combined Pipeline"
        input["Input\n(Text, Image, or Pose)"]
        museV["MuseV\n(Video Generation)"]
        frameInterp["Frame Interpolation\n(Optional)"]
        audioInput["Audio Input"]
        museTalk["MuseTalk\n(Lip-syncing)"]
        output["Final Output\n(Talking Avatar)"]
    end
    
    input --> museV
    museV --> frameInterp
    frameInterp --> museTalk
    audioInput --> museTalk
    museTalk --> output
```

Sources: [README.md:511-514]().

## Performance Considerations

When running inference on the sample data, note these performance characteristics:

| Configuration | Hardware | Performance |
|---------------|----------|-------------|
| Real-time Mode | NVIDIA Tesla V100 | 30+ FPS |
| Web UI (fp16) | NVIDIA GeForce RTX 3050 Ti (4GB VRAM) | ~5 minutes for 8-second video |

For optimal results with sample data, use videos with 25fps frame rate, which matches the model's training data. If your video has a different frame rate, consider using frame interpolation or convert it to 25fps using ffmpeg.

Sources: [README.md:319-320](), [README.md:334-336]().

---

# Page: Parameter Tuning

# Parameter Tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- assets/BBOX_SHIFT.md
- assets/demo/man/man.png
- assets/demo/musk/musk.png
- assets/demo/sit/sit.jpeg

</details>



This page provides guidance on adjusting parameters in MuseTalk to optimize generation results for different faces and audio inputs. The primary focus is on the `bbox_shift` parameter and other key settings that significantly impact the quality and behavior of lip-sync generation. For information about the overall inference process, see [Inference Modes](#4).

## 1. Key Parameters Overview

MuseTalk contains several adjustable parameters that can significantly affect the quality of generated videos. The most important parameters include:

| Parameter | Description | Impact |
|-----------|-------------|--------|
| `bbox_shift` | Adjusts the upper bound of the face mask | Controls mouth openness and lip movement intensity |
| `width_shift` | Adjusts face mask width | Controls cheek width in generated faces |
| `batch_size` | Number of frames processed at once | Affects processing speed and memory usage |
| `fps` | Frames per second in output video | Affects smoothness of motion |

The quality of the lip-sync generation is highly dependent on proper parameter tuning, especially for faces with different shapes and proportions.

Sources: [README.md:496-509](), [assets/BBOX_SHIFT.md:1-26]()

## 2. Understanding the bbox_shift Parameter

The `bbox_shift` parameter is the most critical adjustment for optimizing lip-sync quality. It controls the position of the upper bound of the face mask, which directly impacts how audio features influence lip movements.

```mermaid
flowchart TD
    subgraph "Face Detection and Masking"
        FD["Face Detection"] --> |"Detects face region"| FB["Bounding Box"]
        FL["Facial Landmarks"] --> |"Identifies key points"| FM["Face Mask Creation"]
        FB --> FM
        FM --> |"Applies bbox_shift"| AM["Adjusted Mask"]
    end
    
    subgraph "Effect on Generation"
        AM --> |"Negative shift\n(moves up)"| LS["Less mouth movement\nBetter face details"]
        AM --> |"Positive shift\n(moves down)"| MS["More mouth movement\nStronger lip sync"]
    end
```

### 2.1 How bbox_shift Works

During training, MuseTalk uses a combination of face detection results (bounding box) and facial landmarks to determine the region of the head segmentation box:

* The **upper bound** of the bbox is used as the upper boundary of the segmentation box
* The **maximum y-value** of the facial landmarks is used as the lower boundary
* The **min/max x-values** of the landmarks are used as the left/right boundaries

The mask's upper bound typically aligns with one of three key facial landmarks:
- Landmark 28 (15% of dataset cases)
- Landmark 29 (63% of dataset cases)
- Landmark 30 (22% of dataset cases)

```mermaid
flowchart TD
    subgraph "Facial Landmarks and Mask Upper Bound"
        FL["Original Facial\nLandmarks"] --> L28["Landmark 28\n(15% of cases)"]
        FL --> L29["Landmark 29\n(63% of cases)"]
        FL --> L30["Landmark 30\n(22% of cases)"]
        
        L28 --> |"Further from mouth"| FD["More focus on\nfacial details"]
        L30 --> |"Closer to mouth"| LM["More focus on\nlip movement"]
        L29 --> |"Balance point"| BL["Balanced generation"]
    end
```

### 2.2 Impact on Generation

The position of the mask's upper bound affects how audio features contribute to the generation:

* **Upper bound closer to mouth** (positive bbox_shift): Audio features contribute more to lip movements, resulting in more pronounced mouth movements but potentially less facial detail fidelity
* **Upper bound further from mouth** (negative bbox_shift): Audio features contribute more to generating facial appearance details, resulting in better facial fidelity but potentially less pronounced lip movements

Sources: [assets/BBOX_SHIFT.md:1-11]()

## 3. How to Use bbox_shift

Using the `bbox_shift` parameter effectively involves a two-step process:

### 3.1 Step 1: Determine the Adjustable Range

Run inference with the default configuration to determine the adjustable range for your specific input:

```bash
python -m scripts.inference --inference_config configs/inference/test.yaml
```

This will output an adjustable range, for example:
```
********************************************bbox_shift parameter adjustment**********************************************************
Total frame:「838」 Manually adjust range : [ -9~9 ] , the current value: 0
*************************************************************************************************************************************
```

### 3.2 Step 2: Adjust Within the Range

Re-run the script with a specific `bbox_shift` value within the identified range:

```bash
python -m scripts.inference --inference_config configs/inference/test.yaml --bbox_shift -7
```

### 3.3 Guidelines for Adjustment

* **Positive values** (moving the mask bound down): Generally increases mouth openness
* **Negative values** (moving the mask bound up): Generally decreases mouth openness
* **Start with small adjustments**: Try values at 1/3 increments of your range (e.g., -6, -3, 0, 3, 6 for a range of [-9, 9])
* **Generate test frames**: Create single frames to test different values before generating full videos

```mermaid
flowchart LR
    subgraph "bbox_shift Adjustment Process"
        Start["Default Run\nIdentify Range"] --> |"Parse output"| Range["Note Range\ne.g. [-9, 9]"]
        Range --> |"Try negative values"| Neg["Decreased Mouth\nOpenness\n(e.g. -7)"]
        Range --> |"Try positive values"| Pos["Increased Mouth\nOpenness\n(e.g. +7)"]
        Neg --> |"Evaluate results"| Eval["Choose Optimal\nValue"]
        Pos --> |"Evaluate results"| Eval
        Eval --> |"Use final value"| Final["Generate Final\nVideo"]
    end
```

Sources: [assets/BBOX_SHIFT.md:12-26](), [README.md:499-508]()

## 4. Using the Gradio Interface for Parameter Tuning

MuseTalk provides a Gradio web interface that allows for intuitive parameter tuning with visual feedback.

### 4.1 Launching the Interface

```bash
python app.py --use_float16 --ffmpeg_path <path_to_ffmpeg>
```

### 4.2 Efficient Parameter Tuning Workflow

The Gradio interface allows you to generate only the first frame to quickly test different parameters:

1. Upload your reference video and audio
2. Adjust the `bbox_shift` parameter 
3. Select "Generate First Frame Only"
4. Click "Generate"
5. Review the result and adjust parameters as needed
6. Once satisfied, deselect "Generate First Frame Only" and generate the full video

This approach is much faster than generating entire videos for each parameter adjustment.

```mermaid
flowchart TD
    subgraph "Gradio Interface Parameter Tuning"
        Upload["Upload Video\nand Audio"] --> Adjust["Adjust Parameters\n(bbox_shift, etc.)"]
        Adjust --> FirstFrame["Generate\nFirst Frame Only"]
        FirstFrame --> Review["Review Result"]
        Review --> |"Needs adjustment"| Adjust
        Review --> |"Satisfied"| FullVideo["Generate\nFull Video"]
    end
```

Sources: [README.md:333-336]()

## 5. Other Tunable Parameters

While `bbox_shift` is the most important parameter, several other parameters can be adjusted to optimize results:

### 5.1 Image Parameters

| Parameter | Description | Impact |
|-----------|-------------|--------|
| `width_shift` | Adjusts the width of the face mask | Controls the width of generated face features, useful for faces with different proportions |
| `smooth_boundary` | Controls mask blending smoothness | Higher values create softer transitions between generated and original content |
| `batch_size` | Number of frames processed in a batch | Affects processing speed and memory requirements |

### 5.2 Audio Processing Parameters

| Parameter | Description | Impact |
|-----------|-------------|--------|
| `audio_preprocessing` | Audio preprocessing method | Affects how audio features are extracted |
| `audio_energy_threshold` | Threshold for audio energy detection | Controls sensitivity to quiet sounds |

### 5.3 Video Output Parameters

| Parameter | Description | Impact |
|-----------|-------------|--------|
| `fps` | Frames per second in output video | Affects smoothness; 25fps recommended (matches training) |
| `frame_format` | Output frame format | PNG offers better quality but larger files than JPG |

### 5.4 Resource Management Parameters

| Parameter | Description | Impact |
|-----------|-------------|--------|
| `use_float16` | Use half-precision floating point | Reduces VRAM usage but may slightly reduce quality |
| `skip_save_images` | Skip saving intermediate frames | Faster generation without saving each frame |

Sources: [README.md:316-321](), [README.md:328-331]()

## 6. Parameter Tuning Based on Face Characteristics

Different face types may require different parameter adjustments for optimal results:

### 6.1 Face Shape Considerations

```mermaid
flowchart TD
    subgraph "Face Shape Parameter Recommendations"
        Round["Round Faces"] --> |"Often need"| RoundParams["Negative bbox_shift\nPositive width_shift"]
        Long["Long/Narrow Faces"] --> |"Often need"| LongParams["Positive bbox_shift\nNegative width_shift"]
        Wide["Wide Faces"] --> |"Often need"| WideParams["Neutral bbox_shift\nNegative width_shift"]
    end
```

### 6.2 Facial Feature Considerations

* **Prominent cheekbones**: May require negative `width_shift` to avoid distortion
* **Thin lips**: Often benefit from slightly positive `bbox_shift` to increase mouth movement
* **Full lips**: May need negative `bbox_shift` to avoid exaggerated movements
* **Facial hair**: Can affect face detection; may require manual adjustment of face boundaries

## 7. Version-Specific Parameter Tuning

MuseTalk has different versions with slightly different parameter behavior:

### 7.1 MuseTalk 1.0 vs 1.5

```mermaid
flowchart TD
    subgraph "Version-Specific Parameter Behavior"
        V1["MuseTalk 1.0"] --> |"Uses"| V1P["Basic Loss Function\nStandard Blending"]
        V15["MuseTalk 1.5"] --> |"Uses"| V15P["Enhanced Loss\nImproved Blending"]
        
        V1P --> |"Parameter impact"| V1I["More sensitive to\nbbox_shift"]
        V15P --> |"Parameter impact"| V15I["More robust\nConfigurable cheeks"]
    end
```

| Parameter | MuseTalk 1.0 | MuseTalk 1.5 |
|-----------|--------------|--------------|
| `bbox_shift` | More sensitive | More balanced response |
| `width_shift` | Limited effect | Enhanced cheek width control |
| Blending parameters | Standard | Enhanced with configurable cheeks |

Sources: [README.md:23-26]()

## 8. Recommended Parameter Tuning Workflow

For optimal results, follow this recommended workflow:

1. **Start with defaults**: Run once with default parameters
2. **Identify range**: Note the adjustable `bbox_shift` range
3. **Test first frame**: Use the Gradio interface or generate only the first frame with different values
4. **Refine bbox_shift**: Start with the middle of the range and move up or down based on results
5. **Adjust width_shift**: After finding the optimal `bbox_shift`, adjust `width_shift` if needed
6. **Fine-tune other parameters**: Make smaller adjustments to other parameters
7. **Generate test video**: Create a short clip to verify all parameters work well together
8. **Generate final output**: Use the optimized parameters for the full video

```mermaid
flowchart TD
    subgraph "Complete Parameter Tuning Workflow"
        Start["Run with\nDefault Parameters"] --> Range["Identify\nAdjustable Range"]
        Range --> Test["Test First Frame\nwith Various Values"]
        Test --> BBox["Optimize\nbbox_shift"]
        BBox --> Width["Adjust\nwidth_shift"]
        Width --> Other["Fine-tune\nOther Parameters"]
        Other --> Short["Generate\nShort Test Video"]
        Short --> |"Verify results"| Final["Generate\nFinal Output"]
        Short --> |"Needs adjustment"| BBox
    end
```

## 9. Troubleshooting Common Parameter-Related Issues

| Issue | Possible Cause | Solution |
|-------|----------------|----------|
| Mouth barely moves | `bbox_shift` too negative | Try more positive `bbox_shift` values |
| Mouth moves too much | `bbox_shift` too positive | Try more negative `bbox_shift` values |
| Distorted face sides | Incorrect `width_shift` | Adjust `width_shift` to match face proportions |
| Jittery movement | Processing individual frames | Use default `batch_size` or increase it |
| Low quality output | Using `use_float16` | Switch to full precision if VRAM allows |
| Poor sync with audio | Non-standard FPS | Use 25fps (same as training) |

## 10. Conclusion

Parameter tuning, particularly of the `bbox_shift` parameter, is essential for achieving optimal results with MuseTalk. The impact of parameter adjustments varies based on face shape, facial features, and the specific version of MuseTalk being used. Using the recommended workflow and understanding how each parameter affects generation will help you achieve the best possible lip-sync quality for your specific inputs.

For more detailed information about the system architecture and components, refer to [Model Architecture](#3) and its sub-pages.

---

# Page: Troubleshooting and FAQ

# Troubleshooting and FAQ

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- app.py
- requirements.txt

</details>



This document provides solutions to common issues encountered when using MuseTalk and answers to frequently asked questions. For information about parameter tuning and optimization, see [Parameter Tuning](#8).

## Common Installation Issues

### Model Weight Download Problems

If you encounter issues downloading model weights, try the following solutions:

| Issue | Solution |
|-------|----------|
| Missing model files | Use the provided download scripts (`download_weights.sh` for Linux, `download_weights.bat` for Windows) |
| Manual download needed | Download manually from the links in [README.md:220-230]() and place them in the correct directory structure |
| Permission denied errors | Ensure you have write permissions to the `models` directory |
| Incomplete downloads | Check your internet connection and retry, or use a VPN if HuggingFace is blocked in your region |

The system checks for required model files at startup as shown in app.py:

```python
# Required model files check
required_models = {
    "MuseTalk": f"{CheckpointsDir}/musetalkV15/unet.pth",
    "MuseTalk": f"{CheckpointsDir}/musetalkV15/musetalk.json",
    "SD VAE": f"{CheckpointsDir}/sd-vae/config.json",
    "Whisper": f"{CheckpointsDir}/whisper/config.json",
    "DWPose": f"{CheckpointsDir}/dwpose/dw-ll_ucoco_384.pth",
    "SyncNet": f"{CheckpointsDir}/syncnet/latentsync_syncnet.pt",
    "Face Parse": f"{CheckpointsDir}/face-parse-bisent/79999_iter.pth",
    "ResNet": f"{CheckpointsDir}/face-parse-bisent/resnet18-5c106cde.pth"
}
```

Sources: [app.py:131-142](), [README.md:220-230]()

### FFmpeg Setup Issues

FFmpeg is a critical dependency for MuseTalk's video processing capabilities. Common issues include:

| Issue | Solution |
|-------|----------|
| FFmpeg not found | Follow installation instructions in [README.md:187-201]() |
| Path configuration errors | Set `ffmpeg_path` parameter correctly when running the application |
| Codec errors | Ensure you have the required codecs installed with your FFmpeg build |
| Permission issues | Ensure FFmpeg executable has proper permissions |

The system will attempt to add FFmpeg to your PATH when launching:

```python
if not fast_check_ffmpeg():
    print(f"Adding ffmpeg to PATH: {args.ffmpeg_path}")
    # According to operating system, choose path separator
    path_separator = ';' if sys.platform == 'win32' else ':'
    os.environ["PATH"] = f"{args.ffmpeg_path}{path_separator}{os.environ['PATH']}"
```

Sources: [app.py:550-558](), [README.md:187-201]()

### Dependency and Environment Issues

Common dependency issues and their solutions:

| Issue | Solution |
|-------|----------|
| PyTorch version conflicts | Use the exact versions specified in [README.md:158-167]() (PyTorch 2.0.1) |
| CUDA compatibility issues | Ensure your CUDA version is compatible (recommended: CUDA 11.7/11.8) |
| MMLab package errors | Install using `mim` as specified in [README.md:176-185]() |
| Missing Python packages | Run `pip install -r requirements.txt` |

Sources: [README.md:158-167](), [README.md:169-174](), [README.md:176-185](), [requirements.txt:1-20]()

## Inference Problems

### Diagram: Inference Issue Diagnosis Workflow

```mermaid
flowchart TD
    Start["Start Troubleshooting"] --> CheckHW["Check Hardware\nRequirements"]
    CheckHW --> CheckGPU["GPU Memory\nSufficient?"]
    CheckGPU -- "No" --> LowerBatch["Reduce batch_size\nor use --use_float16"]
    CheckGPU -- "Yes" --> CheckModel["Model Files\nCorrectly Loaded?"]
    
    CheckModel -- "No" --> RedownloadModel["Re-download model\nfiles"]
    CheckModel -- "Yes" --> CheckFace["Face Detection\nWorking?"]
    
    CheckFace -- "No" --> AdjustBBox["Try different\nbbox_shift values"]
    CheckFace -- "Yes" --> CheckAudio["Audio Processing\nWorking?"]
    
    CheckAudio -- "No" --> CheckWhisper["Check Whisper\nmodel installation"]
    CheckAudio -- "Yes" --> CheckOutput["Output Video\nGenerating?"]
    
    CheckOutput -- "No" --> CheckFFmpeg["Verify FFmpeg\ninstallation"]
    CheckOutput -- "Yes" --> CheckQuality["Output Quality\nSatisfactory?"]
    
    CheckQuality -- "No" --> AdjustParams["Adjust blending parameters\n(parsing_mode, cheek_width)"]
    CheckQuality -- "Yes" --> End["End: Issue Resolved"]
    
    LowerBatch --> Start
    RedownloadModel --> Start
    AdjustBBox --> Start
    CheckWhisper --> Start
    CheckFFmpeg --> Start
    AdjustParams --> Start
```

Sources: [app.py:184-386](), [README.md:257-327]()

### Face Detection Issues

If the system fails to detect faces in your input video:

| Issue | Solution |
|-------|----------|
| No face detected | Try adjusting the `bbox_shift` parameter (try values between -9 and 9) |
| Multiple faces detected | Ensure only one face is prominently visible in the frame |
| Face detection too slow | Use the `--use_saved_coord` flag after the first run to reuse detection results |
| Face too small/large | Adjust the input video to have an appropriate face size |

From app.py, face detection failure is indicated by:

```python
if bbox == coord_placeholder:
    return None, "No face detected, please adjust bbox_shift parameter"
```

Sources: [app.py:77-78](), [README.md:499-508]()

### VRAM and Performance Issues

If you're experiencing memory issues or slow performance:

| Issue | Solution |
|-------|----------|
| CUDA out of memory error | Use `--use_float16` flag to reduce VRAM usage |
| Slow generation | Reduce `batch_size` in configuration |
| Low FPS | Try real-time inference mode for faster processing |
| Performance degradation | Ensure no other GPU-intensive tasks are running |

Sources: [app.py:405-416](), [README.md:334-338]()

### Video Quality Issues

If the output video quality is not satisfactory:

| Issue | Solution |
|-------|----------|
| Blurred faces | Ensure input video has good resolution and clear faces |
| Poor lip sync | Try different values for `extra_margin` |
| Facial artifacts | Experiment with `parsing_mode` ("jaw" vs "raw") |
| Cheek distortion | Adjust `left_cheek_width` and `right_cheek_width` parameters |

Debug your parameter settings using the "Test Inpainting" feature in the Gradio interface to check how parameters affect the first frame before generating the full video.

Sources: [app.py:36-123](), [app.py:508-511]()

## Real-time Inference Issues

### Diagram: Real-time Inference Setup and Troubleshooting

```mermaid
flowchart TD
    Start["Start Real-time\nInference"] --> AvatarProc["Avatar Preparation\n(preparation=True)"]
    AvatarProc --> FaceDetect["Face Detection\nand Landmarks"]
    FaceDetect --> CoordSave["Save Coordinates"]
    CoordSave --> StreamMode["Switch to Stream Mode\n(preparation=False)"]
    
    StreamMode --> AudioProc["Audio Processing"]
    AudioProc --> Generate["Generate Frames"]
    Generate --> Blend["Blend Output"]
    
    subgraph "Common Issues"
        I1["Issue: Low FPS"] --> S1["Solution: Reduce\ninput resolution"]
        I2["Issue: Avatar preparation\nfails"] --> S2["Solution: Adjust\nbbox_shift parameter"]
        I3["Issue: Audio not\nsynchronized"] --> S3["Solution: Ensure\n25 FPS processing"]
        I4["Issue: Inconsistent\nface tracking"] --> S4["Solution: Use\nstable pose video"]
    end
```

Sources: [README.md:295-327]()

### Real-time Performance Optimization

Tips for improving real-time performance:

| Issue | Solution |
|-------|----------|
| Low frame rate | Set `--skip_save_images` to avoid disk I/O overhead |
| Stuttering output | Ensure your system meets minimum hardware requirements (NVIDIA Tesla V100 or equivalent) |
| Preparation phase slow | This is expected - avatar preparation is compute-intensive but only needed once per avatar |
| High memory usage | Use `--use_float16` for faster inference with lower precision |

Sources: [README.md:326-331](), [app.py:405-416]()

## Web Interface Issues

### Diagram: Gradio Interface Workflow and Troubleshooting

```mermaid
flowchart TD
    WebUI["Gradio Web Interface\n(app.py)"] --> VideoUpload["Upload Reference\nVideo"]
    VideoUpload --> AudioUpload["Upload Driving\nAudio"]
    AudioUpload --> ParamAdjust["Adjust Parameters\n(bbox_shift, parsing_mode, etc.)"]
    
    ParamAdjust --> TestInpaint["Test Inpainting\n(First Frame Only)"]
    TestInpaint -- "Not Satisfied" --> ParamAdjust
    TestInpaint -- "Satisfied" --> FullGenerate["Generate\nFull Video"]
    
    subgraph "Common Issues"
        I1["Video format\nincompatible"] --> S1["Convert to\nstandard format"]
        I2["Video frame rate\nincorrect"] --> S2["System converts\nto 25 FPS"]
        I3["Browser timeout"] --> S3["Use smaller\ninput files"]
        I4["Parameters not\nsaving"] --> S4["Parameters are\nsession-based only"]
    end
```

Sources: [app.py:479-548]()

### Browser and Interface Issues

Common issues with the Gradio web interface:

| Issue | Solution |
|-------|----------|
| Interface not loading | Check if the server is running and accessible at the specified IP/port |
| Timeout during generation | Processing long videos can take significant time; try shorter clips first |
| Parameter slider issues | Refresh the page if sliders become unresponsive |
| Video player not working | Ensure your browser supports HTML5 video playback |

Sources: [app.py:479-570]()

## Frequently Asked Questions

### General Questions

**Q: What is the difference between MuseTalk 1.0 and 1.5?**  
A: MuseTalk 1.5 includes significant improvements over 1.0:
- Integrated training with perceptual loss, GAN loss, and sync loss
- Two-stage training strategy and spatio-temporal data sampling
- Better overall visual quality and lip-sync accuracy
- Enhanced blending with configurable cheek widths

**Q: What hardware is required to run MuseTalk?**  
A: Minimum requirements:
- NVIDIA GPU with at least 4GB VRAM (for fp16 mode)
- For better quality and performance, 8GB+ VRAM is recommended
- Real-time inference (30fps+) has been tested on NVIDIA Tesla V100

**Q: How long does video generation take?**  
A: Processing time depends on hardware, video length, and resolution:
- On an NVIDIA GeForce RTX 3050 Ti Laptop GPU (4GB VRAM), generating an 8-second video takes approximately 5 minutes in fp16 mode.
- Real-time inference can achieve 30fps+ on an NVIDIA Tesla V100.

**Q: Can I use MuseTalk with other AI generation systems?**  
A: Yes, MuseTalk can be combined with other systems:
- Works well with [MuseV](https://github.com/TMElyralab/MuseV) for a complete virtual human solution
- Can be combined with super-resolution models like GFPGAN for higher resolution results

Sources: [README.md:23-27](), [README.md:334-338](), [README.md:510-514](), [README.md:523-524]()

### Technical Questions

**Q: Why does the mouth movement look unnatural?**  
A: Adjust the following parameters:
- Try different `bbox_shift` values (typically between -9 and 9)
- Increase or decrease `extra_margin` to change jaw movement range
- Adjust `left_cheek_width` and `right_cheek_width` for better face blending

**Q: How can I optimize for different face types?**  
A: Different faces may require different parameters:
- First run with default settings to determine the adjustable value range
- For smaller mouth openings, use negative `bbox_shift` values
- For larger mouth openings, use positive `bbox_shift` values
- Use the "Test Inpainting" function in the web UI to quickly test parameter effects

**Q: What frame rate should my input video have?**  
A: MuseTalk works best with 25fps videos, which is the same frame rate used during model training. The system will automatically convert your video to 25fps if it has a different frame rate.

**Q: Can I use MuseTalk for languages other than English?**  
A: Yes, MuseTalk supports multiple languages including Chinese, English, and Japanese, thanks to its use of the Whisper model for audio processing.

Sources: [README.md:499-508](), [app.py:36-123](), [README.md:32-33]()

### Known Limitations

**Q: What are the known limitations of MuseTalk?**  
A: MuseTalk has several known limitations:
1. Resolution: Limited to face region of 256 x 256. For higher resolution, consider combining with super-resolution models.
2. Identity preservation: Some facial details may not be well preserved, such as mustache, lip shape, and color.
3. Jitter: There may be some jitter in the output as the current pipeline uses single-frame generation.

**Q: How can I improve the resolution of the output?**  
A: You can apply super-resolution models such as GFPGAN in combination with MuseTalk to enhance the final output resolution.

**Q: Why do some facial features like mustaches get lost?**  
A: The current version may not perfectly preserve all facial details. This is a known limitation that may be addressed in future versions.

Sources: [README.md:522-529]()

## Debugging Tools

### Testing Inpainting Parameters

The Gradio interface includes a "Test Inpainting" button that processes only the first frame to help you fine-tune parameters before generating the entire video:

1. Upload your reference video and driving audio
2. Adjust parameters (bbox_shift, extra_margin, parsing_mode, cheek widths)
3. Click "1. Test Inpainting" to see the effect on just the first frame
4. Refine parameters until satisfied
5. Click "2. Generate" to process the full video

This saves considerable time compared to generating the entire video for each parameter adjustment.

Sources: [app.py:36-123](), [app.py:514-515]()

### Finding the Optimal bbox_shift Value

The `bbox_shift` parameter significantly impacts mouth openness and overall quality:

1. Start with `bbox_shift` = 0
2. Run the inference with default configuration
3. Note the adjustable value range displayed (typically between -9 and 9)
4. Adjust within this range:
   - Negative values (moving toward upper half): Decrease mouth openness
   - Positive values (moving toward lower half): Increase mouth openness
5. Rerun with your selected value

Sources: [README.md:499-508]()

### System Diagnostics

If you're experiencing persistent issues, check these system aspects:

1. **GPU Utilization**: Monitor using `nvidia-smi` to ensure the GPU is properly utilized
2. **Memory Usage**: Check available VRAM with `nvidia-smi` before and during inference
3. **CPU Usage**: Some preprocessing steps are CPU-intensive; ensure your CPU isn't a bottleneck
4. **Disk I/O**: For better performance, use an SSD instead of HDD, especially for real-time inference

Sources: [README.md:326-331](), [app.py:405-416]()

---

# Page: License and Third-party Components

# License and Third-party Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- LICENSE
- README.md

</details>



This page provides comprehensive information about the licensing structure of the MuseTalk repository and details about the third-party components integrated within the system. For information about the overall system architecture, please see [Overview](#1).

## 1. License Structure

MuseTalk's licensing structure is divided into four distinct categories:

1. **Code**: The entire codebase is released under the MIT License, allowing for both academic and commercial usage without restrictions.
2. **Model**: The trained models are available for any purpose, including commercial applications.
3. **Third-party Components**: Each third-party component must comply with its own license terms (detailed in section 3).
4. **Test Data**: Sample data provided in the repository is collected from the internet and is available for non-commercial research purposes only.

Sources: [LICENSE:1-24](), [README.md:539-544]()

```mermaid
flowchart TD
    subgraph "MuseTalk License Structure"
        A["MuseTalk Repository"] --> B["Code<br>(MIT License)"]
        A --> C["Models<br>(Free for Any Use)"]
        A --> D["Third-party Components<br>(Various Licenses)"]
        A --> E["Test Data<br>(Non-commercial Only)"]
        
        D --> F["MIT Licensed<br>Components"]
        D --> G["Apache 2.0 Licensed<br>Components"]
        D --> H["BSD 3-Clause Licensed<br>Components"]
        
        F --> F1["sd-vae-ft-mse"]
        F --> F2["whisper"]
        F --> F3["face-parsing.PyTorch"]
        G --> G1["DWPose"]
        H --> H1["face-alignment"]
    end
    
    classDef default stroke-width:1px;
```

Sources: [LICENSE:1-24](), [LICENSE:25-153](), [README.md:539-544]()

## 2. MIT License (MuseTalk Core)

The core MuseTalk code is released under the MIT License, with Tencent Music Entertainment Group as the copyright holder. This permissive license allows:

- Free use, modification, and distribution
- Commercial and private use
- No warranty provided
- Copyright notice and license must be included in all copies

The complete MIT License text can be found in the [LICENSE]() file in the repository.

Sources: [LICENSE:1-24]()

## 3. Third-party Components

MuseTalk integrates multiple third-party components, each with its own license. These components are grouped below by license type:

### 3.1 MIT Licensed Components

| Component | Source | Copyright | Function in MuseTalk |
|-----------|--------|-----------|----------------------|
| sd-vae-ft-mse | [Stability AI](https://huggingface.co/stabilityai/sd-vae-ft-mse/tree/main) | Stability AI | Image encoding/decoding in latent space |
| whisper | [OpenAI](https://github.com/openai/whisper) | 2022 OpenAI | Audio processing and feature extraction |
| face-parsing.PyTorch | [zll](https://github.com/zllrunning/face-parsing.PyTorch) | 2019 zll | Face parsing for blending masks |
| LatentSync | [ByteDance](https://huggingface.co/ByteDance/LatentSync/tree/main) | ByteDance | Audio-visual synchronization |

Sources: [LICENSE:28-46](), [README.md:515-518]()

### 3.2 Apache 2.0 Licensed Components

| Component | Source | Function in MuseTalk |
|-----------|--------|----------------------|
| DWPose | [IDEA-Research](https://huggingface.co/yzd-v/DWPose/tree/main) | Pose detection for accurate face alignment |

Sources: [LICENSE:49-114](), [README.md:515-518]()

### 3.3 BSD 3-Clause Licensed Components

| Component | Source | Copyright | Function in MuseTalk |
|-----------|--------|-----------|----------------------|
| face-alignment | [Adrian Bulat](https://github.com/1adrianb/face-alignment/tree/master) | 2017 Adrian Bulat | Facial landmark detection |

Sources: [LICENSE:118-153](), [README.md:515-518]()

### 3.4 Other Components

| Component | Source | Function in MuseTalk |
|-----------|--------|----------------------|
| S3FD.pytorch | [yxlijun](https://github.com/yxlijun/S3FD.pytorch) | Face detection |
| HDTF dataset | [MRzzm](https://github.com/MRzzm/HDTF) | Training data |
| diffusers | [HuggingFace](https://github.com/huggingface/diffusers) | Reference for model structure |

Sources: [LICENSE:156-160](), [README.md:515-518]()

## 4. Component Integration Architecture

The following diagram illustrates how third-party components are integrated into the MuseTalk architecture:

```mermaid
graph TD
    subgraph "MuseTalk System"
        M["MuseTalk Core<br>(MIT License)"]
    end
    
    subgraph "Input Processing"
        FD["Face Detection<br>(S3FD.pytorch)"]
        FA["Face Alignment<br>(face-alignment)"]
        AP["Audio Processing<br>(whisper)"]
    end
    
    subgraph "Model Components"
        VAE["Image Encoding/Decoding<br>(sd-vae-ft-mse)"]
        UNET["MuseTalk UNet<br>(Core Component)"]
    end
    
    subgraph "Post-Processing"
        FP["Face Parsing<br>(face-parsing.PyTorch)"]
        PD["Pose Detection<br>(DWPose)"]
        SN["Synchronization<br>(LatentSync)"]
    end
    
    M --> FD
    M --> FA
    M --> AP
    M --> VAE
    M --> UNET
    M --> FP
    M --> PD
    M --> SN
    
    AP --> UNET
    VAE --> UNET
    
    classDef default stroke-width:1px;
```

Sources: [README.md:47-49](), [README.md:515-518]()

## 5. Code to License Relationship

This diagram illustrates the mapping between code modules and their respective licenses:

```mermaid
graph TD
    subgraph "MIT License"
        A["MuseTalk Core<br>(scripts/, model/)"]
        B["Whisper Integration<br>(whisper_processor.py)"]
        C["VAE Encoding/Decoding<br>(vae.py)"]
        D["Face Parsing<br>(face_parsing.py)"]
    end
    
    subgraph "Apache 2.0"
        E["Pose Estimation<br>(dwpose/)"]
    end
    
    subgraph "BSD 3-Clause"
        F["Facial Landmark Detection<br>(face_alignment/)"]
    end
    
    subgraph "Mixed / External"
        G["S3FD Face Detection<br>(s3fd/)"]
        H["Model Integration Code<br>(inference.py)"]
    end
    
    H --> A
    H --> B
    H --> C
    H --> D
    H --> E
    H --> F
    H --> G
    
    classDef default stroke-width:1px;
```

Sources: [README.md:47-49](), [README.md:515-518](), [LICENSE:25-160]()

## 6. Usage Guidelines

### 6.1 Commercial Use

- **MuseTalk Core Code**: Permitted under MIT License
- **MuseTalk Models**: Permitted for any purpose
- **Third-party Components**: Follow respective licenses
- **Test Data**: Not permitted for commercial use

### 6.2 Required Attributions

When using MuseTalk, proper attribution must include:

1. MIT License copyright notice for MuseTalk
2. Appropriate attributions for third-party components as required by their respective licenses
3. Citation of the MuseTalk paper when used in academic or research contexts:

```
@article{musetalk,
  title={MuseTalk: Real-Time High-Fidelity Video Dubbing via Spatio-Temporal Sampling},
  author={Zhang, Yue and Zhong, Zhizhou and Liu, Minhao and Chen, Zhaokang and Wu, Bin and Zeng, Yubin and Zhan, Chao and He, Yingjie and Huang, Junxin and Zhou, Wenjiang},
  journal={arxiv},
  year={2025}
}
```

Sources: [README.md:530-538](), [README.md:539-544]()

### 6.3 AIGC Content Disclaimer

As stated in the repository's disclaimer, MuseTalk is intended to positively impact AI-driven video generation. Users have freedom to create videos using this tool but must:

1. Comply with local laws
2. Use the technology responsibly
3. Understand that the developers do not assume responsibility for potential misuse

Sources: [README.md:544-544]()

## 7. Third-Party Integrations

The MuseTalk team acknowledges community contributions that make installation and usage more convenient, including:

- [ComfyUI](https://github.com/chaojie/ComfyUI-MuseTalk) - A third-party integration for ComfyUI

Note that third-party integrations are not verified, maintained, or updated by the MuseTalk team. Users should refer to the official MuseTalk repository for authoritative results.

Sources: [README.md:141-145]()

## 8. License FAQs

**Q: Can I use MuseTalk for commercial applications?**  
A: Yes, the code and models are available for commercial use. However, the test data included in the repository is for non-commercial research only.

**Q: Do I need to open-source my application if I use MuseTalk?**  
A: No, the MIT License doesn't require derivative works to be open-sourced.

**Q: What attribution is required when using MuseTalk?**  
A: You must include the copyright notice and MIT License text in your distributions. For academic use, cite the MuseTalk paper.

**Q: Are there any usage limitations?**  
A: The technology should be used responsibly and in compliance with local laws. The test data is limited to non-commercial research.

Sources: [LICENSE:1-24](), [README.md:539-544]()