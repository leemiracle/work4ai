<!-- source: DeepWiki mcp.deepwiki.com · repo jixiaozhong/Sonic · page 2 System Architecture · fetched 2026-11-12 -->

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

