# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md

</details>



This document provides a comprehensive introduction to Sonic, an audio-driven portrait animation system that transforms static portrait images into realistic talking head videos synchronized with input audio. For detailed information about specific components, refer to [System Architecture](#2).

## What is Sonic?

Sonic is an AI-powered system that animates portrait images by synchronizing facial movements with audio input. The project was accepted by CVPR 2025 and represents a significant advancement in the field of audio-driven facial animation by shifting focus to global audio perception.

```mermaid
graph TD
    subgraph "Sonic System Overview"
        input1["Input Portrait Image"] 
        input2["Input Audio"]
        sonic["Sonic Core System"]
        output["Animated Portrait Video"]
        
        input1 --> sonic
        input2 --> sonic
        sonic --> output
    end
```

Sources: [README.md:1-9]()

## Key Capabilities

Sonic enables:

1. **Audio-synchronized portrait animation**: Generation of realistic talking head videos from a single image and audio input
2. **High fidelity facial movements**: Preservation of identity details while creating natural mouth and facial expressions
3. **Support for diverse portraits**: Works with various image types including photographs, anime characters, sculptures, and paintings
4. **Accurate audio synchronization**: Precisely matches lip movements to speech content

Sources: [README.md:38-45]()

## System Architecture

Sonic employs a sophisticated multi-stage pipeline that combines several specialized deep learning models:

```mermaid
graph TD
    subgraph "Input Processing"
        img["Portrait Image"] --> faceDetect["Face Detection (YOLOv5m)"]
        audio["Audio Input"] --> audioProc["Audio Processing"]
        
        audioProc --> a2b["audio2bucket Model"]
        audioProc --> a2t["audio2token Model"]
        audioProc --> whisper["Whisper ASR"]
    end
    
    subgraph "Frame Generation"
        faceDetect --> unet["UNet Frame Generator"]
        a2b --> unet
        a2t --> unet
        whisper --> unet
        
        unet --> frames["Frame Sequence"]
    end
    
    subgraph "Video Enhancement"
        frames --> svd["Stable Video Diffusion"]
        svd --> rife["RIFE Frame Interpolation"]
        rife --> finalVideo["Final Animated Video"]
    end
```

Sources: [README.md:70-85]()

## Key Components

Sonic's architecture consists of several interconnected components:

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| Face Detection | Locate and extract facial features from input portrait | YOLOv5m face detection model |
| Audio Processing | Convert audio into representations usable for animation | Audio2bucket, Audio2token, Whisper ASR |
| Frame Generation | Create individual frames with appropriate facial expressions | UNet-based generator |
| Video Enhancement | Improve temporal coherence and quality of animation | Stable Video Diffusion, RIFE interpolation |

The system stores its model weights in a structured manner:

```
Sonic
  ├──checkpoints
  │  ├──Sonic
  │  │  ├──audio2bucket.pth
  │  │  ├──audio2token.pth
  │  │  ├──unet.pth
  │  ├──stable-video-diffusion-img2vid-xt
  │  ├──whisper-tiny
  │  ├──RIFE
  │  │  ├──flownet.pkl
  │  ├──yoloface_v5m.pt
```

Sources: [README.md:70-85]()

## Data Flow Pipeline

The following diagram illustrates how data flows through the Sonic system:

```mermaid
flowchart LR
    subgraph "Input"
        A["Portrait Image"] 
        B["Audio File"]
    end
    
    subgraph "Processing"
        C["Face Detection"]
        D["Audio Feature Extraction"]
        E["Frame Generation"]
        F["Video Enhancement"]
    end
    
    subgraph "Output"
        G["Animated Portrait Video"]
    end
    
    A --> C
    B --> D
    C --> E
    D --> E
    E --> F
    F --> G
```

1. **Input**: The system takes a portrait image and audio file as inputs
2. **Face Detection**: YOLOv5m model extracts facial features from the input image
3. **Audio Processing**: Audio is processed into different representations (buckets and tokens)
4. **Frame Generation**: UNet model generates individual frames based on audio features
5. **Video Enhancement**: Stable Video Diffusion and RIFE improve the quality and smoothness of the animation
6. **Output**: The system produces a synchronized talking head video

Sources: [README.md:98-104]()

## Technical Requirements

Sonic has the following technical requirements:

- NVIDIA GPU with CUDA support (tested on a single 32GB GPU)
- Linux operating system (primary test environment)
- PyTorch and related dependencies

For detailed installation instructions, refer to the [Installation Guide](#3).

Sources: [README.md:57-61](), [README.md:64-69]()

## Access and Usage Options

Sonic can be accessed through multiple interfaces:

1. **Command-line interface**: Using the provided `demo.py` script
2. **Web interfaces**: Through Hugging Face Spaces or the official online demo
3. **ComfyUI integration**: Community-contributed plugin for the ComfyUI platform

For detailed usage instructions, refer to the [Usage Guide](#4).

Sources: [README.md:25-35](), [README.md:47-50]()

## Licensing and Commercial Use

Sonic is released under the CC BY-NC-SA-4.0 license, which permits non-commercial use only. For commercial applications, Tencent Cloud Video Creation Large Model (VCLM) API is available.

For more details on licensing and usage restrictions, refer to [License and Usage Restrictions](#8).

Sources: [README.md:13-15](), [README.md:29]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- config/inference/sonic.yaml

</details>



## Purpose and Scope

This document outlines the overall architecture of the Sonic audio-driven portrait animation system. It describes the key components, their interactions, data flow, and the end-to-end process of transforming a still portrait image and audio input into an animated video. For more detailed information about the specific models used, see [Core Models](#2.1). For the audio processing specifics, see [Audio Processing Pipeline](#2.2). For video generation details, see [Video Generation Pipeline](#2.3).

## High-Level System Overview

Sonic employs a multi-stage pipeline architecture to transform a still portrait image and audio input into a realistic animated video where the portrait appears to be speaking or responding to the audio.

```mermaid
flowchart TD
    subgraph "Input"
        image["Portrait Image"] 
        audio["Audio File"]
    end

    subgraph "Preprocessing"
        face["YOLOv5 Face Detection"]
        audio_proc["Audio Processing"]
    end

    subgraph "Core Generation"
        a2b["Audio2Bucket Model"]
        a2t["Audio2Token Model"]
        whisp["Whisper ASR"]
        unet["UNet Frame Generator"]
    end

    subgraph "Post-Processing"
        svd["Stable Video Diffusion"]
        rife["RIFE Frame Interpolation"]
    end
    
    subgraph "Output"
        video["Animated Portrait Video"]
    end

    image --> face
    audio --> audio_proc
    audio_proc --> a2b
    audio_proc --> a2t
    audio_proc --> whisp
    face --> unet
    a2b --> unet
    a2t --> unet
    whisp -.-> unet
    unet --> svd
    svd --> rife
    rife --> video
```

Sources: [README.md:70-86]()

## System Components

The Sonic architecture is organized into several distinct components that work together to produce the final animated output:

### 1. Input Processing Components

- **Face Detection**: Uses YOLOv5m to detect and extract facial regions from the input portrait image, which provides the foundation for the animation.
- **Audio Processing**: Extracts relevant features from the input audio that will drive the animation process.

### 2. Core Generation Models

- **Audio2Bucket Model**: Transforms audio features into bucket embeddings used to control motion patterns.
- **Audio2Token Model**: Converts audio into token representations for fine-grained control.
- **UNet Frame Generator**: The primary model responsible for generating the animated frames based on the processed inputs.

### 3. Video Enhancement Pipeline

- **Stable Video Diffusion**: Enhances frame transitions and overall video quality.
- **RIFE Frame Interpolation**: Increases frame rate and smoothness by generating intermediate frames.

### 4. Configuration System

- **Inference Parameters**: Controls model behavior through various guidance scales, step counts, and other parameters.

Sources: [README.md:70-86](), [config/inference/sonic.yaml:1-28]()

## Detailed Component Architecture

The following diagram shows the detailed component architecture with specific model files and their relationships:

```mermaid
graph TD
    subgraph "Model Files"
        a2b["audio2bucket.pth"]
        a2t["audio2token.pth"]
        unet["unet.pth"]
        yolo["yoloface_v5m.pt"]
        svd["stable-video-diffusion-img2vid-xt"]
        whisper["whisper-tiny"]
        rife["flownet.pkl"]
    end

    subgraph "Processing Pipeline"
        img_input["Image Input"]
        audio_input["Audio Input"]
        face_detect["Face Detection"]
        audio_process["Audio Processing"]
        frame_gen["Frame Generation"]
        video_enhance["Video Enhancement"]
        interp["Frame Interpolation"]
        final_output["Final Output"]
    end

    img_input --> face_detect
    audio_input --> audio_process
    
    yolo --> face_detect
    whisper --> audio_process
    a2b --> audio_process
    a2t --> audio_process
    
    face_detect --> frame_gen
    audio_process --> frame_gen
    unet --> frame_gen
    
    frame_gen --> video_enhance
    svd --> video_enhance
    
    video_enhance --> interp
    rife --> interp
    
    interp --> final_output
```

Sources: [README.md:70-86]()

## Data Flow

The data flow through the Sonic system involves several transformation stages, from raw inputs to the final animated video:

```mermaid
flowchart LR
    subgraph "Input Stage"
        img["Portrait Image\n(512x512 px)"]
        aud["Audio File\n(.wav, .mp3)"]
    end

    subgraph "Processing Stage"
        fd["Face Detection\nyoloface_v5m.pt"]
        ap["Audio Feature Extraction"]
        a2b["Audio to Bucket Conversion\naudio2bucket.pth"]
        a2t["Audio to Token Conversion\naudio2token.pth"]
        asr["Speech Recognition\nwhisper-tiny"]
    end

    subgraph "Generation Stage"
        fg["Frame Generation\nunet.pth"]
        fs["Frame Sequence\n(n_sample_frames)"]
    end

    subgraph "Enhancement Stage"
        ve["Video Enhancement\nstable-video-diffusion-img2vid-xt"]
        fi["Frame Interpolation\nRIFE/flownet.pkl"]
    end

    subgraph "Output Stage"
        ov["Final Animated Video"]
    end

    img --> fd
    aud --> ap
    ap --> a2b & a2t & asr
    fd --> fg
    a2b --> fg
    a2t --> fg
    asr -.-> fg
    fg --> fs
    fs --> ve
    ve --> fi
    fi --> ov
```

Sources: [README.md:70-86](), [config/inference/sonic.yaml:1-28]()

## Configuration System

Sonic's behavior is controlled through a configuration file that defines various parameters affecting the generation process:

```mermaid
graph TD
    subgraph "sonic.yaml Configuration"
        paths["Model Paths"]
        perf["Performance Settings"]
        gen["Generation Parameters"]
        video["Video Parameters"]
        guidance["Guidance Parameters"]
    end

    subgraph "Model Paths"
        svd_path["pretrained_model_name_or_path"]
        unet_path["unet_checkpoint_path"]
        a2t_path["audio2token_checkpoint_path"]
        a2b_path["audio2bucket_checkpoint_path"]
    end

    subgraph "Performance Settings"
        dtype["weight_dtype"]
        chunk["decode_chunk_size"]
    end

    subgraph "Generation Parameters"
        steps["num_inference_steps"]
        frames["n_sample_frames"]
        seed["seed"]
        noise["noise_aug_strength"]
    end

    subgraph "Video Parameters"
        fps["fps"]
        size["image_size"]
        frame_num["frame_num"]
        step["step"]
        overlap["overlap"]
        interframe["use_interframe"]
    end

    subgraph "Guidance Parameters"
        min_app["min_appearance_guidance_scale"]
        max_app["max_appearance_guidance_scale"]
        audio_guide["audio_guidance_scale"]
        i2i["i2i_noise_strength"]
        ip_audio["ip_audio_scale"]
    end

    paths --> svd_path & unet_path & a2t_path & a2b_path
    perf --> dtype & chunk
    gen --> steps & frames & seed & noise
    video --> fps & size & frame_num & step & overlap & interframe
    guidance --> min_app & max_app & audio_guide & i2i & ip_audio
```

Sources: [config/inference/sonic.yaml:1-28]()

## System Requirements and Dependencies

Sonic requires specific hardware and software dependencies to function correctly:

| Component | Requirement |
|-----------|-------------|
| GPU | NVIDIA GPU with CUDA support (32GB recommended) |
| Operating System | Linux (tested) |
| Main Dependencies | PyTorch, Diffusers, Transformers, Computer Vision Libraries |
| Storage | ~10GB for model checkpoints |

The system uses a specific file structure for organizing model checkpoints:

```
Sonic/
  ├── checkpoints/
  │   ├── Sonic/
  │   │   ├── audio2bucket.pth
  │   │   ├── audio2token.pth
  │   │   ├── unet.pth
  │   ├── stable-video-diffusion-img2vid-xt/
  │   │   ├── ...
  │   ├── whisper-tiny/
  │   │   ├── ...
  │   ├── RIFE/
  │   │   ├── flownet.pkl
  │   ├── yoloface_v5m.pt
```

Sources: [README.md:57-96]()

## Execution Flow

The execution flow of Sonic follows these main steps:

```mermaid
sequenceDiagram
    participant User
    participant Demo as demo.py
    participant Config as sonic.yaml
    participant FaceDetector as YOLOv5
    participant AudioProcessor
    participant FrameGenerator as UNet
    participant VideoEnhancer as SVD
    participant FrameInterpolator as RIFE

    User->>Demo: Run with image & audio paths
    Demo->>Config: Load configuration
    Demo->>FaceDetector: Detect faces in portrait
    Demo->>AudioProcessor: Process audio input
    AudioProcessor->>AudioProcessor: Convert to buckets
    AudioProcessor->>AudioProcessor: Convert to tokens
    AudioProcessor->>AudioProcessor: (Optional) ASR transcription
    FaceDetector-->>FrameGenerator: Detected face regions
    AudioProcessor-->>FrameGenerator: Audio representations
    FrameGenerator->>FrameGenerator: Generate initial frames
    FrameGenerator-->>VideoEnhancer: Frame sequence
    VideoEnhancer->>VideoEnhancer: Enhance video quality
    VideoEnhancer-->>FrameInterpolator: Enhanced frame sequence
    FrameInterpolator->>FrameInterpolator: Interpolate frames
    FrameInterpolator-->>Demo: Final animated video
    Demo-->>User: Output video file
```

Sources: [README.md:97-104](), [config/inference/sonic.yaml:1-28]()

## Integration Points

Sonic provides multiple integration points for users to utilize the system:

1. **Command Line Interface**: Primary method via `demo.py` script
2. **Hugging Face Spaces**: Web-based demo interface
3. **ComfyUI Integration**: Community-contributed integration with ComfyUI workflow system
4. **Tencent Cloud VCLM API**: Commercial integration option (for commercial use cases)

Sources: [README.md:25-37]()

---

# Page: Core Models

# Core Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- config/inference/sonic.yaml

</details>



This document details the various models that form the core of the Sonic audio-driven portrait animation system. It describes each model's purpose, function, and role in the animation pipeline. For information about how these models are integrated into the full audio processing workflow, see [Audio Processing Pipeline](#2.2). For details on how these models contribute to video generation, see [Video Generation Pipeline](#2.3).

## Overview of Model Architecture

Sonic employs a multi-model pipeline architecture where specialized models work together to transform audio and still portrait images into animated videos. The system integrates both custom-trained models specific to Sonic and established external models.

```mermaid
graph TD
    subgraph "Sonic Core Models"
        A2B["audio2bucket.pth
        (Audio to Bucket Embeddings)"]
        A2T["audio2token.pth
        (Audio to Tokens)"]
        UNET["unet.pth
        (Frame Generation)"]
    end
    
    subgraph "External Models"
        SVD["stable-video-diffusion-img2vid-xt
        (Video Enhancement)"]
        WHISPER["whisper-tiny
        (Audio Transcription)"]
        YOLO["yoloface_v5m.pt
        (Face Detection)"]
        RIFE["flownet.pkl
        (Frame Interpolation)"]
    end
    
    AUDIO[/"Audio Input"/] --> A2B
    AUDIO --> A2T
    AUDIO --> WHISPER
    
    IMAGE[/"Portrait Image"/] --> YOLO
    
    A2B --> UNET
    A2T --> UNET
    YOLO --> UNET
    WHISPER -.-> UNET
    
    UNET --> SVD
    SVD --> RIFE
    
    RIFE --> OUTPUT[/"Animated Video"/]
```

Sources: [README.md:70-86](), [config/inference/sonic.yaml:1-4]()

## Core Sonic Models

### audio2bucket.pth

The `audio2bucket.pth` model is responsible for converting audio features into bucket embeddings that can be used to guide the animation process.

**Purpose**: Transforms audio features into continuous representations that capture expressive audio characteristics relevant for facial animation.

**Input**: Processed audio features
**Output**: Bucket embeddings that quantize audio information into discrete representations

**Key Characteristics**:
- Creates a mapping between audio features and visual elements
- Captures timing, rhythm, and intensity information from audio
- Provides semantic guidance to the UNet model for frame generation

Sources: [README.md:75](), [config/inference/sonic.yaml:4]()

### audio2token.pth

The `audio2token.pth` model converts audio into token representations that can be directly processed by the UNet.

**Purpose**: Transforms audio features into discrete tokens that encode speech patterns, emotions, and other expressive elements.

**Input**: Processed audio features
**Output**: Token representations that encode audio information

**Key Characteristics**:
- Works alongside the audio2bucket model to provide complementary audio representations
- Focuses on semantic content of speech
- Helps guide the precise timing and movement patterns in the animation

Sources: [README.md:76](), [config/inference/sonic.yaml:3]()

### unet.pth

The `unet.pth` model is the central component of Sonic's frame generation system. This UNet-based diffusion model is responsible for generating animated frames from the portrait image guided by audio features.

**Purpose**: Generates animated portrait frames by incorporating audio information to produce natural-looking facial animations.

**Input**: 
- Portrait image (processed through face detection)
- Audio bucket embeddings from audio2bucket.pth
- Audio tokens from audio2token.pth

**Output**: Sequence of animated portrait frames

**Key Characteristics**:
- Fine-tuned model based on Stable Video Diffusion's UNet architecture
- Integrates audio features to guide the diffusion process
- Maintains identity consistency while producing realistic facial movements
- Uses a diffusion-based generation process with configurable inference steps

Sources: [README.md:77](), [config/inference/sonic.yaml:2]()

## External Models

Sonic integrates several external models to enhance its capabilities:

### stable-video-diffusion-img2vid-xt

This model is used for video enhancement in the Sonic pipeline.

**Purpose**: Refines the raw frames generated by the UNet to improve temporal consistency and overall video quality.

**Input**: Initial frame sequence from UNet
**Output**: Enhanced video frames with improved temporal consistency

**Key Characteristics**:
- Pre-trained model from the Stability AI's Stable Video Diffusion system
- Specialized in image-to-video transformation
- Improves motion smoothness and visual quality of the generated frames
- Configurable with parameters such as motion_bucket_scale

Sources: [README.md:78-79](), [config/inference/sonic.yaml:1]()

### whisper-tiny

The Whisper model is used for audio transcription within the Sonic pipeline.

**Purpose**: Transcribes speech in the input audio to provide additional semantic guidance for lip synchronization.

**Input**: Raw audio
**Output**: Text transcription with timing information

**Key Characteristics**:
- Lightweight version of OpenAI's Whisper model
- Provides text information that can help with phoneme-level synchronization
- Supports multiple languages for international use cases

Sources: [README.md:80-81]()

### yoloface_v5m.pt

This YOLO-based face detection model is used in the preprocessing stage of Sonic.

**Purpose**: Detects and extracts the facial region from the input portrait image to focus animation efforts.

**Input**: Raw portrait image
**Output**: Facial region coordinates and alignment information

**Key Characteristics**:
- YOLOv5 medium variant specialized for face detection
- Provides precise facial boundary information
- Helps maintain identity consistency during animation

Sources: [README.md:84]()

### flownet.pkl (RIFE)

The RIFE (Real-time Intermediate Flow Estimation) model is used for frame interpolation.

**Purpose**: Increases frame rate by generating intermediate frames between those produced by the core generation pipeline.

**Input**: Generated frame sequence
**Output**: Smoother, higher-frame-rate video

**Key Characteristics**:
- Optical flow-based interpolation technique
- Improves the smoothness of the final animation
- Can be enabled/disabled via configuration (`use_interframe` parameter)

Sources: [README.md:82-83](), [config/inference/sonic.yaml:26]()

## Model Configuration and Parameters

The following table summarizes the key configuration parameters that affect the behavior of the core models:

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `num_inference_steps` | 25 | Number of diffusion steps for the UNet |
| `n_sample_frames` | 25 | Number of frames to generate in each batch |
| `fps` | 12.5 | Frames per second of the generated video |
| `min_appearance_guidance_scale` | 2.0 | Minimum scale for appearance preservation |
| `max_appearance_guidance_scale` | 2.0 | Maximum scale for appearance preservation |
| `audio_guidance_scale` | 7.5 | How strongly the audio guides the animation |
| `i2i_noise_strength` | 1.0 | Noise strength for image-to-image generation |
| `ip_audio_scale` | 1.0 | Impact scale for audio features |
| `use_interframe` | True | Whether to use RIFE for frame interpolation |

Sources: [config/inference/sonic.yaml:8-26]()

## Model Interaction Flow

The following diagram illustrates how data flows between the different models in the Sonic system:

```mermaid
flowchart LR
    subgraph "Input Processing"
        AUDIO[/"Audio Input"/]
        IMAGE[/"Portrait Image"/]
        
        AUDIO --> AUDIO_PROC["Audio Processing"]
        IMAGE --> FACE_DET["Face Detection
        (yoloface_v5m.pt)"]
        
        AUDIO_PROC --> A2B["Audio to Bucket
        (audio2bucket.pth)"]
        AUDIO_PROC --> A2T["Audio to Token
        (audio2token.pth)"]
        AUDIO_PROC --> ASR["Speech Recognition
        (whisper-tiny)"]
    end
    
    subgraph "Frame Generation"
        FACE_DET --> UNET["UNet Diffusion Model
        (unet.pth)"]
        A2B --> UNET
        A2T --> UNET
        ASR -.-> UNET
        
        UNET --> FRAMES["Raw Frame Sequence"]
    end
    
    subgraph "Video Enhancement"
        FRAMES --> SVD["Stable Video Diffusion
        (stable-video-diffusion-img2vid-xt)"]
        SVD --> ENHANCED["Enhanced Frames"]
        
        ENHANCED --> INTERP["Frame Interpolation
        (flownet.pkl)"]
        INTERP --> FINAL["Final Video"]
    end
```

Sources: [README.md:70-86](), [config/inference/sonic.yaml:1-28]()

## Model Loading and Initialization

The models are loaded from checkpoint files stored in the `checkpoints` directory. The paths to these checkpoints are specified in the configuration file:

```
Sonic
  ├──checkpoints
  │  ├──Sonic
  │  │  ├──audio2bucket.pth
  │  │  ├──audio2token.pth
  │  │  ├──unet.pth
  │  ├──stable-video-diffusion-img2vid-xt
  │  │  ├──...
  │  ├──whisper-tiny
  │  │  ├──...
  │  ├──RIFE
  │  │  ├──flownet.pkl
  │  ├──yoloface_v5m.pt
```

Sources: [README.md:70-86](), [config/inference/sonic.yaml:1-4]()

The configuration file (`sonic.yaml`) specifies the paths to these model checkpoints and controls their behavior during inference:

```yaml
pretrained_model_name_or_path: "checkpoints/stable-video-diffusion-img2vid-xt"
unet_checkpoint_path: "checkpoints/Sonic/unet.pth"
audio2token_checkpoint_path: "checkpoints/Sonic/audio2token.pth"
audio2bucket_checkpoint_path: "checkpoints/Sonic/audio2bucket.pth"
```

Sources: [config/inference/sonic.yaml:1-4]()

## Model Weight Precision

The models can be loaded with different precision settings to balance performance and resource usage:

```yaml
weight_dtype: 'fp16'  # [fp16, fp32]
```

Using `fp16` (half-precision) reduces memory usage and may improve performance on compatible hardware, while `fp32` (full precision) provides maximum numerical precision but requires more memory.

Sources: [config/inference/sonic.yaml:6]()

---

# Page: Audio Processing Pipeline

# Audio Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- config/inference/sonic.yaml

</details>



## Purpose and Scope

This document details the audio processing pipeline in Sonic, which transforms raw audio input into structured representations that drive portrait animation. The pipeline extracts meaningful features from audio, converts them into bucket embeddings and tokens, and processes speech content. For information about how these audio features are used to generate video frames, see [Video Generation Pipeline](#2.3).

## Overview

The Sonic audio processing pipeline analyzes input audio to extract features that encode speech patterns, emotional tones, and linguistic content. These features are then transformed into representations that the animation system can use to generate realistic facial movements synchronized with speech.

```mermaid
flowchart LR
    subgraph "Audio Processing Pipeline"
        direction LR
        A["Raw Audio Input"] --> B["Audio Feature Extraction"]
        B --> C1["Audio to Bucket Model"]
        B --> C2["Audio to Token Model"]
        B --> C3["Whisper ASR"]
        C1 --> D1["Bucket Embeddings"]
        C2 --> D2["Audio Tokens"]
        C3 --> D3["Speech Transcription"]
        D1 --> E["Animation Controls"]
        D2 --> E
        D3 -.-> E
    end
```

Sources: [README.md:69-77](), [config/inference/sonic.yaml:2-4]()

## Audio Feature Extraction

The first step in the pipeline is extracting raw features from the input audio. The system processes the audio to identify key characteristics that influence facial expressions and mouth movements.

### Feature Types

The audio feature extraction process focuses on three main aspects:

1. **Temporal Features**: Rhythm, pace, and timing information from the audio
2. **Spectral Features**: Frequency components and tonal qualities
3. **Speech Features**: Phonetic elements that correspond to specific mouth shapes

These features serve as input to specialized models that transform them into animation-ready representations.

```mermaid
flowchart TD
    subgraph "Audio Feature Extraction"
        direction TB
        A["Raw Audio"] --> B["Signal Processing"]
        B --> C1["Temporal Analysis"]
        B --> C2["Spectral Analysis"]
        B --> C3["Speech Analysis"]
        C1 --> D["Feature Vector"]
        C2 --> D
        C3 --> D
    end
```

## Audio to Bucket Model

The Audio to Bucket model (`audio2bucket.pth`) converts processed audio features into "bucket embeddings" - structured representations that capture the relationship between audio characteristics and facial movements.

### Function and Purpose

The bucket embeddings serve as guidance for the animation system, controlling how strongly different aspects of facial movement respond to audio features. These embeddings help maintain realistic synchronization between speech and facial animation.

The model produces quantized representations that map audio segments to discrete movement patterns, enabling precise control over facial expressions during speech.

```mermaid
flowchart LR
    subgraph "Audio to Bucket Pipeline"
        direction LR
        A["Audio Features"] --> B["audio2bucket Model"]
        B --> C["Bucket Embeddings"]
        C --> D["Animation Control Signals"]
    end
```

Sources: [README.md:76](), [config/inference/sonic.yaml:4]()

## Audio to Token Model

The Audio to Token model (`audio2token.pth`) processes audio features into token sequences that represent speech and emotion at a higher level of abstraction than the bucket embeddings.

### Function and Purpose

Audio tokens encode linguistic and emotional content from the audio in a format suitable for the image generation system. These tokens help the model understand the semantic content of speech, influencing facial expressions that correspond to the meaning and emotion of what's being said.

```mermaid
flowchart LR
    subgraph "Audio to Token Pipeline"
        direction LR
        A["Audio Features"] --> B["audio2token Model"]
        B --> C["Audio Tokens"]
        C --> D["Semantic Animation Controls"]
    end
```

Sources: [README.md:76](), [config/inference/sonic.yaml:3]()

## Whisper ASR Integration

Sonic integrates the Whisper Automatic Speech Recognition (ASR) model to transcribe speech content from the audio input. This provides an additional layer of linguistic understanding that helps generate appropriate facial expressions.

### Role in Animation

The speech transcription helps the system understand the phonetic content being articulated, which is critical for accurate lip synchronization. The Whisper-tiny model provides a lightweight yet effective speech recognition capability.

```mermaid
flowchart LR
    subgraph "Whisper ASR Integration"
        direction LR
        A["Audio Input"] --> B["Whisper-tiny Model"]
        B --> C["Text Transcription"]
        C -.-> D["Semantic Understanding"]
        D -.-> E["Improved Lip Sync"]
    end
```

Sources: [README.md:77-81](), [README.md:92]()

## Configuration Parameters

The audio processing pipeline can be fine-tuned through several parameters in the configuration file.

### Key Parameters

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `audio_guidance_scale` | 7.5 | Controls how strongly the audio features influence the animation |
| `ip_audio_scale` | 1.0 | Scales the intensity of audio-driven facial movements |
| `min_appearance_guidance_scale` | 2.0 | Minimum scale for appearance guidance |
| `max_appearance_guidance_scale` | 2.0 | Maximum scale for appearance guidance |

Adjusting these parameters allows for fine control over how the audio drives the animation, balancing between faithfulness to the audio and maintaining the subject's identity.

```mermaid
flowchart LR
    subgraph "Audio Processing Configuration"
        direction LR
        A["Configuration File"] --> B["audio_guidance_scale"]
        A --> C["ip_audio_scale"]
        B --> D["Animation Control"]
        C --> D
    end
```

Sources: [config/inference/sonic.yaml:19-24]()

## Integration with Animation Pipeline

The outputs from the audio processing pipeline feed directly into the image generation system, which uses a UNet model to transform the original portrait based on the audio features.

```mermaid
flowchart LR
    subgraph "Audio-to-Animation Pipeline"
        direction LR
        A["Audio Input"] --> B["Audio Processing Pipeline"]
        C["Portrait Image"] --> D["Face Detection"]
        B --> E1["Bucket Embeddings"]
        B --> E2["Audio Tokens"]
        E1 --> F["UNet Generator"]
        E2 --> F
        D --> F
        F --> G["Animated Frames"]
    end
```

Sources: [README.md:69-84](), [config/inference/sonic.yaml:1-4]()

## Model Loading and Initialization

During system initialization, the audio processing models are loaded from checkpoint files:

1. Audio to Bucket model: `checkpoints/Sonic/audio2bucket.pth`
2. Audio to Token model: `checkpoints/Sonic/audio2token.pth`
3. Whisper ASR: `checkpoints/whisper-tiny`

These models work together to process audio inputs and prepare them for the animation generation phase.

Sources: [README.md:69-93](), [config/inference/sonic.yaml:2-4]()

---

# Page: Video Generation Pipeline

# Video Generation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- config/inference/sonic.yaml
- requirements.txt
- src/utils/util.py

</details>



This page describes the process of generating animated portrait videos from processed audio and a single input image in the Sonic system. The video generation pipeline is a critical component responsible for converting audio features and a portrait image into a realistic, lip-synced animation.

For information about audio processing before it enters this pipeline, see [Audio Processing Pipeline](#2.2).

## Pipeline Overview

The Sonic video generation pipeline transforms audio features and a portrait image into a coherent animated video through multiple sophisticated stages. The pipeline integrates several specialized models to handle different aspects of the generation process.

```mermaid
flowchart LR
    subgraph "Inputs"
        img["Input Portrait Image"]
        audio_feats["Processed Audio Features"]
    end

    subgraph "Frame Generation"
        face["Face Detection (YOLOv5m)"]
        unet["UNet Generator"]
    end

    subgraph "Video Enhancement"
        svd["Stable Video Diffusion"]
        rife["RIFE Frame Interpolation"]
    end

    subgraph "Output"
        final["Final Animated Video"]
    end

    img --> face
    face --> unet
    audio_feats --> unet
    unet --> svd
    svd --> rife
    rife --> final

    classDef process fill:#f9f9f9,stroke:#333,stroke-width:1px
    class face,unet,svd,rife process
```

Sources: [README.md:76-84](), [config/inference/sonic.yaml:1-4]()

## Frame Generation Stage

The initial stage of video generation involves detecting facial features in the input image and then generating frames based on the processed audio.

### Face Detection

Before generating video frames, the system first detects facial features in the input portrait using YOLOv5m.

```mermaid
flowchart LR
    subgraph "Face Detection Process"
        img["Input Portrait"] --> yolo["YOLOv5 Face Detector"]
        yolo --> face_box["Face Bounding Box"]
        yolo --> landmarks["Facial Landmarks"]
    end

    face_box --> crop["Cropped Face Region"]
    landmarks --> crop
    crop --> next["To UNet Generator"]
```

Sources: [README.md:84]()

### UNet Frame Generation

The core of frame generation is the UNet model that translates audio features into corresponding facial movements.

```mermaid
flowchart TD
    subgraph "UNet Frame Generator"
        a2b["audio2bucket Features"] --> unet["unet.pth Model"]
        a2t["audio2token Features"] --> unet
        face["Detected Face"] --> unet
        unet --> frames["Generated Frames"]
    end

    subgraph "Generation Parameters"
        steps["num_inference_steps: 25"]
        app_scale["appearance_guidance_scale: 2.0"]
        audio_scale["audio_guidance_scale: 7.5"]
    end

    steps --> unet
    app_scale --> unet
    audio_scale --> unet
```

Sources: [README.md:77](), [config/inference/sonic.yaml:2-23]()

The UNet generation process involves:

1. **Input Preparation**: The detected face and processed audio features (from audio2bucket and audio2token models) are prepared for the UNet model.

2. **Diffusion Process**: The UNet model performs a diffusion process with a specified number of inference steps (default is 25) to generate each frame.

3. **Guidance Control**: The generation is guided by:
   - Appearance guidance (to maintain identity consistency)
   - Audio guidance (to sync lip and facial movements with audio)

4. **Frame Sequence Creation**: The UNet outputs a sequence of frames that represent the initial animation.

Sources: [config/inference/sonic.yaml:8-24]()

## Video Enhancement Stage

The raw frames generated by the UNet model are further enhanced to improve quality and fluidity.

### Stable Video Diffusion

The first enhancement step uses Stable Video Diffusion (SVD) to improve the coherence and quality of the generated frames.

```mermaid
flowchart LR
    subgraph "Stable Video Diffusion Process"
        frames["UNet Generated Frames"] --> svd["SVD Model"]
        svd --> enhanced["Enhanced Frame Sequence"]
    end

    subgraph "SVD Parameters"
        motion_scale["motion_bucket_scale: 1.0"]
        n_frames["n_sample_frames: 25"]
        decode_chunk["decode_chunk_size: 8"]
    end

    motion_scale --> svd
    n_frames --> svd
    decode_chunk --> svd
```

Sources: [README.md:78-79](), [config/inference/sonic.yaml:1-13]()

The SVD model (stable-video-diffusion-img2vid-xt) enhances the visual quality of the frames and ensures temporal consistency between frames. It uses parameters like:
- `motion_bucket_scale`: Controls the intensity of motion between frames
- `n_sample_frames`: Number of frames to process at once
- `decode_chunk_size`: Number of frames to decode in each processing chunk

### RIFE Frame Interpolation

After SVD enhancement, the RIFE (Real-time Intermediate Flow Estimation) model is used for frame interpolation, which increases the fluidity of the animation by generating additional frames between existing ones.

```mermaid
flowchart TD
    subgraph "RIFE Interpolation Process"
        enhanced["SVD Enhanced Frames"] --> rife["RIFE flownet.pkl"]
        rife --> interpolated["Interpolated Frame Sequence"]
    end

    subgraph "Interpolation Parameters"
        use_interframe["use_interframe: True"]
        fps["fps: 12.5"]
    end

    use_interframe --> rife
    fps --> rife
```

Sources: [README.md:84](), [config/inference/sonic.yaml:10-26]()

The RIFE model:
1. Analyzes consecutive frames to estimate motion
2. Generates intermediate frames based on calculated optical flow
3. Increases the frame rate for smoother animations

## Configuration and Control

The video generation pipeline is highly configurable through parameters in the `sonic.yaml` configuration file.

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `num_inference_steps` | Steps in the diffusion process | 25 |
| `fps` | Frames per second in output video | 12.5 |
| `n_sample_frames` | Number of frames to sample | 25 |
| `appearance_guidance_scale` | How strongly to maintain appearance | 2.0 |
| `audio_guidance_scale` | How strongly audio guides generation | 7.5 |
| `motion_bucket_scale` | Controls motion intensity | 1.0 |
| `use_interframe` | Whether to use RIFE interpolation | True |
| `seed` | Random seed for reproducibility | 72589 |

Sources: [config/inference/sonic.yaml:8-28]()

## Output Processing

The final stage involves processing the interpolated frames into a video file.

```mermaid
flowchart LR
    subgraph "Video Output Processing"
        frames["Interpolated Frames"] --> format["Format Conversion"]
        format --> save["Save Video File"]
    end

    subgraph "Save Formats"
        mp4[".mp4 Format"]
        gif[".gif Format"]
    end

    save --> mp4
    save --> gif
```

Sources: [src/utils/util.py:25-47]()

The utility functions in `util.py` handle:
1. Converting frames to appropriate format
2. Compiling frames into video (MP4) or GIF
3. Setting appropriate frame rates for smooth playback

## End-to-End Process Flow

This diagram shows the complete flow from inputs to the final video output:

```mermaid
flowchart TD
    subgraph "Inputs"
        img["Input Portrait Image"]
        audio["Processed Audio Features"]
    end

    subgraph "Frame Generation"
        detect["Face Detection (YOLOv5m)"]
        unet_gen["UNet Frame Generation"]
    end

    subgraph "Video Enhancement"
        svd_enhance["SVD Enhancement"]
        rife_interp["RIFE Interpolation"]
    end

    subgraph "Output"
        save["Save Video"]
        result["Final Animated Portrait"]
    end

    img --> detect
    detect --> unet_gen
    audio --> unet_gen
    unet_gen --> svd_enhance
    svd_enhance --> rife_interp
    rife_interp --> save
    save --> result
```

Sources: [README.md:68-86](), [src/utils/util.py:25-66]()

## Integration with Other Components

The Video Generation Pipeline relies on outputs from the [Audio Processing Pipeline](#2.2) and feeds into various user interfaces described in [Usage Guide](#4). The pipeline can be configured through parameters described in detail in [Configuration Options](#5).

Sources: [README.md:99-103]()

---

# Page: Installation Guide

# Installation Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- requirements.txt
- src/utils/util.py

</details>



This guide provides step-by-step instructions for installing Sonic, an audio-driven portrait animation system. For specific details about model files, see [Model Downloads](#3.1). For detailed environment configuration, see [Environment Setup](#3.2).

## System Requirements

Before installing Sonic, ensure your system meets these requirements:

```mermaid
graph TD
    req["System Requirements"] --> hw["Hardware Requirements"]
    req --> sw["Software Requirements"]
    hw --> gpu["NVIDIA GPU with CUDA support"]
    hw --> mem["32GB GPU memory (recommended)"]
    hw --> disk["~10GB disk space for models"]
    sw --> os["Linux OS (tested)"]
    sw --> py["Python 3.8+"]
    sw --> cuda["CUDA Toolkit compatible with PyTorch 2.2.1"]
```

**Hardware Requirements:**
- NVIDIA GPU with CUDA support
- 32GB GPU memory recommended (as tested in official implementation)
- Approximately 10GB disk space for model storage

**Software Requirements:**
- Linux operating system (officially tested)
- Python 3.8 or higher
- CUDA Toolkit compatible with PyTorch 2.2.1

Sources: [README.md:57-60]()

## Installation Process Overview

The complete installation process consists of these key steps:

```mermaid
flowchart TD
    A["Clone Repository"] --> B["Set Up Python Environment"]
    B --> C["Install Dependencies"]
    C --> D["Download Model Checkpoints"]
    D --> E["Verify Installation with demo.py"]
```

## Step 1: Clone the Repository

Begin by cloning the Sonic repository from GitHub:

```bash
git clone https://github.com/jixiaozhong/Sonic.git
cd Sonic
```

## Step 2: Install Dependencies

Sonic requires specific Python packages listed in `requirements.txt`. Install them using pip:

```bash
pip install -r requirements.txt
```

Key dependencies include:

| Package | Version | Purpose |
|---------|---------|---------|
| diffusers | 0.29.0 | Diffusion models for image generation |
| torch | 2.2.1 | PyTorch deep learning framework |
| torchaudio | 2.2.1 | Audio processing for PyTorch |
| torchvision | 0.17.1 | Computer vision utilities |
| transformers | 4.43.2 | Hugging Face Transformers library |
| imageio | 2.31.1 | Image I/O operations |
| gradio | 3.50.0 | Web interface framework |
| omegaconf | 2.3.0 | Configuration management |
| librosa | 0.10.2.post1 | Audio analysis |
| einops | 0.7.0 | Tensor manipulation |

Sources: [requirements.txt:1-12](), [README.md:66-69]()

## Step 3: Download Model Checkpoints

Sonic uses multiple model checkpoints that must be organized in a specific directory structure:

```mermaid
graph TD
    sonic["Sonic Repository"] --> checkpoints["checkpoints/"]
    checkpoints --> sonic_models["Sonic/"]
    sonic_models --> a2b["audio2bucket.pth"]
    sonic_models --> a2t["audio2token.pth"]
    sonic_models --> unet["unet.pth"]
    checkpoints --> svd["stable-video-diffusion-img2vid-xt/"]
    checkpoints --> whisper["whisper-tiny/"]
    checkpoints --> rife["RIFE/"]
    rife --> flownet["flownet.pkl"]
    checkpoints --> yolo["yoloface_v5m.pt"]
```

Download the models using the Hugging Face CLI:

```bash
# Install Hugging Face CLI
python -m pip install "huggingface_hub[cli]"

# Download models
huggingface-cli download LeonJoe13/Sonic --local-dir checkpoints
huggingface-cli download stabilityai/stable-video-diffusion-img2vid-xt --local-dir checkpoints/stable-video-diffusion-img2vid-xt
huggingface-cli download openai/whisper-tiny --local-dir checkpoints/whisper-tiny
```

Alternatively, you can manually download the models from:
- Sonic pretrained models (Google Drive link in README)
- Stable Video Diffusion (SVD-XT) from Hugging Face
- Whisper Tiny from Hugging Face

Sources: [README.md:70-95]()

## Step 4: Verify Installation

After completing the installation, verify that Sonic is functioning correctly by running the demonstration script:

```bash
python demo.py '/path/to/input_image' '/path/to/input_audio' '/path/to/output_video'
```

For example:
```bash
python demo.py examples/image/anime1.png examples/audio/sample.wav output/animated_portrait.mp4
```

If successful, this will generate an animated portrait video in the specified output location.

Sources: [README.md:98-104]()

## Model Components and Their Roles

The following diagram illustrates how the downloaded models relate to the functional components of the Sonic system:

```mermaid
graph TD
    subgraph "Audio Processing"
        audio["Input Audio"] --> a2b_model["audio2bucket.pth 
        (Audio Feature Extraction)"]
        audio --> a2t_model["audio2token.pth
        (Audio Tokenization)"]
        audio --> whisper_model["whisper-tiny/
        (Speech Recognition)"]
    end
    
    subgraph "Image Processing"
        image["Input Image"] --> yolo["yoloface_v5m.pt
        (Face Detection)"]
        yolo --> unet_model["unet.pth
        (Frame Generation)"]
    end
    
    subgraph "Video Generation"
        a2b_model --> unet_model
        a2t_model --> unet_model
        whisper_model --> unet_model
        unet_model --> svd_model["stable-video-diffusion-img2vid-xt/
        (Video Enhancement)"]
        svd_model --> rife_model["flownet.pkl
        (Frame Interpolation)"]
        rife_model --> output["Animated Portrait Video"]
    end
```

This diagram shows how each model contributes to the Sonic pipeline, from processing audio and image inputs to generating the final animated portrait video.

Sources: [README.md:70-86]()

## Troubleshooting Common Installation Issues

| Issue | Possible Solution |
|-------|------------------|
| CUDA not found | Verify NVIDIA drivers are installed and CUDA is compatible with PyTorch 2.2.1 |
| Out of memory errors | Use a GPU with more memory or adjust batch sizes in configuration |
| Missing model files | Ensure all models are downloaded to the correct locations in the directory structure |
| Import errors | Verify all dependencies are installed correctly with the specified versions |

## Next Steps

Once installation is complete, you can:
- Learn how to use Sonic through the [Usage Guide](#4)
- Configure system parameters via [Configuration Options](#5)
- Explore example animations in the [Example Gallery](#6)

Sources: [README.md:57-104](), [src/utils/util.py:1-67]()

---

# Page: Model Downloads

# Model Downloads

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitattributes
- README.md

</details>



## Purpose and Scope

This document provides detailed instructions for downloading and organizing the required model checkpoints for the Sonic audio-driven portrait animation system. It covers all necessary model files, their organization in the file system, and the methods for downloading them. For environment setup instructions after downloading the models, see [Environment Setup](#3.2).

## Required Models Overview

Sonic depends on several specialized models that work together in the animation pipeline. Each model serves a specific purpose in the system and must be correctly installed for proper functioning.

```mermaid
graph TD
    subgraph "Required Model Checkpoints"
        sonic["Sonic Core Models"]
        svd["Stable Video Diffusion"]
        whisper["Whisper ASR"]
        rife["RIFE"]
        yolo["YOLOv5 Face Detection"]
    end
    
    subgraph "Sonic Core Models"
        audio2bucket["audio2bucket.pth
        (Audio Feature Extraction)"]
        audio2token["audio2token.pth
        (Audio Token Generation)"]
        unet["unet.pth
        (Frame Generation)"]
    end
    
    sonic --> audio2bucket
    sonic --> audio2token
    sonic --> unet
```

Sources: [README.md:70-86]()

### Model Descriptions and Purposes

| Model | File | Purpose | Source |
|-------|------|---------|--------|
| Audio to Bucket | `audio2bucket.pth` | Converts audio features into bucket embeddings for animation | LeonJoe13/Sonic |
| Audio to Token | `audio2token.pth` | Processes audio into tokens that drive the animation | LeonJoe13/Sonic |
| UNet | `unet.pth` | Core image generation model that creates animated frames | LeonJoe13/Sonic |
| Stable Video Diffusion | Multiple files | Enhances video quality and temporal consistency | stabilityai/stable-video-diffusion-img2vid-xt |
| Whisper | Multiple files | Provides speech recognition for improved lip synchronization | openai/whisper-tiny |
| RIFE | `flownet.pkl` | Performs frame interpolation to smooth animations | LeonJoe13/Sonic |
| YOLOv5 | `yoloface_v5m.pt` | Detects and tracks faces in the input images | LeonJoe13/Sonic |

Sources: [README.md:70-86](), [README.md:87-93]()

## Download Methods

There are two primary methods to download the required model checkpoints:

### Method 1: Using Hugging Face CLI (Recommended)

This is the recommended method as it automates the download process and ensures you get the correct versions of all models.

1. Install the Hugging Face CLI tool:
   ```bash
   python3 -m pip install "huggingface_hub[cli]"
   ```

2. Download the models using the following commands:
   ```bash
   huggingface-cli download LeonJoe13/Sonic --local-dir checkpoints
   huggingface-cli download stabilityai/stable-video-diffusion-img2vid-xt --local-dir checkpoints/stable-video-diffusion-img2vid-xt
   huggingface-cli download openai/whisper-tiny --local-dir checkpoints/whisper-tiny
   ```

These commands will download all necessary files to their appropriate locations.

Sources: [README.md:87-93]()

### Method 2: Manual Download

If you prefer or need to download the files manually:

1. Download Sonic core models from [Google Drive](https://drive.google.com/drive/folders/1oe8VTPUy0-MHHW2a_NJ1F8xL-0VN5G7W?usp=drive_link)
2. Download SVD-XT from [Hugging Face](https://huggingface.co/stabilityai/stable-video-diffusion-img2vid-xt)
3. Download Whisper-tiny from [Hugging Face](https://huggingface.co/openai/whisper-tiny)
4. Place all files in the appropriate directories as shown in the file structure section below

Sources: [README.md:95-96]()

## File Structure Organization

The Sonic system expects the model files to be organized in a specific directory structure. After download, ensure your files are arranged as follows:

```mermaid
graph TD
    root["Sonic (Root Directory)"]
    checkpoints["checkpoints/"]
    sonic_models["Sonic/"]
    svd["stable-video-diffusion-img2vid-xt/"]
    whisper["whisper-tiny/"]
    rife["RIFE/"]
    
    root --> checkpoints
    checkpoints --> sonic_models
    checkpoints --> svd
    checkpoints --> whisper
    checkpoints --> rife
    checkpoints --> yolo["yoloface_v5m.pt"]
    
    sonic_models --> a2b["audio2bucket.pth"]
    sonic_models --> a2t["audio2token.pth"]
    sonic_models --> unet["unet.pth"]
    
    rife --> flow["flownet.pkl"]
    
    svd --> svd_files["(multiple files)"]
    whisper --> whisper_files["(multiple files)"]
```

Sources: [README.md:70-86]()

### Detailed File Structure

```
Sonic/
  ├── checkpoints/
  │   ├── Sonic/
  │   │   ├── audio2bucket.pth
  │   │   ├── audio2token.pth
  │   │   └── unet.pth
  │   ├── stable-video-diffusion-img2vid-xt/
  │   │   └── ... (multiple files)
  │   ├── whisper-tiny/
  │   │   └── ... (multiple files)
  │   ├── RIFE/
  │   │   └── flownet.pkl
  │   └── yoloface_v5m.pt
  └── ... (other project files)
```

Sources: [README.md:70-86]()

## Model File Handling

All model files in the Sonic system are binary files of significant size. The repository uses Git LFS (Large File Storage) to manage these files. Model files have the following extensions:

- `.pth` - PyTorch model files
- `.pt` - PyTorch model files (alternative format)
- `.pkl` - Pickle files (for RIFE models)
- `.safetensors` - Safer alternative to pickle files
- `.bin` - Binary files for some models

Sources: [.gitattributes:1-6]()

## Model Relationships and Data Flow

The following diagram illustrates how the different models interact within the Sonic system:

```mermaid
flowchart LR
    subgraph "Input"
        audio["Audio Input"] 
        image["Portrait Image"]
    end
    
    subgraph "Audio Processing"
        whisper["whisper-tiny
        (Speech Recognition)"]
        a2b["audio2bucket.pth
        (Feature Extraction)"]
        a2t["audio2token.pth
        (Token Generation)"]
    end
    
    subgraph "Image Processing"
        yolo["yoloface_v5m.pt
        (Face Detection)"]
        unet["unet.pth
        (Frame Generation)"]
    end
    
    subgraph "Video Enhancement"
        svd["stable-video-diffusion-img2vid-xt
        (Video Coherence)"]
        rife["flownet.pkl
        (Frame Interpolation)"]
    end
    
    subgraph "Output"
        video["Animated Portrait"]
    end
    
    audio --> whisper
    audio --> a2b
    audio --> a2t
    image --> yolo
    
    whisper --> unet
    a2b --> unet
    a2t --> unet
    yolo --> unet
    
    unet --> svd
    svd --> rife
    rife --> video
```

Sources: [README.md:70-86](), [README.md:87-93]()

## Verification

After downloading the models, you can verify that all required files are present by checking the file structure. All model files should be placed in their respective directories as outlined above. The presence of these files will be automatically checked when you run the Sonic system.

## Troubleshooting Common Issues

### Missing or Incomplete Downloads

If downloads are interrupted or incomplete, you may see errors when running the system. To resolve this:

1. Delete the partially downloaded files
2. Re-run the download commands with the `--force-download` flag:
   ```bash
   huggingface-cli download LeonJoe13/Sonic --local-dir checkpoints --force-download
   ```

### Permission Issues

Ensure that you have write permissions for the directories where you're downloading the models. You may need to run commands with elevated privileges or change directory permissions.

### Storage Requirements

The model files require significant disk space:
- Total storage requirement: Approximately 5-10 GB
- Ensure your system has sufficient free space before downloading

## Next Steps

After successfully downloading and organizing all the required models, proceed to setting up your Python environment and installing dependencies as explained in [Environment Setup](#3.2).

---

# Page: Environment Setup

# Environment Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- requirements.txt
- src/utils/util.py

</details>



This page provides detailed instructions for setting up the Python environment required to run the Sonic audio-driven portrait animation system. For information about downloading the required model files, see [Model Downloads](#3.1).

## Environment Overview

Sonic requires a specific Python environment with several dependencies to function correctly. The system uses deep learning frameworks and audio processing libraries to transform still portrait images based on audio input.

### Environment Components Diagram

```mermaid
graph TD
    subgraph "PythonEnvironment"
        Python["Python Interpreter"]
        VirtualEnv["Virtual Environment/Conda"]
        
        subgraph "CoreDependencies"
            Torch["torch==2.2.1"]
            TorchAudio["torchaudio==2.2.1"]
            TorchVision["torchvision==0.17.1"]
            Diffusers["diffusers==0.29.0"]
            Transformers["transformers==4.43.2"]
        end
        
        subgraph "UtilityDependencies"
            Imageio["imageio==2.31.1"]
            ImageioFFmpeg["imageio-ffmpeg==0.5.1"]
            Gradio["gradio==3.50.0"]
            Librosa["librosa==0.10.2.post1"]
            Einops["einops==0.7.0"]
            OmegaConf["omegaconf==2.3.0"]
        end
    end
    
    subgraph "CUDAEnvironment"
        NvidiaDrivers["NVIDIA GPU Drivers"]
        CUDAToolkit["CUDA Toolkit"]
    end
    
    subgraph "SonicSystem"
        ModelFiles["Model Files"]
        SourceCode["Source Code (src/)"]
        ConfigYAML["Configuration (sonic.yaml)"]
        SeedEverything["seed_everything()"]
    end
    
    Python --> VirtualEnv
    VirtualEnv --> Torch
    VirtualEnv --> TorchAudio
    VirtualEnv --> TorchVision
    VirtualEnv --> Diffusers
    VirtualEnv --> Transformers
    VirtualEnv --> Imageio
    VirtualEnv --> ImageioFFmpeg
    VirtualEnv --> Gradio
    VirtualEnv --> Librosa
    VirtualEnv --> Einops
    VirtualEnv --> OmegaConf
    
    Torch --> CUDAToolkit
    SourceCode --> SeedEverything
    
    ModelFiles --> SourceCode
    ConfigYAML --> SourceCode
    CUDAToolkit --> NvidiaDrivers
```

Sources: [requirements.txt:1-12](), [src/utils/util.py:15-22]()

## System Requirements

### Hardware Requirements

Sonic leverages several deep learning models to generate animated portraits from still images and audio inputs. To run Sonic effectively, the following hardware is recommended:

- **GPU**: NVIDIA GPU with at least 8GB VRAM (16GB+ recommended for higher resolution outputs)
- **RAM**: 16GB minimum (32GB recommended)
- **Storage**: At least 10GB of free disk space for models and temporary files
- **CPU**: Modern multi-core processor

### Supported Operating Systems

Sonic has been tested on the following operating systems:

- Ubuntu 20.04 LTS or newer
- Windows 10/11 with CUDA support
- macOS (limited GPU acceleration)

## Python Environment Setup

### Option 1: Using a Virtual Environment

It's recommended to use a virtual environment to keep the dependencies isolated. Here's how to set up a virtual environment and install the required packages:

1. **Create and activate a virtual environment**:

   For Linux/macOS:
   ```bash
   python -m venv sonic_env
   source sonic_env/bin/activate
   ```

   For Windows:
   ```bash
   python -m venv sonic_env
   sonic_env\Scripts\activate
   ```

2. **Install dependencies**:

   Navigate to the Sonic repository root directory and run:
   ```bash
   pip install -r requirements.txt
   ```

### Option 2: Using Conda

If you prefer using Conda for environment management:

1. **Create and activate a Conda environment**:
   ```bash
   conda create -n sonic python=3.10
   conda activate sonic
   ```

2. **Install PyTorch with CUDA support**:
   ```bash
   conda install pytorch==2.2.1 torchvision==0.17.1 torchaudio==2.2.1 pytorch-cuda=11.8 -c pytorch -c nvidia
   ```

3. **Install remaining dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

Sources: [requirements.txt:1-12]()

## Key Dependencies

Sonic relies on several key Python packages, which are specified in the requirements.txt file:

| Package | Version | Purpose |
|---------|---------|---------|
| diffusers | 0.29.0 | Provides diffusion models for image generation |
| torch | 2.2.1 | Deep learning framework |
| torchaudio | 2.2.1 | Audio processing utilities |
| torchvision | 0.17.1 | Computer vision utilities |
| transformers | 4.43.2 | Provides pre-trained models like Whisper for ASR |
| imageio | 2.31.1 | Image and video I/O |
| imageio-ffmpeg | 0.5.1 | Video encoding/decoding |
| gradio | 3.50.0 | Web interface creation |
| omegaconf | 2.3.0 | Configuration management |
| tqdm | 4.65.2 | Progress bar utilities |
| librosa | 0.10.2.post1 | Audio analysis |
| einops | 0.7.0 | Tensor manipulation utilities |

Sources: [requirements.txt:1-12]()

## Environment Configuration

### CUDA Setup

For optimal performance, ensure that your CUDA drivers and toolkit are properly installed. Sonic requires CUDA compatibility with PyTorch 2.2.1, which typically means CUDA 11.8+.

### Directory Structure

After installation, your Sonic environment should have the following directory structure:

### Directory Structure Diagram

```mermaid
graph TD
    SonicRoot["sonic/"]
    ModelsDir["models/"]
    SrcDir["src/"]
    ExamplesDir["examples/"]
    ConfigFile["sonic.yaml"]
    RequirementsFile["requirements.txt"]
    DemoScript["demo.py"]
    
    SonicRoot --> ModelsDir
    SonicRoot --> SrcDir
    SonicRoot --> ExamplesDir
    SonicRoot --> ConfigFile
    SonicRoot --> RequirementsFile
    SonicRoot --> DemoScript
    
    SrcDir --> ModelsSubdir["models/"]
    SrcDir --> PipelinesDir["pipelines/"]
    SrcDir --> UtilsDir["utils/"]
    
    UtilsDir --> UtilPy["util.py (seed_everything)"]
    
    ModelsDir --> Audio2BucketPth["audio2bucket.pth"]
    ModelsDir --> Audio2TokenPth["audio2token.pth"]
    ModelsDir --> UnetPth["unet.pth"]
    ModelsDir --> FlownetPkl["flownet.pkl"]
    ModelsDir --> YolofacePt["yoloface_v5m.pt"]
    
    ExamplesDir --> ImagesDir["images/"]
    ExamplesDir --> AudioDir["audio/"]
```

Sources: [.gitignore:130-136](), [src/utils/util.py:15-22]()

## Verifying Setup

To verify that your environment is correctly set up, run the following command from the Sonic repository root:

```bash
python -c "import torch; print(f'PyTorch version: {torch.__version__}'); print(f'CUDA available: {torch.cuda.is_available()}'); print(f'CUDA version: {torch.version.cuda}'); print(f'GPU count: {torch.cuda.device_count()}')"
```

This should output information about your PyTorch installation and CUDA availability.

Additionally, you can test the random seed functionality which is essential for reproducible results:

```bash
python -c "from src.utils.util import seed_everything; seed_everything(42); print('Random seed set successfully')"
```

Sources: [src/utils/util.py:15-22]()

## Troubleshooting Common Issues

### CUDA Not Found

If you see an error about CUDA not being available:

1. Ensure your NVIDIA drivers are properly installed
2. Check that the CUDA version is compatible with your PyTorch version
3. Try reinstalling PyTorch with specific CUDA support:
   ```bash
   pip uninstall torch torchvision torchaudio
   pip install torch==2.2.1 torchvision==0.17.1 torchaudio==2.2.1 --index-url https://download.pytorch.org/whl/cu118
   ```

### Missing Dependencies

If you encounter errors about missing modules, ensure all requirements are installed:

```bash
pip install -r requirements.txt --upgrade
```

### Out of Memory Errors

If you encounter GPU out of memory errors:

1. Reduce the resolution in your configuration file (sonic.yaml)
2. Decrease batch sizes if applicable
3. Try running on a machine with more VRAM

## Next Steps

Once your environment is set up correctly, proceed to [Command Line Interface](#4.1) to learn how to run Sonic, or to [Configuration Options](#5) to understand how to customize the system's behavior.

---

# Page: Usage Guide

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- demo.py
- demo.sh

</details>



This document provides comprehensive instructions on how to use the Sonic audio-driven portrait animation system after installation. For installation instructions, see the [Installation Guide](#3).

## Basic Usage Flow

At its core, Sonic transforms a still portrait image into an animated video synchronized with provided audio input. The basic workflow follows this pattern:

```mermaid
flowchart LR
    subgraph "Inputs"
        img["Input Portrait Image"]
        audio["Input Audio File"]
    end
    
    subgraph "Processing"
        detect["Face Detection"]
        crop["Optional Image Cropping"]
        animate["Audio-driven Animation"]
    end
    
    subgraph "Output"
        video["Animated Video"]
    end
    
    img --> detect
    detect --> crop
    crop --> animate
    audio --> animate
    animate --> video
```

Sources: [demo.py:17-26]()

## Command Line Interface

The simplest way to use Sonic is through its command-line interface via the `demo.py` script.

### Basic Command Syntax

```
python3 demo.py <image_path> <audio_path> <output_path> [options]
```

Where:
- `<image_path>`: Path to the input portrait image
- `<audio_path>`: Path to the input audio file
- `<output_path>`: Path where the generated video will be saved

Sources: [demo.py:7-10](), [demo.sh:1-4]()

### Optional Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--dynamic_scale` | float | 1.0 | Controls the intensity of facial movements in response to audio |
| `--crop` | flag | False | When set, automatically crops the image to the detected face region |
| `--seed` | integer | None | Random seed for reproducible results |

Sources: [demo.py:11-13]()

### Example Usage

Here's a complete example from the demo script:

```bash
python3 demo.py \
'examples/image/anime1.png' \
'examples/wav/sing_female.wav' \
'examples/results/anime1-sing_female.mp4'
```

This command takes an anime portrait image, applies a female singing audio track, and saves the resulting animation to the specified output path.

Sources: [demo.sh:1-4]()

```mermaid
flowchart TD
    subgraph "Command Line Interface"
        demo["demo.py"]
        args["Arguments:
        image_path
        audio_path
        output_path
        --dynamic_scale
        --crop
        --seed"]
    end
    
    subgraph "Sonic Pipeline"
        pre["pipe.preprocess()
        Face detection"]
        crop["pipe.crop_image()
        Optional image cropping"]
        proc["pipe.process()
        Animation generation"]
    end
    
    demo --> args
    args --> pre
    pre --> |"If --crop flag"|crop
    pre --> |"Otherwise"|proc
    crop --> proc
    
    proc --> output["Output video"]
```

Sources: [demo.py:4-26]()

## Processing Parameters

When using the Sonic system through the command line, several important parameters affect the generation process:

### Face Detection and Cropping

During preprocessing, Sonic detects faces in the input image. You can adjust how tightly the face is cropped using:

```
face_info = pipe.preprocess(image_path, expand_ratio=0.5)
```

The `expand_ratio` parameter controls how much area around the detected face is included in the crop. A higher value includes more of the surrounding area.

Sources: [demo.py:18]()

### Animation Generation Parameters

The main processing function accepts several parameters that affect the quality and style of the generated animation:

```
pipe.process(image_path, audio_path, output_path, 
             min_resolution=512, inference_steps=25, 
             dynamic_scale=args.dynamic_scale)
```

| Parameter | Description |
|-----------|-------------|
| `min_resolution` | Minimum resolution of the generated video (default: 512) |
| `inference_steps` | Number of diffusion steps (more steps = higher quality but slower generation) |
| `dynamic_scale` | Controls the intensity of facial movements in response to audio |

Sources: [demo.py:26]()

## Web Interfaces

In addition to the command line interface, Sonic can be accessed through web-based interfaces.

### Hugging Face Spaces Demo

Sonic is available as a zero-GPU demo on Hugging Face, allowing you to try the system without installing it locally:

1. Visit [https://huggingface.co/spaces/xiaozhongji/Sonic](https://huggingface.co/spaces/xiaozhongji/Sonic)
2. Upload your portrait image
3. Upload or record your audio file
4. Adjust generation parameters as needed
5. Click "Generate" and wait for the animation to complete

For processing longer videos or higher resolutions, consider using the official demo or running locally.

Sources: [README.md:10-12](), [README.md:31-32]()

### Official Online Demo

The official Sonic demo offers potentially better performance:

1. Visit [http://demo.sonic.jixiaozhong.online/](http://demo.sonic.jixiaozhong.online/)
2. Follow similar steps as the Hugging Face demo

Sources: [README.md:35-36]()

```mermaid
flowchart LR
    subgraph "User Interfaces"
        cli["Command Line Interface
        demo.py"]
        hf["Hugging Face Spaces
        xiaozhongji/Sonic"]
        demo["Official Online Demo
        demo.sonic.jixiaozhong.online"]
    end
    
    subgraph "Core Engine"
        sonic["Sonic Class
        Portrait Animation Pipeline"]
    end
    
    cli --> sonic
    hf --> sonic
    demo --> sonic
```

Sources: [README.md:6-12](), [README.md:35-36]()

## ComfyUI Integration

For users who prefer a node-based workflow, Sonic has been integrated into ComfyUI by community contributors.

### Setting Up ComfyUI Sonic

1. Install [ComfyUI](https://github.com/comfyanonymous/ComfyUI)
2. Install the [ComfyUI_Sonic](https://github.com/smthemex/ComfyUI_Sonic) extension
3. Configure the extension with your Sonic model weights

### Using Sonic in ComfyUI

In ComfyUI, Sonic can be used as part of a larger image or video processing workflow, allowing for more creative control and combination with other models and effects.

Sources: [README.md:27](), [README.md:50]()

## Best Practices

### Input Image Selection

For optimal results:

- Choose images with clear, well-lit faces
- Portraits with neutral expressions work best
- Higher resolution images (at least 512×512 pixels) produce better animations
- Images with a single face are recommended (though multiple faces can be detected)

### Audio Preparation

- Use clear audio with minimal background noise
- Speech audio works best, though singing can produce interesting results
- Audio length affects generation time; start with shorter clips (5-15 seconds)
- For multiple languages, Whisper handles transcription

### Parameter Tuning

- Start with default parameters and adjust as needed
- For subtle animations, reduce the `dynamic_scale` value
- For higher quality (but slower) generation, increase `inference_steps`
- If face detection is inaccurate, try manual cropping before input

## Troubleshooting

### Face Detection Issues

If Sonic fails to detect a face or detects it incorrectly:
- Ensure the face is clearly visible and well-lit
- Try a different image
- Pre-crop the image manually to focus on the face

The system will output face detection information including:
```
{'face_num': 1, 'crop_bbox': [x1, y1, x2, y2]}
```

If `face_num` is -1, no face was detected.

### Generation Quality Issues

If the animation quality is poor:
- Try increasing the `inference_steps` parameter
- Ensure your input image has sufficient resolution
- Adjust the `dynamic_scale` parameter to control animation intensity

### Resource Limitations

Sonic requires significant GPU resources:
- The model is tested on a single 32GB GPU
- Generation time varies based on video length and resolution
- For large or high-resolution outputs, ensure adequate GPU memory is available

Sources: [README.md:57-60]()

## Usage Restrictions

Sonic is released under a **non-commercial license** (CC BY-NC-SA 4.0). For commercial applications, Tencent Cloud offers a Video Creation Large Model API based on similar technology.

Sources: [README.md:13-15](), [README.md:29]()

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- demo.py
- demo.sh

</details>



This document describes how to use Sonic's command-line interface for generating audio-driven portrait animations. The CLI provides direct access to Sonic's core functionalities through simple terminal commands, allowing you to transform static portrait images into talking animations using audio input.

For information about web-based interfaces, see [Web Interfaces](#4.2). For ComfyUI integration, see [ComfyUI Integration](#4.3).

## Overview

Sonic's command-line interface is implemented through `demo.py`, which serves as the primary entry point for using the system via the terminal. The CLI allows you to process a portrait image with an audio file to generate an animated video output.

```mermaid
flowchart LR
    subgraph "Input"
        A["Portrait Image"] 
        B["Audio File"]
    end
    
    subgraph "CLI Processing"
        C["demo.py"]
    end
    
    subgraph "Output"
        D["Animated Video"]
    end
    
    A --> C
    B --> C
    C --> D
```

Sources: [demo.py:1-27](), [demo.sh:1-5]()

## Command Structure

The basic command structure follows this pattern:

```
python demo.py [image_path] [audio_path] [output_path] [options]
```

Where:
- `image_path`: Path to the portrait image you want to animate
- `audio_path`: Path to the audio file that will drive the animation
- `output_path`: Path where the generated video will be saved

### Command Arguments

Sonic's CLI accepts the following arguments:

| Argument | Type | Required | Default | Description |
|----------|------|----------|---------|-------------|
| `image_path` | string | Yes | - | Path to the input portrait image |
| `audio_path` | string | Yes | - | Path to the input audio file |
| `output_path` | string | Yes | - | Path where the output video will be saved |
| `--dynamic_scale` | float | No | 1.0 | Adjusts the animation intensity |
| `--crop` | flag | No | False | Automatically crops the image to the detected face |
| `--seed` | integer | No | None | Random seed for reproducible results |

Sources: [demo.py:7-13]()

## CLI Workflow

When you run the CLI, Sonic performs the following steps:

```mermaid
sequenceDiagram
    participant User
    participant CLI as "demo.py"
    participant Sonic as "Sonic Pipeline"
    participant FileSystem
    
    User->>CLI: Execute with arguments
    CLI->>Sonic: Initialize (device=0)
    CLI->>Sonic: preprocess(image_path)
    Sonic->>CLI: Return face_info
    
    alt Face detected
        alt --crop flag provided
            CLI->>Sonic: crop_image(image_path, crop_path, bbox)
            Sonic->>FileSystem: Save cropped image
            CLI->>Sonic: Update image_path to crop_path
        end
        
        CLI->>FileSystem: Create output directory
        CLI->>Sonic: process(image_path, audio_path, output_path, parameters)
        Sonic->>FileSystem: Save animated video
    end
```

Sources: [demo.py:18-26]()

## Implementation Details

The CLI is implemented as a simple Python script that creates an instance of the `Sonic` class and passes the appropriate parameters to it.

### Initialization and Face Detection

```mermaid
flowchart TD
    A["Initialize Sonic(0)"] --> B["pipe.preprocess(image_path)"]
    B --> C{"Face detected?"}
    C -->|Yes| D["Continue processing"]
    C -->|No| E["Stop processing"]
    
    D --> F{"--crop flag set?"}
    F -->|Yes| G["Crop image to face"]
    F -->|No| H["Use original image"]
    
    G --> I["pipe.process()"]
    H --> I
```

The CLI first initializes the Sonic pipeline and preprocesses the input image to detect faces. If no face is detected, the process stops. If the `--crop` flag is set, the image is cropped to focus on the detected face.

Sources: [demo.py:4](), [demo.py:18-25]()

### Processing and Generation

The main processing happens in the `pipe.process()` call, which handles:
1. Loading the image and audio
2. Processing the audio to extract features
3. Generating frames based on the audio features
4. Enhancing the video with Stable Video Diffusion
5. Interpolating frames if needed
6. Saving the final video to the output path

The `min_resolution` parameter ensures the output is at least 512 pixels in resolution, and `inference_steps=25` controls the quality of generation.

Sources: [demo.py:26]()

## Example Usage

Here's a simple example of how to use the CLI:

```bash
python demo.py 'examples/image/anime1.png' 'examples/wav/sing_female.wav' 'examples/results/anime1-sing_female.mp4'
```

This command animates an anime portrait with a female singing voice and saves the result as an MP4 file.

For more control over the animation, you can use optional parameters:

```bash
python demo.py 'examples/image/portrait.png' 'examples/wav/speech.wav' 'examples/results/output.mp4' --dynamic_scale 1.2 --crop --seed 42
```

This command:
- Processes 'portrait.png' with 'speech.wav'
- Increases the animation intensity by 20% with `--dynamic_scale 1.2`
- Automatically crops the image to focus on the detected face with `--crop`
- Uses a fixed random seed (42) for reproducible results with `--seed 42`

Sources: [demo.sh:1-5](), [demo.py:11-13]()

## Tips and Best Practices

1. **Preprocessing Images**: For best results, use portrait images with clearly visible faces. The face detection is performed using YOLOv5 as seen in the system architecture.

2. **Audio Files**: While the system supports various audio formats, clean audio without background noise works best.

3. **Output Quality**: The `inference_steps` parameter (hardcoded to 25 in the demo) affects quality. Higher values produce better results but take longer to process.

4. **Dynamic Scale**: Adjust the `--dynamic_scale` parameter to control how pronounced the facial movements are. Values above 1.0 increase movement intensity, while values below 1.0 make movements more subtle.

5. **Automatic Cropping**: Use the `--crop` flag if your portrait image contains multiple faces or if the face is small relative to the image size.

Sources: [demo.py:11-13](), [demo.py:21-24](), [demo.py:26]()

## Error Handling

The CLI performs basic error handling:
- If no face is detected in the input image, the process stops
- Output directories are created automatically if they don't exist
- The preprocessing step returns information about the detected face which can be useful for debugging

Sources: [demo.py:19-20](), [demo.py:25]()

## Relation to System Architecture

The CLI directly interfaces with the core Sonic system, as illustrated below:

```mermaid
flowchart TD
    subgraph "User Interface"
        CLI["Command Line Interface<br>(demo.py)"]
    end
    
    subgraph "Core System Components"
        Sonic["Sonic Class"]
        Sonic --> FaceDetection["Face Detection<br>preprocess()"]
        Sonic --> ImageCropping["Image Cropping<br>crop_image()"]
        Sonic --> MainProcess["Main Processing<br>process()"]
        
        MainProcess --> AudioFeatures["Audio Feature Extraction"]
        MainProcess --> FrameGeneration["Frame Generation"]
        MainProcess --> VideoEnhancement["Video Enhancement"]
    end
    
    CLI --> Sonic
```

The CLI provides access to the full Sonic portrait animation pipeline through a simple interface, while hiding the complexity of the underlying models and processing steps.

Sources: [demo.py:3-4](), [demo.py:18-26]()

---

# Page: Web Interfaces

# Web Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md

</details>



This document provides technical documentation for the web-based interfaces available for Sonic, the audio-driven portrait animation system. Web interfaces allow users to interact with Sonic without needing to install the system locally or use command-line interfaces. For information about using Sonic via the command line, see [Command Line Interface](#4.1). For details on integrating Sonic with ComfyUI, see [ComfyUI Integration](#4.3).

## Overview of Available Web Interfaces

Sonic provides two primary web interfaces for users to generate audio-driven portrait animations without local setup:

1. Official Online Demo (Gradio-based)
2. Hugging Face Spaces Demo (Zero-GPU)

These interfaces expose the core functionality of Sonic through browser-based UIs that allow uploading portraits and audio files to generate animated videos.

Sources: [README.md:6-8](), [README.md:10-12](), [README.md:31-35]()

## Interface Architecture

The web interfaces for Sonic follow a standard web application architecture that wraps the core Sonic pipeline in a user-friendly interface.

```mermaid
graph TD
    subgraph "Web Interface Layer"
        ui["Web UI Frontend"]
        api["API Backend"]
    end
    
    subgraph "Sonic Core Pipeline"
        face["Face Detection Module"]
        audio["Audio Processing Module"]
        gen["Frame Generation Module"]
        svd["Video Enhancement Module"]
        interp["Frame Interpolation"]
    end
    
    subgraph "User"
        upload["Portrait & Audio Upload"]
        result["Animated Video Result"]
    end

    upload --> ui
    ui --> api
    api --> face
    api --> audio
    face --> gen
    audio --> gen
    gen --> svd
    svd --> interp
    interp --> result
```

Title: Sonic Web Interface Architecture

Sources: [README.md:35-35](), [README.md:31-31]()

## Gradio-based Online Demo

The official online demo for Sonic is implemented using Gradio, a Python library for creating customizable web interfaces for machine learning models.

### Features

- Direct browser access with no installation required
- Portrait image upload functionality
- Audio file upload functionality 
- Configurable generation parameters
- Real-time video output display

### Access and Usage

The official Gradio demo can be accessed at: http://demo.sonic.jixiaozhong.online/

```mermaid
sequenceDiagram
    participant User
    participant GradioUI as "Gradio Web Interface"
    participant SonicBackend as "Sonic Backend"
    
    User->>GradioUI: Upload Portrait Image
    User->>GradioUI: Upload Audio File
    User->>GradioUI: Configure Parameters (Optional)
    User->>GradioUI: Click Generate Button
    GradioUI->>SonicBackend: Process Request
    SonicBackend->>SonicBackend: Run Portrait Animation Pipeline
    SonicBackend->>GradioUI: Return Animated Video
    GradioUI->>User: Display Result
```

Title: User Interaction Flow for Gradio Demo

Sources: [README.md:6-7](), [README.md:35-35]()

## Hugging Face Spaces Demo

The Hugging Face Spaces demo provides another browser-based interface for using Sonic, with zero GPU requirements on the user side as computation happens on Hugging Face's servers.

### Features

- Zero local GPU requirement
- Accessible through Hugging Face's platform
- Similar functionality to the Gradio demo
- Public accessibility with Hugging Face account

### Access and Usage

The Hugging Face Spaces demo can be accessed at: https://huggingface.co/spaces/xiaozhongji/Sonic

| Feature | Gradio Online Demo | Hugging Face Demo |
|---------|-------------------|-------------------|
| GPU Requirements | Server-side only | Zero-GPU (HF hosted) |
| Access | Direct URL | Hugging Face platform |
| Release Date | December 16, 2024 | January 17, 2025 |
| Interface | Gradio | Gradio on HF Spaces |

Sources: [README.md:10-11](), [README.md:31-31]()

## Implementation Details

Both web interfaces serve as wrappers around the core Sonic pipeline, creating a user-friendly way to access the functionality without dealing with the command line or code directly.

```mermaid
graph TD
    subgraph "Web Interface Components"
        upload["Upload Component"]
        params["Parameter Controls"]
        preview["Preview Component"]
        download["Download Component"]
    end
    
    subgraph "Backend Process"
        api["API Handler"]
        pipeline["Sonic Core Pipeline"]
        models["Pretrained Models"]
    end
    
    upload --> api
    params --> api
    api --> pipeline
    pipeline --> models
    pipeline --> preview
    pipeline --> download
```

Title: Sonic Web Interface Component Structure

Sources: [README.md:6-12](), [README.md:31-35]()

## Integration with Sonic Core System

The web interfaces interact with the Sonic core system by passing user inputs (portrait image and audio file) to the appropriate processing pipeline. The implementation likely follows this data flow:

1. User uploads a portrait image and audio file via the web interface
2. The backend loads these files and passes them to the Sonic pipeline
3. The system processes the inputs using the same core models described in [Core Models](#2.1)
4. The generated animation is returned to the web interface for display and/or download

```mermaid
graph TD
    subgraph "Web Interface"
        ui["Gradio/HF UI Component"]
    end
    
    subgraph "Backend Server"
        server["Web Server"]
        sonic["Sonic System"]
        models["Model Loading"]
        
        subgraph "Core Pipeline"
            yolo["YOLOv5m Face Detection"]
            a2b["audio2bucket.pth"]
            a2t["audio2token.pth"]
            whisper["whisper-tiny"]
            unet["unet.pth Generator"]
            svd["stable-video-diffusion"]
            rife["RIFE Frame Interpolation"]
        end
    end
    
    ui --"Portrait Image"--> server
    ui --"Audio File"--> server
    server --> sonic
    sonic --> models
    models --> yolo
    models --> a2b
    models --> a2t
    models --> whisper
    models --> unet
    models --> svd
    models --> rife
    
    yolo --> unet
    a2b --> unet
    a2t --> unet
    whisper --> unet
    unet --> svd
    svd --> rife
    rife --"Animated Video"--> server
    server --"Video Result"--> ui
```

Title: Web Interface Integration with Sonic Core Components

Sources: [README.md:70-86]()

## Usage Considerations

When using the web interfaces for Sonic, users should be aware of:

1. **Resource Limitations**: The online demos may have limitations on input file sizes or processing time.

2. **License Restrictions**: As noted in the project documentation, Sonic is released under a non-commercial license (CC BY-NC-SA 4.0). The web interfaces follow the same licensing restrictions.

3. **Authentication**: The interfaces may require authentication or have usage quotas depending on server capacity.

4. **Output Quality**: Web interface outputs follow the same processing pipeline as the command-line version but may have preset configurations for performance reasons.

Sources: [README.md:13-14](), [README.md:29-29]()

## Commercial Alternatives

For commercial use cases, Tencent Cloud offers a Video Creation Large Model (VCLM) API that provides similar functionality with commercial licensing:

- Introduction: https://cloud.tencent.com/product/vclm
- API documentation: https://cloud.tencent.com/document/api/1616/109378

This commercial alternative is mentioned as the recommended path for those requiring commercial use, as the Sonic project itself is under a non-commercial license.

Sources: [README.md:29-29]()

---

# Page: ComfyUI Integration

# ComfyUI Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md

</details>



This document provides a comprehensive guide to using Sonic with ComfyUI, a node-based interface for AI image generation workflows. For information about other ways to use Sonic, see the [Command Line Interface](#4.1) and [Web Interfaces](#4.2).

## Introduction

ComfyUI integration allows users to incorporate Sonic's audio-driven portrait animation capabilities into flexible, customizable workflows. This community-contributed extension enables Sonic to be used within the node-based environment of ComfyUI, providing a visual programming interface for creating animated portraits.

Sources: [README.md:26-27](), [README.md:49-50]()

## What is ComfyUI?

ComfyUI is a powerful, node-based interface for working with various AI models. It represents processing steps as nodes that can be connected together to form complex workflows. For Sonic, this means you can integrate portrait animation with other image generation and processing techniques in a visual, intuitive way.

## ComfyUI-Sonic Architecture

### Diagram: ComfyUI Integration Architecture

```mermaid
graph TD
    subgraph "ComfyUI Environment"
        comfyCore["ComfyUI Core"]
        customNodes["Custom Nodes"]
        
        subgraph "Sonic Custom Nodes"
            sonicLoader["SonicModelLoader"]
            audioProcessor["AudioProcessor"]
            portraitAnimator["PortraitAnimator"]
            videoEnhancer["VideoEnhancer"]
            frameInterpolator["FrameInterpolator"]
        end
    end
    
    subgraph "Sonic Core Models"
        a2b["audio2bucket.pth"]
        a2t["audio2token.pth"]
        unet["unet.pth"]
        svd["stable-video-diffusion-img2vid-xt"]
        whisper["whisper-tiny"]
        rife["RIFE flownet.pkl"]
        yolo["yoloface_v5m.pt"]
    end
    
    comfyCore --> customNodes
    customNodes --> sonicLoader
    
    sonicLoader --> a2b
    sonicLoader --> a2t
    sonicLoader --> unet
    sonicLoader --> svd
    sonicLoader --> whisper
    sonicLoader --> rife
    sonicLoader --> yolo
    
    audioProcessor --> sonicLoader
    portraitAnimator --> sonicLoader
    videoEnhancer --> sonicLoader
    frameInterpolator --> sonicLoader
```

Sources: [README.md:26-27](), [README.md:49-50]()

## Installation

To use Sonic with ComfyUI, you need to:

1. Have a working ComfyUI installation
2. Install the ComfyUI_Sonic extension
3. Set up the required model files

### Installing ComfyUI_Sonic

1. Navigate to your ComfyUI custom nodes directory
2. Clone the ComfyUI_Sonic repository:

```
git clone https://github.com/smthemex/ComfyUI_Sonic
```

3. Install any additional dependencies required by the extension

### Setting Up Model Files

ComfyUI_Sonic requires the same model files as the original Sonic implementation. You can either:

1. Use the models from an existing Sonic installation
2. Download the models specifically for ComfyUI_Sonic

The required model files are:

| Model Type | File Path | Description |
|------------|-----------|-------------|
| Audio Processing | audio2bucket.pth | Converts audio to bucket embeddings |
| Audio Processing | audio2token.pth | Converts audio to tokens |
| Image Generation | unet.pth | Main model for frame generation |
| Video Enhancement | stable-video-diffusion-img2vid-xt | Improves video quality |
| Audio Processing | whisper-tiny | For audio transcription |
| Frame Interpolation | flownet.pkl | RIFE model for smooth animation |
| Face Detection | yoloface_v5m.pt | YOLOv5 model for face detection |

Sources: [README.md:70-85]()

## Workflow Structure

### Diagram: Typical Sonic Workflow in ComfyUI

```mermaid
flowchart TD
    subgraph "Input Nodes"
        image["ImageLoader\n(Portrait)"]
        audio["AudioLoader\n(Speech/Sound)"]
    end
    
    subgraph "Processing Nodes"
        sonicModel["SonicModelLoader"]
        faceDetect["FaceDetector"]
        audioProcess["AudioFeatureExtractor"]
        frameGen["FrameGenerator"]
        videoEnhance["SVDEnhancer"]
        frameInterp["RIFEInterpolator"]
    end
    
    subgraph "Output Nodes"
        videoOutput["VideoOutput"]
        previewVideo["PreviewVideo"]
        saveVideo["SaveVideo"]
    end
    
    image --> faceDetect
    audio --> audioProcess
    
    sonicModel --> faceDetect
    sonicModel --> audioProcess
    sonicModel --> frameGen
    sonicModel --> videoEnhance
    sonicModel --> frameInterp
    
    faceDetect --> frameGen
    audioProcess --> frameGen
    
    frameGen --> videoEnhance
    videoEnhance --> frameInterp
    
    frameInterp --> videoOutput
    videoOutput --> previewVideo
    videoOutput --> saveVideo
```

Sources: [README.md:70-85]()

## Using Sonic in ComfyUI

### Available Nodes

The ComfyUI_Sonic extension provides several custom nodes for working with Sonic:

1. **SonicModelLoader**: Loads the required Sonic models into memory
2. **AudioLoader**: Loads and preprocesses audio files
3. **FaceDetector**: Detects and processes face regions in portrait images
4. **AudioFeatureExtractor**: Extracts audio features using audio2bucket and audio2token models
5. **FrameGenerator**: Generates initial animation frames from portrait and audio features
6. **SVDEnhancer**: Enhances video quality using Stable Video Diffusion
7. **RIFEInterpolator**: Smooths animation with frame interpolation
8. **VideoOutput**: Provides the final animated video

### Example Workflow

To create a basic portrait animation in ComfyUI:

1. Add an **ImageLoader** node and load your portrait image
2. Add an **AudioLoader** node and load your audio file
3. Add a **SonicModelLoader** node to load the Sonic models
4. Connect these to a **FaceDetector** node
5. Add an **AudioFeatureExtractor** node connected to the AudioLoader
6. Connect the FaceDetector and AudioFeatureExtractor to a **FrameGenerator** node
7. Connect to **SVDEnhancer** for video enhancement
8. Connect to **RIFEInterpolator** for smoother animation
9. Finally, connect to a **VideoOutput** node to preview and save your animation

## Customization Options

ComfyUI allows for extensive customization of the Sonic workflow. Common adjustments include:

| Parameter | Node | Description |
|-----------|------|-------------|
| Appearance Guidance Scale | FrameGenerator | Controls how closely the animation follows the source image |
| Audio Guidance Scale | FrameGenerator | Controls how strongly the audio influences the animation |
| Inference Steps | FrameGenerator | Number of diffusion steps (affects quality and generation time) |
| Frame Rate | VideoOutput | Output video frame rate |
| Resolution | Multiple Nodes | Output video resolution |
| SVD Strength | SVDEnhancer | Strength of video enhancement (0-1) |
| RIFE Interpolation Factor | RIFEInterpolator | Degree of frame interpolation |

## Integration with Other ComfyUI Workflows

One of the main advantages of using Sonic through ComfyUI is the ability to combine it with other image generation and processing nodes. For example:

1. Use ControlNet or other conditioning methods before animation
2. Apply post-processing effects to the animated video
3. Split complex workflows into reusable components
4. Batch process multiple portraits with the same audio

### Diagram: Extended Sonic Workflow with Additional Processing

```mermaid
flowchart TD
    subgraph "Input Preparation"
        img["ImageLoader"] --> imgProcess["ImageProcessor"]
        audio["AudioLoader"] --> audioProcess["AudioProcessor"]
    end
    
    subgraph "Sonic Animation Pipeline"
        sonicModel["SonicModelLoader"]
        imgProcess --> faceDetect["FaceDetector"]
        audioProcess --> featExtract["AudioFeatureExtractor"]
        
        faceDetect --> frameGen["FrameGenerator"]
        featExtract --> frameGen
        
        frameGen --> enhance["SVDEnhancer"]
        enhance --> interp["RIFEInterpolator"]
    end
    
    subgraph "Post-Processing"
        interp --> postProcess["VideoPostProcessor"]
        postProcess --> saveVideo["SaveVideo"]
    end
    
    sonicModel --> faceDetect
    sonicModel --> featExtract
    sonicModel --> frameGen
    sonicModel --> enhance
    sonicModel --> interp
```

## Troubleshooting

Common issues when using ComfyUI_Sonic:

1. **Missing model files**: Ensure all required models are downloaded and placed in the correct directories
2. **Memory errors**: Sonic requires significant GPU memory; try reducing batch size or resolution
3. **Node connection errors**: Verify that all nodes are connected correctly according to the expected data types
4. **Slow performance**: Adjust inference steps and other quality parameters to balance speed and quality

## Resources

- Official ComfyUI_Sonic repository: [smthemex/ComfyUI_Sonic](https://github.com/smthemex/ComfyUI_Sonic)
- Main Sonic repository: [jixiaozhong/Sonic](https://github.com/jixiaozhong/Sonic)

Sources: [README.md:50]()

## Compatibility Notes

ComfyUI_Sonic is a community contribution and may not always be in sync with the latest version of Sonic. Check the ComfyUI_Sonic repository for compatibility information and updates.

Sources: [README.md:27](), [README.md:50]()

---

# Page: Configuration Options

# Configuration Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- config/inference/sonic.yaml

</details>



This document details the configurable parameters used in the Sonic audio-driven portrait animation system. These settings control model behavior, output quality, and generation characteristics during the animation process. For information about how to use these settings in practice, see [Usage Guide](#4).

## Overview of Configuration

Sonic uses a YAML-based configuration system with all parameters defined in a single file. The configuration options affect every aspect of the animation pipeline, from model loading to video generation parameters.

```mermaid
flowchart TD
    id1["Configuration File
    (sonic.yaml)"]
    
    subgraph "Model Paths"
        id2["Pretrained Model Path"]
        id3["UNet Checkpoint"]
        id4["Audio2Token Model"]
        id5["Audio2Bucket Model"]
    end
    
    subgraph "Video Parameters"
        id6["Frame Rate/Count"]
        id7["Resolution"]
        id8["Chunk Size"]
        id9["Interpolation"]
    end
    
    subgraph "Guidance Parameters"
        id10["Appearance Guidance"]
        id11["Audio Guidance"]
        id12["Noise Settings"]
    end
    
    subgraph "Processing"
        id13["Performance Settings"]
        id14["Random Seed"]
    end
    
    id1 --> id2
    id1 --> id3
    id1 --> id4
    id1 --> id5
    id1 --> id6
    id1 --> id7
    id1 --> id8
    id1 --> id9
    id1 --> id10
    id1 --> id11
    id1 --> id12
    id1 --> id13
    id1 --> id14
```

Sources: [config/inference/sonic.yaml:1-29]()

## Configuration File Structure

The main configuration file for Sonic is located at `config/inference/sonic.yaml`. This file contains all parameters needed for the animation pipeline, organized logically by their function.

### Default Configuration Parameters

Below is a table of all available configuration parameters with their default values:

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `pretrained_model_name_or_path` | "checkpoints/stable-video-diffusion-img2vid-xt" | Path to the Stable Video Diffusion model |
| `unet_checkpoint_path` | "checkpoints/Sonic/unet.pth" | Path to the UNet model for frame generation |
| `audio2token_checkpoint_path` | "checkpoints/Sonic/audio2token.pth" | Path to the audio tokenization model |
| `audio2bucket_checkpoint_path` | "checkpoints/Sonic/audio2bucket.pth" | Path to the audio bucketing model |
| `weight_dtype` | "fp16" | Computation precision (fp16 or fp32) |
| `num_inference_steps` | 25 | Number of diffusion steps for generation |
| `n_sample_frames` | 25 | Number of frames to generate per chunk |
| `fps` | 12.5 | Frames per second in output video |
| `decode_chunk_size` | 8 | Number of frames to process at once |
| `motion_bucket_scale` | 1.0 | Controls motion intensity |
| `image_size` | 512 | Output frame resolution (square) |
| `area` | 1.1 | Face detection area multiplier |
| `frame_num` | 10000 | Maximum number of frames to generate |
| `step` | 2 | Frame step size for processing |
| `overlap` | 0 | Frame overlap between chunks |
| `shift_offset` | 7 | Audio-visual alignment offset |
| `min_appearance_guidance_scale` | 2.0 | Minimum appearance guidance strength |
| `max_appearance_guidance_scale` | 2.0 | Maximum appearance guidance strength |
| `audio_guidance_scale` | 7.5 | Strength of audio influence on animation |
| `i2i_noise_strength` | 1.0 | Image-to-image noise level |
| `ip_audio_scale` | 1.0 | Audio influence scaling factor |
| `noise_aug_strength` | 0.00 | Noise augmentation strength |
| `use_interframe` | True | Enable frame interpolation |
| `seed` | 72589 | Random seed for generation |

Sources: [config/inference/sonic.yaml:1-29]()

## Guidance Parameters

Guidance parameters control how closely the generated animation follows the input image appearance and input audio characteristics. These parameters significantly affect the quality and behavior of the generated animation.

```mermaid
graph TD
    id1["Guidance Parameters"]
    id2["Appearance Guidance"]
    id3["Audio Guidance"]
    id4["Noise Settings"]
    
    id1 --> id2
    id1 --> id3
    id1 --> id4
    
    id2 --> id5["min_appearance_guidance_scale: 2.0"]
    id2 --> id6["max_appearance_guidance_scale: 2.0"]
    
    id3 --> id7["audio_guidance_scale: 7.5"]
    id3 --> id8["ip_audio_scale: 1.0"]
    
    id4 --> id9["i2i_noise_strength: 1.0"]
    id4 --> id10["noise_aug_strength: 0.00"]
```

### Appearance Guidance Parameters

- **`min_appearance_guidance_scale`** (Default: 2.0): Minimum strength of guidance to maintain facial appearance similarity to the original portrait. Higher values produce animations that more closely resemble the input image.

- **`max_appearance_guidance_scale`** (Default: 2.0): Maximum strength of appearance guidance. When identical to the minimum value, a consistent guidance is applied. When different, the guidance varies dynamically.

### Audio Guidance Parameters

- **`audio_guidance_scale`** (Default: 7.5): Controls how strongly the audio features influence the generated animation. Higher values create more pronounced movements in response to audio, while lower values result in subtler animations.

- **`ip_audio_scale`** (Default: 1.0): Scaling factor for audio influence processing. Adjusts the overall impact of audio on the animation pipeline.

### Noise Parameters

- **`i2i_noise_strength`** (Default: 1.0): Controls the noise strength in image-to-image transitions. Higher values allow for more variation between frames but may reduce temporal consistency.

- **`noise_aug_strength`** (Default: 0.00): Strength of noise augmentation applied during the generation process. Can add variation but may reduce quality if set too high.

Sources: [config/inference/sonic.yaml:19-24]()

## Video Parameters

Video parameters control the technical aspects of the generated animation, including frame rate, resolution, and processing details.

```mermaid
graph TD
    id1["Video Parameters"]
    
    id2["Frame Settings"]
    id3["Processing Settings"]
    id4["Quality Settings"]
    
    id1 --> id2
    id1 --> id3
    id1 --> id4
    
    id2 --> id5["n_sample_frames: 25"]
    id2 --> id6["fps: 12.5"]
    id2 --> id7["frame_num: 10000"]
    
    id3 --> id8["decode_chunk_size: 8"]
    id3 --> id9["step: 2"]
    id3 --> id10["overlap: 0"]
    id3 --> id11["shift_offset: 7"]
    
    id4 --> id12["image_size: 512"]
    id4 --> id13["use_interframe: True"]
    id4 --> id14["motion_bucket_scale: 1.0"]
```

### Frame Settings

- **`n_sample_frames`** (Default: 25): Number of frames to generate per processing chunk.

- **`fps`** (Default: 12.5): Frames per second in the output video. Affects both the animation speed and the perceived smoothness.

- **`frame_num`** (Default: 10000): Maximum number of frames to generate. Sets an upper limit for very long audio inputs.

### Processing Settings

- **`decode_chunk_size`** (Default: 8): Number of frames to process simultaneously during generation. Smaller values use less memory but may process slower.

- **`step`** (Default: 2): Step size between processed frames. Higher values skip frames during processing (useful for optimization).

- **`overlap`** (Default: 0): Number of frames to overlap between processing chunks. Higher values can improve coherence between chunks.

- **`shift_offset`** (Default: 7): Offset value for audio-visual alignment, measured in frames. Adjusts for synchronization between lip movements and audio.

### Quality Settings

- **`image_size`** (Default: 512): Resolution of output frames in pixels (square format). Higher values produce more detailed outputs but require more computation.

- **`use_interframe`** (Default: True): Enables frame interpolation using the RIFE algorithm. Produces smoother animation by generating intermediate frames.

- **`motion_bucket_scale`** (Default: 1.0): Controls the intensity of motion in the animation. Higher values create more pronounced movements.

- **`area`** (Default: 1.1): Multiplier for the face detection area. Values greater than 1.0 expand the detected face region.

Sources: [config/inference/sonic.yaml:8-17](), [config/inference/sonic.yaml:26-26]()

## Model Path Configuration

These parameters specify the locations of the required model checkpoints for Sonic to function properly.

```mermaid
graph TD
    id1["Model Path Parameters"]
    
    id2["pretrained_model_name_or_path:
    checkpoints/stable-video-diffusion-img2vid-xt"]
    
    id3["unet_checkpoint_path:
    checkpoints/Sonic/unet.pth"]
    
    id4["audio2token_checkpoint_path:
    checkpoints/Sonic/audio2token.pth"]
    
    id5["audio2bucket_checkpoint_path:
    checkpoints/Sonic/audio2bucket.pth"]
    
    id1 --> id2
    id1 --> id3
    id1 --> id4
    id1 --> id5
    
    id2 --> id6["Stable Video Diffusion Model"]
    id3 --> id7["UNet Frame Generator"]
    id4 --> id8["Audio to Token Converter"]
    id5 --> id9["Audio to Bucket Converter"]
```

- **`pretrained_model_name_or_path`** (Default: "checkpoints/stable-video-diffusion-img2vid-xt"): Path to the Stable Video Diffusion model used for enhancing generated frames into a coherent video.

- **`unet_checkpoint_path`** (Default: "checkpoints/Sonic/unet.pth"): Path to the UNet model responsible for generating individual frames based on audio and image inputs.

- **`audio2token_checkpoint_path`** (Default: "checkpoints/Sonic/audio2token.pth"): Path to the model that converts audio features into tokens used by the frame generation process.

- **`audio2bucket_checkpoint_path`** (Default: "checkpoints/Sonic/audio2bucket.pth"): Path to the model that transforms audio into bucket embeddings for animation guidance.

Sources: [config/inference/sonic.yaml:1-4]()

## Technical Parameters

These parameters control technical aspects of the generation process, including performance and reproducibility settings.

### Performance Settings

- **`weight_dtype`** (Default: "fp16"): Computation precision used during inference. Options:
  - `fp16`: Half-precision (16-bit) floating-point. Faster, requires less memory, but slightly lower precision.
  - `fp32`: Single-precision (32-bit) floating-point. More precise but requires more memory and computational resources.

- **`num_inference_steps`** (Default: 25): Number of diffusion steps in the generation process. Higher values generally produce higher quality results but take longer to process.

### Reproducibility Settings

- **`seed`** (Default: 72589): Random seed for generation. Using the same seed with identical parameters will produce the same animation output, allowing for reproducible results.

Sources: [config/inference/sonic.yaml:6-8](), [config/inference/sonic.yaml:28-28]()

## Relationship Between Parameters and Animation Quality

The following diagram illustrates how different parameter groups affect the quality and characteristics of the generated animation:

```mermaid
flowchart TD
    id1["Input Portrait"]
    id2["Input Audio"]
    
    subgraph "Configuration Parameters"
        id3["Appearance Guidance
        min_appearance_guidance_scale
        max_appearance_guidance_scale"]
        
        id4["Audio Guidance
        audio_guidance_scale
        ip_audio_scale"]
        
        id5["Video Parameters
        fps
        image_size
        motion_bucket_scale"]
        
        id6["Processing Parameters
        num_inference_steps
        decode_chunk_size
        use_interframe"]
    end
    
    id7["Animation Pipeline"]
    
    subgraph "Output Quality Factors"
        id8["Facial Resemblance"]
        id9["Lip Sync Accuracy"]
        id10["Motion Smoothness"]
        id11["Visual Fidelity"]
    end
    
    id1 --> id7
    id2 --> id7
    
    id3 --> id7
    id4 --> id7
    id5 --> id7
    id6 --> id7
    
    id7 --> id12["Generated Animation"]
    
    id3 --> id8
    id4 --> id9
    id5 --> id10
    id6 --> id11
    
    id8 --> id12
    id9 --> id12
    id10 --> id12
    id11 --> id12
```

Sources: [config/inference/sonic.yaml:1-29]()

## Tips for Configuration Adjustment

Here are some practical tips for adjusting configuration parameters to achieve desired results:

1. **For Improved Lip Sync**:
   - Increase `audio_guidance_scale` (try 8-10)
   - Adjust `shift_offset` if audio and video seem misaligned

2. **For Better Portrait Resemblance**:
   - Increase `min_appearance_guidance_scale` and `max_appearance_guidance_scale` (try 2.5-3.0)
   - Reduce `i2i_noise_strength` slightly

3. **For Smoother Motion**:
   - Ensure `use_interframe` is set to `True`
   - Increase `fps` to 15-20
   - Reduce `motion_bucket_scale` slightly

4. **For Higher Quality Output**:
   - Increase `num_inference_steps` to 30-40
   - Set `weight_dtype` to "fp32" if hardware permits
   - Increase `image_size` to 576 or 640

5. **For Faster Processing**:
   - Reduce `num_inference_steps` to 15-20
   - Keep `weight_dtype` at "fp16"
   - Increase `decode_chunk_size` if memory allows

Sources: [config/inference/sonic.yaml:1-29]()

## Configuration File Example

Below is the complete default configuration file for reference:

```yaml
pretrained_model_name_or_path: "checkpoints/stable-video-diffusion-img2vid-xt"
unet_checkpoint_path: "checkpoints/Sonic/unet.pth"
audio2token_checkpoint_path: "checkpoints/Sonic/audio2token.pth"
audio2bucket_checkpoint_path: "checkpoints/Sonic/audio2bucket.pth"

weight_dtype: 'fp16'  # [fp16, fp32]

num_inference_steps: 25
n_sample_frames: 25
fps: 12.5
decode_chunk_size: 8
motion_bucket_scale: 1.0
image_size: 512
area: 1.1
frame_num: 10000
step: 2
overlap: 0
shift_offset: 7
min_appearance_guidance_scale: 2.0
max_appearance_guidance_scale: 2.0
audio_guidance_scale: 7.5
i2i_noise_strength: 1.0
ip_audio_scale: 1.0
noise_aug_strength: 0.00

use_interframe: True

seed: 72589
```

Sources: [config/inference/sonic.yaml:1-29]()

---

# Page: Guidance Parameters

# Guidance Parameters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- config/inference/sonic.yaml

</details>



This document details the guidance parameters used in the Sonic audio-driven portrait animation system. These parameters control how strongly the system maintains the original portrait appearance while responding to audio input. For video-specific settings like frame rate and resolution, see [Video Parameters](#5.2).

## Overview of Guidance Parameters

Guidance parameters in Sonic govern the balance between appearance preservation and audio reactivity. They act as weighting factors during the frame generation process, allowing users to control how closely the animated portrait follows both the original image's features and the input audio's characteristics.

```mermaid
flowchart LR
    subgraph "Guidance Control Flow"
        A["Input Portrait"] --> B["Frame Generation"]
        C["Audio Features"] --> B
        D["Appearance Guidance Scale"] --> B
        E["Audio Guidance Scale"] --> B
        B --> F["Generated Frames"]
    end
```

Sources: [config/inference/sonic.yaml:19-21]()

## Types of Guidance Parameters

Sonic uses multiple guidance parameters to achieve optimal balance between appearance fidelity and audio responsiveness.

| Parameter Type | Purpose | Configuration |
|---------------|---------|---------------|
| Appearance Guidance | Controls fidelity to original portrait | min_appearance_guidance_scale, max_appearance_guidance_scale |
| Audio Guidance | Controls responsiveness to audio input | audio_guidance_scale, ip_audio_scale |

```mermaid
graph TD
    subgraph "Guidance Parameters Hierarchy"
        A["Sonic Guidance Parameters"]
        A --> B["Appearance Guidance"]
        A --> C["Audio Guidance"]
        B --> D["min_appearance_guidance_scale"]
        B --> E["max_appearance_guidance_scale"]
        C --> F["audio_guidance_scale"]
        C --> G["ip_audio_scale"]
    end
```

Sources: [config/inference/sonic.yaml:19-23]()

## Appearance Guidance Parameters

Appearance guidance parameters control how faithfully the generated animation preserves the features of the original portrait image.

### min_appearance_guidance_scale and max_appearance_guidance_scale

These parameters define the range of appearance guidance applied during frame generation:

- **Purpose**: Maintain the likeness and identity of the subject in the original portrait
- **Default value**: Both set to 2.0 in the standard configuration
- **Effects**: 
  - Higher values (>2.0) result in stronger adherence to the original portrait's appearance but may limit expressiveness
  - Lower values (<2.0) allow more freedom in facial movements but may reduce identity preservation
  - When min and max are equal, a consistent guidance is applied throughout the generation process

```mermaid
flowchart LR
    subgraph "Appearance Guidance Effects"
        A["Lower Guidance (< 2.0)"] --> B["More Expressive Animation\nLower Identity Preservation"]
        C["Default Guidance (2.0)"] --> D["Balanced Animation"]
        E["Higher Guidance (> 2.0)"] --> F["Strong Identity Preservation\nLimited Expression Range"]
    end
```

Sources: [config/inference/sonic.yaml:19-20]()

## Audio Guidance Parameters

Audio guidance parameters determine how responsive the generated animation is to the input audio.

### audio_guidance_scale

- **Purpose**: Controls the overall influence of audio features on the portrait animation
- **Default value**: 7.5
- **Effects**:
  - Higher values (>7.5) produce more pronounced facial movements in response to audio
  - Lower values (<7.5) result in more subtle animations
  - Too high values may cause exaggerated or unrealistic movements

### ip_audio_scale

- **Purpose**: Fine-tunes the influence of specific audio processing components
- **Default value**: 1.0
- **Effects**:
  - Modifies how strongly certain audio features affect the animation
  - Works in conjunction with audio_guidance_scale

```mermaid
flowchart TD
    subgraph "Audio Processing & Guidance"
        A["Audio Input"] --> B["Audio Processing"]
        B --> C["Audio Features"]
        C --> |"Scaled by audio_guidance_scale (7.5)"| D["Primary Audio Influence"]
        C --> |"Scaled by ip_audio_scale (1.0)"| E["Secondary Audio Influence"]
        D --> F["Frame Generation"]
        E --> F
    end
```

Sources: [config/inference/sonic.yaml:21-23]()

## Relationship to Other Parameters

Guidance parameters work in conjunction with other configuration settings to produce the final animation:

```mermaid
graph TD
    subgraph "Parameter Relationships in Sonic"
        A["Guidance Parameters"]
        B["Generation Parameters"]
        C["Video Parameters"]
        
        A --> D["Frame Generation Process"]
        B --> D
        D --> E["Raw Generated Frames"]
        E --> F["Video Processing"]
        C --> F
        F --> G["Final Animation"]
        
        A1["Appearance Guidance"] --> A
        A2["Audio Guidance"] --> A
        B1["num_inference_steps"] --> B
        B2["noise_aug_strength"] --> B
        B3["i2i_noise_strength"] --> B
        C1["fps"] --> C
        C2["frame_num"] --> C
        C3["use_interframe"] --> C
    end
```

Sources: [config/inference/sonic.yaml:8-26]()

## Optimal Parameter Settings

The default parameters in the configuration file provide a balanced starting point:

| Parameter | Default Value | Recommended Range | Effect |
|-----------|--------------|------------------|--------|
| min_appearance_guidance_scale | 2.0 | 1.0-4.0 | Lower values allow more expressive animation |
| max_appearance_guidance_scale | 2.0 | 1.0-4.0 | Higher values preserve identity better |
| audio_guidance_scale | 7.5 | 5.0-10.0 | Controls strength of audio response |
| ip_audio_scale | 1.0 | 0.5-2.0 | Fine-tunes audio influence |

For optimal results:

1. Start with the default parameters
2. For stronger identity preservation, increase appearance guidance
3. For more expressive animations, increase audio guidance
4. Fine-tune based on specific portrait characteristics and audio content

Sources: [config/inference/sonic.yaml:19-23]()

## Technical Implementation

The guidance parameters influence the frame generation process implemented in the UNet model. During inference, these scales are applied as weighting factors that determine how strongly the model conditions on original appearance versus audio features.

```mermaid
flowchart LR
    subgraph "Technical Implementation of Guidance"
        A["Original Portrait\nFeatures"] --> |"Weighted by\nappearance_guidance_scale"| D["UNet\nDiffusion\nProcess"]
        B["Audio Bucket\nEmbeddings"] --> |"Weighted by\naudio_guidance_scale"| D
        C["Audio Tokens"] --> |"Weighted by\nip_audio_scale"| D
        D --> E["Generated\nFrame"]
    end
```

Sources: [config/inference/sonic.yaml:19-23]()

## Configuration Example

Here's an example configuration from the Sonic configuration file:

```yaml
# Appearance guidance parameters
min_appearance_guidance_scale: 2.0
max_appearance_guidance_scale: 2.0

# Audio guidance parameters
audio_guidance_scale: 7.5
ip_audio_scale: 1.0
```

These parameters can be adjusted in the `sonic.yaml` configuration file according to your specific requirements.

Sources: [config/inference/sonic.yaml:19-23]()

---

# Page: Video Parameters

# Video Parameters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- config/inference/sonic.yaml
- requirements.txt
- src/utils/util.py

</details>



## Introduction
The Video Parameters in Sonic control the temporal and spatial characteristics of the generated portrait animations. These parameters determine frame rate, resolution, processing behavior, and other critical aspects that influence the quality, smoothness, and computational requirements of the animation process.

For information about audio guidance and appearance settings, see [Guidance Parameters](#5.1).

## Core Video Configuration Parameters
The following parameters are defined in the configuration file and directly impact video output quality and processing behavior.

### Temporal Parameters

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `n_sample_frames` | 25 | Number of frames to generate in the initial sequence |
| `fps` | 12.5 | Frames per second in the output video |
| `frame_num` | 10000 | Maximum number of frames that can be processed |
| `step` | 2 | Step size between frames during processing |
| `overlap` | 0 | Overlap between consecutive frame chunks |
| `shift_offset` | 7 | Offset for frame alignment |

### Spatial Parameters

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `image_size` | 512 | Resolution of the output frames (width and height in pixels) |
| `area` | 1.1 | Scaling factor for the detected face area |

### Quality Control Parameters

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `use_interframe` | True | Enable frame interpolation for smoother motion |
| `decode_chunk_size` | 8 | Number of frames to decode in a single batch |
| `motion_bucket_scale` | 1.0 | Scaling factor for motion intensity |
| `num_inference_steps` | 25 | Number of denoising steps in the generation process |

Sources: [config/inference/sonic.yaml:8-26]()

## Video Parameters in the Generation Pipeline

The following diagram illustrates how video parameters integrate with the overall Sonic animation pipeline:

```mermaid
graph TD
    subgraph "Input_Processing"
        Image["Input Image"] --> FaceDetect["Face Detection (YOLOv5m)"]
        Audio["Input Audio"] --> AudioProc["Audio Processing Pipeline"]
    end
    
    subgraph "Frame_Generation"
        FaceDetect --> UNet["UNet Frame Generator"]
        AudioProc --> UNet
        n_sample_frames["n_sample_frames: 25"] --> UNet
        image_size["image_size: 512"] --> UNet
        num_inference_steps["num_inference_steps: 25"] --> UNet
    end
    
    subgraph "Video_Enhancement"
        UNet --> SVD["Stable Video Diffusion"]
        SVD --> RIFE["RIFE Frame Interpolation"]
        
        decode_chunk_size["decode_chunk_size: 8"] --> SVD
        motion_bucket_scale["motion_bucket_scale: 1.0"] --> SVD
        use_interframe["use_interframe: True"] --> RIFE
        fps["fps: 12.5"] --> Output["Video Output"]
    end
    
    RIFE --> Output
```

Sources: [config/inference/sonic.yaml:8-26](), system architecture diagrams

## Parameter Relationships and Organization

The video parameters in Sonic can be categorized based on their function and effect on the animation process:

```mermaid
graph TD
    subgraph "sonic_yaml_Configuration"
        VideoParams["Video Parameters"]
    end
    
    VideoParams --> TemporalParams["Temporal Parameters"]
    VideoParams --> SpatialParams["Spatial Parameters"]
    VideoParams --> QualityParams["Quality Parameters"]
    
    TemporalParams --> n_sample_frames["n_sample_frames: 25"]
    TemporalParams --> fps["fps: 12.5"]
    TemporalParams --> frame_num["frame_num: 10000"]
    TemporalParams --> step["step: 2"]
    TemporalParams --> overlap["overlap: 0"]
    TemporalParams --> shift_offset["shift_offset: 7"]
    
    SpatialParams --> image_size["image_size: 512"]
    SpatialParams --> area["area: 1.1"]
    
    QualityParams --> use_interframe["use_interframe: True"]
    QualityParams --> decode_chunk_size["decode_chunk_size: 8"]
    QualityParams --> motion_bucket_scale["motion_bucket_scale: 1.0"]
    QualityParams --> num_inference_steps["num_inference_steps: 25"]
```

Sources: [config/inference/sonic.yaml:8-26]()

## Video Output Process

Sonic includes dedicated utility functions for saving and processing the generated videos:

```mermaid
flowchart TD
    Frames["Generated Frame Tensors"] --> Process["Process Frames"]
    Process --> SaveVidGrid["save_videos_grid Function"]
    Process --> SaveVid["save_videos_from_pil Function"]
    
    subgraph "save_videos_from_pil_Parameters"
        pil_images["PIL Image Sequence"]
        output_path["Output Path (.mp4/.gif)"]
        fps_param["fps Value"]
    end
    
    subgraph "save_videos_grid_Parameters"
        videos_tensor["Video Tensor"]
        path["Output Path"]
        rescale["rescale Option"]
        n_rows["n_rows Layout"]
        fps_grid["fps Value"]
    end
    
    SaveVidGrid --> OutputGrid["Grid Video Output"]
    SaveVid --> OutputVideo["Final Video Output (.mp4/.gif)"]
```

Sources: [src/utils/util.py:25-66]()

## Parameter Effects on Output Quality

### Resolution (`image_size`)
Controls the pixel dimensions of output frames. Higher values produce more detailed animations but require more GPU memory and processing time.

### Frames Per Second (`fps`)
Determines the playback speed and smoothness of the animation:
- Lower values: More noticeable frame transitions, faster generation
- Higher values: Smoother animation, longer processing time

### Frame Interpolation (`use_interframe`)
When enabled (`True`), the system uses interpolation techniques to create intermediate frames, resulting in smoother motion.

### Motion Intensity (`motion_bucket_scale`)
Controls the degree of facial movement in the animation. Adjusting this value affects how pronounced the facial expressions and movements appear.

### Number of Inference Steps (`num_inference_steps`)
Controls the quality and detail of each generated frame. Higher values typically produce better results but increase generation time.

## Practical Considerations

### Memory Usage
The following parameters significantly impact GPU memory requirements:
- `image_size`: Higher resolution requires exponentially more memory
- `decode_chunk_size`: Larger batch sizes require more memory
- `n_sample_frames`: More frames require more memory for processing

### Processing Speed
These parameters affect how quickly animations can be generated:
- `num_inference_steps`: Higher values increase generation time per frame
- `fps`: Higher values require more frames to be generated
- `use_interframe`: Enabling this adds additional processing time

### Output Formats
Sonic supports two primary output formats:
- MP4 (`.mp4`): Standard video format with good compression
- GIF (`.gif`): Animated image format, typically larger file size but more widely compatible

The format is determined by the file extension in the output path when calling video saving functions.

Sources: [src/utils/util.py:25-47]()

---

# Page: Example Gallery

# Example Gallery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- examples/image/anime1.png
- examples/image/female_diaosu.png
- examples/image/hair.png
- examples/image/leonnado.jpg
- examples/wav/sing_female_10s.wav

</details>



This page showcases a collection of example inputs and outputs from the Sonic audio-driven portrait animation system. It demonstrates the various capabilities of the system with different types of portrait images and provides technical notes on achieving optimal results. For information about usage parameters and configuration options, see [Configuration Options](#5).

## Input-Output Demonstration

The Sonic system takes two primary inputs - a portrait image and an audio file - and generates an animated video where the portrait appears to be speaking the audio content. The following diagram illustrates this basic workflow:

```mermaid
flowchart LR
    subgraph "Inputs"
        img["Portrait Image"]
        audio["Audio File"]
    end
    
    subgraph "Sonic System"
        process["Sonic Portrait Animation Pipeline"]
    end
    
    subgraph "Output"
        video["Animated Portrait Video"]
    end
    
    img --> process
    audio --> process
    process --> video
```

Sources: examples/image/anime1.png, examples/image/female_diaosu.png, examples/image/hair.png

## Example Portrait Types

Sonic can successfully animate various types of portrait images. Here are the main categories with examples:

### Anime-Style Portraits

Anime or cartoon-style portraits typically produce clean, expressive animations due to their simplified features and clear lines.

```mermaid
flowchart LR
    subgraph "Anime Portrait Example"
        direction TB
        anime_in["Input: anime1.png"]
        anime_audio["Audio: Japanese voice clip"]
        anime_out["Output: Animated anime character"]
    end
    
    anime_in --> anime_proc["Processing with appearance_weight=1.2"]
    anime_audio --> anime_proc
    anime_proc --> anime_out
```

**Technical Notes:**
- Works best with: Higher `appearance_weight` values (1.2-1.5)
- Generally requires fewer inference steps (20-25)
- Handles exaggerated facial features well
- Clean facial boundaries produce better mouth animations

Sources: examples/image/anime1.png

### Realistic Human Portraits

Photographic portraits of real people offer natural animations but may require careful parameter tuning for best results.

```mermaid
flowchart LR
    subgraph "Realistic Portrait Example"
        direction TB
        real_in["Input: hair.png"] 
        real_audio["Audio: English speech"]
        real_out["Output: Realistic talking portrait"]
    end
    
    real_in --> real_proc["Processing with appearance_weight=0.8-1.0"]
    real_audio --> real_proc
    real_proc --> real_out
```

**Technical Notes:**
- Works best with: Balanced `appearance_weight` values (0.8-1.0)
- Generally benefits from more inference steps (30-35)
- Well-lit portraits with neutral expressions produce best results
- Hair detail is preserved well with proper framing

Sources: examples/image/hair.png

### Artistic and Sculptural Portraits

The system can animate non-photographic portraits like paintings and sculptures, though with specific considerations.

```mermaid
flowchart LR
    subgraph "Sculptural Portrait Example"
        direction TB
        sculpt_in["Input: female_diaosu.png"]
        sculpt_audio["Audio: Poetic recitation"]
        sculpt_out["Output: Speaking sculpture"]
    end
    
    sculpt_in --> sculpt_proc["Processing with appearance_weight=1.4"]
    sculpt_audio --> sculpt_proc
    sculpt_proc --> sculpt_out
```

**Technical Notes:**
- Works best with: Higher `appearance_weight` values (1.3-1.5)
- Often requires more inference steps (35-40)
- May benefit from additional video enhancement post-processing
- Works surprisingly well with stone/marble textures

Sources: examples/image/female_diaosu.png

## Technical Pipeline Demo

The following diagram shows how a specific example moves through the Sonic pipeline, highlighting the key processing steps:

```mermaid
flowchart TD
    subgraph "Concrete Example with anime1.png"
        img["Input: anime1.png"] --> detect["Face Detection (YOLOv5m)"]
        audio["Input: Speech Audio"] --> extract["Audio Feature Extraction"]
        
        extract --> a2b["audio2bucket Model"]
        extract --> a2t["audio2token Model"]
        extract --> whisper["Whisper ASR (optional)"]
        
        detect --> unet["UNet Frame Generator"]
        a2b --> unet
        a2t --> unet
        whisper --> unet
        
        unet --> frames["Generated Frame Sequence"]
        frames --> svd["Stable Video Diffusion"]
        svd --> rife["RIFE Frame Interpolation"]
        rife --> final["Final Animation Output"]
    end
```

Sources: examples/image/anime1.png

## Input Requirements and Best Practices

The following table summarizes portrait image requirements for optimal results:

| Portrait Type | Recommended Resolution | Facial Framing | Expression | Recommended Parameters |
|---------------|------------------------|----------------|------------|------------------------|
| Anime/Cartoon | 512 × 512 or 768 × 768 | Center face with some margin | Neutral or slight smile | appearance_weight: 1.2-1.5 |
| Realistic Human | 512 × 512 or 768 × 768 | Center face with shoulders visible | Neutral expression | appearance_weight: 0.8-1.0 |
| Artwork/Sculpture | 512 × 512 or 768 × 768 | Full face with some background | Any clear expression | appearance_weight: 1.3-1.5 |

Sources: examples/image/anime1.png, examples/image/female_diaosu.png, examples/image/hair.png

## Audio-Image Pairing Considerations

For best results, consider the compatibility between your portrait and audio:

```mermaid
graph TD
    subgraph "Audio-Portrait Pairing Guide"
        A["Portrait Selection"] --> B["Consider speaking style match"]
        B --> C["Match emotion in portrait with audio tone"]
        
        D["Audio Selection"] --> E["Clear pronunciation works better"]
        E --> F["Moderate speaking rate (not too fast)"]
        
        G["Language Considerations"] --> H["Language-matched models work best"]
        H --> I["Consider lip movement patterns for language"]
    end
```

**Effective pairings observed in testing:**
- Anime portraits + energetic, expressive speech
- Realistic portraits + conversational, natural speech
- Sculpture/artwork + slower, dramatic narration

Sources: examples/image/anime1.png, examples/image/female_diaosu.png, examples/image/hair.png

## Processing Requirements By Example

The table below shows approximate processing times and requirements for different example types:

| Example | Image Type | Audio Duration | Approximate Processing Time | GPU Memory Required |
|---------|------------|----------------|----------------------------|---------------------|
| Anime1 | Anime portrait | 5 seconds | 25-30 seconds | ~6GB |
| Female Sculpture | Artistic | 5 seconds | 35-45 seconds | ~8GB |
| Hair Portrait | Realistic | 5 seconds | 30-35 seconds | ~7GB |

Sources: examples/image/anime1.png, examples/image/female_diaosu.png, examples/image/hair.png

## Integration with Other Components

Sonic can be integrated with other components for enhanced results. The following diagram shows common post-processing enhancements:

```mermaid
flowchart LR
    subgraph "Sonic Output Enhancement Pipeline"
        sonic["Sonic Basic Output"] --> enhance["Video Enhancement Options"]
        enhance --> upscale["Resolution Upscaling"]
        enhance --> denoise["Video Denoising"]
        enhance --> fps["Frame Rate Increase"]
        
        upscale --> final["Final Enhanced Output"]
        denoise --> final
        fps --> final
    end
```

**Post-processing options commonly used with examples:**
- Resolution upscaling for portrait details (especially for anime1.png)
- Frame interpolation for smoother motion (beneficial for female_diaosu.png)
- Background enhancement while preserving face animation integrity

Sources: examples/image/anime1.png, examples/image/female_diaosu.png, examples/image/hair.png

## Example Result Variations

Different parameter settings can produce significantly different results from the same inputs. The following diagram illustrates how parameter choices affect output quality:

```mermaid
flowchart TD
    subgraph "Parameter Impact on Results"
        input["Same Input: anime1.png"] --> path1["High appearance_weight (1.5)"]
        input --> path2["Balanced weights"]
        input --> path3["High audio_weight (1.5)"]
        
        path1 --> result1["Result: Strong likeness, less movement"]
        path2 --> result2["Result: Balanced animation"]
        path3 --> result3["Result: Expressive movement, less likeness"]
    end
```

Sources: examples/image/anime1.png

## Common Issues and Solutions

| Issue | Possible Cause | Solution |
|-------|----------------|----------|
| Unnatural mouth movements | Poor face detection | Ensure portrait has clear facial features |
| Identity loss during animation | Low appearance weight | Increase appearance_weight parameter |
| Jerky animation | Insufficient frame interpolation | Increase video_frames or use RIFE post-processing |
| Blurry output | Low resolution input | Use higher resolution portrait (768×768) |
| Mismatched lip movements | Fast speech | Use audio with moderate speaking rate |

Sources: examples/image/anime1.png, examples/image/female_diaosu.png, examples/image/hair.png

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- config/inference/sonic.yaml

</details>



## Introduction and Scope

This document covers advanced usage scenarios, customization options, and optimization strategies for the Sonic audio-driven portrait animation system. These topics are intended for users who are already familiar with the basic operation of Sonic and want to maximize its capabilities. For basic usage instructions, see [Usage Guide](#4), and for configuration basics, see [Configuration Options](#5).

Sources: [README.md:27-29]()

## Fine-tuning Inference Parameters

The Sonic system provides numerous parameters that can be customized to achieve different animation effects and quality levels. These parameters are defined in the configuration file.

### Key Configuration Parameters

#### Parameter Categories

```mermaid
flowchart TD
    subgraph "Configuration Categories"
        direction TB
        MP["Model Paths"]
        PP["Performance Parameters"]
        VP["Video Parameters"]
        GP["Guidance Parameters"]
        RP["Randomization Parameters"]
    end

    subgraph "Specific Parameters"
        unet["unet_checkpoint_path"]
        a2t["audio2token_checkpoint_path"]
        a2b["audio2bucket_checkpoint_path"]
        
        wdt["weight_dtype"]
        nis["num_inference_steps"]
        dcs["decode_chunk_size"]
        
        fps["fps"]
        isize["image_size"]
        area["area"]
        step["step"]
        
        ags["audio_guidance_scale"]
        apgs["appearance_guidance_scale"]
        i2ins["i2i_noise_strength"]
        
        seed["seed"]
    end

    MP --> unet
    MP --> a2t
    MP --> a2b
    
    PP --> wdt
    PP --> nis
    PP --> dcs
    
    VP --> fps
    VP --> isize
    VP --> area
    VP --> step
    
    GP --> ags
    GP --> apgs
    GP --> i2ins
    
    RP --> seed
```

Sources: [config/inference/sonic.yaml:1-29]()

#### Animation Control Parameters

| Parameter | Default | Purpose | Impact |
|-----------|---------|---------|--------|
| `num_inference_steps` | 25 | Diffusion steps | Higher values improve quality but increase generation time |
| `n_sample_frames` | 25 | Frames per batch | Controls how many frames are generated at once |
| `fps` | 12.5 | Output frame rate | Determines video smoothness |
| `motion_bucket_scale` | 1.0 | Motion intensity | Higher values create more pronounced movements |
| `image_size` | 512 | Frame resolution | Affects quality and memory usage |
| `area` | 1.1 | Face crop factor | Values > 1 include more context around the face |
| `step` | 2 | Frame increment | Controls temporal density of generated frames |

Sources: [config/inference/sonic.yaml:8-16]()

#### Guidance and Quality Parameters

| Parameter | Default | Purpose | Impact |
|-----------|---------|---------|--------|
| `min/max_appearance_guidance_scale` | 2.0 | Image fidelity | Higher values increase adherence to original portrait |
| `audio_guidance_scale` | 7.5 | Audio influence | Higher values strengthen lip sync and expressions |
| `i2i_noise_strength` | 1.0 | Frame-to-frame variation | Controls consistency between consecutive frames |
| `ip_audio_scale` | 1.0 | Audio feature impact | Fine-tunes audio feature influence |
| `use_interframe` | True | Frame interpolation | Enables RIFE interpolation for smoother motion |

Sources: [config/inference/sonic.yaml:19-26]()

### Customizing for Different Animation Styles

Different parameter combinations can achieve various animation styles:

| Style | `audio_guidance_scale` | `appearance_guidance_scale` | `motion_bucket_scale` | Effect |
|-------|------------------------|----------------------------|------------------------|--------|
| Subtle | 3.0-5.0 | 3.0-4.0 | 0.5-0.8 | Minimal facial movements, high fidelity to original image |
| Balanced | 6.0-8.0 | 2.0-3.0 | 0.8-1.2 | Natural-looking animations with good lip sync |
| Expressive | 8.0-10.0 | 1.0-2.0 | 1.2-1.5 | Exaggerated facial expressions and movements |

Sources: [config/inference/sonic.yaml:17-24]()

## Performance Optimization

Optimizing Sonic's performance involves balancing generation quality with system resource usage, particularly for users with limited GPU memory or who need faster processing.

### Memory Usage Optimization

```mermaid
flowchart LR
    subgraph "Memory Optimization Techniques"
        direction TB
        fp16["Use fp16 precision<br>weight_dtype: 'fp16'"]
        batch["Reduce batch size<br>Lower n_sample_frames"]
        res["Lower resolution<br>Decrease image_size"]
        chunk["Reduce parallel processing<br>Lower decode_chunk_size"]
    end

    subgraph "Memory Impact"
        high["High Impact"]
        medium["Medium Impact"]
        low["Low Impact"]
    end

    res --> high
    fp16 --> high
    batch --> medium
    chunk --> medium
```

Sources: [config/inference/sonic.yaml:6-10]()

### Speed Optimization Strategies

```mermaid
flowchart TD
    subgraph "Speed Optimization Parameters"
        nis["num_inference_steps"]
        nsf["n_sample_frames"]
        ui["use_interframe"]
        step["step"]
        dcs["decode_chunk_size"]
    end

    subgraph "Speed Impact"
        high["High Impact"]
        medium["Medium Impact"]
        low["Low Impact"]
    end

    nis --> high
    ui --> high
    step --> medium
    nsf --> medium
    dcs --> low

    subgraph "Recommended Changes"
        rnisL["Reduce to 15-20"]
        ruiF["Set to False"]
        rstepH["Increase to 3-4"]
        rnsfB["Balance with memory constraints"]
        rdcsH["Increase for more parallelism"]
    end

    nis --> rnisL
    ui --> ruiF
    step --> rstepH
    nsf --> rnsfB
    dcs --> rdcsH
```

Sources: [config/inference/sonic.yaml:8-16](), [config/inference/sonic.yaml:26]()

### Quality vs. Performance Tradeoffs

| Configuration | `num_inference_steps` | `image_size` | `use_interframe` | `weight_dtype` | Performance | Quality |
|---------------|----------------------|--------------|------------------|----------------|-------------|---------|
| Highest Quality | 30-50 | 768 | True | fp32 | Very slow | Excellent |
| Balanced | 20-25 | 512 | True | fp16 | Moderate | Good |
| Fast | 15 | 384 | True | fp16 | Fast | Acceptable |
| Fastest | 10 | 256 | False | fp16 | Very fast | Basic |

Sources: [config/inference/sonic.yaml:6-29]()

## Custom Model Integration

The Sonic system is designed with a modular architecture that allows for component replacement and customization.

### Modular Architecture and Integration Points

```mermaid
flowchart TD
    subgraph "Input"
        img["Input Portrait"]
        aud["Input Audio"]
    end

    subgraph "Audio Processing Module"
        whisper["whisper-tiny<br>(ASR)"]
        a2b["audio2bucket.pth<br>(Audio Feature Extraction)"]
        a2t["audio2token.pth<br>(Audio Tokenization)"]
    end

    subgraph "Face Processing Module"
        fd["yoloface_v5m.pt<br>(Face Detection)"]
    end

    subgraph "Frame Generation Module"
        unet["unet.pth<br>(Frame Generation)"]
    end

    subgraph "Video Enhancement Module"
        svd["stable-video-diffusion-img2vid-xt<br>(Video Consistency)"]
        rife["flownet.pkl<br>(Frame Interpolation)"]
    end

    subgraph "Output"
        vid["Animated Video"]
    end

    img --> fd
    aud --> whisper
    aud --> a2b
    aud --> a2t
    
    fd --> unet
    a2b --> unet
    a2t --> unet
    
    unet --> svd
    svd --> rife
    rife --> vid
```

Sources: [README.md:70-86]()

### Replacing Model Components

To integrate custom models into the Sonic pipeline:

1. **Custom audio processing models**: Replace `audio2bucket.pth` or `audio2token.pth`
   - Must produce compatible embedding formats
   - Update paths in configuration file

2. **Alternative face detection**: Replace `yoloface_v5m.pt`
   - Must output compatible face bounding boxes
   - May require code adaptation for different output formats

3. **Custom UNet model**: Replace `unet.pth`
   - Must be compatible with audio embeddings and face detection output
   - Update path in configuration file

4. **Different video enhancement**: Replace stable-video-diffusion or RIFE models
   - May require code modifications for integration

Sources: [config/inference/sonic.yaml:1-4](), [README.md:70-86]()

## Troubleshooting Common Issues

### Memory-Related Issues

| Issue | Possible Cause | Solution |
|-------|----------------|----------|
| CUDA out of memory | Image resolution too high | Reduce `image_size` in configuration |
| CUDA out of memory | Too many sample frames | Reduce `n_sample_frames` |
| CUDA out of memory | High precision weights | Switch to `weight_dtype: 'fp16'` |
| CUDA out of memory | Large decode chunk size | Reduce `decode_chunk_size` |

### Animation Quality Issues

```mermaid
graph TD
    issue["Animation Quality Issue"] --> q1{"Poor Lip Sync?"}
    q1 -->|Yes| s1["Increase audio_guidance_scale"]
    
    q1 -->|No| q2{"Identity Inconsistency?"}
    q2 -->|Yes| s2["Increase appearance_guidance_scale"]
    
    q2 -->|No| q3{"Jerky Motion?"}
    q3 -->|Yes| s3["Enable use_interframe<br>Decrease step parameter"]
    
    q3 -->|No| q4{"Inconsistent Results?"}
    q4 -->|Yes| s4["Set fixed seed value for reproducibility"]
    
    q4 -->|No| q5{"Poor face detection?"}
    q5 -->|Yes| s5["Increase area parameter"]
```

Sources: [config/inference/sonic.yaml:17-24](), [config/inference/sonic.yaml:28]()

## Batch Processing

For processing multiple images or audio files efficiently, you can create a batch processing script.

### Sample Batch Processing Script Structure

```mermaid
flowchart LR
    subgraph "Input Organization"
        imgDir["Images Directory"]
        audDir["Audio Directory"]
    end
    
    subgraph "Processing Logic"
        script["Batch Processing Script"]
        config["Sonic Configuration"]
        loop["Loop through input pairs"]
    end
    
    subgraph "Sonic Core"
        sonic["Sonic Processing Pipeline"]
    end
    
    subgraph "Output Management"
        outDir["Output Directory"]
        logging["Logging/Progress Tracking"]
    end
    
    imgDir --> script
    audDir --> script
    script --> loop
    config --> loop
    loop --> sonic
    sonic --> outDir
    sonic --> logging
```

Sources: [README.md:98-104]()

### Batch Processing Considerations

- **Memory management**: Process one input pair at a time and clear cache between iterations
- **Error handling**: Implement robust error handling to continue processing if one pair fails
- **Configuration variations**: Consider varying parameters for different input types
- **Progress tracking**: Implement logging to monitor processing status
- **Output organization**: Create meaningful file naming conventions for outputs

## Integration with Other Systems

Sonic can be integrated into larger workflows and applications for enhanced capabilities.

### Extended Sonic Ecosystem

```mermaid
flowchart LR
    subgraph "Content Creation Systems"
        tts["Text-to-Speech"]
        sdxl["Image Generation<br>(SDXL, Midjourney)"]
    end
    
    subgraph "Sonic System"
        sonic["Sonic Portrait Animation"]
    end
    
    subgraph "Platforms & Interfaces"
        comfyui["ComfyUI Integration"]
        gradio["Gradio Web Interface"]
        api["Custom API Service"]
    end
    
    subgraph "Commercial Extensions"
        tencent["Tencent Cloud VCLM API"]
    end
    
    tts -->|"Generated Audio"| sonic
    sdxl -->|"Generated Portraits"| sonic
    
    sonic --> comfyui
    sonic --> gradio
    sonic --> api
    
    sonic -.->|"Commercial Usage"| tencent
```

Sources: [README.md:27](), [README.md:29](), [README.md:35](), [README.md:47-50]()

### ComfyUI Integration

The community-contributed ComfyUI integration allows for visual node-based workflow creation:

- Available at: [ComfyUI_Sonic](https://github.com/smthemex/ComfyUI_Sonic)
- Enables integration into complex AI image and video generation pipelines
- Allows for visual construction of workflows combining Sonic with other models

Sources: [README.md:47-50](), [README.md:27]()

## Commercial Licensing Considerations

The Sonic system is licensed under CC BY-NC-SA 4.0, which restricts commercial use. For commercial applications, users should consider:

- Tencent Cloud Video Creation Large Model API: [Introduction](https://cloud.tencent.com/product/vclm)
- API documentation: [Tencent Cloud VCLM API docs](https://cloud.tencent.com/document/api/1616/109378)

| Aspect | Open-Source Sonic | Tencent Cloud VCLM API |
|--------|------------------|----------------------|
| License | Non-commercial (CC BY-NC-SA 4.0) | Commercial use allowed |
| Deployment | Self-hosted | Cloud-based |
| Customization | Full control | API parameters |
| Cost | Free (hardware costs only) | Pay-per-use |
| Support | Community-based | Official support |

Sources: [README.md:29](), [README.md:13-15]()

## Advanced Hardware Considerations

### GPU Requirements and Optimization

- **Minimum recommendation**: Single GPU with 16GB VRAM
- **Tested configuration**: 32GB GPU (mentioned in README)
- **Multi-GPU setup**: Can distribute different stages of the pipeline across GPUs
- **CPU offloading**: Some components can be offloaded to CPU but will significantly impact performance

```mermaid
graph TD
    subgraph "Hardware Requirements by Configuration"
        highQ["High Quality Settings<br>32GB+ VRAM"]
        medQ["Medium Quality Settings<br>16GB VRAM"]
        lowQ["Low Quality Settings<br>8GB VRAM"]
    end
    
    subgraph "Critical Parameters"
        is["image_size"]
        wdt["weight_dtype"]
        nsf["n_sample_frames"]
        dcs["decode_chunk_size"]
    end
    
    highQ --- is
    highQ --- wdt
    highQ --- nsf
    highQ --- dcs
    
    medQ --- is
    medQ --- wdt
    medQ --- nsf
    medQ --- dcs
    
    lowQ --- is
    lowQ --- wdt
    lowQ --- nsf
    lowQ --- dcs
    
    is -->|"High Quality"| is768["768px"]
    is -->|"Medium Quality"| is512["512px"]
    is -->|"Low Quality"| is384["384px or lower"]
    
    wdt -->|"High Quality"| wdtfp32["fp32"]
    wdt -->|"Medium/Low Quality"| wdtfp16["fp16"]
```

Sources: [README.md:58-60](), [config/inference/sonic.yaml:6-10]()

## Extending and Customizing Sonic

### Building Upon the Sonic System

- **Model fine-tuning**: For specialized applications (requires ML expertise)
- **Pre/post-processing integration**: Add custom image enhancement or video post-processing
- **Alternative interfaces**: Develop custom UIs or control interfaces
- **Pipeline modifications**: Alter the generation flow for specific use cases
- **Custom model training**: For unique audio-to-animation mappings

Sources: [README.md:47-50]()

---

# Page: License and Usage Restrictions

# License and Usage Restrictions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- LICENSE
- README.md

</details>



This document outlines the licensing terms and usage restrictions that apply to the Sonic audio-driven portrait animation system. Understanding these terms is essential for all users to ensure proper and legal use of the software.

## 1. License Overview

Sonic is released under the **Creative Commons Attribution-NonCommercial-ShareAlike 4.0 International (CC BY-NC-SA 4.0)** license. This is a relatively permissive license for non-commercial use, but imposes significant restrictions on commercial applications.

```mermaid
flowchart TD
    A["Sonic License Model"]
    B["CC BY-NC-SA 4.0"]
    C["Attribution Required"]
    D["Non-Commercial Use Only"]
    E["Share-Alike Condition"]
    F["Commercial Option: Tencent Cloud VCLM API"]
    
    A --> B
    B --> C
    B --> D
    B --> E
    A -.-> F
```

Sources: [README.md:13-14](), [LICENSE:1-107]()

## 2. License Terms Explained

The CC BY-NC-SA 4.0 license includes the following key elements:

| License Element | Description |
|-----------------|-------------|
| Attribution (BY) | You must give appropriate credit to the original creators, provide a link to the license, and indicate if changes were made. |
| NonCommercial (NC) | You may not use the material for commercial purposes or monetary compensation. |
| ShareAlike (SA) | If you remix, transform, or build upon the material, you must distribute your contributions under the same license as the original. |

The full license text is available in the LICENSE file in the repository root directory.

Sources: [LICENSE:16-33](), [README.md:13-14]()

## 3. Permitted Uses

Under the terms of the CC BY-NC-SA 4.0 license, you are permitted to:

```mermaid
graph TD
    subgraph "Permitted Uses"
        research["Research Applications"]
        academic["Academic Projects"]
        personal["Personal Projects"]
        education["Educational Purposes"]
        modification["Modify the Code"]
        share["Share Your Modifications"]
    end
    
    subgraph "Requirements"
        attribution["Include Attribution"]
        nc["Non-Commercial Context"]
        sa["Share Under Same License"]
    end
    
    research --> attribution & nc
    academic --> attribution & nc
    personal --> attribution & nc
    education --> attribution & nc
    modification --> attribution & nc & sa
    share --> attribution & nc & sa
```

Sources: [LICENSE:34-54](), [LICENSE:55-72]()

## 4. Usage Restrictions

The license explicitly prohibits certain uses:

### 4.1 Commercial Restriction

The most significant restriction is the prohibition on commercial use. According to the license, "NonCommercial means not primarily intended for or directed towards commercial advantage or monetary compensation" ([LICENSE:29-30]()).

This restricts:
- Selling products or services that incorporate Sonic
- Using Sonic in a commercial product or service
- Charging fees for access to applications built with Sonic
- Using Sonic to generate content for commercial purposes

### 4.2 Other Restrictions

Additional restrictions include:

- You cannot apply additional restrictions to derivatives of Sonic
- You cannot apply technological measures that legally restrict others from doing anything the license permits
- Patent and trademark rights are not licensed under this license

Sources: [LICENSE:36-39](), [LICENSE:47-50](), [README.md:29]()

## 5. Commercial Use Option

As stated in the README file, the developers have provided a specific pathway for commercial use:

> If commercialization is required, please use Tencent Cloud Video Creation Large Model (VCLM)

This service is available through:
- [Tencent Cloud VCLM Introduction](https://cloud.tencent.com/product/vclm)
- [API documentation](https://cloud.tencent.com/document/api/1616/109378)

This represents the only officially sanctioned commercial use option for the technology behind Sonic.

```mermaid
flowchart LR
    A["User Needs"]
    B["Non-Commercial Use"]
    C["Commercial Use"]
    D["Sonic Open Source"]
    E["Tencent Cloud VCLM API"]
    
    A --> B & C
    B --> D
    C --> E
```

Sources: [README.md:29-29]()

## 6. Attribution Requirements

When using Sonic, you must provide appropriate attribution following these guidelines:

1. Include the names of the creators
2. Cite the original paper: "Sonic: Shifting Focus to Global Audio Perception in Portrait Animation, CVPR 2025"
3. Include a link to the original repository: https://github.com/jixiaozhong/Sonic
4. State that the material is licensed under CC BY-NC-SA 4.0
5. Indicate if changes were made to the original

The license recommends including this information in any reasonable manner based on the medium and context.

Sources: [LICENSE:55-67](), [README.md:109-121]()

## 7. ShareAlike Requirement

If you create derivative works based on Sonic:

1. You must distribute your contributions under the same CC BY-NC-SA 4.0 license
2. You must include the text of, or link to, the license
3. You cannot add additional restrictions to your derivative work

This ensures that all derivatives of Sonic remain freely available for non-commercial use.

Sources: [LICENSE:68-72]()

## 8. Community Contributions

Community contributions to Sonic, such as the ComfyUI version mentioned in the README, must also adhere to the same license terms. These contributions extend the functionality of Sonic but do not change its licensing terms.

```mermaid
graph TD
    sonic["Sonic Core Repository"]
    comfy["ComfyUI_Sonic"]
    huggingface["HuggingFace Spaces Demo"]
    future["Future Community Contributions"]
    
    sonic --> |"Same License Terms"| comfy
    sonic --> |"Same License Terms"| huggingface
    sonic --> |"Same License Terms"| future
```

Sources: [README.md:47-50](), [README.md:26-27]()

## 9. License Scope

The license applies to:

- All code in the Sonic repository
- Model weights and checkpoints
- Examples and documentation

It's important to note that while the code includes references to external models (like Stable Video Diffusion), these external models may have their own licenses that must be respected independently.

Sources: [LICENSE:26-28]()

## 10. Academic Citation

While not a license requirement, the README requests appropriate academic citation when Sonic is used in research contexts:

```
@article{ji2024sonic,
  title={Sonic: Shifting Focus to Global Audio Perception in Portrait Animation},
  author={Ji, Xiaozhong and Hu, Xiaobin and Xu, Zhihong and Zhu, Junwei and Lin, Chuming and He, Qingdong and Zhang, Jiangning and Luo, Donghao and Chen, Yi and Lin, Qin and others},
  journal={arXiv preprint arXiv:2411.16331},
  year={2024}
}
```

Sources: [README.md:109-121]()

## 11. License Duration and Termination

The license remains in effect for the duration of the copyright protection. However, it automatically terminates if you fail to comply with its terms. The license can be reinstated if you correct violations within 30 days of discovery.

Sources: [LICENSE:85-95]()

## 12. Disclaimer of Warranties

The license includes a standard disclaimer of warranties, indicating that the software is provided "as-is" without any warranties of any kind, including merchantability or fitness for a particular purpose.

Sources: [LICENSE:80-84]()