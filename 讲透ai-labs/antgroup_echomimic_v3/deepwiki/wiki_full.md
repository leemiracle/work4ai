# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [asset/echomimicv3.jpg](asset/echomimicv3.jpg)
- [asset/wechat_group.png](asset/wechat_group.png)

</details>



## Purpose and Scope

This document provides an introduction to EchoMimicV3, a 1.3 billion parameter multi-modal human animation generation system. It covers the system's core capabilities, high-level architecture, and key components. For detailed installation and setup instructions, see [Getting Started](#2). For technical implementation details, see [System Architecture](#3). For usage examples and configuration, see [Inference and Usage](#4).

## What is EchoMimicV3

EchoMimicV3 is a unified multi-modal and multi-task human animation system that generates realistic human animations from multiple input types. It represents the third generation in the EchoMimic series, following EchoMimicV1 (portrait animations with landmark conditioning) and EchoMimicV2 (semi-body animation with simplified pipeline).

The system processes four primary input modalities:
- **Text prompts** describing the desired animation
- **Audio files** providing speech or voice data for lip synchronization
- **Reference images** serving as the base portrait for animation
- **Face masks** defining facial regions and coordinates

EchoMimicV3 generates synchronized video output where the reference person appears to speak the provided audio while following the text prompt description.

**Sources:** [README.md:1-149]()

## System Capabilities

EchoMimicV3 supports multiple animation types and configurations:

| Feature | Description | Configuration |
|---------|-------------|---------------|
| **Talking Head** | Portrait-focused animations | 5 sampling steps |
| **Talking Body** | Semi-body animations | 15-25 sampling steps |
| **Long Video Generation** | Extended sequences >138 frames | Long Video CFG enabled |
| **Multi-language Support** | English and Chinese speech | Wav2Vec2 audio encoder |
| **GPU Optimization** | Memory-efficient inference | TeaCache threshold 0-0.1 |

The system provides fine-grained control through configuration parameters:
- **Audio CFG (2-3)**: Controls lip synchronization quality
- **Text CFG (4-6)**: Controls prompt adherence
- **Sampling Steps**: Adjusts generation quality vs speed tradeoff

**Sources:** [README.md:114-118]()

## High-Level System Architecture

```mermaid
graph TB
    subgraph "Input Processing"
        TXT["Text Prompts"]
        AUD["Audio WAV Files"]
        IMG["Reference Images"]
        MSK["Face Masks"]
    end
    
    subgraph "EchoMimicV3 Core System"
        subgraph "Feature Encoders"
            T5["WanT5EncoderModel"]
            W2V["Wav2Vec2Model"]
            CLIP["CLIPModel"]
        end
        
        subgraph "Generation Pipeline"
            PIPELINE["WanFunInpaintAudioPipeline"]
            TRANS["WanTransformer3D"]
            VAE["AutoencoderKLWan"]
        end
        
        subgraph "Inference Engine"
            INFER["infer.py"]
            SCHED["Flow Schedulers"]
        end
    end
    
    subgraph "Foundation Models"
        WAN["Wan2.1-Fun-1.3B-InP"]
        W2VBASE["wav2vec2-base-960h"]
    end
    
    subgraph "Output Generation"
        OUT["Human Animation Videos"]
    end
    
    TXT --> T5
    AUD --> W2V
    IMG --> CLIP
    MSK --> PIPELINE
    
    T5 --> PIPELINE
    W2V --> PIPELINE
    CLIP --> PIPELINE
    
    PIPELINE --> TRANS
    TRANS --> VAE
    VAE --> OUT
    
    INFER --> PIPELINE
    SCHED --> TRANS
    
    WAN --> TRANS
    W2VBASE --> W2V
```

**Sources:** [README.md:96-108]()

## Core Model Components

The system integrates multiple specialized neural network components, each serving a specific role in the multi-modal processing pipeline:

```mermaid
graph LR
    subgraph "Multi-Modal Encoders"
        TXT_IN["Text Input"] --> T5_ENC["WanT5EncoderModel<br/>Text Feature Extraction"]
        AUD_IN["Audio Input"] --> W2V_ENC["Wav2Vec2Model<br/>Speech Feature Extraction"]
        IMG_IN["Image Input"] --> CLIP_ENC["CLIPModel<br/>Visual Feature Extraction"]
    end
    
    subgraph "Unified Processing Core"
        T5_ENC --> TRANSFORMER["WanTransformer3D<br/>1.3B Parameter<br/>Audio-Mask Diffusion Model"]
        W2V_ENC --> TRANSFORMER
        CLIP_ENC --> TRANSFORMER
        MASK_IN["Face Masks"] --> TRANSFORMER
    end
    
    subgraph "Generation Backend"
        TRANSFORMER --> VAE_DEC["AutoencoderKLWan<br/>Video VAE Decoder"]
        VAE_DEC --> VIDEO_OUT["Generated Animation Frames"]
    end
    
    subgraph "Foundation Layer"
        BASE_MODEL["Wan2.1-Fun-1.3B-InP<br/>Base Foundation Model"] --> TRANSFORMER
    end
```

The `WanTransformer3D` serves as the central processing unit, integrating features from all modalities and generating temporally coherent animations. The `AutoencoderKLWan` VAE handles the final video frame synthesis, converting latent representations to pixel-space video frames.

**Sources:** [README.md:96-108]()

## Model Organization Structure

The system requires specific model organization as defined in the model preparation section:

```mermaid
graph TD
    subgraph "Model Directory Structure"
        ROOT["./models/"]
        
        subgraph "Foundation Models"
            WAN_DIR["Wan2.1-Fun-1.3B-InP/"]
            W2V_DIR["wav2vec2-base-960h/"]
        end
        
        subgraph "EchoMimicV3 Weights"
            TRANS_DIR["transformer/"]
            WEIGHTS["diffusion_pytorch_model.safetensors"]
        end
    end
    
    ROOT --> WAN_DIR
    ROOT --> W2V_DIR
    ROOT --> TRANS_DIR
    TRANS_DIR --> WEIGHTS
    
    subgraph "Hugging Face Sources"
        HF_WAN["🤗 alibaba-pai/Wan2.1-Fun-1.3B-InP"]
        HF_W2V["🤗 facebook/wav2vec2-base-960h"]
        HF_ECHO["🤗 BadToBest/EchoMimicV3"]
    end
    
    HF_WAN -.-> WAN_DIR
    HF_W2V -.-> W2V_DIR
    HF_ECHO -.-> WEIGHTS
```

The main inference entry point is implemented in `infer.py`, which orchestrates the entire pipeline from input processing through final video generation.

**Sources:** [README.md:100-108](), [README.md:111-112]()

## Evolution from Previous Versions

EchoMimicV3 represents a significant architectural advancement over previous iterations:

| Version | Focus | Key Features |
|---------|-------|--------------|
| **EchoMimicV1** | Portrait animations | Editable landmark conditioning |
| **EchoMimicV2** | Semi-body animation | Simplified pipeline, faster inference |
| **EchoMimicV3** | Multi-modal unification | 1.3B parameters, unified multi-task system |

The V3 architecture consolidates multiple specialized models into a single 1.3 billion parameter system, enabling more coherent multi-modal processing and improved generation quality across different animation types.

**Sources:** [README.md:42-45]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [requirements.txt](requirements.txt)

</details>



This document covers the initial setup and installation process for EchoMimicV3, a 1.3B parameter multi-modal human animation generation system. It provides step-by-step instructions for environment preparation, model downloads, and running your first inference.

For detailed system architecture information, see [System Architecture](#3). For comprehensive usage and parameter tuning, see [Inference and Usage](#4). For distributed training setup, see [Distributed Training](#5).

## System Requirements

EchoMimicV3 requires specific hardware and software configurations for optimal performance. The system has been tested across multiple environments to ensure compatibility.

### Hardware Requirements

| Component | Specification | Notes |
|-----------|---------------|--------|
| **GPU** | A100 (80GB) / RTX4090D (24GB) / V100 (16GB) | Minimum 16GB VRAM recommended |
| **CUDA** | Version ≥ 12.1 | Required for PyTorch GPU acceleration |
| **RAM** | 32GB+ | For loading 1.3B parameter models |
| **Storage** | 50GB+ free space | For models, datasets, and output videos |

### Software Environment

| Component | Version | Purpose |
|-----------|---------|---------|
| **Operating System** | CentOS 7.2 / Ubuntu 22.04 | Tested distributions |
| **Python** | 3.10 / 3.11 | Core runtime environment |
| **Conda** | Latest | Environment management |

Sources: [README.md:77-79]()

## Installation Workflow

The installation process involves creating an isolated environment, installing dependencies, and preparing the model weights. This workflow ensures reproducible deployments across different systems.

### Installation Process Flow

```mermaid
graph TD
    START["Start Installation"]
    ENV["conda create -n echomimic_v3 python=3.10"]
    ACTIVATE["conda activate echomimic_v3"]
    DEPS["pip install -r requirements.txt"]
    MODELS["Download Model Weights"]
    VERIFY["python infer.py"]
    END["Ready for Inference"]
    
    START --> ENV
    ENV --> ACTIVATE
    ACTIVATE --> DEPS
    DEPS --> MODELS
    MODELS --> VERIFY
    VERIFY --> END
    
    ENV -.-> ERR1["Environment Creation Failed"]
    DEPS -.-> ERR2["Dependency Installation Failed"]
    MODELS -.-> ERR3["Model Download Failed"]
    VERIFY -.-> ERR4["Inference Test Failed"]
```

### Step-by-Step Installation

**1. Create Conda Environment**

```bash
conda create -n echomimic_v3 python=3.10
conda activate echomimic_v3
```

**2. Install Dependencies**

The `requirements.txt` file contains all necessary Python packages with specific version constraints:

```bash
pip install -r requirements.txt
```

### Key Dependencies

The system relies on several critical libraries for different functionalities:

| Category | Packages | Purpose |
|----------|----------|---------|
| **Deep Learning** | `torch>=2.1.2`, `diffusers>=0.30.1`, `transformers>=4.46.2` | Core ML framework and model components |
| **Computer Vision** | `opencv-python`, `Pillow`, `scikit-image`, `decord` | Image and video processing |
| **Audio Processing** | `librosa`, `SentencePiece` | Audio feature extraction |
| **Web Interface** | `gradio>=3.41.2` | Interactive demo interface |
| **Optimization** | `accelerate>=0.25.0`, `einops`, `tomesd` | Performance acceleration |

Sources: [README.md:82-91](), [requirements.txt:1-31]()

## Model Preparation

EchoMimicV3 requires three separate model components that must be downloaded from Hugging Face and organized in a specific directory structure.

### Model Architecture and File Organization

```mermaid
graph TD
    subgraph MODELS["./models/ Directory"]
        subgraph WAN["Wan2.1-Fun-1.3B-InP/"]
            WAN_CONFIG["config.json"]
            WAN_WEIGHTS["diffusion_pytorch_model.safetensors"]
            WAN_OTHER["tokenizer files, scheduler configs"]
        end
        
        subgraph WAV2VEC["wav2vec2-base-960h/"]
            W2V_CONFIG["config.json"]
            W2V_WEIGHTS["pytorch_model.bin"]
            W2V_TOKENIZER["tokenizer files"]
        end
        
        subgraph TRANSFORMER["transformer/"]
            TRANS_WEIGHTS["diffusion_pytorch_model.safetensors"]
        end
    end
    
    subgraph HF["Hugging Face Downloads"]
        HF_WAN["alibaba-pai/Wan2.1-Fun-1.3B-InP"]
        HF_WAV["facebook/wav2vec2-base-960h"] 
        HF_ECHO["BadToBest/EchoMimicV3"]
    end
    
    HF_WAN --> WAN
    HF_WAV --> WAV2VEC
    HF_ECHO --> TRANS_WEIGHTS
```

### Required Model Downloads

| Model Component | Repository | Local Path | Purpose |
|-----------------|------------|------------|---------|
| **Wan2.1-Fun-1.3B-InP** | [alibaba-pai/Wan2.1-Fun-1.3B-InP](https://huggingface.co/alibaba-pai/Wan2.1-Fun-1.3B-InP) | `./models/Wan2.1-Fun-1.3B-InP/` | Base diffusion model (1.3B parameters) |
| **wav2vec2-base** | [facebook/wav2vec2-base-960h](https://huggingface.co/facebook/wav2vec2-base-960h) | `./models/wav2vec2-base-960h/` | Audio feature encoder |
| **EchoMimicV3-preview** | [BadToBest/EchoMimicV3](https://huggingface.co/BadToBest/EchoMimicV3) | `./models/transformer/` | Fine-tuned transformer weights |

### Directory Structure Verification

After downloading, verify your model directory matches this structure:

```
./models/
├── Wan2.1-Fun-1.3B-InP/
│   ├── config.json
│   ├── diffusion_pytorch_model.safetensors
│   └── [additional model files]
├── wav2vec2-base-960h/
│   ├── config.json
│   ├── pytorch_model.bin
│   └── [additional model files]
└── transformer/
    └── diffusion_pytorch_model.safetensors
```

Sources: [README.md:94-108]()

## Quick Inference Execution

Once the environment and models are prepared, you can run inference using the main entry point script. The system provides multiple configuration options for different use cases.

### Inference Execution Flow

```mermaid
graph LR
    subgraph INPUT["Input Sources"]
        AUDIO_FILE["audio.wav"]
        REF_IMAGE["reference.jpg"]
        PROMPT["text prompt"]
        MASK_DATA["face_mask.npy"]
    end
    
    subgraph SCRIPT["infer.py"]
        LOAD_MODELS["Load Models"]
        PROCESS_INPUTS["Process Inputs"]
        GENERATE["Generate Animation"]
        SAVE_OUTPUT["Save Video"]
    end
    
    subgraph MODELS["Model Components"]
        WAN_MODEL["WanTransformer3D"]
        WAV2VEC["Wav2Vec2Model"]
        VAE["AutoencoderKLWan"]
        CLIP["CLIPModel"]
    end
    
    subgraph OUTPUT["Generated Output"]
        VIDEO_FILE["output_video.mp4"]
    end
    
    INPUT --> SCRIPT
    SCRIPT --> MODELS
    MODELS --> OUTPUT
    
    LOAD_MODELS --> WAN_MODEL
    LOAD_MODELS --> WAV2VEC
    LOAD_MODELS --> VAE
    LOAD_MODELS --> CLIP
```

### Basic Inference Command

```bash
python infer.py
```

This command runs inference with default parameters using the demo datasets provided in the repository.

### Key Configuration Parameters

The inference script accepts several important parameters that control generation quality and performance:

| Parameter | Optimal Range | Effect | Usage |
|-----------|---------------|--------|--------|
| **Audio CFG** | 2-3 | Controls lip synchronization vs visual quality | Higher = better sync, lower = better visuals |
| **Text CFG** | 4-6 | Controls prompt following vs visual quality | Higher = better prompt adherence |
| **TeaCache Threshold** | 0-0.1 | Performance optimization | Caches computations for speed |
| **Sampling Steps** | 5 (head) / 15-25 (body) | Quality vs speed tradeoff | More steps = higher quality |
| **Long Video CFG** | Special mode | For videos >138 frames | Extended generation capability |

Sources: [README.md:110-119]()

## Verification and Next Steps

### Testing Installation

After installation, verify everything works correctly by running the default inference:

```bash
python infer.py
```

This should complete without errors and generate a test video using the provided demo data.

### Troubleshooting Common Issues

| Issue | Likely Cause | Solution |
|-------|--------------|----------|
| CUDA out of memory | Insufficient GPU VRAM | Use smaller batch size or lower resolution |
| Model loading failed | Incorrect directory structure | Verify model paths match expected structure |
| Import errors | Missing dependencies | Reinstall requirements.txt |
| Slow inference | Not using GPU acceleration | Check CUDA installation and GPU availability |

### What's Next

Once you have EchoMimicV3 running, explore these areas:

- **[Demo Datasets](#4.2)** - Learn about the provided sample data and how to use your own inputs
- **[Configuration Options](#4.1)** - Deep dive into parameter tuning for optimal results  
- **[System Architecture](#3)** - Understand the technical components and model pipeline
- **[Distributed Training](#5)** - Scale up for multi-GPU processing and optimization

Sources: [README.md:75-119]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [asset/algo_framework.jpg](asset/algo_framework.jpg)
- [infer.py](infer.py)

</details>



This document provides a comprehensive technical overview of EchoMimicV3's system architecture, covering the core model components, pipeline structure, and distributed computing infrastructure. It explains how the 1.3B parameter multi-modal system integrates various neural network models to generate human animations from text, audio, and image inputs.

For information about using the system for inference, see [Inference and Usage](#4). For details about individual model components, see [Models and Encoders](#3.2). For distributed training setup, see [Distributed Training](#5).

## High-Level System Architecture

The EchoMimicV3 system follows a multi-stage pipeline architecture that processes different input modalities through specialized encoders before feeding into a unified transformer model for generation.

```mermaid
graph TB
    subgraph "Input Processing Layer"
        AudioInput["Audio WAV Files"]
        TextInput["Text Prompts"]  
        ImageInput["Reference Images"]
        MaskInput["Face Mask Coordinates"]
    end
    
    subgraph "Feature Extraction Models"
        Wav2Vec["Wav2Vec2Model<br/>Audio Features"]
        T5Encoder["WanT5EncoderModel<br/>Text Features"]
        CLIPEncoder["CLIPModel<br/>Image Features"] 
        MaskProcessor["get_mask_coord()<br/>Face Detection"]
    end
    
    subgraph "Core Generation Pipeline"
        Pipeline["WanFunInpaintAudioPipeline"]
        Transformer["WanTransformerAudioMask3DModel<br/>Main Generation Model"]
        VAE["AutoencoderKLWan<br/>Video VAE"]
        Scheduler["FlowDPMSolverMultistepScheduler<br/>Sampling Strategy"]
    end
    
    subgraph "Optimization Layer"
        TeaCache["TeaCache<br/>Performance Optimization"]
        FSDP["FSDP Sharding<br/>Memory Management"]
        MultiGPU["Multi-GPU Support<br/>Distributed Inference"]
    end
    
    subgraph "Output Generation"
        VideoFrames["Generated Video Frames"]
        AudioSync["Audio Synchronization"]
        FinalVideo["MP4 Output"]
    end
    
    AudioInput --> Wav2Vec
    TextInput --> T5Encoder
    ImageInput --> CLIPEncoder
    MaskInput --> MaskProcessor
    
    Wav2Vec --> Pipeline
    T5Encoder --> Pipeline
    CLIPEncoder --> Pipeline
    MaskProcessor --> Pipeline
    
    Pipeline --> Transformer
    Transformer --> VAE
    Scheduler --> Transformer
    
    TeaCache --> Transformer
    FSDP --> Transformer
    MultiGPU --> Pipeline
    
    VAE --> VideoFrames
    VideoFrames --> AudioSync
    AudioSync --> FinalVideo
```

**Sources:** [infer.py:1-388](), [README.md:1-149]()

## Core Model Components

The system integrates five main neural network models, each responsible for processing a specific input modality or generation task.

```mermaid
graph TD
    subgraph "Foundation Models"
        BaseModel["Wan2.1-Fun-1.3B-InP<br/>🤗 HuggingFace Base"]
        W2VBase["wav2vec2-base-960h<br/>🤗 Facebook Audio Model"]
    end
    
    subgraph "Specialized Encoders"
        AudioEnc["Wav2Vec2Model<br/>extract_audio_features()"]
        TextEnc["WanT5EncoderModel<br/>text_encoder"]
        ImageEnc["CLIPModel<br/>clip_image_encoder"]
    end
    
    subgraph "Generation Components" 
        MainTransformer["WanTransformerAudioMask3DModel<br/>transformer<br/>1.3B Parameters"]
        VideoVAE["AutoencoderKLWan<br/>vae<br/>Video Encoding/Decoding"]
    end
    
    subgraph "Pipeline Integration"
        MainPipeline["WanFunInpaintAudioPipeline<br/>pipeline<br/>Orchestrates All Models"]
    end
    
    BaseModel --> MainTransformer
    W2VBase --> AudioEnc
    
    AudioEnc --> MainPipeline
    TextEnc --> MainPipeline
    ImageEnc --> MainPipeline
    MainTransformer --> MainPipeline
    VideoVAE --> MainPipeline
```

### Model Loading and Configuration

| Component | File Path | Configuration Source | Purpose |
|-----------|-----------|---------------------|---------|
| `WanTransformerAudioMask3DModel` | [infer.py:166-179]() | `cfg['transformer_additional_kwargs']` | Main generation model |
| `AutoencoderKLWan` | [infer.py:181-184]() | `cfg['vae_kwargs']` | Video VAE encoder/decoder |
| `WanT5EncoderModel` | [infer.py:190-194]() | `cfg['text_encoder_kwargs']` | Text feature extraction |
| `CLIPModel` | [infer.py:196-198]() | `cfg['image_encoder_kwargs']` | Image feature extraction |
| `Wav2Vec2Model` | [infer.py:103-108]() | Direct HuggingFace loading | Audio feature extraction |

**Sources:** [infer.py:166-198](), [config/config.yaml]()

## Pipeline Architecture

The `WanFunInpaintAudioPipeline` serves as the central orchestrator that coordinates all model components during inference.

```mermaid
graph LR
    subgraph "Input Preparation"
        AudioFeats["audio_embeds<br/>Wav2Vec Features"]
        TextTokens["prompt<br/>Tokenized Text"]
        RefImage["clip_image<br/>CLIP Features"]
        IPMask["ip_mask<br/>Face Region Mask"]
        InputVideo["input_video<br/>Reference Latents"]
    end
    
    subgraph "Pipeline Processing"
        PipelineCall["pipeline()<br/>Main Generation Call"]
        CFGProcessing["Classifier-Free Guidance<br/>guidance_scale<br/>audio_guidance_scale"]
        Sampling["num_inference_steps<br/>Iterative Denoising"]
    end
    
    subgraph "Generation Parameters"
        AudioCFG["audio_guidance_scale: 2.0-3.0<br/>Lip Sync Quality"]
        TextCFG["guidance_scale: 4.0-6.0<br/>Prompt Following"]
        DynamicCFG["use_dynamic_cfg<br/>Adaptive Guidance"]
        NegPrompt["negative_prompt<br/>Quality Control"]
    end
    
    AudioFeats --> PipelineCall
    TextTokens --> PipelineCall
    RefImage --> PipelineCall
    IPMask --> PipelineCall
    InputVideo --> PipelineCall
    
    AudioCFG --> CFGProcessing
    TextCFG --> CFGProcessing
    DynamicCFG --> CFGProcessing
    NegPrompt --> CFGProcessing
    
    PipelineCall --> CFGProcessing
    CFGProcessing --> Sampling
    Sampling --> VideoOutput["Generated Video Tensor"]
```

### Pipeline Parameters

The pipeline accepts numerous configuration parameters that control the generation process:

| Parameter Category | Key Parameters | Code Location | Effect |
|-------------------|----------------|---------------|---------|
| Guidance Scales | `guidance_scale`, `audio_guidance_scale` | [infer.py:334-335]() | Controls prompt following vs quality |
| Dynamic Control | `use_dynamic_cfg`, `use_dynamic_acfg` | [infer.py:332-333]() | Adaptive guidance scaling |
| Sampling | `num_inference_steps`, `shift` | [infer.py:336,341]() | Generation quality vs speed |
| Video Processing | `num_frames`, `height`, `width` | [infer.py:321,327-328]() | Output video dimensions |

**Sources:** [infer.py:319-342](), [src/pipeline_wan_fun_inpaint_audio.py]()

## Input Processing Flow

The system processes four distinct input modalities through specialized preprocessing pipelines before generation.

```mermaid
flowchart TD
    subgraph "Audio Processing Pipeline"
        AudioFile["audio_path<br/>WAV File"]
        LibrosaLoad["librosa.load()<br/>16kHz Sampling"]
        W2VProcess["wav2vec_processor<br/>Feature Extraction"]
        AudioEmbeds["audio_embeds<br/>Temporal Features"]
    end
    
    subgraph "Image Processing Pipeline" 
        RefImgFile["ref_img_path<br/>PNG/JPEG File"]
        PILLoad["Image.open().convert('RGB')"]
        SizeCalc["get_sample_size()<br/>Dimension Calculation"]
        CLIPProcess["clip_image_encoder<br/>Visual Features"]
        ClipImage["clip_image<br/>Image Embeddings"]
    end
    
    subgraph "Mask Processing Pipeline"
        MaskCoords["Face Coordinates"]
        MaskCalc["get_ip_mask()<br/>Binary Mask Generation"]
        IPMask["ip_mask<br/>Face Region Tensor"]
    end
    
    subgraph "Text Processing Pipeline"
        PromptFile["prompt_path<br/>Text File"]
        TokenizerProcess["tokenizer<br/>Text Tokenization"]
        T5Process["text_encoder<br/>Semantic Features"]
        TextEmbeds["Text Embeddings"]
    end
    
    AudioFile --> LibrosaLoad
    LibrosaLoad --> W2VProcess  
    W2VProcess --> AudioEmbeds
    
    RefImgFile --> PILLoad
    PILLoad --> SizeCalc
    SizeCalc --> CLIPProcess
    CLIPProcess --> ClipImage
    
    MaskCoords --> MaskCalc
    MaskCalc --> IPMask
    
    PromptFile --> TokenizerProcess
    TokenizerProcess --> T5Process
    T5Process --> TextEmbeds
    
    AudioEmbeds --> Generation["Generation Pipeline"]
    ClipImage --> Generation
    IPMask --> Generation  
    TextEmbeds --> Generation
```

### Input Processing Implementation

| Processing Stage | Function | File Location | Key Operations |
|------------------|----------|---------------|----------------|
| Audio Loading | `extract_audio_features()` | [infer.py:111-117]() | 16kHz sampling, Wav2Vec processing |
| Image Sizing | `get_sample_size()` | [infer.py:120-134]() | Aspect ratio preservation, 16-pixel alignment |
| Mask Generation | `get_ip_mask()` | [infer.py:137-143]() | Binary mask from coordinates |
| Face Detection | `get_mask_coord()` | [src/face_detect.py]() | Automatic face region detection |

**Sources:** [infer.py:111-143](), [infer.py:237-266](), [src/face_detect.py]()

## Scheduler and Sampling Architecture  

EchoMimicV3 supports multiple numerical solvers for the diffusion generation process, each optimized for different quality-speed tradeoffs.

```mermaid
graph TD
    subgraph "Available Schedulers"
        FlowEuler["FlowMatchEulerDiscreteScheduler<br/>Flow"]
        FlowUniPC["FlowUniPCMultistepScheduler<br/>Flow_Unipc"]
        FlowDPM["FlowDPMSolverMultistepScheduler<br/>Flow_DPM++"]
    end
    
    subgraph "Scheduler Selection"
        ConfigSampler["config.sampler_name<br/>scheduler_cls lookup"]
        SchedulerInit["scheduler_cls(**cfg['scheduler_kwargs'])"]
    end
    
    subgraph "Sampling Parameters"
        NumSteps["num_inference_steps<br/>5: Talking Head<br/>15-25: Talking Body"]
        ShiftParam["shift: 5.0<br/>Flow Matching Parameter"]
        CFGSkip["cfg_skip_ratio<br/>Guidance Optimization"]
    end
    
    subgraph "Pipeline Integration"
        PipelineScheduler["pipeline.scheduler<br/>Integrated Scheduler"]
        SamplingLoop["Iterative Denoising<br/>T Steps"]
    end
    
    FlowEuler --> ConfigSampler
    FlowUniPC --> ConfigSampler  
    FlowDPM --> ConfigSampler
    
    ConfigSampler --> SchedulerInit
    SchedulerInit --> PipelineScheduler
    
    NumSteps --> SamplingLoop
    ShiftParam --> SamplingLoop
    CFGSkip --> SamplingLoop
    
    PipelineScheduler --> SamplingLoop
```

**Sources:** [infer.py:201-206](), [src/fm_solvers.py](), [src/fm_solvers_unipc.py]()

## Optimization and Performance Architecture

The system includes several performance optimization mechanisms for efficient inference and memory management.

```mermaid
graph TB
    subgraph "Memory Optimization"
        TeaCacheSystem["TeaCache System<br/>enable_teacache"]
        TeaCacheCoeff["get_teacache_coefficients()<br/>Model-Specific Coefficients"]
        TeaCacheThresh["teacache_threshold: 0.0-0.1<br/>Activation Threshold"]
        TeaCacheOffload["teacache_offload<br/>CPU Memory Management"]
    end
    
    subgraph "Distributed Computing"
        MultiGPU["set_multi_gpus_devices()<br/>Multi-GPU Setup"]
        UlyssesDegree["ulysses_degree: 1<br/>Sequence Parallelism"]
        RingDegree["ring_degree: 1<br/>Ring Attention"]
        FSDPModel["fsdp_dit: False<br/>Model Sharding"]
    end
    
    subgraph "Generation Optimization"
        DynamicCFG["Dynamic CFG<br/>Adaptive Guidance"]
        CFGSkipRatio["cfg_skip_ratio<br/>Skip Classifier-Free Steps"]
        RiflexSystem["enable_riflex<br/>Long Sequence Optimization"]
        ChunkProcessing["Chunk-based Processing<br/>partial_video_length: 113"]
    end
    
    TeaCacheSystem --> TeaCacheCoeff
    TeaCacheCoeff --> TeaCacheThresh
    TeaCacheThresh --> TeaCacheOffload
    
    MultiGPU --> UlyssesDegree
    MultiGPU --> RingDegree
    MultiGPU --> FSDPModel
    
    DynamicCFG --> CFGSkipRatio
    RiflexSystem --> ChunkProcessing
    
    TeaCacheSystem --> PerformanceOutput["Optimized Inference"]
    MultiGPU --> PerformanceOutput
    DynamicCFG --> PerformanceOutput
```

### Performance Configuration

| Optimization Type | Configuration Parameters | Code Location | Impact |
|-------------------|-------------------------|---------------|---------|
| TeaCache | `enable_teacache`, `teacache_threshold` | [infer.py:220-225]() | Reduces computation through caching |
| Multi-GPU | `ulysses_degree`, `ring_degree` | [infer.py:47-48]() | Enables distributed inference |
| Chunked Generation | `partial_video_length`, `overlap_video_length` | [infer.py:75-76]() | Manages memory for long videos |
| Dynamic CFG | `use_dynamic_cfg`, `use_dynamic_acfg` | [infer.py:81-82]() | Adaptive guidance scaling |

**Sources:** [infer.py:44-99](), [infer.py:220-225](), [src/dist.py](), [src/cache_utils.py]()

## Video Generation Pipeline

The system generates videos through a sophisticated chunking mechanism that handles long sequences while maintaining temporal consistency.

```mermaid
flowchart TD
    subgraph "Video Length Calculation"
        AudioDuration["audio_clip.duration<br/>Audio Length in Seconds"]
        FPSConv["duration * fps<br/>Frame Count Calculation"]
        TemporalAlign["Temporal Compression Alignment<br/>vae.config.temporal_compression_ratio"]
        FinalLength["video_length<br/>Final Frame Count"]
    end
    
    subgraph "Chunked Processing Loop"
        InitChunk["init_frames: 0<br/>Starting Position"]
        ChunkSize["partial_video_length: 113<br/>Chunk Size"]
        OverlapFrames["overlap_video_length: 8<br/>Temporal Consistency"]
        ChunkGeneration["Pipeline Generation<br/>Per-Chunk Processing"]
    end
    
    subgraph "Chunk Blending"
        MixRatio["mix_ratio Calculation<br/>Linear Interpolation Weights"]
        FrameBlending["Weighted Frame Mixing<br/>Temporal Smoothing"]
        ChunkConcatenation["torch.cat()<br/>Sequence Assembly"]
    end
    
    subgraph "Output Processing"
        VideoTensor["Final Video Tensor<br/>Generated Frames"]
        VideoSaving["save_videos_grid()<br/>MP4 File Creation"]
        AudioSync["Audio Synchronization<br/>moviepy Integration"]
    end
    
    AudioDuration --> FPSConv
    FPSConv --> TemporalAlign
    TemporalAlign --> FinalLength
    
    FinalLength --> InitChunk
    InitChunk --> ChunkSize
    ChunkSize --> OverlapFrames
    OverlapFrames --> ChunkGeneration
    
    ChunkGeneration --> MixRatio
    MixRatio --> FrameBlending
    FrameBlending --> ChunkConcatenation
    
    ChunkConcatenation --> VideoTensor
    VideoTensor --> VideoSaving
    VideoSaving --> AudioSync
```

**Sources:** [infer.py:267-385](), [infer.py:295-368](), [src/utils.py]()

---

# Page: Core Pipeline

# Core Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [infer.py](infer.py)
- [src/pipeline_wan_fun_inpaint_audio.py](src/pipeline_wan_fun_inpaint_audio.py)

</details>



The Core Pipeline represents the central orchestration component of EchoMimicV3, implemented through the `WanFunInpaintAudioPipeline` class. This pipeline coordinates multi-modal inputs (text prompts, audio features, reference images, and masks) through a series of neural network models to generate synchronized human animation videos. For information about the individual models and encoders used by the pipeline, see [Models and Encoders](#3.2). For details about the schedulers and solvers, see [Schedulers and Solvers](#3.3).

## Pipeline Architecture

The `WanFunInpaintAudioPipeline` serves as the central coordinator that integrates multiple specialized models into a unified generation system.

```mermaid
graph TD
    subgraph "WanFunInpaintAudioPipeline Components"
        PIPE["WanFunInpaintAudioPipeline"]
        INIT["__init__()"]
        CALL["__call__()"]
        
        subgraph "Registered Models"
            TOK["tokenizer<br/>(AutoTokenizer)"]
            TE["text_encoder<br/>(WanT5EncoderModel)"]
            VAE["vae<br/>(AutoencoderKLWan)"]
            TRANS["transformer<br/>(WanTransformerAudioMask3DModel)"]
            CLIP["clip_image_encoder<br/>(CLIPModel)"]
            SCHED["scheduler<br/>(FlowMatchEulerDiscreteScheduler)"]
        end
        
        subgraph "Processors"
            VID_PROC["video_processor<br/>(VideoProcessor)"]
            IMG_PROC["image_processor<br/>(VaeImageProcessor)"]
            MASK_PROC["mask_processor<br/>(VaeImageProcessor)"]
        end
    end
    
    subgraph "Input Processing Methods"
        ENC_PROMPT["encode_prompt()"]
        PREP_LAT["prepare_latents()"]
        PREP_MASK["prepare_mask_latents()"]
        CHECK["check_inputs()"]
    end
    
    subgraph "Generation Flow"
        TIMESTEPS["retrieve_timesteps()"]
        DENOISE["Denoising Loop"]
        DECODE["decode_latents()"]
    end
    
    INIT --> TOK
    INIT --> TE
    INIT --> VAE
    INIT --> TRANS
    INIT --> CLIP
    INIT --> SCHED
    
    INIT --> VID_PROC
    INIT --> IMG_PROC
    INIT --> MASK_PROC
    
    CALL --> CHECK
    CALL --> ENC_PROMPT
    CALL --> PREP_LAT
    CALL --> PREP_MASK
    CALL --> TIMESTEPS
    CALL --> DENOISE
    CALL --> DECODE
    
    TE --> ENC_PROMPT
    VAE --> PREP_LAT
    VAE --> PREP_MASK
    VAE --> DECODE
    SCHED --> TIMESTEPS
    TRANS --> DENOISE
```

**Sources:** [src/pipeline_wan_fun_inpaint_audio.py:155-191](), [src/pipeline_wan_fun_inpaint_audio.py:172-185]()

## Pipeline Initialization

The pipeline initialization process registers all required models and creates specialized processors for different data modalities.

```mermaid
graph LR
    subgraph "Model Registration Process"
        MODELS["Model Components"]
        REG["register_modules()"]
        PROC_INIT["Processor Initialization"]
    end
    
    subgraph "Input Models"
        TOKENIZER["tokenizer:<br/>AutoTokenizer"]
        TEXT_ENC["text_encoder:<br/>WanT5EncoderModel"]
        VAE_MODEL["vae:<br/>AutoencoderKLWan"]
        TRANSFORMER["transformer:<br/>WanTransformerAudioMask3DModel"]
        CLIP_ENC["clip_image_encoder:<br/>CLIPModel"]
        SCHEDULER["scheduler:<br/>FlowMatchEulerDiscreteScheduler"]
    end
    
    subgraph "Processors Created"
        VP["video_processor<br/>VaeImageProcessor<br/>vae_scale_factor=8"]
        IP["image_processor<br/>VaeImageProcessor<br/>vae_scale_factor=8"]
        MP["mask_processor<br/>VaeImageProcessor<br/>do_normalize=False<br/>do_binarize=True"]
    end
    
    TOKENIZER --> REG
    TEXT_ENC --> REG
    VAE_MODEL --> REG
    TRANSFORMER --> REG
    CLIP_ENC --> REG
    SCHEDULER --> REG
    
    REG --> PROC_INIT
    PROC_INIT --> VP
    PROC_INIT --> IP
    PROC_INIT --> MP
    
    VAE_MODEL --> VP
    VAE_MODEL --> IP
    VAE_MODEL --> MP
```

**Sources:** [src/pipeline_wan_fun_inpaint_audio.py:183-191](), [infer.py:208-217]()

## Multi-Modal Input Processing Flow

The pipeline processes four distinct input modalities through specialized encoding and preprocessing steps.

```mermaid
flowchart TD
    subgraph "Input Modalities"
        PROMPT["Text Prompt<br/>String or List[String]"]
        AUDIO["Audio Embeds<br/>Tensor from Wav2Vec2"]
        REF_IMG["Reference Image<br/>PIL Image"]
        IP_MASK["IP Mask<br/>Face Region Coordinates"]
    end
    
    subgraph "Text Processing Pipeline"
        TOK_STEP["tokenizer()<br/>max_length=512<br/>truncation=True"]
        T5_ENC["text_encoder()<br/>WanT5EncoderModel"]
        TEXT_EMB["prompt_embeds<br/>negative_prompt_embeds"]
    end
    
    subgraph "Image Processing Pipeline"
        IMG_PREP["image_processor.preprocess()<br/>resize to height x width"]
        CLIP_PROC["clip_image_encoder()<br/>extract visual features"]
        CLIP_EMB["clip_context<br/>image embeddings"]
    end
    
    subgraph "Audio Processing Pipeline"
        AUDIO_CFG["Audio CFG Processing<br/>torch.cat([neg, neg, pos])"]
        AUDIO_SCALE["Audio Scale Multiplication<br/>audio_scale parameter"]
    end
    
    subgraph "Mask Processing Pipeline"
        MASK_RESIZE["get_ip_mask()<br/>coordinates to mask tensor"]
        MASK_TILE["torch.cat([mask]*3)<br/>for CFG"]
    end
    
    PROMPT --> TOK_STEP --> T5_ENC --> TEXT_EMB
    REF_IMG --> IMG_PREP --> CLIP_PROC --> CLIP_EMB
    AUDIO --> AUDIO_CFG --> AUDIO_SCALE
    IP_MASK --> MASK_RESIZE --> MASK_TILE
    
    TEXT_EMB --> UNIFIED["Unified Context Tuple<br/>(text_embeds, audio_embeds, frames, ip_mask, audio_scale)"]
    AUDIO_SCALE --> UNIFIED
    CLIP_EMB --> UNIFIED
    MASK_TILE --> UNIFIED
```

**Sources:** [src/pipeline_wan_fun_inpaint_audio.py:237-316](), [src/pipeline_wan_fun_inpaint_audio.py:564-578](), [infer.py:262-287]()

## Generation Loop Architecture

The core generation process implements a diffusion-based denoising loop with multi-modal conditioning and classifier-free guidance.

```mermaid
graph TD
    subgraph "Denoising Loop Structure"
        START["Start Denoising Loop<br/>timesteps from scheduler"]
        
        subgraph "Per-Timestep Processing"
            CFG_CHECK["Check CFG Status<br/>do_classifier_free_guidance"]
            LAT_INPUT["Prepare latent_model_input<br/>torch.cat([latents] * 3)"]
            SCALE["scheduler.scale_model_input()<br/>apply timestep scaling"]
            
            subgraph "Context Preparation"
                PROMPT_CTX["Prepare prompt context<br/>neg + pos + pos embeddings"]
                AUDIO_CTX["Prepare audio context<br/>neg + neg + pos audio"]
                CLIP_CTX["Prepare clip context<br/>broadcast image features"]
                MASK_CTX["Prepare mask context<br/>mask_input + masked_video"]
            end
            
            TRANSFORMER["transformer()<br/>WanTransformerAudioMask3DModel<br/>x, context, t, seq_len, y, clip_fea"]
            
            subgraph "Guidance Application"
                CHUNK["noise_pred.chunk(3)<br/>uncond, drop_audio, cond"]
                CFG_CALC["CFG Calculation<br/>uncond + cfg_scale*(drop_audio - uncond)<br/>+ audio_cfg*(cond - drop_audio)"]
            end
            
            STEP["scheduler.step()<br/>noise_pred, t, latents"]
        end
        
        END_CHECK["Check if last timestep"]
        DECODE["decode_latents()<br/>VAE decode to video"]
    end
    
    START --> CFG_CHECK
    CFG_CHECK --> LAT_INPUT
    LAT_INPUT --> SCALE
    SCALE --> PROMPT_CTX
    SCALE --> AUDIO_CTX
    SCALE --> CLIP_CTX
    SCALE --> MASK_CTX
    
    PROMPT_CTX --> TRANSFORMER
    AUDIO_CTX --> TRANSFORMER
    CLIP_CTX --> TRANSFORMER
    MASK_CTX --> TRANSFORMER
    
    TRANSFORMER --> CHUNK
    CHUNK --> CFG_CALC
    CFG_CALC --> STEP
    STEP --> END_CHECK
    END_CHECK --> START
    END_CHECK --> DECODE
```

**Sources:** [src/pipeline_wan_fun_inpaint_audio.py:685-767](), [src/pipeline_wan_fun_inpaint_audio.py:722-731](), [src/pipeline_wan_fun_inpaint_audio.py:746-748]()

## Scheduler Integration

The pipeline supports multiple scheduler types through a unified interface, each handling timestep generation differently.

| Scheduler Type | Class Name | Timestep Method | Key Parameters |
|---|---|---|---|
| Flow Matching | `FlowMatchEulerDiscreteScheduler` | `retrieve_timesteps()` with `mu=1` | `num_inference_steps` |
| UniPC | `FlowUniPCMultistepScheduler` | `set_timesteps()` | `shift` parameter |
| DPM++ | `FlowDPMSolverMultistepScheduler` | `retrieve_timesteps()` with `sigmas` | `sampling_sigmas` from shift |
| Default | Generic scheduler | `retrieve_timesteps()` | Standard diffusion timesteps |

```mermaid
graph LR
    subgraph "Scheduler Selection Logic"
        SCHED_TYPE["Scheduler Type Check<br/>isinstance() calls"]
        
        subgraph "Flow Schedulers"
            FLOW["FlowMatchEulerDiscreteScheduler<br/>retrieve_timesteps(mu=1)"]
            UNIPC["FlowUniPCMultistepScheduler<br/>set_timesteps(shift=shift)"]
            DPM["FlowDPMSolverMultistepScheduler<br/>get_sampling_sigmas(shift)"]
        end
        
        DEFAULT["Default Scheduler<br/>retrieve_timesteps(standard)"]
        
        TIMESTEPS["timesteps tensor<br/>num_inference_steps"]
    end
    
    SCHED_TYPE --> FLOW
    SCHED_TYPE --> UNIPC  
    SCHED_TYPE --> DPM
    SCHED_TYPE --> DEFAULT
    
    FLOW --> TIMESTEPS
    UNIPC --> TIMESTEPS
    DPM --> TIMESTEPS
    DEFAULT --> TIMESTEPS
```

**Sources:** [src/pipeline_wan_fun_inpaint_audio.py:581-594](), [infer.py:201-206]()

## Dynamic Guidance Scaling

The pipeline implements dynamic classifier-free guidance (CFG) and audio classifier-free guidance (ACFG) that adjust throughout the generation process.

```mermaid
graph TD
    subgraph "Dynamic Guidance System"
        STEP_CHECK["Current Step i<br/>vs num_inference_steps"]
        
        subgraph "Dynamic CFG"
            USE_DYN_CFG["use_dynamic_cfg<br/>boolean flag"]
            CFG_CALC["guidance_scale calculation<br/>(base/2 + (base/2) * cosine_schedule)"]
            CFG_APPLY["Apply to text guidance<br/>self._guidance_scale"]
        end
        
        subgraph "Dynamic ACFG" 
            USE_DYN_ACFG["use_dynamic_acfg<br/>boolean flag"]
            ACFG_CALC["audio_guidance_scale calculation<br/>(base/2 + (base/2) * cosine_schedule)"]
            ACFG_APPLY["Apply to audio guidance<br/>self._audio_guidance_scale"]
        end
        
        subgraph "Guidance Application"
            FINAL_PRED["Final noise prediction<br/>uncond + cfg*(drop_audio - uncond)<br/>+ acfg*(cond - drop_audio)"]
        end
    end
    
    STEP_CHECK --> USE_DYN_CFG
    STEP_CHECK --> USE_DYN_ACFG
    
    USE_DYN_CFG --> CFG_CALC --> CFG_APPLY
    USE_DYN_ACFG --> ACFG_CALC --> ACFG_APPLY
    
    CFG_APPLY --> FINAL_PRED
    ACFG_APPLY --> FINAL_PRED
```

**Sources:** [src/pipeline_wan_fun_inpaint_audio.py:738-748](), [infer.py:81-82]()

## Pipeline Configuration and Usage

The pipeline exposes numerous configuration parameters that control generation behavior, video processing, and optimization features.

| Parameter Category | Key Parameters | Default Values | Purpose |
|---|---|---|---|
| **Generation Control** | `guidance_scale`, `audio_guidance_scale` | 4.5, 2.5 | CFG strength |
| **Sampling** | `num_inference_steps`, `shift` | 20, 5.0 | Denoising steps |
| **Video Properties** | `num_frames`, `height`, `width` | 113, 768, 768 | Output dimensions |
| **Dynamic Features** | `use_dynamic_cfg`, `use_dynamic_acfg` | True, True | Adaptive guidance |
| **Optimization** | `cfg_skip_ratio`, `neg_steps` | 0, 2 | Performance tuning |

**Sources:** [infer.py:44-99](), [src/pipeline_wan_fun_inpaint_audio.py:479-518]()

---

# Page: Models and Encoders

# Models and Encoders

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/wan_camera_adapter.py](src/wan_camera_adapter.py)
- [src/wan_image_encoder.py](src/wan_image_encoder.py)

</details>



This page documents the core neural network components that form the foundation of EchoMimicV3's multi-modal architecture. It covers the text encoders, image encoders, audio encoders, VAE components, and adapter modules that process and integrate different input modalities for human animation generation.

For information about the overall pipeline orchestration, see [Core Pipeline](#3.1). For details about the diffusion schedulers used with these models, see [Schedulers and Solvers](#3.3).

## Model Architecture Overview

The EchoMimicV3 system integrates multiple specialized neural network components to process text, audio, and visual inputs. Each encoder is responsible for transforming its respective input modality into a unified latent representation space.

**EchoMimicV3 Model Components Architecture**

```mermaid
graph TD
    subgraph "Input Processing Layer"
        TEXT_INPUT["Text Prompts"]
        AUDIO_INPUT["Audio WAV Files"]  
        IMAGE_INPUT["Reference Images"]
        VIDEO_INPUT["Video Frames"]
    end
    
    subgraph "Encoder Models"
        CLIP_MODEL["CLIPModel<br/>(src/wan_image_encoder.py)"]
        XLM_ROBERTA["XLMRobertaCLIP<br/>(src/wan_image_encoder.py)"]
        VISION_TRANSFORMER["VisionTransformer<br/>(src/wan_image_encoder.py)"]
        WAV2VEC["Wav2Vec2Model<br/>(HuggingFace)"]
        T5_ENCODER["WanT5EncoderModel<br/>(External)"]
    end
    
    subgraph "Adapter Components"
        SIMPLE_ADAPTER["SimpleAdapter<br/>(src/wan_camera_adapter.py)"]
        RESIDUAL_BLOCK["ResidualBlock<br/>(src/wan_camera_adapter.py)"]
    end
    
    subgraph "Core Generation Models"
        WAN_TRANSFORMER["WanTransformer3D<br/>(Audio-Mask Model)"]
        VAE_ENCODER["AutoencoderKLWan<br/>(Video VAE)"]
    end
    
    TEXT_INPUT --> T5_ENCODER
    IMAGE_INPUT --> CLIP_MODEL
    IMAGE_INPUT --> VISION_TRANSFORMER
    AUDIO_INPUT --> WAV2VEC
    VIDEO_INPUT --> SIMPLE_ADAPTER
    
    CLIP_MODEL --> XLM_ROBERTA
    VISION_TRANSFORMER --> XLM_ROBERTA
    SIMPLE_ADAPTER --> RESIDUAL_BLOCK
    
    T5_ENCODER --> WAN_TRANSFORMER
    XLM_ROBERTA --> WAN_TRANSFORMER
    WAV2VEC --> WAN_TRANSFORMER
    RESIDUAL_BLOCK --> WAN_TRANSFORMER
    
    WAN_TRANSFORMER --> VAE_ENCODER
```

Sources: [README.md:94-108](), [src/wan_image_encoder.py:503-529](), [src/wan_camera_adapter.py:4-18]()

## Image Encoder Components

### CLIPModel Implementation

The `CLIPModel` class serves as the primary image encoder, implementing a vision transformer architecture optimized for multi-modal understanding. It processes video frames and reference images to extract visual features.

**CLIPModel Processing Flow**

```mermaid
graph LR
    subgraph "CLIPModel Processing"
        INPUT_VIDEO["Input Videos<br/>[B, F, C, H, W]"]
        INTERPOLATE["F.interpolate<br/>(Resize to 224x224)"]
        TRANSFORMS["transforms.transforms[-1]<br/>(Normalization)"]
        VISUAL_FORWARD["model.visual<br/>(VisionTransformer)"]
        OUTPUT_FEATURES["Visual Features<br/>[B, L, C]"]
    end
    
    INPUT_VIDEO --> INTERPOLATE
    INTERPOLATE --> TRANSFORMS  
    TRANSFORMS --> VISUAL_FORWARD
    VISUAL_FORWARD --> OUTPUT_FEATURES
```

The implementation includes automatic mixed precision support and uses the final 31 transformer blocks for feature extraction:

- **Input Processing**: Handles variable-size videos with bicubic interpolation to 224×224 resolution
- **Normalization**: Applies CLIP-standard normalization with mean `[0.48145466, 0.4578275, 0.40821073]` and std `[0.26862954, 0.26130258, 0.27577711]`
- **Feature Extraction**: Uses `use_31_block=True` to extract features from the penultimate layer

Sources: [src/wan_image_encoder.py:513-528]()

### VisionTransformer Architecture

The `VisionTransformer` class implements the core vision processing backbone with configurable architecture parameters:

| Component | Configuration | Purpose |
|-----------|---------------|---------|
| **Image Size** | 224×224 | Standard CLIP input resolution |
| **Patch Size** | 14×14 | Patch embedding granularity |
| **Embedding Dim** | 1280 | Hidden dimension size |
| **Attention Heads** | 16 | Multi-head attention configuration |
| **Transformer Layers** | 32 | Deep transformer architecture |
| **Pool Type** | `token` | Feature pooling strategy |

The vision transformer supports dynamic position interpolation for variable sequence lengths and includes residual connections with layer normalization.

Sources: [src/wan_image_encoder.py:211-302](), [src/wan_image_encoder.py:473-500]()

### XLMRobertaCLIP Multi-Modal Integration

The `XLMRobertaCLIP` class combines vision and text processing into a unified multi-modal encoder:

```mermaid
graph TD
    subgraph "XLMRobertaCLIP Architecture"
        IMG_INPUT["Images<br/>[B, 3, H, W]"]
        TXT_INPUT["Text IDs<br/>[B, L]"]
        
        VISUAL_BRANCH["VisionTransformer<br/>(vision_dim=1280)"]
        TEXTUAL_BRANCH["XLMRobertaWithHead<br/>(text_dim=1024)"]
        
        IMG_FEATURES["Image Features<br/>[B, embed_dim]"]
        TXT_FEATURES["Text Features<br/>[B, embed_dim]"]
        
        LOG_SCALE["Learnable Temperature<br/>(log_scale parameter)"]
    end
    
    IMG_INPUT --> VISUAL_BRANCH
    TXT_INPUT --> TEXTUAL_BRANCH
    VISUAL_BRANCH --> IMG_FEATURES
    TEXTUAL_BRANCH --> TXT_FEATURES
    
    IMG_FEATURES --> LOG_SCALE
    TXT_FEATURES --> LOG_SCALE
```

Key architectural features:
- **Unified Embedding Space**: Both modalities project to `embed_dim=1024`
- **Learnable Temperature**: `log_scale` parameter for contrastive learning
- **Multi-Language Support**: XLM-RoBERTa backbone for international text processing

Sources: [src/wan_image_encoder.py:330-434](), [src/wan_image_encoder.py:408-418]()

## Attention Mechanisms

### SelfAttention Implementation

The `SelfAttention` class provides the core attention mechanism used throughout the vision transformer:

```mermaid
graph LR
    subgraph "SelfAttention Forward Pass"
        INPUT_X["Input X<br/>[B, L, C]"]
        TO_QKV["to_qkv Linear<br/>(dim → dim*3)"]
        QKV_SPLIT["Split Q, K, V<br/>[B, L, num_heads, head_dim]"]
        ATTENTION_COMPUTE["attention()<br/>(Flash Attention)"]
        PROJECT["proj Linear<br/>(dim → dim)"]
        OUTPUT_X["Output X<br/>[B, L, C]"]
    end
    
    INPUT_X --> TO_QKV
    TO_QKV --> QKV_SPLIT
    QKV_SPLIT --> ATTENTION_COMPUTE
    ATTENTION_COMPUTE --> PROJECT
    PROJECT --> OUTPUT_X
```

Configuration parameters:
- **Causal Masking**: Optional causal attention for autoregressive tasks
- **Dropout**: Separate dropout for attention weights and projections
- **Multi-Head**: Supports configurable number of attention heads

Sources: [src/wan_image_encoder.py:55-93]()

### AttentionPool for Feature Aggregation

The `AttentionPool` class implements cross-attention pooling for global feature extraction:

- **Learnable Query**: Uses a learnable `cls_embedding` as the query token
- **Cross-Attention**: Attends over all spatial positions in the feature map
- **MLP Head**: Includes feed-forward processing after attention aggregation

Sources: [src/wan_image_encoder.py:158-208]()

## Video Frame Adapter

### SimpleAdapter for Video Processing

The `SimpleAdapter` class handles video frame preprocessing and feature extraction for camera inputs:

**SimpleAdapter Processing Pipeline**

```mermaid
graph TD
    subgraph "SimpleAdapter Forward Pass"
        INPUT_VIDEO["Input Video<br/>[B, C, F, H, W]"]
        RESHAPE_BF["Reshape<br/>[B*F, C, H, W]"]
        PIXEL_UNSHUFFLE["PixelUnshuffle<br/>(downscale_factor=8)"]
        CONV_REDUCE["Conv2d<br/>(in_dim*64 → out_dim)"]
        RESIDUAL_BLOCKS["ResidualBlock<br/>(Feature Extraction)"]
        RESHAPE_RESTORE["Restore Dimensions<br/>[B, out_dim, F, H', W']"]
        PERMUTE_OUTPUT["Permute<br/>[B, out_dim, F, H', W']"]
    end
    
    INPUT_VIDEO --> RESHAPE_BF
    RESHAPE_BF --> PIXEL_UNSHUFFLE
    PIXEL_UNSHUFFLE --> CONV_REDUCE
    CONV_REDUCE --> RESIDUAL_BLOCKS
    RESIDUAL_BLOCKS --> RESHAPE_RESTORE
    RESHAPE_RESTORE --> PERMUTE_OUTPUT
```

Key processing steps:
1. **Batch-Frame Merge**: Processes all frames simultaneously
2. **Spatial Downsampling**: 8× reduction using pixel unshuffle operation
3. **Channel Expansion**: Increases channel dimension by 64× (8² from unshuffle)
4. **Feature Refinement**: ResidualBlock processing for enhanced features

Sources: [src/wan_camera_adapter.py:20-40]()

### ResidualBlock Architecture

The `ResidualBlock` provides feature refinement through residual connections:

| Component | Configuration |
|-----------|---------------|
| **Conv1** | 3×3 convolution with padding |
| **Activation** | ReLU (in-place) |
| **Conv2** | 3×3 convolution with padding |
| **Skip Connection** | Direct addition of input |

This follows the standard ResNet architecture pattern for stable gradient flow and enhanced feature learning.

Sources: [src/wan_camera_adapter.py:42-54]()

## Model Integration and Loading

### Pretrained Model Configuration

The system integrates several pretrained models from Hugging Face:

| Model Component | Source | Purpose |
|----------------|--------|---------|
| **Wan2.1-Fun-1.3B-InP** | `alibaba-pai/Wan2.1-Fun-1.3B-InP` | Base transformer model |
| **wav2vec2-base-960h** | `facebook/wav2vec2-base-960h` | Audio feature extraction |
| **EchoMimicV3-preview** | `BadToBest/EchoMimicV3` | Custom weights for animation |

### Dynamic Model Loading

The `CLIPModel.from_pretrained()` method implements flexible model loading with state dict preprocessing:

```python
# State dict key transformation
tmp_state_dict = {} 
for key in state_dict:
    tmp_state_dict["model." + key] = state_dict[key]
```

This handles the conversion between different checkpoint formats while maintaining compatibility with the Diffusers framework.

Sources: [README.md:94-108](), [src/wan_image_encoder.py:530-552]()

## Parameter Optimization

### Weight Decay Configuration

The `XLMRobertaCLIP.param_groups()` method implements differentiated weight decay for optimal training:

- **No Weight Decay**: Layer normalization and bias parameters
- **Standard Weight Decay**: All other parameters (weights, embeddings)

This approach follows best practices for transformer training to prevent overfitting while maintaining model expressiveness.

Sources: [src/wan_image_encoder.py:420-433]()

---

# Page: Schedulers and Solvers

# Schedulers and Solvers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/fm_solvers.py](src/fm_solvers.py)
- [src/fm_solvers_unipc.py](src/fm_solvers_unipc.py)

</details>



This document covers the numerical schedulers and solvers used in EchoMimicV3 for the diffusion sampling process. These components implement flow matching adaptations of popular diffusion schedulers, specifically DPM-Solver and UniPC, to generate high-quality samples with fewer inference steps.

For information about the core pipeline that orchestrates these schedulers, see [Core Pipeline](#3.1). For details about the models that these schedulers work with, see [Models and Encoders](#3.2).

## Overview

EchoMimicV3 provides two main scheduler implementations adapted for flow matching:

- **FlowDPMSolverMultistepScheduler** - A flow matching adaptation of the DPM-Solver algorithm
- **FlowUniPCMultistepScheduler** - A flow matching adaptation of the UniPC algorithm

Both schedulers are designed to solve the reverse-time stochastic differential equation (SDE) or ordinary differential equation (ODE) of the diffusion process using high-order numerical methods.

### Scheduler Class Hierarchy

```mermaid
graph TD
    SM["SchedulerMixin"] --> FDPM["FlowDPMSolverMultistepScheduler"]
    CM["ConfigMixin"] --> FDPM
    SM --> FUPC["FlowUniPCMultistepScheduler"] 
    CM --> FUPC
    
    FDPM --> |"algorithm_type"| DPMP["dpmsolver++"]
    FDPM --> |"algorithm_type"| SDE["sde-dpmsolver++"]
    FDPM --> |"solver_type"| MID["midpoint"]
    FDMP --> |"solver_type"| HN["heun"]
    
    FUPC --> |"solver_type"| BH1["bh1"]
    FUPC --> |"solver_type"| BH2["bh2"]
    
    FDPM --> |"prediction_type"| FP["flow_prediction"]
    FUPC --> |"prediction_type"| FP
```

Sources: [src/fm_solvers.py:69-128](), [src/fm_solvers_unipc.py:20-75]()

## FlowDPMSolverMultistepScheduler

The `FlowDPMSolverMultistepScheduler` is adapted from the DPMSolver algorithm for fast sampling of diffusion models. It supports multiple solver orders and algorithm variants.

### Key Configuration Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `solver_order` | int | 2 | Order of the solver (1, 2, or 3) |
| `algorithm_type` | str | "dpmsolver++" | Algorithm variant |
| `solver_type` | str | "midpoint" | Solver method for second-order |
| `prediction_type` | str | "flow_prediction" | Must be flow_prediction |
| `shift` | float | 1.0 | Timestep shifting factor |
| `use_dynamic_shifting` | bool | False | Apply dynamic shifting based on resolution |
| `thresholding` | bool | False | Enable dynamic thresholding |
| `lower_order_final` | bool | True | Use lower-order solvers for final steps |

### Algorithm Types

The scheduler supports several algorithm variants:

- **dpmsolver++**: Recommended for guided sampling, discretizes data prediction model
- **dpmsolver**: Legacy variant, discretizes noise prediction model  
- **sde-dpmsolver++**: Stochastic variant with added noise
- **sde-dpmsolver**: Legacy stochastic variant

### Scheduling Process Flow

```mermaid
graph TD
    INIT["set_timesteps()"] --> |"num_inference_steps"| SIGS["compute sigmas"]
    SIGS --> |"sigmas array"| TS["generate timesteps"]
    
    STEP["step()"] --> |"model_output"| CONV["convert_model_output()"]
    CONV --> |"x0_pred or epsilon"| ORDER{"solver_order?"}
    
    ORDER --> |"1"| FIRST["dpm_solver_first_order_update()"]
    ORDER --> |"2"| SECOND["multistep_dpm_solver_second_order_update()"]  
    ORDER --> |"3"| THIRD["multistep_dpm_solver_third_order_update()"]
    
    FIRST --> |"prev_sample"| OUT["SchedulerOutput"]
    SECOND --> |"prev_sample"| OUT
    THIRD --> |"prev_sample"| OUT
    
    OUT --> |"increment"| STEPIDX["step_index++"]
```

Sources: [src/fm_solvers.py:225-289](), [src/fm_solvers.py:705-797]()

## FlowUniPCMultistepScheduler

The `FlowUniPCMultistepScheduler` implements the UniPC algorithm, which is a training-free framework for fast sampling with predictor-corrector methods.

### Key Features

- **UniP (Predictor)**: High-order predictor step using B(h) coefficients
- **UniC (Corrector)**: Optional corrector step for improved accuracy
- **Flexible Order**: Supports any positive integer solver order
- **Corrector Control**: Can disable corrector for specific steps

### UniPC Algorithm Components

```mermaid
graph TD
    STEP["step()"] --> CONV["convert_model_output()"]
    CONV --> CORR{"use_corrector?"}
    
    CORR --> |"yes"| UNIC["multistep_uni_c_bh_update()"]
    CORR --> |"no"| UNIP["multistep_uni_p_bh_update()"]
    
    UNIC --> |"corrected_sample"| UNIP
    UNIP --> |"prev_sample"| OUT["SchedulerOutput"]
    
    UNIP --> |"solver_p?"| SOLVERP{"external solver?"}
    SOLVERP --> |"yes"| EXTERNAL["solver_p.step()"]
    SOLVERP --> |"no"| BH{"solver_type?"}
    
    BH --> |"bh1"| BH1["B_h = hh"]
    BH --> |"bh2"| BH2["B_h = expm1(hh)"]
    
    EXTERNAL --> OUT
    BH1 --> OUT  
    BH2 --> OUT
```

Sources: [src/fm_solvers_unipc.py:655-739](), [src/fm_solvers_unipc.py:350-484]()

## Flow Matching Adaptations

Both schedulers have been specifically adapted for flow matching rather than traditional diffusion models. Key adaptations include:

### Sigma and Alpha Relationships

The schedulers use a simplified relationship between noise and signal components:

- `alpha_t = 1 - sigma_t` [src/fm_solvers.py:333-334]()
- `sigma_t` represents the noise level at timestep t
- Linear interpolation between clean data (t=0) and pure noise (t=1)

### Flow Prediction Type

Both schedulers enforce `prediction_type="flow_prediction"`, meaning the model outputs the velocity field of the flow:

```python
# Flow prediction conversion
x0_pred = sample - sigma_t * model_output
```

Sources: [src/fm_solvers.py:381-383](), [src/fm_solvers_unipc.py:319-321]()

### Dynamic Shifting Support

Both schedulers support dynamic shifting for different image resolutions:

```python
def time_shift(mu: float, sigma: float, t: torch.Tensor):
    return math.exp(mu) / (math.exp(mu) + (1 / t - 1)**sigma)
```

This allows the noise schedule to be adjusted based on the content being generated.

Sources: [src/fm_solvers.py:337-338](), [src/fm_solvers_unipc.py:276-277]()

## Numerical Methods

### Multi-step Integration

Both schedulers maintain a history of model outputs for multi-step methods:

- **First-order**: Uses only current model output (equivalent to DDIM)
- **Second-order**: Uses current and previous model outputs  
- **Third-order**: Uses current and two previous model outputs

### Stability Features

Several features ensure numerical stability:

- **Lower Order Final**: Automatically reduces solver order for final steps when using <15 inference steps
- **Dynamic Thresholding**: Clips extreme values to prevent saturation
- **Lambda Clipping**: Prevents numerical instability in log-space calculations

### Step Size Control

The schedulers compute step sizes in log-space using lambda functions:

```python
lambda_t = torch.log(alpha_t) - torch.log(sigma_t)
h = lambda_t - lambda_s  # step size
```

This provides better numerical stability compared to direct sigma calculations.

Sources: [src/fm_solvers.py:461-464](), [src/fm_solvers_unipc.py:410-413]()

## Integration with Pipeline

The schedulers integrate with `WanFunInpaintAudioPipeline` through a standardized interface:

1. **Initialization**: Pipeline creates scheduler with desired configuration
2. **Timesteps Setup**: `set_timesteps()` called with inference steps count
3. **Sampling Loop**: `step()` called iteratively with model outputs
4. **Sample Scaling**: `scale_model_input()` applied before model inference
5. **Noise Addition**: `add_noise()` used for img2img or inpainting tasks

The schedulers automatically track their internal state through the `step_index` counter and maintain model output history for multi-step methods.

Sources: [src/fm_solvers.py:799-812](), [src/fm_solvers_unipc.py:741-755]()

---

# Page: Inference and Usage

# Inference and Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [infer.py](infer.py)

</details>



This page provides a comprehensive guide for running inference with EchoMimicV3 to generate human animations from multi-modal inputs. For detailed information about the underlying system architecture, see [System Architecture](#3). For in-depth configuration parameter explanations, see [Configuration Options](#4.1). For information about the demo datasets used in examples, see [Demo Datasets](#4.2).

## Overview

The inference process in EchoMimicV3 transforms multi-modal inputs (text prompts, audio files, reference images, and face masks) into synchronized human animation videos. The main entry point is the `infer.py` script, which orchestrates model loading, data preprocessing, and video generation through the `WanFunInpaintAudioPipeline`.

## Inference Pipeline Architecture

The following diagram shows how the main inference components interact in code:

```mermaid
graph TD
    subgraph "infer.py Main Script"
        Config["Config()"]
        main["main()"]
        load_wav2vec["load_wav2vec_models()"]
        extract_audio["extract_audio_features()"]
        get_sample_size_func["get_sample_size()"]
        get_ip_mask_func["get_ip_mask()"]
    end
    
    subgraph "Model Components"
        WanTransformerAudioMask3DModel["WanTransformerAudioMask3DModel"]
        AutoencoderKLWan["AutoencoderKLWan"] 
        WanT5EncoderModel["WanT5EncoderModel"]
        CLIPModel["CLIPModel"]
        Wav2Vec2Model["Wav2Vec2Model"]
    end
    
    subgraph "Pipeline System"
        WanFunInpaintAudioPipeline["WanFunInpaintAudioPipeline"]
        scheduler_cls["FlowDPMSolverMultistepScheduler"]
    end
    
    subgraph "Input Processing"
        get_image_to_video_latent3["get_image_to_video_latent3()"]
        get_teacache_coefficients["get_teacache_coefficients()"]
        save_videos_grid["save_videos_grid()"]
    end
    
    Config --> main
    main --> load_wav2vec
    main --> WanTransformerAudioMask3DModel
    main --> AutoencoderKLWan
    main --> WanT5EncoderModel
    main --> CLIPModel
    
    WanTransformerAudioMask3DModel --> WanFunInpaintAudioPipeline
    AutoencoderKLWan --> WanFunInpaintAudioPipeline
    WanT5EncoderModel --> WanFunInpaintAudioPipeline
    CLIPModel --> WanFunInpaintAudioPipeline
    scheduler_cls --> WanFunInpaintAudioPipeline
    
    load_wav2vec --> Wav2Vec2Model
    main --> extract_audio
    main --> get_sample_size_func
    main --> get_ip_mask_func
    main --> get_image_to_video_latent3
    main --> save_videos_grid
    
    WanFunInpaintAudioPipeline --> save_videos_grid
```

Sources: [infer.py:1-388]()

## Basic Usage

### Quick Start Command

The simplest way to run inference is using the default configuration:

```bash
python infer.py
```

This command uses the predefined test cases in the `Config` class and generates animations using the default parameters.

### Input Data Structure

EchoMimicV3 expects inputs organized in a specific directory structure:

```
datasets/echomimicv3_demos/
├── imgs/           # Reference images (.png, .jpeg, .jpg)
├── audios/         # Audio files (.WAV, .wav)  
├── masks/          # Face mask coordinates (.npy)
└── prompts/        # Text prompts (.txt)
```

Sources: [infer.py:93-98](), [infer.py:237-241]()

## Multi-Modal Input Processing Flow

The following diagram illustrates how different input types are processed through specific code functions:

```mermaid
graph LR
    subgraph "Input Files"
        ref_img_path["ref_img_path<br/>(PNG/JPEG/JPG)"]
        audio_path["audio_path<br/>(WAV file)"]
        ip_mask_path["ip_mask_path<br/>(NPY file)"]
        prompt_path["prompt_path<br/>(TXT file)"]
    end
    
    subgraph "Processing Functions"
        Image_open["Image.open().convert('RGB')"]
        extract_audio_features_func["extract_audio_features()"]
        np_load["np.load()"]
        file_read["f.read()"]
    end
    
    subgraph "Feature Extraction"
        Wav2Vec2Processor["Wav2Vec2Processor"]
        Wav2Vec2Model_process["Wav2Vec2Model"]
        get_mask_coord_func["get_mask_coord()"]
        get_ip_mask_process["get_ip_mask()"]
    end
    
    subgraph "Pipeline Input"
        ref_img["ref_img"]
        audio_embeds["audio_embeds"]
        ip_mask["ip_mask"]
        prompt["prompt"]
        clip_image["clip_image"]
    end
    
    ref_img_path --> Image_open
    audio_path --> extract_audio_features_func
    ip_mask_path --> np_load
    prompt_path --> file_read
    
    Image_open --> ref_img
    extract_audio_features_func --> Wav2Vec2Processor
    extract_audio_features_func --> Wav2Vec2Model_process
    np_load --> get_ip_mask_process
    file_read --> prompt
    
    Wav2Vec2Processor --> audio_embeds
    Wav2Vec2Model_process --> audio_embeds
    get_ip_mask_process --> ip_mask
    
    ref_img --> get_image_to_video_latent3_func["get_image_to_video_latent3()"]
    get_image_to_video_latent3_func --> clip_image
```

Sources: [infer.py:111-118](), [infer.py:137-143](), [infer.py:237-261](), [infer.py:292-293]()

## Key Configuration Parameters

The `Config` class in `infer.py` defines all inference parameters. Here are the most important ones:

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `guidance_scale` | 4.5 | Text CFG scale (4.0-6.0 optimal range) |
| `audio_guidance_scale` | 2.5 | Audio CFG scale (2.0-3.0 optimal range) |
| `num_inference_steps` | 20 | Sampling steps (5 for talking head, 15-25 for talking body) |
| `teacache_threshold` | 0.1 | TeaCache optimization threshold (0-0.1 range) |
| `partial_video_length` | 113 | Maximum frames per generation chunk |
| `overlap_video_length` | 8 | Frame overlap between chunks |
| `sample_size` | [768, 768] | Output video resolution |
| `fps` | 25 | Output video frame rate |

Sources: [infer.py:44-99]()

## Video Generation Process

### Chunked Processing

EchoMimicV3 processes long videos in chunks to manage memory usage. The generation loop handles this automatically:

```mermaid
graph TD
    subgraph "Video Length Calculation"
        audio_clip["AudioFileClip(audio_path)"]
        duration["audio_clip.duration"]
        video_length["video_length = duration * fps"]
    end
    
    subgraph "Chunk Processing Loop"
        init_frames["init_frames = 0"]
        while_loop["while init_frames < video_length"]
        partial_video_length_calc["partial_video_length = min(113, remaining)"]
        get_image_to_video_latent3_call["get_image_to_video_latent3()"]
        pipeline_call["pipeline()"]
    end
    
    subgraph "Overlap Blending"
        mix_ratio["mix_ratio calculation"]
        blend_frames["blend overlapping frames"]
        torch_cat["torch.cat() concatenation"]
    end
    
    subgraph "Output Generation"
        save_videos_grid_call["save_videos_grid()"]
        VideoFileClip_create["VideoFileClip()"]
        with_audio["video.with_audio()"]
        write_videofile["write_videofile()"]
    end
    
    audio_clip --> duration
    duration --> video_length
    video_length --> while_loop
    
    while_loop --> partial_video_length_calc
    partial_video_length_calc --> get_image_to_video_latent3_call
    get_image_to_video_latent3_call --> pipeline_call
    
    pipeline_call --> mix_ratio
    mix_ratio --> blend_frames
    blend_frames --> torch_cat
    
    torch_cat --> while_loop
    while_loop --> save_videos_grid_call
    save_videos_grid_call --> VideoFileClip_create
    VideoFileClip_create --> with_audio
    with_audio --> write_videofile
```

Sources: [infer.py:268-274](), [infer.py:295-368](), [infer.py:369-383]()

## Advanced Features

### TeaCache Optimization

TeaCache can be enabled for performance optimization:

```python
if config.enable_teacache:
    coefficients = get_teacache_coefficients(config.model_name)
    pipeline.transformer.enable_teacache(
        coefficients, config.num_inference_steps, config.teacache_threshold,
        num_skip_start_steps=config.num_skip_start_steps, 
        offload=config.teacache_offload
    )
```

Sources: [infer.py:219-225]()

### Dynamic CFG Scaling

The system supports dynamic classifier-free guidance scaling for both text and audio:

- `use_dynamic_cfg`: Dynamically adjusts text guidance during generation
- `use_dynamic_acfg`: Dynamically adjusts audio guidance during generation

Sources: [infer.py:81-82](), [infer.py:332-333]()

### Scheduler Options

Three scheduler types are available:

| Scheduler | Class Name | Use Case |
|-----------|------------|----------|
| `Flow` | `FlowMatchEulerDiscreteScheduler` | Basic flow matching |
| `Flow_Unipc` | `FlowUniPCMultistepScheduler` | UniPC solver |
| `Flow_DPM++` | `FlowDPMSolverMultistepScheduler` | DPM++ solver (default) |

Sources: [infer.py:201-206]()

## Best Practices

### Parameter Recommendations

Based on the README guidance:

- **Audio CFG**: Use 2-3 for optimal lip synchronization. Higher values improve sync but may reduce visual quality.
- **Text CFG**: Use 4-6 for optimal prompt following. Higher values improve prompt adherence but may reduce visual quality.
- **TeaCache**: Keep threshold between 0-0.1 for performance gains without quality loss.
- **Sampling Steps**: Use 5 steps for talking head animations, 15-25 steps for talking body animations.
- **Long Videos**: Enable Long Video CFG for videos longer than 138 frames.

Sources: [README.md:113-118]()

### Memory Management

The system includes several memory optimization features:

- Chunked video processing with configurable `partial_video_length`
- Frame overlap blending to ensure smooth transitions
- TeaCache offloading option for reduced memory usage
- Weight data type configuration (`torch.bfloat16` default)

Sources: [infer.py:67](), [infer.py:75-76](), [infer.py:88]()

### File Organization Tips

Organize your input data to match the expected directory structure. The system supports multiple image formats (PNG, JPEG, JPG) and will automatically search for the correct extension. Audio files should be in WAV format at 16kHz sampling rate for optimal results.

Sources: [infer.py:145-151](), [infer.py:112-114]()

---

# Page: Configuration Options

# Configuration Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/config.yaml](config/config.yaml)
- [infer.py](infer.py)

</details>



This document provides a comprehensive reference for all configuration parameters available in EchoMimicV3. These parameters control model behavior, inference settings, performance optimizations, and output quality for human animation generation.

The configuration system consists of two main components: runtime configuration parameters defined in the `Config` class and model-specific settings stored in YAML files. For information about the core pipeline that uses these configurations, see [Core Pipeline](#3.1). For details about distributed training configurations, see [Multi-GPU Setup](#5.1).

## Configuration Architecture Overview

**Configuration System Architecture**
```mermaid
graph TD
    subgraph "Configuration Sources"
        CC["Config() class<br/>[infer.py:44-99]"]
        YC["config.yaml<br/>[config/config.yaml]"]
    end
    
    subgraph "Configuration Categories"
        SYS["System Settings<br/>ulysses_degree, ring_degree<br/>fsdp_dit"]
        PIPE["Pipeline Parameters<br/>num_skip_start_steps<br/>teacache_offload, cfg_skip_ratio"]
        PATH["Model Paths<br/>model_name, transformer_path<br/>vae_path, wav2vec_model_dir"]
        SAMP["Sampling Settings<br/>sampler_name, shift<br/>num_inference_steps"]
        INF["Inference Parameters<br/>guidance_scale, audio_guidance_scale<br/>negative_prompt"]
        OPT["Optimization Features<br/>enable_teacache, enable_riflex<br/>use_dynamic_cfg"]
    end
    
    subgraph "Pipeline Components"
        WFIP["WanFunInpaintAudioPipeline<br/>[infer.py:209-216]"]
        TRANS["WanTransformerAudioMask3DModel<br/>[infer.py:166-179]"]
        SCHED["Flow Schedulers<br/>[infer.py:201-206]"]
    end
    
    CC --> SYS
    CC --> PIPE  
    CC --> PATH
    CC --> SAMP
    CC --> INF
    CC --> OPT
    
    YC --> TRANS
    YC --> SCHED
    
    SYS --> WFIP
    PIPE --> WFIP
    SAMP --> SCHED
    INF --> WFIP
    OPT --> TRANS
    PATH --> TRANS
```

Sources: [infer.py:44-99](), [config/config.yaml:1-39]()

## Core Configuration Parameters

The primary configuration is managed through the `Config` class which defines runtime behavior and inference parameters.

### System and Distributed Computing Settings

| Parameter | Default Value | Description | Code Reference |
|-----------|---------------|-------------|----------------|
| `ulysses_degree` | 1 | Ulysses parallelism degree for sequence parallelism | [infer.py:47]() |
| `ring_degree` | 1 | Ring parallelism degree for distributed processing | [infer.py:48]() |
| `fsdp_dit` | False | Enable Fully Sharded Data Parallel for transformer | [infer.py:49]() |

These parameters control the distributed computing setup when running on multiple GPUs. The `set_multi_gpus_devices()` function uses these values to configure the parallel processing environment.

### Pipeline Control Parameters

| Parameter | Default Value | Description | Code Reference |
|-----------|---------------|-------------|----------------|
| `num_skip_start_steps` | 5 | Number of initial steps to skip in TeaCache | [infer.py:52]() |
| `teacache_offload` | False | Enable CPU offloading for TeaCache | [infer.py:53]() |
| `cfg_skip_ratio` | 0 | Classifier-free guidance skip ratio | [infer.py:54]() |
| `enable_riflex` | False | Enable RiFlex optimization technique | [infer.py:55]() |
| `riflex_k` | 6 | RiFlex parameter k for optimization | [infer.py:56]() |

**Pipeline Parameter Flow**
```mermaid
graph LR
    subgraph "TeaCache Configuration"
        ENABLE_TC["enable_teacache<br/>[infer.py:67]"]
        TC_THRESH["teacache_threshold: 0.1<br/>[infer.py:68]"]
        SKIP_STEPS["num_skip_start_steps: 5<br/>[infer.py:52]"]
        TC_OFFLOAD["teacache_offload<br/>[infer.py:53]"]
    end
    
    subgraph "RiFlex Configuration" 
        ENABLE_RF["enable_riflex<br/>[infer.py:55]"]
        RF_K["riflex_k: 6<br/>[infer.py:56]"]
    end
    
    subgraph "Pipeline Methods"
        TC_METHOD["transformer.enable_teacache()<br/>[infer.py:222-225]"]
        RF_METHOD["transformer.enable_riflex()<br/>[infer.py:275-276]"]
    end
    
    ENABLE_TC --> TC_METHOD
    TC_THRESH --> TC_METHOD
    SKIP_STEPS --> TC_METHOD
    TC_OFFLOAD --> TC_METHOD
    
    ENABLE_RF --> RF_METHOD
    RF_K --> RF_METHOD
```

Sources: [infer.py:52-56](), [infer.py:67-68](), [infer.py:220-276]()

## Model and Path Configuration

### Model Paths and Components

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `config_path` | "config/config.yaml" | YAML configuration file path |
| `model_name` | "models/Wan2.1-Fun-1.3B-InP" | Base model directory |
| `transformer_path` | "models/transformer/diffusion_pytorch_model.safetensors" | Transformer checkpoint path |
| `vae_path` | None | Custom VAE path (optional) |
| `wav2vec_model_dir` | "models/wav2vec2-base-960h" | Wav2Vec2 model directory |

The system loads multiple model components from these paths:

- **WanTransformerAudioMask3DModel**: Primary diffusion transformer
- **AutoencoderKLWan**: Video VAE for latent space encoding/decoding  
- **WanT5EncoderModel**: Text encoder for prompt processing
- **CLIPModel**: Image encoder for reference image processing
- **Wav2Vec2Model**: Audio feature extraction

### Sampling and Scheduler Configuration

| Parameter | Default Value | Options | Description |
|-----------|---------------|---------|-------------|
| `sampler_name` | "Flow_DPM++" | "Flow", "Flow_Unipc", "Flow_DPM++" | Diffusion scheduler type |
| `shift` | 5.0 | float | Flow matching shift parameter |
| `num_inference_steps` | 20 | int | Number of denoising steps |

**Scheduler Selection Logic**
```mermaid
graph TD
    SAMP_NAME["sampler_name<br/>[infer.py:65]"]
    
    subgraph "Scheduler Classes"
        FLOW["FlowMatchEulerDiscreteScheduler<br/>Flow"]
        UNIPC["FlowUniPCMultistepScheduler<br/>Flow_Unipc"] 
        DPM["FlowDPMSolverMultistepScheduler<br/>Flow_DPM++"]
    end
    
    SCHED_DICT["scheduler_cls dict<br/>[infer.py:201-205]"]
    SCHED_INST["scheduler instance<br/>[infer.py:206]"]
    
    SAMP_NAME --> SCHED_DICT
    SCHED_DICT --> FLOW
    SCHED_DICT --> UNIPC  
    SCHED_DICT --> DPM
    
    FLOW --> SCHED_INST
    UNIPC --> SCHED_INST
    DPM --> SCHED_INST
```

Sources: [infer.py:65](), [infer.py:201-206]()

## Inference Quality Parameters

### Guidance Scale Configuration

| Parameter | Default Value | Range | Purpose |
|-----------|---------------|-------|---------|
| `guidance_scale` | 4.5 | 4.0 - 6.0 | Text prompt adherence strength |
| `audio_guidance_scale` | 2.5 | 2.0 - 3.0 | Audio-visual synchronization strength |
| `neg_scale` | 1.5 | float | Negative prompt influence |
| `neg_steps` | 2 | int | Negative guidance application steps |

### Dynamic Configuration Features

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `use_dynamic_cfg` | True | Enable dynamic classifier-free guidance |
| `use_dynamic_acfg` | True | Enable dynamic audio classifier-free guidance |

The dynamic guidance features automatically adjust guidance scales during generation to optimize quality and avoid over-guidance artifacts.

### Video Generation Parameters  

| Parameter | Default Value | Description | Usage Context |
|-----------|---------------|-------------|---------------|
| `partial_video_length` | 113 | Frames per generation chunk | Long video processing |
| `overlap_video_length` | 8 | Frame overlap between chunks | Smooth transitions |
| `fps` | 25 | Frames per second | Video output rate |
| `sample_size` | [768, 768] | Default resolution | Adaptive to input |

**Video Length Processing Flow**
```mermaid
graph TD
    AUDIO_DUR["audio_clip.duration<br/>[infer.py:268]"]
    VID_LEN["video_length = duration * fps<br/>[infer.py:268]"]
    TEMPORAL_COMP["temporal_compression_ratio<br/>[infer.py:270-271]"]
    LATENT_FRAMES["latent_frames calculation<br/>[infer.py:273]"]
    
    subgraph "Chunking Parameters"
        PARTIAL_LEN["partial_video_length: 113<br/>[infer.py:75]"]
        OVERLAP_LEN["overlap_video_length: 8<br/>[infer.py:76]"]
    end
    
    subgraph "Generation Loop"
        INIT_FRAMES["init_frames<br/>[infer.py:296]"]
        LAST_FRAMES["last_frames<br/>[infer.py:297]"]
        GEN_CHUNK["pipeline() call<br/>[infer.py:319-342]"]
    end
    
    AUDIO_DUR --> VID_LEN
    VID_LEN --> TEMPORAL_COMP  
    TEMPORAL_COMP --> LATENT_FRAMES
    
    PARTIAL_LEN --> INIT_FRAMES
    OVERLAP_LEN --> LAST_FRAMES
    INIT_FRAMES --> GEN_CHUNK
    LAST_FRAMES --> GEN_CHUNK
```

Sources: [infer.py:268-273](), [infer.py:75-76](), [infer.py:296-342]()

## Advanced Optimization Features

### TeaCache Configuration

TeaCache is a caching mechanism that accelerates inference by reusing computed features across denoising steps.

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `enable_teacache` | False | Enable TeaCache acceleration |
| `teacache_threshold` | 0.1 | Similarity threshold for cache hits |
| `num_skip_start_steps` | 5 | Initial steps before caching begins |
| `teacache_offload` | False | CPU memory offloading for cache |

When enabled, TeaCache uses pre-computed coefficients loaded from the model directory and applies caching logic during the diffusion process.

### Audio Processing Configuration

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `audio_scale` | 1.0 | Audio feature scaling factor |
| `use_un_ip_mask` | False | Use inverted inpainting mask |

The system extracts audio features using Wav2Vec2 and processes them through the `extract_audio_features()` function at a fixed sample rate of 16kHz.

## YAML Configuration Structure

The `config.yaml` file contains model-specific parameters that define the architecture and behavior of individual components:

### Model Architecture Parameters

```yaml
transformer_additional_kwargs:
  transformer_subpath: ./
  dict_mapping:
    in_dim: in_channels
    dim: hidden_size

vae_kwargs:
  temporal_compression_ratio: 4
  spatial_compression_ratio: 8

text_encoder_kwargs:
  dim: 4096
  num_heads: 64
  num_layers: 24
```

### Scheduler Configuration

```yaml
scheduler_kwargs:
  num_train_timesteps: 1000
  shift: 5.0
  use_dynamic_shifting: false
  base_shift: 0.5
  max_shift: 1.15
```

Sources: [config/config.yaml:3-37]()

## Configuration Usage in Pipeline

The configuration system integrates with the main pipeline through several key initialization steps:

1. **Config Instantiation**: `Config()` class creates default parameters
2. **YAML Loading**: `OmegaConf.load()` loads model-specific settings  
3. **Model Initialization**: Components use filtered configuration parameters
4. **Pipeline Creation**: `WanFunInpaintAudioPipeline` receives configured models
5. **Inference Execution**: Runtime parameters control generation behavior

The `filter_kwargs()` utility function ensures only relevant parameters are passed to each component, providing robust configuration management across the complex multi-modal system.

Sources: [infer.py:156-217](), [infer.py:31-35]()

---

# Page: Demo Datasets

# Demo Datasets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [datasets/echomimicv3_demos/audios/demo_ch_man_01.WAV](datasets/echomimicv3_demos/audios/demo_ch_man_01.WAV)
- [datasets/echomimicv3_demos/audios/demo_ch_woman_04.WAV](datasets/echomimicv3_demos/audios/demo_ch_woman_04.WAV)
- [datasets/echomimicv3_demos/imgs/demo_ch_man_01.jpeg](datasets/echomimicv3_demos/imgs/demo_ch_man_01.jpeg)
- [datasets/echomimicv3_demos/imgs/demo_ch_woman_04.png](datasets/echomimicv3_demos/imgs/demo_ch_woman_04.png)
- [datasets/echomimicv3_demos/masks/demo_ch_man_01.npy](datasets/echomimicv3_demos/masks/demo_ch_man_01.npy)
- [datasets/echomimicv3_demos/masks/demo_ch_woman_04.npy](datasets/echomimicv3_demos/masks/demo_ch_woman_04.npy)
- [datasets/echomimicv3_demos/prompts/demo_ch_man_01.txt](datasets/echomimicv3_demos/prompts/demo_ch_man_01.txt)
- [datasets/echomimicv3_demos/prompts/demo_ch_woman_04.txt](datasets/echomimicv3_demos/prompts/demo_ch_woman_04.txt)

</details>



This document covers the demonstration datasets provided with EchoMimicV3 for testing and example usage. These datasets contain pre-prepared multi-modal inputs including text prompts, audio files, and face mask data that demonstrate the system's human animation generation capabilities.

For information about configuring inference parameters, see [Configuration Options](#4.1). For details about the core pipeline that processes these datasets, see [Core Pipeline](#3.1).

## Dataset Structure

The demo datasets are organized in the `datasets/echomimicv3_demos/` directory with separate subdirectories for each input modality required by the EchoMimicV3 system.

### Directory Organization

```mermaid
graph TD
    root["datasets/echomimicv3_demos/"]
    prompts["prompts/"]
    audios["audios/"]
    masks["masks/"]
    images["images/"]
    
    root --> prompts
    root --> audios  
    root --> masks
    root --> images
    
    prompts --> prompt1["demo_ch_man_01.txt"]
    prompts --> prompt2["demo_ch_woman_04.txt"]
    
    audios --> audio1["demo_ch_man_01.WAV"]
    audios --> audio2["demo_ch_woman_04.WAV"]
    
    masks --> mask1["demo_ch_man_01.npy"]
    masks --> mask2["demo_ch_woman_04.npy"]
```

**Sources:** [datasets/echomimicv3_demos/prompts/demo_ch_man_01.txt](), [datasets/echomimicv3_demos/prompts/demo_ch_woman_04.txt](), [datasets/echomimicv3_demos/masks/demo_ch_man_01.npy](), [datasets/echomimicv3_demos/masks/demo_ch_woman_04.npy](), [datasets/echomimicv3_demos/audios/demo_ch_man_01.WAV](), [datasets/echomimicv3_demos/audios/demo_ch_woman_04.WAV]()

## Data Types and Input Processing

The demo datasets provide examples of the four primary input modalities processed by the `WanFunInpaintAudioPipeline`:

### Input Modality Mapping

```mermaid
graph LR
    subgraph "Demo Dataset Files"
        txt_files["Text Prompts<br/>*.txt files"]
        wav_files["Audio Files<br/>*.WAV files"]  
        npy_files["Face Masks<br/>*.npy files"]
        img_files["Reference Images<br/>*.jpg/*.png files"]
    end
    
    subgraph "Pipeline Processing"
        text_enc["WanT5EncoderModel"]
        audio_enc["Wav2Vec2Model"]
        image_enc["CLIPModel"]  
        mask_proc["WanTransformer3D"]
    end
    
    subgraph "Core Models"
        pipeline["WanFunInpaintAudioPipeline"]
        transformer["WanTransformer3D"]
        vae["AutoencoderKLWan"]
    end
    
    txt_files --> text_enc
    wav_files --> audio_enc
    img_files --> image_enc
    npy_files --> mask_proc
    
    text_enc --> pipeline
    audio_enc --> pipeline
    image_enc --> pipeline
    mask_proc --> pipeline
    
    pipeline --> transformer
    transformer --> vae
```

**Sources:** [datasets/echomimicv3_demos/prompts/demo_ch_man_01.txt](), [datasets/echomimicv3_demos/audios/demo_ch_man_01.WAV](), [datasets/echomimicv3_demos/masks/demo_ch_man_01.npy]()

## File Formats and Content

### Text Prompts

Text prompt files contain detailed descriptions of human behavior and appearance for animation generation. These files use a structured format describing:

| Component | Description | Example Content |
|-----------|-------------|----------------|
| **Gestures** | Hand and finger movements | "Hands and Fingers Movements: The individual is actively gesturing with both hands" |
| **Body Positions** | Posture and positioning | "Body Positions and Posture: The person remains seated at a table" |
| **Face Expressions** | Facial expression changes | "Face Expressions Change: The individual appears to be speaking" |
| **Background** | Scene description | "Background: The background features a modern, tech-oriented setting" |
| **Clothing** | Attire details | "Clothing: The individual is wearing a dark-colored t-shirt" |

**Sources:** [datasets/echomimicv3_demos/prompts/demo_ch_man_01.txt:1](), [datasets/echomimicv3_demos/prompts/demo_ch_woman_04.txt:1]()

### Audio Files

Audio files are provided in WAV format with the following characteristics:

- **Format**: WAV (RIFF container)
- **Sample Rate**: 44.1kHz (standard rate for `Wav2Vec2Model` processing)
- **Channels**: Mono/Stereo support
- **Purpose**: Speech audio for lip-sync and vocal expression generation

**Sources:** [datasets/echomimicv3_demos/audios/demo_ch_man_01.WAV:1](), [datasets/echomimicv3_demos/audios/demo_ch_woman_04.WAV:1]()

### Face Mask Data

Face mask files are NumPy binary arrays containing facial landmark coordinates:

- **Format**: `.npy` (NumPy binary format)
- **Data Type**: `<i8` (64-bit signed integers)
- **Shape**: `(6,)` coordinate arrays
- **Purpose**: Facial region masking for targeted animation control

**Sources:** [datasets/echomimicv3_demos/masks/demo_ch_man_01.npy:1-2](), [datasets/echomimicv3_demos/masks/demo_ch_woman_04.npy:1-2]()

## Naming Convention

Demo dataset files follow a consistent naming pattern:

```
demo_[language]_[gender]_[index].[extension]
```

| Component | Values | Description |
|-----------|--------|-------------|
| `language` | `ch` (Chinese) | Language/locale identifier |
| `gender` | `man`, `woman` | Subject gender classification |  
| `index` | `01`, `04`, etc. | Sequential demo number |
| `extension` | `txt`, `WAV`, `npy`, `jpg`, `png` | File format identifier |

### Available Demo Sets

| Demo ID | Description | Files Available |
|---------|-------------|-----------------|
| `demo_ch_man_01` | Chinese male presenter | `txt`, `WAV`, `npy` |
| `demo_ch_woman_04` | Chinese female in studio setting | `txt`, `WAV`, `npy` |

**Sources:** [datasets/echomimicv3_demos/prompts/demo_ch_man_01.txt](), [datasets/echomimicv3_demos/prompts/demo_ch_woman_04.txt](), [datasets/echomimicv3_demos/audios/demo_ch_man_01.WAV](), [datasets/echomimicv3_demos/audios/demo_ch_woman_04.WAV](), [datasets/echomimicv3_demos/masks/demo_ch_man_01.npy](), [datasets/echomimicv3_demos/masks/demo_ch_woman_04.npy]()

## Usage in Inference Pipeline

The demo datasets serve as test inputs for the main inference script and can be loaded directly into the `WanFunInpaintAudioPipeline`:

```python
# Example usage pattern (referenced from pipeline architecture)
prompt_path = "datasets/echomimicv3_demos/prompts/demo_ch_man_01.txt"
audio_path = "datasets/echomimicv3_demos/audios/demo_ch_man_01.WAV"  
mask_path = "datasets/echomimicv3_demos/masks/demo_ch_man_01.npy"

# Files processed by respective encoders:
# - Text: WanT5EncoderModel
# - Audio: Wav2Vec2Model  
# - Masks: WanTransformer3D coordinate processing
```

These datasets provide complete multi-modal input examples for testing the full EchoMimicV3 generation pipeline from text and audio inputs to animated video outputs.

**Sources:** [datasets/echomimicv3_demos/prompts/demo_ch_man_01.txt](), [datasets/echomimicv3_demos/audios/demo_ch_man_01.WAV](), [datasets/echomimicv3_demos/masks/demo_ch_man_01.npy]()

---

# Page: Audio Samples

# Audio Samples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [datasets/echomimicv3_demos/audios/demo_ch_man_01.WAV](datasets/echomimicv3_demos/audios/demo_ch_man_01.WAV)
- [datasets/echomimicv3_demos/audios/demo_ch_woman_04.WAV](datasets/echomimicv3_demos/audios/demo_ch_woman_04.WAV)
- [datasets/echomimicv3_demos/audios/here put audio clips](datasets/echomimicv3_demos/audios/here put audio clips)

</details>



This document covers the audio samples provided in the EchoMimicV3 demonstration dataset, their format specifications, and their role in the human animation generation process. For information about other demo dataset components like reference images and masks, see [Reference Images](#4.2.2) and [Prompts and Masks](#4.2.3).

## Overview

The demo audio samples serve as input for testing and demonstrating EchoMimicV3's audio-driven human animation capabilities. These samples are processed by the `Wav2Vec2Model` audio encoder to extract speech features that drive lip synchronization and facial expressions in the generated animations.

## Dataset Structure

The audio samples are located in the demo dataset directory and follow a specific naming convention for different speaker characteristics.

### Demo Audio Dataset Structure

```mermaid
graph TB
    subgraph "datasets/echomimicv3_demos/audios/"
        A["demo_ch_woman_04.WAV"]
        B["here put audio clips"]
        C["Additional WAV files"]
    end
    
    subgraph "Audio Processing Pipeline"
        D["Wav2Vec2Model"]
        E["WanFunInpaintAudioPipeline"] 
        F["Audio CFG: 2-3"]
    end
    
    subgraph "Output"
        G["Lip Sync Features"]
        H["Facial Animation Data"]
    end
    
    A --> D
    C --> D
    D --> E
    F --> E
    E --> G
    E --> H
```

**Sources:** [datasets/echomimicv3_demos/audios/demo_ch_woman_04.WAV](), [datasets/echomimicv3_demos/audios/here put audio clips]()

## Audio File Format

The demonstration audio samples use the WAV format with specific technical specifications optimized for speech processing.

### Technical Specifications

| Property | Value | Purpose |
|----------|--------|---------|
| Format | RIFF WAV | Standard uncompressed audio format |
| Sample Rate | 16 kHz (typical) | Optimized for speech recognition |
| Bit Depth | 16-bit | Sufficient quality for speech analysis |
| Channels | Mono | Single channel for speech processing |
| Duration | Variable | Matches intended animation length |

### Audio Processing Flow

```mermaid
graph LR
    subgraph "Input Audio"
        A1["WAV File"]
        A2["RIFF Header"]
        A3["PCM Data"]
    end
    
    subgraph "Wav2Vec2Model Processing"
        B1["Audio Preprocessing"]
        B2["Feature Extraction"] 
        B3["Contextual Embeddings"]
    end
    
    subgraph "WanTransformer3D Integration"
        C1["Audio-Mask Model"]
        C2["Temporal Alignment"]
        C3["Lip Sync Generation"]
    end
    
    A1 --> B1
    A2 --> B1
    A3 --> B1
    B1 --> B2
    B2 --> B3
    B3 --> C1
    C1 --> C2
    C2 --> C3
```

**Sources:** [datasets/echomimicv3_demos/audios/demo_ch_woman_04.WAV:1-4]()

## Integration with Generation Pipeline

The audio samples integrate with EchoMimicV3's multi-modal processing through several key components that handle audio encoding and synchronization.

### Audio Pipeline Integration

```mermaid
graph TD
    subgraph "Demo Audio Input"
        D1["demo_ch_woman_04.WAV"]
        D2["Audio Sample Rate: 16kHz"]
        D3["Mono Channel PCM"]
    end
    
    subgraph "Audio Encoder Stack"
        E1["wav2vec2-base"]
        E2["WanT5EncoderModel"] 
        E3["Audio Feature Extraction"]
    end
    
    subgraph "Multi-Modal Fusion"
        F1["WanFunInpaintAudioPipeline"]
        F2["Audio CFG: 2-3"]
        F3["WanTransformer3D"]
    end
    
    subgraph "Synchronization Output"
        G1["Lip Movement Vectors"]
        G2["Facial Expression Maps"]
        G3["Temporal Alignment Data"]
    end
    
    D1 --> E1
    D2 --> E3
    D3 --> E3
    E1 --> F1
    E2 --> F1
    E3 --> F1
    F2 --> F3
    F1 --> F3
    F3 --> G1
    F3 --> G2
    F3 --> G3
```

**Sources:** [datasets/echomimicv3_demos/audios/demo_ch_woman_04.WAV:1]()

## Configuration Parameters

Audio processing behavior is controlled by several key parameters that affect the quality and characteristics of the generated lip synchronization.

### Audio CFG Settings

| Parameter | Range | Effect | Usage |
|-----------|--------|--------|--------|
| Audio CFG | 2-3 | Lip sync quality control | Higher values = stricter audio-visual alignment |
| Sampling Steps | 5 | Talking head optimization | Reduced steps for head-only animations |
| Long Video CFG | Custom | Extended sequence handling | For audio longer than 138 frames |

### Processing Configuration

```mermaid
graph LR
    subgraph "Audio Input Configuration"
        A1["Sample Rate Check"]
        A2["Duration Validation"] 
        A3["Format Verification"]
    end
    
    subgraph "Processing Parameters"
        B1["Audio CFG: 2-3"]
        B2["TeaCache: 0-0.1"]
        B3["Sampling Steps"]
    end
    
    subgraph "Output Quality Control"
        C1["Lip Sync Precision"]
        C2["Temporal Consistency"]
        C3["Audio-Visual Alignment"]
    end
    
    A1 --> B1
    A2 --> B3
    A3 --> B2
    B1 --> C1
    B2 --> C2
    B3 --> C3
```

**Sources:** [datasets/echomimicv3_demos/audios/demo_ch_woman_04.WAV]()

## Usage in Inference

The demo audio samples serve as reference inputs for testing various aspects of the animation generation pipeline, from basic lip sync to complex emotional expression mapping.

### Typical Inference Workflow

```mermaid
sequenceDiagram
    participant U as "User/infer.py"
    participant D as "Demo Dataset"
    participant W as "Wav2Vec2Model" 
    participant P as "WanFunInpaintAudioPipeline"
    participant T as "WanTransformer3D"
    
    U->>D: Load demo_ch_woman_04.WAV
    D->>W: Audio data stream
    W->>W: Extract speech features
    W->>P: Audio embeddings
    P->>T: Multi-modal input
    T->>T: Generate lip sync
    T->>U: Animation output
```

**Sources:** [datasets/echomimicv3_demos/audios/demo_ch_woman_04.WAV:1](), [datasets/echomimicv3_demos/audios/here put audio clips:1-2]()

The demo audio samples provide a standardized foundation for testing EchoMimicV3's audio-driven animation capabilities, ensuring consistent results across different deployment scenarios and hardware configurations.

---

# Page: Reference Images

# Reference Images

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [datasets/echomimicv3_demos/imgs/demo_ch_man_01.jpeg](datasets/echomimicv3_demos/imgs/demo_ch_man_01.jpeg)
- [datasets/echomimicv3_demos/imgs/demo_ch_woman_04.png](datasets/echomimicv3_demos/imgs/demo_ch_woman_04.png)
- [datasets/echomimicv3_demos/imgs/here put reference images](datasets/echomimicv3_demos/imgs/here put reference images)

</details>



This page documents the reference images used as input to the EchoMimicV3 human animation generation system. Reference images serve as the visual foundation for generating animated talking head and body videos, providing the facial appearance and pose information that guides the animation process.

For information about audio inputs, see [Audio Samples](#4.2.1). For text prompts and face mask data, see [Prompts and Masks](#4.2.3).

## Purpose and Role

Reference images in EchoMimicV3 provide the visual identity and appearance characteristics for generated animations. These images undergo feature extraction through the CLIP image encoder and are combined with audio and text inputs to produce synchronized human animations.

The system supports both portrait-style talking head animations and semi-body talking animations, depending on the reference image content and configuration parameters.

## Image Processing Pipeline

The following diagram shows how reference images flow through the EchoMimicV3 processing pipeline:

```mermaid
graph TD
    subgraph "Reference Image Input"
        A["Reference Images<br/>(JPEG/PNG)"]
        B["datasets/echomimicv3_demos/imgs/"]
    end
    
    subgraph "Feature Extraction"
        C["CLIPModel<br/>Image Encoder"]
        D["Image Features<br/>Tensor Output"]
    end
    
    subgraph "Core Processing Pipeline"
        E["WanFunInpaintAudio<br/>Pipeline"]
        F["WanTransformer3D<br/>Audio-Mask Model"]
        G["AutoencoderKLWan<br/>VAE Decoder"]
    end
    
    subgraph "Output Generation"
        H["Generated Animation<br/>MP4 Video"]
    end
    
    A --> C
    B --> A
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    
    style A fill:#fff3e0
    style C fill:#e1f5fe
    style H fill:#e8f5e8
```

Sources: High-level system architecture diagrams, `src/models/` directory structure

## Demo Dataset Structure

The demo reference images are organized in a specific directory structure within the EchoMimicV3 dataset:

```mermaid
graph TD
    A["datasets/echomimicv3_demos/"] --> B["imgs/"]
    B --> C["demo_ch_man_01.jpeg"]
    B --> D["here put reference images"]
    B --> E["Additional demo images..."]
    
    subgraph "Image Processing"
        F["Image Loading<br/>PIL/OpenCV"]
        G["Preprocessing<br/>Resize/Normalize"]
        H["CLIP Encoding<br/>Feature Extraction"]
    end
    
    C --> F
    E --> F
    F --> G
    G --> H
```

Sources: [datasets/echomimicv3_demos/imgs/demo_ch_man_01.jpeg](), [datasets/echomimicv3_demos/imgs/here put reference images]()

## File Format Requirements

| Attribute | Specification |
|-----------|---------------|
| **Formats** | JPEG, PNG |
| **Encoding** | RGB color space |
| **Resolution** | Variable (auto-resized during preprocessing) |
| **Aspect Ratio** | Portrait orientation recommended for talking heads |
| **Content** | Clear facial features, minimal occlusion |

## Demo Images Overview

The demo dataset includes sample reference images for testing and demonstration purposes:

| Image File | Description | Use Case |
|------------|-------------|----------|
| `demo_ch_man_01.jpeg` | Chinese male portrait | Talking head animation demo |
| Additional files | Various demographics and poses | Extended testing scenarios |

The placeholder file `here put reference images` indicates where users can add their own reference images for custom animations.

## Integration with Processing Components

Reference images integrate with multiple system components during the generation process:

```mermaid
graph LR
    subgraph "Input Processing"
        A["Reference Image<br/>Input File"]
        B["Image Preprocessing<br/>Utils"]
    end
    
    subgraph "Feature Extraction"
        C["CLIPModel"]
        D["Image Features<br/>Tensor"]
    end
    
    subgraph "Multi-Modal Fusion"
        E["WanFunInpaintAudioPipeline"]
        F["Audio Features"]
        G["Text Features"]
        H["Mask Data"]
    end
    
    subgraph "Generation"
        I["WanTransformer3D"]
        J["VAE Decoding"]
        K["Output Video"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    
    F --> E
    G --> E
    H --> E
    
    E --> I
    I --> J
    J --> K
```

Sources: Core pipeline documentation, model architecture specifications

## Usage Guidelines

### Image Selection Criteria

1. **Facial Clarity**: Choose images with clear, unobstructed facial features
2. **Lighting**: Prefer well-lit images with even illumination
3. **Pose**: Front-facing or slight angle poses work best
4. **Resolution**: Higher resolution images generally produce better results
5. **Background**: Simple or neutral backgrounds reduce processing complexity

### Configuration Parameters

Reference images are processed alongside other configuration parameters:

- **Image CFG**: Guidance scale for image conditioning (typically 2-6)
- **Sampling Steps**: 5 steps for talking head, 15-25 for talking body
- **Long Video Support**: Enhanced processing for sequences >138 frames

### File Organization

Store reference images in the designated directory structure:

```
datasets/echomimicv3_demos/imgs/
├── demo_ch_man_01.jpeg          # Example demo image
├── your_custom_image_01.jpeg    # Custom reference images
├── your_custom_image_02.png     # Additional formats supported
└── here put reference images    # Placeholder/instruction file
```

## Technical Specifications

The reference image processing utilizes several key components:

- **CLIP Model**: Pre-trained vision-language model for feature extraction
- **Preprocessing Pipeline**: Handles resizing, normalization, and tensor conversion
- **Multi-Modal Fusion**: Combines image features with audio and text embeddings
- **Memory Optimization**: Supports efficient processing through FSDP and distributed inference

Sources: [datasets/echomimicv3_demos/imgs/demo_ch_man_01.jpeg](), [datasets/echomimicv3_demos/imgs/here put reference images](), system architecture documentation

---

# Page: Prompts and Masks

# Prompts and Masks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [datasets/echomimicv3_demos/masks/demo_ch_man_01.npy](datasets/echomimicv3_demos/masks/demo_ch_man_01.npy)
- [datasets/echomimicv3_demos/masks/demo_ch_woman_04.npy](datasets/echomimicv3_demos/masks/demo_ch_woman_04.npy)
- [datasets/echomimicv3_demos/masks/here put face masks](datasets/echomimicv3_demos/masks/here put face masks)
- [datasets/echomimicv3_demos/prompts/demo_ch_man_01.txt](datasets/echomimicv3_demos/prompts/demo_ch_man_01.txt)
- [datasets/echomimicv3_demos/prompts/demo_ch_woman_04.txt](datasets/echomimicv3_demos/prompts/demo_ch_woman_04.txt)

</details>



This document covers the text prompts and face mask data used as control inputs for EchoMimicV3 animation generation. Text prompts provide detailed descriptions of desired gestures, expressions, and movements, while face masks define spatial regions for face-specific processing. These inputs work together with audio samples (see [4.2.1](#4.2.1)) and reference images (see [4.2.2](#4.2.2)) to control the animation generation process.

## Text Prompt Structure

Text prompts in EchoMimicV3 follow a structured format that describes multiple aspects of the desired animation in detail. The prompts are organized into specific categories that correspond to different aspects of human movement and appearance.

### Prompt Categories

The demonstration prompts contain the following structured sections:

| Category | Description | Purpose |
|----------|-------------|---------|
| **Gesture, Body, Face Expressions and Movements** | Primary section containing movement descriptions | Controls animation dynamics |
| **Hands and Fingers Movements** | Detailed hand gesture descriptions | Fine-grained hand animation control |
| **Body Positions and Posture** | Torso and overall body positioning | Body pose and stability |
| **Body Coverage in Frame** | Visibility and framing information | Camera composition guidance |
| **Face Expressions Change** | Facial expression descriptions | Facial animation control |
| **Eyes Movement** | Eye gaze and movement patterns | Eye animation specificity |
| **Head Movement** | Head positioning and motion | Head pose control |
| **Jewelry/Accessories** | Descriptive details of worn items | Visual consistency |
| **Background** | Scene and environment description | Context setting |
| **Clothing** | Apparel and styling details | Visual appearance |
| **Overall Description** | Summary and context | High-level animation intent |

### Example Prompt Analysis

The demo prompts demonstrate comprehensive movement descriptions. For instance, `demo_ch_man_01.txt` describes:

- **Hand gestures**: "Hands are open with palms facing up, fingers slightly spread apart"
- **Progressive movement**: "Hands move closer together, fingers interlocking briefly before spreading out again"
- **Contextual behavior**: "Individual appears to be speaking or explaining something"
- **Environmental context**: "Modern, tech-oriented setting with shelves holding various items"

**Prompt Input Flow Diagram**
```mermaid
flowchart TD
    PromptFile["demo_ch_man_01.txt<br/>demo_ch_woman_04.txt"]
    TextContent["Text Content"]
    Categories["Structured Categories"]
    
    subgraph "Prompt Categories"
        Gestures["Hands and Fingers Movements"]
        Body["Body Positions and Posture"]
        Face["Face Expressions Change"]
        Eyes["Eyes Movement"]
        Head["Head Movement"]
        Context["Background/Clothing/Overall"]
    end
    
    subgraph "Text Processing Pipeline"
        Tokenizer["T5 Tokenizer"]
        TextEncoder["WanT5EncoderModel"]
        TextEmbeddings["Text Embeddings"]
    end
    
    subgraph "Animation Control"
        Pipeline["WanFunInpaintAudioPipeline"]
        Generation["Animation Generation"]
    end
    
    PromptFile --> TextContent
    TextContent --> Categories
    Categories --> Gestures
    Categories --> Body
    Categories --> Face
    Categories --> Eyes
    Categories --> Head
    Categories --> Context
    
    Categories --> Tokenizer
    Tokenizer --> TextEncoder
    TextEncoder --> TextEmbeddings
    TextEmbeddings --> Pipeline
    Pipeline --> Generation
```

Sources: [datasets/echomimicv3_demos/prompts/demo_ch_man_01.txt:1-1](), [datasets/echomimicv3_demos/prompts/demo_ch_woman_04.txt:1-1]()

## Face Mask Data Format

Face masks are stored as NumPy arrays containing coordinate information for face region processing. These masks define spatial boundaries and reference points for face-specific animation control.

### Mask Data Structure

The demonstration mask files use the following format:

| Property | Value | Description |
|----------|-------|-------------|
| **File Format** | `.npy` | NumPy binary format |
| **Data Type** | `<i8` | 64-bit signed integer |
| **Array Shape** | `(6,)` | Six-element coordinate array |
| **Fortran Order** | `False` | C-style memory layout |

### Coordinate System

Each mask file contains a 6-element array representing face region coordinates. The coordinate values observed in the demo files:

**demo_ch_man_01.npy coordinates:**
- Values: [69, 229, 79, 0, 229, 0] (approximate, from binary data)

**demo_ch_woman_04.npy coordinates:** 
- Values: [119, 180, 44, 180, 180, 0] (approximate, from binary data)

These coordinates likely represent bounding box parameters (x, y, width, height) or landmark points for face region identification.

**Mask Data Processing Flow**
```mermaid
flowchart TD
    MaskFiles["demo_ch_man_01.npy<br/>demo_ch_woman_04.npy"]
    NumpyLoader["np.load()"]
    CoordinateArray["6-element int64 array"]
    
    subgraph "Coordinate Interpretation"
        BoundingBox["Face Bounding Box"]
        LandmarkPoints["Face Landmark Points"]
        RegionMask["Spatial Region Mask"]
    end
    
    subgraph "Pipeline Integration"
        MaskProcessor["Face Mask Processor"]
        WanTransformer3D["WanTransformer3D"]
        SpatialAttention["Spatial Attention Mechanism"]
    end
    
    subgraph "Animation Control"
        FaceRegion["Face Region Targeting"]
        ExpressionControl["Expression Control"]
        LipSync["Lip Synchronization"]
    end
    
    MaskFiles --> NumpyLoader
    NumpyLoader --> CoordinateArray
    CoordinateArray --> BoundingBox
    CoordinateArray --> LandmarkPoints
    CoordinateArray --> RegionMask
    
    BoundingBox --> MaskProcessor
    LandmarkPoints --> MaskProcessor
    RegionMask --> MaskProcessor
    
    MaskProcessor --> WanTransformer3D
    WanTransformer3D --> SpatialAttention
    SpatialAttention --> FaceRegion
    SpatialAttention --> ExpressionControl
    SpatialAttention --> LipSync
```

Sources: [datasets/echomimicv3_demos/masks/demo_ch_man_01.npy:1-2](), [datasets/echomimicv3_demos/masks/demo_ch_woman_04.npy:1-2]()

## Integration with Animation Pipeline

Text prompts and face masks work together as control inputs to the `WanFunInpaintAudioPipeline`. The prompts provide semantic guidance while masks provide spatial constraints for face-specific processing.

### Multi-Modal Control Flow

**Combined Input Processing Architecture**
```mermaid
flowchart TD
    subgraph "Input Sources"
        TextPrompt["Text Prompt Files<br/>(.txt)"]
        FaceMasks["Face Mask Arrays<br/>(.npy)"]
        AudioInput["Audio Samples<br/>(.wav)"]
        RefImages["Reference Images<br/>(.jpg/.png)"]
    end
    
    subgraph "Feature Extraction"
        T5Encoder["WanT5EncoderModel<br/>Text → Embeddings"]
        MaskLoader["np.load()<br/>Coordinates → Array"]
        Wav2Vec["Wav2Vec2Model<br/>Audio → Features"]
        CLIPEncoder["CLIPModel<br/>Image → Features"]
    end
    
    subgraph "Attention Mechanisms"
        TextAttention["Text-guided Attention"]
        SpatialAttention["Mask-guided Spatial Attention"]
        AudioAttention["Audio-visual Attention"]
        CrossModalAttention["Cross-modal Fusion"]
    end
    
    subgraph "Generation Control"
        WanTransformer["WanTransformer3D<br/>Audio-Mask Model"]
        VAEDecoder["AutoencoderKLWan<br/>Latent → Video"]
        OutputVideo["Generated Animation"]
    end
    
    TextPrompt --> T5Encoder
    FaceMasks --> MaskLoader
    AudioInput --> Wav2Vec
    RefImages --> CLIPEncoder
    
    T5Encoder --> TextAttention
    MaskLoader --> SpatialAttention
    Wav2Vec --> AudioAttention
    CLIPEncoder --> CrossModalAttention
    
    TextAttention --> WanTransformer
    SpatialAttention --> WanTransformer
    AudioAttention --> WanTransformer
    CrossModalAttention --> WanTransformer
    
    WanTransformer --> VAEDecoder
    VAEDecoder --> OutputVideo
```

Sources: [datasets/echomimicv3_demos/prompts/demo_ch_man_01.txt:1-1](), [datasets/echomimicv3_demos/masks/demo_ch_man_01.npy:1-2]()

### Control Parameter Relationships

The combination of prompts and masks enables fine-grained control over different aspects of animation generation:

| Control Type | Prompt Contribution | Mask Contribution | Combined Effect |
|--------------|-------------------|-------------------|-----------------|
| **Facial Expressions** | Semantic expression description | Face region boundaries | Targeted facial animation |
| **Lip Synchronization** | Speech context and mouth movements | Mouth region coordinates | Audio-visual lip sync |
| **Eye Movements** | Gaze direction and patterns | Eye region coordinates | Precise eye animation |
| **Head Positioning** | Head movement descriptions | Head boundary definition | Controlled head motion |
| **Gesture Consistency** | Hand and body gesture details | Face stability reference | Coordinated full-body animation |

The mask data provides spatial constraints that ensure face-specific processing occurs in the correct regions, while text prompts provide the semantic guidance for what should happen in those regions.

## Demo Dataset Structure

The demonstration dataset provides paired examples showing how prompts and masks work together for different subjects and scenarios.

**Demo Dataset Organization**
```mermaid
flowchart TD
    DemoRoot["datasets/echomimicv3_demos/"]
    
    subgraph "Prompts Directory"
        PromptsDir["prompts/"]
        ManPrompt["demo_ch_man_01.txt"]
        WomanPrompt["demo_ch_woman_04.txt"]
    end
    
    subgraph "Masks Directory"
        MasksDir["masks/"]
        ManMask["demo_ch_man_01.npy"]
        WomanMask["demo_ch_woman_04.npy"]
        MaskPlaceholder["here put face masks"]
    end
    
    subgraph "Paired Examples"
        Example1["Chinese Male Demo<br/>Gesturing + Tech Context"]
        Example2["Chinese Female Demo<br/>Professional + Studio Setting"]
    end
    
    DemoRoot --> PromptsDir
    DemoRoot --> MasksDir
    
    PromptsDir --> ManPrompt
    PromptsDir --> WomanPrompt
    
    MasksDir --> ManMask
    MasksDir --> WomanMask
    MasksDir --> MaskPlaceholder
    
    ManPrompt -.->|"Paired with"| ManMask
    WomanPrompt -.->|"Paired with"| WomanMask
    
    ManPrompt --> Example1
    ManMask --> Example1
    WomanPrompt --> Example2
    WomanMask --> Example2
```

Sources: [datasets/echomimicv3_demos/prompts/demo_ch_man_01.txt:1-1](), [datasets/echomimicv3_demos/masks/demo_ch_man_01.npy:1-2](), [datasets/echomimicv3_demos/masks/here put face masks:1-2]()

The paired structure ensures that each text prompt has a corresponding face mask, enabling consistent control over both semantic content and spatial processing for each demonstration scenario.

---

# Page: Distributed Training

# Distributed Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/dist/__init__.py](src/dist/__init__.py)
- [src/dist/fsdp.py](src/dist/fsdp.py)
- [src/dist/wan_xfuser.py](src/dist/wan_xfuser.py)

</details>



This document covers the distributed training capabilities of EchoMimicV3, including multi-GPU setup, model sharding strategies, and sequence parallelism optimizations for efficient training and inference on large-scale hardware. The system supports both FSDP (Fully Sharded Data Parallel) for model parameter distribution and advanced sequence parallelism techniques through xFuser/pai_fuser integration.

For information about inference optimization techniques like TeaCache, see [Optimization Techniques](#5.2). For general multi-GPU setup instructions, see [Multi-GPU Setup](#5.1).

## Distributed Training Architecture

EchoMimicV3 implements a multi-layered distributed training system that combines model parallelism and data parallelism strategies to handle the 1.3B parameter model efficiently across multiple GPUs.

### Distributed Training Stack

```mermaid
graph TB
    subgraph "Application Layer"
        WAN["WanTransformer3D"]
        VAE["AutoencoderKLWan"]
        PIPELINE["WanFunInpaintAudioPipeline"]
    end
    
    subgraph "Distributed Framework Layer"
        FSDP_MODULE["shard_model()"]
        XFUSER_MODULE["xFuserLongContextAttention"]
        PARALLEL_VAE["parallel_magvit_vae"]
    end
    
    subgraph "Parallelism Strategies"
        FSDP_SHARD["FSDP Model Sharding"]
        SEQ_PAR["Sequence Parallelism"]
        RING_PAR["Ring Parallelism"]
        ULYSSES_PAR["Ulysses Parallelism"]
    end
    
    subgraph "Infrastructure Layer"
        PAI_FUSER["pai_fuser"]
        XFUSER["xfuser"]
        TORCH_DIST["torch.distributed"]
        NCCL["NCCL Backend"]
    end
    
    WAN --> FSDP_MODULE
    VAE --> PARALLEL_VAE
    PIPELINE --> XFUSER_MODULE
    
    FSDP_MODULE --> FSDP_SHARD
    XFUSER_MODULE --> SEQ_PAR
    XFUSER_MODULE --> RING_PAR
    XFUSER_MODULE --> ULYSSES_PAR
    
    FSDP_SHARD --> TORCH_DIST
    SEQ_PAR --> PAI_FUSER
    SEQ_PAR --> XFUSER
    RING_PAR --> PAI_FUSER
    ULYSSES_PAR --> PAI_FUSER
    
    TORCH_DIST --> NCCL
    PAI_FUSER --> NCCL
    XFUSER --> NCCL
```

Sources: [src/dist/__init__.py:1-63](), [src/dist/fsdp.py:1-42](), [src/dist/wan_xfuser.py:1-105]()

## FSDP Model Sharding

The system uses PyTorch's Fully Sharded Data Parallel (FSDP) to distribute model parameters across multiple GPUs, reducing memory requirements per device while maintaining training efficiency.

### FSDP Configuration

```mermaid
graph LR
    subgraph "Model Sharding Process"
        MODEL["Original Model"]
        WRAP_POLICY["lambda_auto_wrap_policy"]
        MIXED_PRECISION["MixedPrecision Config"]
        SHARDED_MODEL["FSDP Wrapped Model"]
    end
    
    subgraph "Sharding Strategy"
        FULL_SHARD["FULL_SHARD"]
        SHARD_GRAD_OP["SHARD_GRAD_OP"]
        NO_SHARD["NO_SHARD"]
    end
    
    subgraph "Precision Settings"
        PARAM_DTYPE["param_dtype: bfloat16"]
        REDUCE_DTYPE["reduce_dtype: float32"]
        BUFFER_DTYPE["buffer_dtype: float32"]
    end
    
    MODEL --> WRAP_POLICY
    WRAP_POLICY --> MIXED_PRECISION
    MIXED_PRECISION --> SHARDED_MODEL
    
    FULL_SHARD --> SHARDED_MODEL
    
    PARAM_DTYPE --> MIXED_PRECISION
    REDUCE_DTYPE --> MIXED_PRECISION
    BUFFER_DTYPE --> MIXED_PRECISION
```

The `shard_model` function in [src/dist/fsdp.py:12-34]() configures FSDP with the following key parameters:

| Parameter | Default Value | Purpose |
|-----------|---------------|---------|
| `param_dtype` | `torch.bfloat16` | Model parameter precision |
| `reduce_dtype` | `torch.float32` | Gradient reduction precision |
| `buffer_dtype` | `torch.float32` | Buffer precision |
| `sharding_strategy` | `FULL_SHARD` | How parameters are distributed |
| `auto_wrap_policy` | `lambda_auto_wrap_policy` | Which modules to wrap |

The auto-wrap policy specifically targets `model.blocks` for wrapping, ensuring that transformer blocks are individually sharded across devices.

Sources: [src/dist/fsdp.py:12-34]()

## Sequence Parallelism Integration

EchoMimicV3 integrates with xFuser and pai_fuser libraries to enable advanced sequence parallelism for handling long video sequences that exceed single GPU memory capacity.

### xFuser Integration Architecture

```mermaid
graph TB
    subgraph "Sequence Parallelism Setup"
        INIT_DIST["init_distributed_environment()"]
        INIT_MODEL_PAR["initialize_model_parallel()"]
        SET_DEVICES["set_multi_gpus_devices()"]
    end
    
    subgraph "Parallelism Degrees"
        RING_DEGREE["ring_degree"]
        ULYSSES_DEGREE["ulysses_degree"]
        SEQ_PAR_DEGREE["sequence_parallel_degree"]
    end
    
    subgraph "Distributed Groups"
        SP_GROUP["get_sp_group()"]
        WORLD_GROUP["get_world_group()"]
        SP_RANK["get_sequence_parallel_rank()"]
        SP_WORLD_SIZE["get_sequence_parallel_world_size()"]
    end
    
    subgraph "Long Context Attention"
        LONG_CTX_ATTN["xFuserLongContextAttention"]
        ROPE_APPLY["rope_apply()"]
        USP_ATTN["usp_attn_forward()"]
    end
    
    SET_DEVICES --> INIT_DIST
    INIT_DIST --> INIT_MODEL_PAR
    
    RING_DEGREE --> INIT_MODEL_PAR
    ULYSSES_DEGREE --> INIT_MODEL_PAR
    SEQ_PAR_DEGREE --> INIT_MODEL_PAR
    
    INIT_MODEL_PAR --> SP_GROUP
    INIT_MODEL_PAR --> WORLD_GROUP
    
    SP_GROUP --> LONG_CTX_ATTN
    SP_RANK --> ROPE_APPLY
    SP_WORLD_SIZE --> ROPE_APPLY
    
    ROPE_APPLY --> USP_ATTN
    LONG_CTX_ATTN --> USP_ATTN
```

The system supports two main parallelism strategies:

1. **Ring Parallelism**: Distributes sequence chunks across GPUs in a ring topology
2. **Ulysses Parallelism**: Splits attention heads across multiple GPUs

Sources: [src/dist/__init__.py:43-62](), [src/dist/wan_xfuser.py:62-105]()

## Multi-GPU Device Configuration

The `set_multi_gpus_devices` function handles the initialization of distributed training environments with specific parallelism degrees.

### Device Setup Process

```mermaid
flowchart TD
    START["set_multi_gpus_devices(ulysses_degree, ring_degree)"]
    
    CHECK_PARALLEL{"ulysses_degree > 1 OR ring_degree > 1?"}
    
    CHECK_XFUSER{"get_sp_group is None?"}
    RAISE_ERROR["Raise RuntimeError: xfuser not installed"]
    
    INIT_PROCESS_GROUP["dist.init_process_group('nccl')"]
    VALIDATE_WORLD_SIZE["Validate: world_size == ring_degree * ulysses_degree"]
    
    INIT_DISTRIBUTED["init_distributed_environment(rank, world_size)"]
    INIT_MODEL_PARALLEL["initialize_model_parallel(...)"]
    
    SET_CUDA_DEVICE["device = torch.device(f'cuda:{local_rank}')"]
    SET_DEFAULT_DEVICE["device = 'cuda'"]
    
    RETURN_DEVICE["return device"]
    
    START --> CHECK_PARALLEL
    CHECK_PARALLEL -->|Yes| CHECK_XFUSER
    CHECK_PARALLEL -->|No| SET_DEFAULT_DEVICE
    
    CHECK_XFUSER -->|Yes| RAISE_ERROR
    CHECK_XFUSER -->|No| INIT_PROCESS_GROUP
    
    INIT_PROCESS_GROUP --> VALIDATE_WORLD_SIZE
    VALIDATE_WORLD_SIZE --> INIT_DISTRIBUTED
    INIT_DISTRIBUTED --> INIT_MODEL_PARALLEL
    INIT_MODEL_PARALLEL --> SET_CUDA_DEVICE
    
    SET_CUDA_DEVICE --> RETURN_DEVICE
    SET_DEFAULT_DEVICE --> RETURN_DEVICE
```

The function performs the following validation:
- Ensures `world_size == ring_degree * ulysses_degree`
- Verifies xFuser is installed when parallelism is enabled
- Sets up NCCL backend for GPU communication

Sources: [src/dist/__init__.py:43-62]()

## RoPE (Rotary Position Embedding) in Distributed Context

The system implements custom RoPE application optimized for sequence parallelism, handling position embeddings across distributed sequence chunks.

### Distributed RoPE Implementation

The `rope_apply` function in [src/dist/wan_xfuser.py:22-60]() implements RoPE with sequence parallelism awareness:

```mermaid
graph LR
    subgraph "Input Processing"
        INPUT_X["x: [B, L, N, C]"]
        GRID_SIZES["grid_sizes: [B, 3]"]
        FREQS["freqs: [M, C//2]"]
    end
    
    subgraph "Sequence Parallelism"
        SP_SIZE["get_sequence_parallel_world_size()"]
        SP_RANK["get_sequence_parallel_rank()"]
        PAD_FREQS["pad_freqs(freqs, s * sp_size)"]
    end
    
    subgraph "RoPE Application"
        SPLIT_FREQS["freqs.split([...], dim=1)"]
        VIEW_COMPLEX["torch.view_as_complex(x_i)"]
        APPLY_ROPE["x_i * freqs_i_rank"]
        VIEW_REAL["torch.view_as_real(...)"]
    end
    
    INPUT_X --> VIEW_COMPLEX
    GRID_SIZES --> SPLIT_FREQS
    FREQS --> PAD_FREQS
    
    SP_SIZE --> PAD_FREQS
    SP_RANK --> APPLY_ROPE
    PAD_FREQS --> APPLY_ROPE
    
    SPLIT_FREQS --> APPLY_ROPE
    VIEW_COMPLEX --> APPLY_ROPE
    APPLY_ROPE --> VIEW_REAL
```

Key features of the distributed RoPE implementation:
- Pads frequency tensors to accommodate sequence parallelism
- Calculates rank-specific frequency slices for each GPU
- Maintains position embedding consistency across distributed sequences

Sources: [src/dist/wan_xfuser.py:22-60]()

## Memory Management and Cleanup

The FSDP implementation includes memory management utilities for efficient cleanup of distributed models.

### Model Memory Cleanup

The `free_model` function in [src/dist/fsdp.py:36-42]() performs comprehensive cleanup:

1. **FSDP Handle Cleanup**: Frees storage for FSDP flat parameters
2. **Model Deletion**: Removes model references
3. **Garbage Collection**: Triggers Python garbage collection
4. **CUDA Cache Clear**: Empties CUDA memory cache

```python
# Example cleanup process
for m in model.modules():
    if isinstance(m, FSDP):
        _free_storage(m._handle.flat_param.data)
del model
gc.collect()
torch.cuda.empty_cache()
```

Sources: [src/dist/fsdp.py:36-42]()

## Fallback Mechanisms

The distributed training system includes robust fallback mechanisms when xFuser dependencies are unavailable:

### Library Import Fallback

```mermaid
graph TD
    TRY_PAI_FUSER["try: import pai_fuser"]
    TRY_XFUSER["except: try import xfuser"]
    SET_NONE["except: set functions to None"]
    
    PARALLEL_MAGVIT_TRY["try: from pai_fuser.core import parallel_magvit_vae"]
    PARALLEL_MAGVIT_FALLBACK["except: define dummy decorator"]
    
    TRY_PAI_FUSER --> TRY_XFUSER
    TRY_XFUSER --> SET_NONE
    
    TRY_PAI_FUSER --> PARALLEL_MAGVIT_TRY
    PARALLEL_MAGVIT_TRY --> PARALLEL_MAGVIT_FALLBACK
```

When xFuser libraries are unavailable, the system gracefully degrades:
- Sets distributed functions to `None`
- Provides dummy implementations for decorators
- Allows single-GPU operation without distributed features

Sources: [src/dist/__init__.py:6-41]()

---

# Page: Multi-GPU Setup

# Multi-GPU Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/dist/__init__.py](src/dist/__init__.py)
- [src/dist/fsdp.py](src/dist/fsdp.py)
- [src/dist/wan_xfuser.py](src/dist/wan_xfuser.py)

</details>



This document covers the multi-GPU distributed computing capabilities of EchoMimicV3, including model sharding, sequence parallelism, and distributed inference setup. The system supports both training and inference across multiple GPUs using advanced parallelism strategies.

For information about performance optimization techniques like TeaCache, see [Optimization Techniques](#5.2).

## Supported Parallelism Strategies

EchoMimicV3 implements multiple parallelism approaches to enable efficient multi-GPU operation:

| Strategy | Purpose | Implementation |
|----------|---------|----------------|
| **FSDP (Fully Sharded Data Parallel)** | Memory-efficient model parameter sharding | `shard_model()` function |
| **Ring Attention** | Distributed attention computation | `xFuserLongContextAttention` |
| **Ulysses Attention** | Sequence dimension parallelism | `usp_attn_forward()` |
| **Sequence Parallelism** | Long context processing across GPUs | `get_sequence_parallel_world_size()` |

The system automatically detects and uses either `pai_fuser` or `xfuser` backends for distributed operations.

Sources: [src/dist/__init__.py:1-63](), [src/dist/fsdp.py:1-42]()

## Multi-GPU Device Setup Flow

```mermaid
graph TD
    A["set_multi_gpus_devices()"] --> B{"ulysses_degree > 1 OR ring_degree > 1?"}
    B -->|Yes| C["dist.init_process_group('nccl')"]
    B -->|No| D["device = 'cuda'"]
    
    C --> E["init_distributed_environment()"]
    E --> F["initialize_model_parallel()"]
    F --> G["device = torch.device(f'cuda:{get_world_group().local_rank}')"]
    
    G --> H["Distributed Setup Complete"]
    D --> I["Single GPU Setup"]
    
    subgraph "Validation"
        J["assert dist.get_world_size() == ring_degree * ulysses_degree"]
    end
    
    C --> J
    J --> E
    
    subgraph "Backend Detection"
        K["try: import pai_fuser"]
        L["except: import xfuser"]
        M["except: fallback to None"]
    end
    
    A --> K
    K --> L
    L --> M
```

Sources: [src/dist/__init__.py:43-62](), [src/dist/__init__.py:6-31]()

## FSDP Model Sharding

The `shard_model()` function implements Fully Sharded Data Parallel for memory-efficient distributed training:

```mermaid
graph TD
    A["shard_model()"] --> B["FSDP()"]
    B --> C["lambda_auto_wrap_policy"]
    B --> D["MixedPrecision"]
    B --> E["ShardingStrategy.FULL_SHARD"]
    
    subgraph "Input Parameters"
        F["model: torch.nn.Module"]
        G["device_id: int"]
        H["param_dtype: torch.bfloat16"]
        I["reduce_dtype: torch.float32"]
        J["buffer_dtype: torch.float32"]
        K["process_group: Optional"]
        L["sharding_strategy: ShardingStrategy"]
        M["sync_module_states: bool"]
    end
    
    subgraph "Auto Wrap Policy"
        N["lambda_fn=lambda m: m in model.blocks"]
    end
    
    A --> F
    A --> G
    A --> H
    A --> I
    A --> J
    A --> K
    A --> L
    A --> M
    
    C --> N
    
    B --> O["Sharded Model"]
    
    subgraph "Memory Management"
        P["free_model()"]
        Q["_free_storage()"]
        R["torch.cuda.empty_cache()"]
    end
    
    O --> P
    P --> Q
    Q --> R
```

Key sharding configuration:
- **Wrapping Policy**: Automatically wraps transformer blocks (`model.blocks`)
- **Mixed Precision**: Uses `bfloat16` for parameters, `float32` for reductions
- **Full Sharding**: Distributes all parameters across GPUs
- **Sync States**: Ensures model state consistency across ranks

Sources: [src/dist/fsdp.py:12-34](), [src/dist/fsdp.py:36-42]()

## Sequence Parallel Attention Implementation

The distributed attention mechanism processes long sequences across multiple GPUs:

```mermaid
graph TD
    subgraph "usp_attn_forward() Flow"
        A["Input: x [B, S, N, D]"] --> B["qkv_fn()"]
        B --> C["q, k, v = norm_q(q), norm_k(k), v"]
        
        C --> D["rope_apply(q, grid_sizes, freqs)"]
        C --> E["rope_apply(k, grid_sizes, freqs)"]
        
        D --> F["xFuserLongContextAttention"]
        E --> F
        C --> F
        
        F --> G["Output: x.flatten(2)"]
        G --> H["self.o(x)"]
    end
    
    subgraph "rope_apply() Details"
        I["pad_freqs(freqs_i, s * sp_size)"]
        J["get_sequence_parallel_rank()"]
        K["get_sequence_parallel_world_size()"]
        
        J --> L["freqs_i_rank = freqs_i[sp_rank * s:(sp_rank+1) * s]"]
        K --> I
        I --> L
        
        L --> M["torch.view_as_real(x_i * freqs_i_rank)"]
    end
    
    subgraph "Sequence Parallelism"
        N["sp_size = get_sequence_parallel_world_size()"]
        O["sp_rank = get_sequence_parallel_rank()"]
        P["s_per_rank = s"]
    end
    
    D --> I
    E --> I
    N --> I
    O --> J
```

The rotary embedding application is distributed across sequence parallel ranks, with each GPU handling a portion of the sequence length.

Sources: [src/dist/wan_xfuser.py:62-105](), [src/dist/wan_xfuser.py:22-60]()

## Configuration Parameters

### Ring and Ulysses Parallelism

| Parameter | Type | Description |
|-----------|------|-------------|
| `ulysses_degree` | `int` | Sequence dimension parallelism factor |
| `ring_degree` | `int` | Ring attention parallelism factor |
| Total GPUs | `int` | Must equal `ulysses_degree * ring_degree` |

### FSDP Configuration

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `param_dtype` | `torch.bfloat16` | Model parameter precision |
| `reduce_dtype` | `torch.float32` | Gradient reduction precision |
| `buffer_dtype` | `torch.float32` | Buffer precision |
| `sharding_strategy` | `FULL_SHARD` | Parameter distribution strategy |
| `sync_module_states` | `True` | Synchronize model states across ranks |

Sources: [src/dist/__init__.py:43-62](), [src/dist/fsdp.py:12-34]()

## Backend Compatibility

The system supports multiple distributed backends with automatic fallback:

```mermaid
graph TD
    A["Import Backend"] --> B{"pai_fuser available?"}
    B -->|Yes| C["Use pai_fuser"]
    B -->|No| D{"xfuser available?"}
    
    D -->|Yes| E["Use xfuser"]
    D -->|No| F["Fallback: Functions = None"]
    
    subgraph "pai_fuser Functions"
        G["get_sequence_parallel_rank"]
        H["get_sequence_parallel_world_size"]
        I["get_sp_group"]
        J["init_distributed_environment"]
        K["initialize_model_parallel"]
        L["xFuserLongContextAttention"]
        M["parallel_magvit_vae"]
    end
    
    subgraph "xfuser Functions (Same Interface)"
        N["get_sequence_parallel_rank"]
        O["get_sequence_parallel_world_size"]
        P["get_sp_group"]
        Q["init_distributed_environment"]
        R["initialize_model_parallel"]
        S["xFuserLongContextAttention"]
    end
    
    C --> G
    C --> H
    C --> I
    C --> J
    C --> K
    C --> L
    C --> M
    
    E --> N
    E --> O
    E --> P
    E --> Q
    E --> R
    E --> S
    
    F --> T["Single GPU Mode Only"]
```

Sources: [src/dist/__init__.py:6-31](), [src/dist/__init__.py:32-41]()

## Memory Management

The system includes utilities for efficient GPU memory management during distributed operations:

- **Model Cleanup**: `free_model()` releases FSDP sharded parameters
- **Storage Management**: `_free_storage()` frees parameter storage
- **Cache Clearing**: `torch.cuda.empty_cache()` releases GPU memory
- **Garbage Collection**: `gc.collect()` cleans up Python objects

This memory management is crucial for handling the 1.3B parameter model across multiple GPUs efficiently.

Sources: [src/dist/fsdp.py:36-42]()

---

# Page: Optimization Techniques

# Optimization Techniques

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cache_utils.py](src/cache_utils.py)
- [src/dist/fsdp.py](src/dist/fsdp.py)
- [src/dist/wan_xfuser.py](src/dist/wan_xfuser.py)

</details>



This document covers advanced performance optimization techniques available in EchoMimicV3 to accelerate inference and enable efficient distributed training. These optimizations include timestep-aware caching, parameter sharding, sequence parallelism, and memory management strategies.

For information about distributed training setup and multi-GPU configuration, see [Multi-GPU Setup](#5.1).

## TeaCache: Timestep Embedding Aware Cache

TeaCache is a training-free caching approach that accelerates inference by estimating and leveraging fluctuating differences among model outputs across timesteps. This optimization is particularly effective for video diffusion models where temporal consistency allows for intelligent caching.

### TeaCache Implementation

The `TeaCache` class provides adaptive caching based on relative L1 distance thresholds:

| Parameter | Purpose | Default |
|-----------|---------|---------|
| `coefficients` | Model-specific polynomial coefficients | Model-dependent |
| `num_steps` | Total number of diffusion steps | Required |
| `rel_l1_thresh` | Relative L1 threshold for cache decisions | 0.0 |
| `num_skip_start_steps` | Initial steps to skip caching | 0 |
| `offload` | Enable memory offloading | True |

### Supported Model Configurations

```mermaid
graph TD
    TeaCache["TeaCache System"]
    
    subgraph "Model Coefficients"
        WAN13B["wan2.1-t2v-1.3b<br/>wan2.1-fun-1.3b"]
        WAN14B["wan2.1-t2v-14b<br/>wan2.1-fun-v1.1-14b"]
        I2V480["wan2.1-i2v-14b-480p"]
        I2V720["wan2.1-i2v-14b-720p<br/>wan2.1-fun-14b"]
    end
    
    subgraph "Cache Operations"
        COEFFS["get_teacache_coefficients()"]
        DISTANCE["compute_rel_l1_distance()"]
        RESCALE["rescale_func = np.poly1d()"]
    end
    
    TeaCache --> COEFFS
    COEFFS --> WAN13B
    COEFFS --> WAN14B
    COEFFS --> I2V480
    COEFFS --> I2V720
    
    TeaCache --> DISTANCE
    TeaCache --> RESCALE
    
    WAN13B --> RESCALE
    WAN14B --> RESCALE
    I2V480 --> RESCALE
    I2V720 --> RESCALE
```

**Sources:** [src/cache_utils.py:5-16](), [src/cache_utils.py:19-74]()

## FSDP: Fully Sharded Data Parallel

FSDP enables training of large models by sharding parameters, gradients, and optimizer states across multiple GPUs. This optimization reduces memory requirements per GPU while maintaining training efficiency.

### FSDP Configuration

The `shard_model()` function configures FSDP with mixed precision and auto-wrapping policies:

```mermaid
graph LR
    subgraph "FSDP Setup"
        MODEL["Original Model"]
        SHARD["shard_model()"]
        FSDP_MODEL["FSDP Wrapped Model"]
    end
    
    subgraph "Configuration Parameters"
        DEVICE["device_id"]
        PARAM_DT["param_dtype = torch.bfloat16"]
        REDUCE_DT["reduce_dtype = torch.float32"]
        BUFFER_DT["buffer_dtype = torch.float32"]
        STRATEGY["ShardingStrategy.FULL_SHARD"]
    end
    
    subgraph "Auto Wrapping"
        POLICY["lambda_auto_wrap_policy"]
        BLOCKS["lambda m: m in model.blocks"]
    end
    
    MODEL --> SHARD
    SHARD --> FSDP_MODEL
    
    DEVICE --> SHARD
    PARAM_DT --> SHARD
    REDUCE_DT --> SHARD
    BUFFER_DT --> SHARD
    STRATEGY --> SHARD
    
    POLICY --> SHARD
    BLOCKS --> POLICY
```

### Memory Management

The `free_model()` function provides efficient memory cleanup for FSDP models:

| Operation | Function | Purpose |
|-----------|----------|---------|
| Parameter deallocation | `_free_storage()` | Free FSDP flat parameter storage |
| Model deletion | `del model` | Remove model references |
| Garbage collection | `gc.collect()` | Clean up Python objects |
| CUDA cleanup | `torch.cuda.empty_cache()` | Free GPU memory cache |

**Sources:** [src/dist/fsdp.py:12-42]()

## Sequence Parallelism with xFuser

Sequence parallelism enables processing of long sequences by distributing computation across multiple GPUs. The integration with xFuser provides efficient attention mechanisms for long-context scenarios.

### Rotary Position Embedding Parallelization

The `rope_apply()` function implements distributed rotary position embeddings:

```mermaid
graph TD
    subgraph "RoPE Input Processing"
        INPUT["x: [B, L, N, C]<br/>grid_sizes: [B, 3]<br/>freqs: [M, C // 2]"]
        SPLIT["freqs.split([c-2*(c//3), c//3, c//3])"]
    end
    
    subgraph "Sequence Parallel Distribution"
        SP_SIZE["get_sequence_parallel_world_size()"]
        SP_RANK["get_sequence_parallel_rank()"]
        PAD_FREQS["pad_freqs(freqs_i, s * sp_size)"]
        RANK_SLICE["freqs_i_rank = freqs_i[sp_rank*s_per_rank:(sp_rank+1)*s_per_rank]"]
    end
    
    subgraph "RoPE Application"
        COMPLEX["torch.view_as_complex()"]
        MULTIPLY["x_i * freqs_i_rank"]
        REAL["torch.view_as_real()"]
    end
    
    INPUT --> SPLIT
    SPLIT --> SP_SIZE
    SP_SIZE --> SP_RANK
    SP_RANK --> PAD_FREQS
    PAD_FREQS --> RANK_SLICE
    
    RANK_SLICE --> COMPLEX
    COMPLEX --> MULTIPLY
    MULTIPLY --> REAL
```

### Unified Sequence Parallel Attention

The `usp_attn_forward()` function implements optimized attention with sequence parallelism:

| Component | Implementation | Optimization |
|-----------|----------------|--------------|
| Query/Key/Value | `qkv_fn()` with layer norms | Normalized attention weights |
| Position encoding | `rope_apply()` on Q and K | Distributed RoPE computation |
| Attention mechanism | `xFuserLongContextAttention()` | Memory-efficient long sequences |
| Mixed precision | Half-precision conversion | Reduced memory and faster compute |

**Sources:** [src/dist/wan_xfuser.py:10-105]()

## Performance Optimization Integration

The optimization techniques work together to provide comprehensive performance improvements:

```mermaid
graph TB
    subgraph "Inference Optimizations"
        TEACACHE["TeaCache<br/>Timestep-aware caching"]
        MIXED_PREC["Mixed Precision<br/>fp16/bf16 computation"]
    end
    
    subgraph "Distributed Training"
        FSDP["FSDP<br/>Parameter sharding"]
        SEQ_PAR["Sequence Parallelism<br/>Long context support"]
        XFUSER["xFuser Integration<br/>Efficient attention"]
    end
    
    subgraph "Memory Management"
        AUTO_CAST["torch.cuda.amp.autocast"]
        FREE_MODEL["free_model()<br/>Memory cleanup"]
        OFFLOAD["CPU offloading"]
    end
    
    TEACACHE --> MIXED_PREC
    FSDP --> SEQ_PAR
    SEQ_PAR --> XFUSER
    
    MIXED_PREC --> AUTO_CAST
    FSDP --> FREE_MODEL
    TEACACHE --> OFFLOAD
```

## Configuration Guidelines

### TeaCache Settings
- Use model-specific coefficients from `get_teacache_coefficients()`
- Set `rel_l1_thresh` between 0.0-0.1 for quality-speed tradeoff
- Enable `offload=True` for memory-constrained environments

### FSDP Settings
- Use `ShardingStrategy.FULL_SHARD` for maximum memory savings
- Configure mixed precision with `param_dtype=torch.bfloat16`
- Set appropriate `device_id` for each GPU

### Sequence Parallelism
- Initialize distributed environment before using sequence parallel functions
- Configure `window_size` in attention based on sequence length requirements
- Monitor memory usage when processing very long sequences

**Sources:** [src/cache_utils.py:5-74](), [src/dist/fsdp.py:12-42](), [src/dist/wan_xfuser.py:4-105]()

---

# Page: Development Reference

# Development Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/face_detect.py](src/face_detect.py)
- [src/utils.py](src/utils.py)

</details>



This document provides technical reference information for developers working with the EchoMimicV3 codebase. It covers utility functions, helper components, and internal tools used for data preparation, image processing, and video generation workflows.

For distributed training setup and optimization, see [Distributed Training](#5). For inference configuration and usage patterns, see [Inference and Usage](#4).

## Core Utility Functions

EchoMimicV3 provides a comprehensive set of utility functions for handling multi-modal data processing, image manipulation, and video generation workflows. These utilities form the foundation layer that supports the main pipeline operations.

### Utility Function Categories

```mermaid
graph TD
    subgraph "Core Utilities"
        FilterKwargs["`filter_kwargs`<br/>Function Parameter Filtering"]
        ImageRes["`get_width_and_height_from_image_and_base_resolution`<br/>Resolution Calculation"]
    end
    
    subgraph "Image Processing"
        ColorTransfer["`color_transfer`<br/>Color Distribution Transfer"]
        GetImageLatent["`get_image_latent`<br/>Single Image Processing"]
    end
    
    subgraph "Video Processing" 
        SaveVideoGrid["`save_videos_grid`<br/>Video Grid Export"]
        SaveVideoGrid2["`save_videos_grid2`<br/>Alternative Grid Export"]
        GetVideoLatent["`get_video_to_video_latent`<br/>Video Input Processing"]
    end
    
    subgraph "Latent Generation"
        ImageToVideo["`get_image_to_video_latent`<br/>Image Animation Setup"]
        ImageToVideo2["`get_image_to_video_latent2`<br/>Enhanced Processing"]
        ImageToVideo3["`get_image_to_video_latent3`<br/>List Input Support"]
    end
    
    subgraph "Face Detection"
        FaceDetect["`get_mask_coord`<br/>RetinaFace Detection"]
    end
    
    FilterKwargs --> ImageRes
    ColorTransfer --> SaveVideoGrid
    ColorTransfer --> SaveVideoGrid2
    
    ImageToVideo --> GetVideoLatent
    ImageToVideo2 --> GetVideoLatent  
    ImageToVideo3 --> GetVideoLatent
    
    GetImageLatent --> ImageToVideo
    FaceDetect --> ImageToVideo
```

**Sources:** [src/utils.py:12-16](), [src/utils.py:18-24](), [src/face_detect.py:8-25]()

## Face Detection System

The face detection system uses RetinaFace for extracting facial coordinates from input images, which are essential for generating face masks used in the animation pipeline.

### Face Detection Architecture

```mermaid
graph LR
    subgraph "Input Processing"
        ImagePath["`image_path`<br/>String Path"]
        PILImage["`Image.open()`<br/>PIL RGB Conversion"]
        NumpyArray["`np.array()`<br/>BGR Format"]
    end
    
    subgraph "RetinaFace Detection"
        RetinaDetect["`RetinaFace.detect_faces()`<br/>Facial Area Detection"]
        FaceAreas["`facial_areas`<br/>Detection Results"]
        FaceCoords["`face['facial_area']`<br/>Coordinate Extraction"]
    end
    
    subgraph "Output Format"
        MaskCoords["`y, y2, x, x2, height, width`<br/>Mask Coordinates"]
    end
    
    ImagePath --> PILImage
    PILImage --> NumpyArray
    NumpyArray --> RetinaDetect
    RetinaDetect --> FaceAreas
    FaceAreas --> FaceCoords
    FaceCoords --> MaskCoords
```

The `get_mask_coord` function processes images to extract facial bounding boxes:

| Parameter | Type | Description |
|-----------|------|-------------|
| `image_path` | str | Path to input image file |
| **Returns** | tuple | `(y, y2, x, x2, height, width)` coordinates |

**Sources:** [src/face_detect.py:8-25](), [src/face_detect.py:17-24]()

## Image and Video Processing Utilities

### Color Transfer System

The color transfer functionality maintains visual consistency across video frames by transferring color distributions between images.

```mermaid
graph TD
    subgraph "Color Transfer Process"
        SourceImg["`sc`<br/>Source Image"]
        DestImg["`dc`<br/>Destination Image"]
        
        subgraph "LAB Conversion"
            RGB2LAB1["`cv2.cvtColor(sc, COLOR_RGB2LAB)`"]
            RGB2LAB2["`cv2.cvtColor(dc, COLOR_RGB2LAB)`"]
        end
        
        subgraph "Statistics Calculation"
            GetStats1["`get_mean_and_std(sc)`<br/>s_mean, s_std"]
            GetStats2["`get_mean_and_std(dc)`<br/>t_mean, t_std"]
        end
        
        subgraph "Transfer Application"
            Transfer["`((sc - s_mean) * (t_std / s_std)) + t_mean`"]
            Clamp["`np.putmask() clamping [0,255]`"]
            LAB2RGB["`cv2.cvtColor(COLOR_LAB2RGB)`"]
        end
    end
    
    SourceImg --> RGB2LAB1
    DestImg --> RGB2LAB2
    RGB2LAB1 --> GetStats1
    RGB2LAB2 --> GetStats2
    GetStats1 --> Transfer
    GetStats2 --> Transfer
    Transfer --> Clamp
    Clamp --> LAB2RGB
```

**Sources:** [src/utils.py:26-52](), [src/utils.py:38-47]()

### Video Grid Export Functions

Two main functions handle video grid export with different color transfer strategies:

| Function | Color Reference | Use Case |
|----------|----------------|----------|
| `save_videos_grid` | First frame (`outputs[0]`) | Standard video export |
| `save_videos_grid2` | Second-to-last frame (`outputs[-2]`) | Alternative reference |

Both functions support:
- Configurable grid layout via `n_rows` parameter
- Frame rate control via `fps` parameter  
- Multiple output formats (MP4, GIF)
- Optional rescaling from `[-1,1]` to `[0,1]` range

**Sources:** [src/utils.py:54-78](), [src/utils.py:80-104]()

## Latent Generation System

The latent generation system prepares input data for the diffusion pipeline by converting images and videos into the appropriate tensor format with corresponding masks.

### Image-to-Video Latent Generation

```mermaid
graph TD
    subgraph "Input Validation"
        StartImg["`validation_image_start`<br/>PIL Image or Path"]
        EndImg["`validation_image_end`<br/>PIL Image or Path"]
        VideoLen["`video_length`<br/>Frame Count"]
        SampleSize["`sample_size`<br/>[height, width]"]
    end
    
    subgraph "Image Processing"
        LoadResize["`Image.open().resize()`<br/>Load and Resize"]
        TensorConv["`torch.from_numpy()`<br/>Tensor Conversion"]
        TileVideo["`torch.tile()`<br/>Video Tensor Creation"]
    end
    
    subgraph "Mask Generation"
        ZeroMask["`torch.zeros_like()`<br/>Base Mask"]
        MaskFill["`mask[:, :, 1:] = 255`<br/>Animation Region"]
    end
    
    subgraph "Output Tensors"
        InputVideo["`input_video`<br/>[1, 3, T, H, W]"]
        InputMask["`input_video_mask`<br/>[1, 1, T, H, W]"]
        ClipImage["`clip_image`<br/>PIL Reference"]
    end
    
    StartImg --> LoadResize
    EndImg --> LoadResize
    LoadResize --> TensorConv
    TensorConv --> TileVideo
    TileVideo --> InputVideo
    
    TileVideo --> ZeroMask
    ZeroMask --> MaskFill
    MaskFill --> InputMask
    
    LoadResize --> ClipImage
```

The system provides three variants of image-to-video latent generation:

| Function | Key Features |
|----------|-------------|
| `get_image_to_video_latent` | Basic implementation with single/multi-image support |
| `get_image_to_video_latent2` | Enhanced with Lanczos resampling |
| `get_image_to_video_latent3` | Improved list handling and validation |

**Sources:** [src/utils.py:106-200](), [src/utils.py:278-372](), [src/utils.py:377-475]()

### Video-to-Video Processing

The `get_video_to_video_latent` function handles video input processing:

```mermaid
graph LR
    subgraph "Video Input"
        VideoPath["`input_video_path`<br/>String Path"]
        VideoFPS["`fps`<br/>Target Frame Rate"]
        OriginalFPS["`cap.get(CAP_PROP_FPS)`<br/>Source Frame Rate"]
    end
    
    subgraph "Frame Processing"
        FrameSkip["`frame_skip = max(1, int(original_fps // fps))`"]
        FrameResize["`cv2.resize(frame, sample_size)`"]
        ColorConvert["`cv2.cvtColor(BGR2RGB)`"]
    end
    
    subgraph "Tensor Preparation"
        TensorConv["`torch.from_numpy()`"]
        Permute["`permute([3, 0, 1, 2])`"]
        Normalize["`/ 255`"]
    end
    
    VideoPath --> OriginalFPS
    VideoFPS --> FrameSkip
    OriginalFPS --> FrameSkip
    FrameSkip --> FrameResize
    FrameResize --> ColorConvert
    ColorConvert --> TensorConv
    TensorConv --> Permute
    Permute --> Normalize
```

**Sources:** [src/utils.py:202-261](), [src/utils.py:204-229]()

## Function Parameter Filtering

The `filter_kwargs` utility provides dynamic parameter filtering for class initialization:

```python
def filter_kwargs(cls, kwargs):
    sig = inspect.signature(cls.__init__)
    valid_params = set(sig.parameters.keys()) - {'self', 'cls'}
    filtered_kwargs = {k: v for k, v in kwargs.items() if k in valid_params}
    return filtered_kwargs
```

This function is used throughout the codebase to safely pass parameters to various model constructors by filtering out invalid arguments based on method signatures.

**Sources:** [src/utils.py:12-16]()

## Resolution Calculation

The `get_width_and_height_from_image_and_base_resolution` function maintains aspect ratio while scaling to target pixel counts:

```python
def get_width_and_height_from_image_and_base_resolution(image, base_resolution):
    target_pixels = int(base_resolution) * int(base_resolution)
    original_width, original_height = Image.open(image).size
    ratio = (target_pixels / (original_width * original_height)) ** 0.5
    width_slider = round(original_width * ratio)
    height_slider = round(original_height * ratio)
    return height_slider, width_slider
```

This utility ensures consistent image scaling across the pipeline while preserving original aspect ratios.

**Sources:** [src/utils.py:18-24]()

---

# Page: Utility Functions

# Utility Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/face_detect.py](src/face_detect.py)
- [src/utils.py](src/utils.py)

</details>



This document covers the helper functions and utilities that support EchoMimicV3's core functionality. These utilities handle face detection, image and video processing, data preparation, and output generation tasks that are essential for the animation pipeline. For information about the main inference pipeline, see [4](#4). For details about the core models and encoders, see [3.2](#3.2).

## Overview

The EchoMimicV3 codebase includes several utility modules that provide essential preprocessing, postprocessing, and data manipulation functions. These utilities primarily focus on:

- **Face Detection**: Automatic facial area detection for mask coordinate extraction
- **Image Processing**: Resolution calculation, color transfer, and format conversions
- **Video Processing**: Frame extraction, grid generation, and output formatting
- **Data Preparation**: Converting images and videos into tensor formats required by the model pipeline

## Face Detection Utilities

The face detection functionality is implemented in `src/face_detect.py` and provides automated facial area detection using the RetinaFace model.

### Face Coordinate Detection

The primary function `get_mask_coord()` processes input images to detect facial areas and return bounding box coordinates:

| Function | Purpose | Input | Output |
|----------|---------|-------|--------|
| `get_mask_coord()` | Detects face and returns coordinates | Image path (string) | Tuple: (y1, y2, x1, x2, height, width) |

The function performs the following operations:
1. Loads and converts image to RGB format using PIL
2. Applies RetinaFace detection to identify facial areas
3. Extracts bounding box coordinates for the first detected face
4. Returns coordinates and image dimensions

**Sources:** [src/face_detect.py:8-25]()

## Image and Video Processing Utilities

The `src/utils.py` module contains comprehensive image and video processing functions that support the EchoMimicV3 pipeline.

### Core Processing Functions

```mermaid
graph TD
    subgraph "Image Processing Pipeline"
        IMG["Input Image/Video"] --> RES["get_width_and_height_from_image_and_base_resolution()"]
        IMG --> PROC["Image Processing Functions"]
        RES --> DIM["Calculated Dimensions"]
        
        PROC --> CT["color_transfer()"]
        PROC --> IL["get_image_latent()"]
        
        CT --> CTR["Color-Corrected Images"]
        IL --> TENSOR["Image Tensors"]
    end
    
    subgraph "Video Processing Pipeline"  
        VID["Input Video"] --> VTL["get_video_to_video_latent()"]
        START["Start Image"] --> ITVL["get_image_to_video_latent()"]
        END["End Image"] --> ITVL
        
        VTL --> VMASK["Video + Mask Tensors"]
        ITVL --> VMASK
    end
    
    subgraph "Output Generation"
        TENSOR --> OUT["save_videos_grid()"]
        VMASK --> OUT
        OUT --> MP4["Generated MP4/GIF"]
    end
```

**Sources:** [src/utils.py:12-275]()

### Resolution and Dimension Utilities

The `get_width_and_height_from_image_and_base_resolution()` function calculates optimal dimensions for image processing:

```python
# Function signature
get_width_and_height_from_image_and_base_resolution(image, base_resolution)
```

This function:
- Takes an image path and target base resolution
- Calculates scaling ratio to maintain aspect ratio
- Returns height and width sliders for the target pixel count

**Sources:** [src/utils.py:18-24]()

### Color Transfer Processing

The `color_transfer()` function implements color distribution transfer between images using LAB color space:

| Parameter | Type | Description |
|-----------|------|-------------|
| `sc` | `numpy.ndarray` | Source image for color transfer |
| `dc` | `numpy.ndarray` | Reference image with target color distribution |
| **Returns** | `numpy.ndarray` | Image with transferred color distribution |

The algorithm:
1. Converts both images to LAB color space
2. Calculates mean and standard deviation for each channel
3. Applies color transfer formula: `((sc - s_mean) * (t_std / s_std)) + t_mean`
4. Converts result back to RGB

**Sources:** [src/utils.py:26-52]()

## Data Preparation Functions

EchoMimicV3 includes several specialized functions for converting images and videos into tensor formats required by the diffusion pipeline.

### Image-to-Video Latent Generation

```mermaid
graph LR
    subgraph "Image Input Processing"
        START_IMG["validation_image_start"] --> RESIZE1["Resize to sample_size"]
        END_IMG["validation_image_end"] --> RESIZE2["Resize to sample_size"] 
        
        RESIZE1 --> TENSOR1["Convert to Tensor"]
        RESIZE2 --> TENSOR2["Convert to Tensor"]
        
        TENSOR1 --> TILE["torch.tile() to video_length"]
        TENSOR2 --> PLACE["Place at final frame"]
        
        TILE --> INPUT_VIDEO["input_video"]
        PLACE --> INPUT_VIDEO
        
        INPUT_VIDEO --> MASK["Generate input_video_mask"]
        INPUT_VIDEO --> CLIP["Extract clip_image"]
    end
    
    subgraph "Output Tensors"
        MASK --> FINAL["(input_video, input_video_mask, clip_image)"]
        CLIP --> FINAL
    end
```

Three variants of image-to-video latent generation are available:

| Function | Primary Use Case | Key Features |
|----------|------------------|--------------|
| `get_image_to_video_latent()` | Basic image animation | Standard resizing, basic masking |
| `get_image_to_video_latent2()` | Enhanced quality | LANCZOS resampling |
| `get_image_to_video_latent3()` | Advanced processing | Improved list handling, robust input validation |

**Sources:** [src/utils.py:106-475]()

### Video-to-Video Processing

The `get_video_to_video_latent()` function processes input videos for video-to-video generation tasks:

```python
# Key processing steps
cap = cv2.VideoCapture(input_video_path)
frame_skip = max(1, int(original_fps // fps))  # FPS adjustment
input_video = torch.from_numpy(np.array(frames))[:video_length]
input_video = input_video.permute([3, 0, 1, 2]).unsqueeze(0) / 255
```

This function:
- Supports FPS conversion through frame skipping
- Handles video masking for selective processing
- Converts video frames to normalized tensors
- Optionally processes reference images for conditioning

**Sources:** [src/utils.py:202-261]()

## Video Generation and Export Functions

### Grid-Based Video Saving

EchoMimicV3 provides two video export functions that arrange multiple video samples in grid layouts:

```mermaid
graph TD
    subgraph "Video Tensor Input"
        VID_TENSOR["videos: torch.Tensor<br/>(b c t h w)"] --> REARRANGE["rearrange(b c t h w -> t b c h w)"]
    end
    
    subgraph "Frame Processing"
        REARRANGE --> LOOP["For each frame"]
        LOOP --> GRID["torchvision.utils.make_grid()"]
        GRID --> TRANSPOSE["Transpose dimensions"]
        TRANSPOSE --> RESCALE["Rescale values (optional)"]
        RESCALE --> NUMPY["Convert to numpy uint8"]
        NUMPY --> PIL["PIL.Image.fromarray()"]
    end
    
    subgraph "Color Processing"
        PIL --> COLOR_CHECK{"color_transfer_post_process?"}
        COLOR_CHECK -->|Yes| COLOR_TRANSFER["color_transfer()"]
        COLOR_CHECK -->|No| OUTPUTS["Frame List"]
        COLOR_TRANSFER --> OUTPUTS
    end
    
    subgraph "Export Options"
        OUTPUTS --> BACKEND_CHECK{"imageio_backend?"}
        BACKEND_CHECK -->|True| IMAGEIO["imageio.mimsave()"]
        BACKEND_CHECK -->|False| GIF["PIL GIF save"]
        
        IMAGEIO --> FORMAT_CHECK{"path.endswith('mp4')?"}
        FORMAT_CHECK -->|True| MP4["MP4 Output"]
        FORMAT_CHECK -->|False| GIF_IO["GIF Output (imageio)"]
    end
```

### Function Comparison

| Function | Color Transfer Reference | Primary Use Case |
|----------|-------------------------|------------------|
| `save_videos_grid()` | First frame (`outputs[0]`) | Standard video export |
| `save_videos_grid2()` | Second-to-last frame (`outputs[-2]`) | Alternative color reference |

**Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `videos` | `torch.Tensor` | Required | Input video tensor (b c t h w) |
| `path` | `str` | Required | Output file path (.mp4 or .gif) |
| `rescale` | `bool` | `False` | Whether to rescale from [-1,1] to [0,1] |
| `n_rows` | `int` | `6` | Number of rows in output grid |
| `fps` | `int` | `12` | Frames per second for video output |
| `imageio_backend` | `bool` | `True` | Use imageio vs PIL for export |
| `color_transfer_post_process` | `bool` | `True` | Apply color transfer between frames |

**Sources:** [src/utils.py:54-104]()

## Helper and Validation Functions

### Function Parameter Filtering

The `filter_kwargs()` utility ensures only valid parameters are passed to class constructors:

```python
def filter_kwargs(cls, kwargs):
    sig = inspect.signature(cls.__init__)
    valid_params = set(sig.parameters.keys()) - {'self', 'cls'}
    filtered_kwargs = {k: v for k, v in kwargs.items() if k in valid_params}
    return filtered_kwargs
```

This function:
- Extracts valid parameter names from class `__init__` signatures
- Filters input kwargs to include only valid parameters
- Prevents errors from invalid parameter passing

**Sources:** [src/utils.py:12-16]()

## Integration with Main Pipeline

```mermaid
graph TB
    subgraph "Face Detection Integration"
        FACE_INPUT["Reference Image"] --> FACE_DETECT["get_mask_coord()"]
        FACE_DETECT --> COORDS["Face Coordinates"]
        COORDS --> PIPELINE["WanFunInpaintAudioPipeline"]
    end
    
    subgraph "Data Preparation Integration"
        IMG_START["Start Image"] --> IMG_TO_VID["get_image_to_video_latent*()"]
        VID_INPUT["Input Video"] --> VID_TO_VID["get_video_to_video_latent()"]
        
        IMG_TO_VID --> TENSORS["Video Tensors + Masks"]
        VID_TO_VID --> TENSORS
        
        TENSORS --> PIPELINE
    end
    
    subgraph "Output Processing Integration"
        PIPELINE --> GEN_VIDEO["Generated Video Tensor"]
        GEN_VIDEO --> SAVE_GRID["save_videos_grid()"]
        SAVE_GRID --> FINAL_OUTPUT["MP4/GIF Output"]
    end
    
    subgraph "Supporting Functions"
        RESOLUTION["get_width_and_height_from_image_and_base_resolution()"]
        COLOR_PROC["color_transfer()"]
        PARAM_FILTER["filter_kwargs()"]
        
        RESOLUTION --> IMG_TO_VID
        COLOR_PROC --> SAVE_GRID
        PARAM_FILTER --> PIPELINE
    end
```

**Sources:** [src/face_detect.py:8-30](), [src/utils.py:12-475]()

---

# Page: Legal and Licensing

# Legal and Licensing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LEGAL.md](LEGAL.md)
- [LICENSE.txt](LICENSE.txt)

</details>



This page covers the legal framework governing the EchoMimicV3 codebase, including Apache 2.0 license terms, code comment language policies, and compliance requirements for distribution and modification. For information about project configuration and development setup, see [6.3](#6.3).

## License Framework

EchoMimicV3 is distributed under the Apache License Version 2.0, providing broad permissions for use, modification, and distribution while maintaining essential legal protections.

### License Structure

```mermaid
graph TD
    subgraph "Apache License 2.0 Framework"
        LICENSE["LICENSE.txt"]
        LEGAL["LEGAL.md"]
    end
    
    subgraph "Core License Terms"
        COPYRIGHT["Copyright Grant"]
        PATENT["Patent License"]
        REDISTRIBUTION["Redistribution Rights"]
        TRADEMARK["Trademark Restrictions"]
    end
    
    subgraph "Language Policy"
        CN_COMMENTS["Chinese Comments<br/>(Authoritative)"]
        OTHER_COMMENTS["Other Language Comments<br/>(Reference Only)"]
        CONFLICT_RESOLUTION["Conflict Resolution<br/>(Chinese Prevails)"]
    end
    
    subgraph "Compliance Requirements"
        LICENSE_NOTICE["License Notice Required"]
        MODIFIED_FILES["Modified File Notices"]
        ATTRIBUTION["Attribution Preservation"]
        DISCLAIMER["Warranty Disclaimer"]
    end
    
    LICENSE --> COPYRIGHT
    LICENSE --> PATENT
    LICENSE --> REDISTRIBUTION
    LICENSE --> TRADEMARK
    
    LEGAL --> CN_COMMENTS
    LEGAL --> OTHER_COMMENTS
    LEGAL --> CONFLICT_RESOLUTION
    
    COPYRIGHT --> LICENSE_NOTICE
    REDISTRIBUTION --> MODIFIED_FILES
    REDISTRIBUTION --> ATTRIBUTION
    PATENT --> DISCLAIMER
```

**Sources:** [LICENSE.txt:1-202](), [LEGAL.md:1-7]()

### License Grant Details

The Apache 2.0 license provides the following key permissions and requirements:

| Permission | Scope | Requirements |
|------------|--------|-------------|
| **Use** | Commercial and non-commercial | Include license notice |
| **Modify** | Create derivative works | Mark modified files |
| **Distribute** | Source and binary forms | Preserve attributions |
| **Sublicense** | Grant rights to third parties | Include original license |
| **Patent Use** | Royalty-free patent license | No patent litigation |

**Sources:** [LICENSE.txt:66-87](), [LICENSE.txt:89-121]()

## Code Comment Language Policy

EchoMimicV3 implements a specific language hierarchy for code comments to ensure consistency and legal clarity.

### Language Authority Hierarchy

```mermaid
graph TD
    subgraph "Comment Language Resolution"
        CHINESE_COMMENT["Chinese Language Comments<br/>中文注释"]
        OTHER_COMMENT["Other Language Comments<br/>其它语言注释"]
        CONFLICT["Language Conflict Detected"]
        RESOLUTION["Chinese Version Prevails<br/>以中文注释为准"]
    end
    
    subgraph "Legal Status"
        OFFICIAL["Official/Governing Version<br/>官方版本"]
        REFERENCE["Reference Only<br/>仅做参考"]
        INCONSISTENCY["Potential Inconsistency<br/>存在不一致"]
    end
    
    CHINESE_COMMENT --> OFFICIAL
    OTHER_COMMENT --> REFERENCE
    
    CONFLICT --> RESOLUTION
    INCONSISTENCY --> RESOLUTION
    
    OFFICIAL --> RESOLUTION
    REFERENCE --> RESOLUTION
```

**Sources:** [LEGAL.md:3-4](), [LEGAL.md:7]()

### Comment Policy Implementation

The language policy as defined in [LEGAL.md:3-7]() establishes:

1. **Chinese Comments**: Official governing version (中文注释为官方版本)
2. **Other Languages**: Reference purposes only (其它语言注释仅做参考)  
3. **Conflict Resolution**: Chinese version takes precedence (以中文注释为准)

This policy applies to all source code comments, documentation strings, and inline explanations within the codebase.

**Sources:** [LEGAL.md:1-7]()

## Distribution Rights and Requirements

### Redistribution Compliance Matrix

| Distribution Type | Required Actions | File Modifications |
|------------------|------------------|-------------------|
| **Source Form** | Include `LICENSE.txt` | Mark changed files |
| **Binary Form** | Include license notice | Preserve attributions |
| **Modified Work** | Retain copyright notices | Add modification notices |
| **Derivative Work** | Include original license | Cannot modify license terms |

**Sources:** [LICENSE.txt:89-121](), [LICENSE.txt:94-105]()

### Attribution Requirements

When redistributing EchoMimicV3 or derivative works, you must:

1. **Preserve License**: Include copy of [LICENSE.txt:1-202]()
2. **Mark Changes**: Add notices to modified files [LICENSE.txt:97-98]()
3. **Retain Notices**: Keep copyright, patent, and trademark notices [LICENSE.txt:100-103]()
4. **Include NOTICE**: If present, include readable copy of attribution notices [LICENSE.txt:106-121]()

**Sources:** [LICENSE.txt:89-121]()

## Patent Licensing Terms

### Patent Rights Flow

```mermaid
graph LR
    subgraph "Patent License Grant"
        CONTRIBUTOR["Each Contributor"]
        PATENT_GRANT["Perpetual Patent License"]
        LICENSEE["You (Licensee)"]
    end
    
    subgraph "Patent Rights"
        MAKE["Make"]
        USE["Use"] 
        SELL["Sell"]
        IMPORT["Import"]
        TRANSFER["Transfer"]
    end
    
    subgraph "Termination Conditions"
        LITIGATION["Patent Litigation Filed"]
        TERMINATION["License Termination"]
    end
    
    CONTRIBUTOR --> PATENT_GRANT
    PATENT_GRANT --> LICENSEE
    
    LICENSEE --> MAKE
    LICENSEE --> USE
    LICENSEE --> SELL
    LICENSEE --> IMPORT
    LICENSEE --> TRANSFER
    
    LITIGATION --> TERMINATION
    TERMINATION --> PATENT_GRANT
```

**Sources:** [LICENSE.txt:73-87]()

### Patent License Scope

The patent license grants rights to patent claims that are:
- **Necessarily infringed** by the contribution alone
- **Necessarily infringed** by combination with the work
- **Limited to** claims licensable by the contributor

**Termination clause**: Patent licenses terminate if you file patent litigation alleging the work constitutes patent infringement.

**Sources:** [LICENSE.txt:79-87]()

## Liability and Warranty Disclaimers

### Warranty Disclaimer Structure

The Apache 2.0 license includes comprehensive disclaimers as specified in [LICENSE.txt:143-151]():

```mermaid
graph TD
    subgraph "Warranty Disclaimer"
        AS_IS["AS IS BASIS"]
        NO_WARRANTIES["NO WARRANTIES"]
        NO_CONDITIONS["NO CONDITIONS"]
    end
    
    subgraph "Disclaimed Warranties"
        TITLE["TITLE"]
        NON_INFRINGEMENT["NON-INFRINGEMENT"]
        MERCHANTABILITY["MERCHANTABILITY"]
        FITNESS["FITNESS FOR PURPOSE"]
    end
    
    subgraph "User Responsibility"
        APPROPRIATENESS["Determine Appropriateness"]
        ASSUME_RISKS["Assume All Risks"]
    end
    
    AS_IS --> NO_WARRANTIES
    AS_IS --> NO_CONDITIONS
    
    NO_WARRANTIES --> TITLE
    NO_WARRANTIES --> NON_INFRINGEMENT
    NO_WARRANTIES --> MERCHANTABILITY
    NO_WARRANTIES --> FITNESS
    
    ASSUME_RISKS --> APPROPRIATENESS
```

**Sources:** [LICENSE.txt:143-151]()

### Limitation of Liability

Contributors are not liable for damages including:
- **Direct, indirect, special damages** [LICENSE.txt:158-159]()
- **Incidental or consequential damages** [LICENSE.txt:159-160]()
- **Loss of goodwill, work stoppage** [LICENSE.txt:160-161]()
- **Computer failure or malfunction** [LICENSE.txt:161]()
- **Commercial damages or losses** [LICENSE.txt:162-163]()

**Sources:** [LICENSE.txt:153-163]()

## Compliance Requirements

### License Compliance Checklist

For any distribution or modification of EchoMimicV3:

- [ ] Include complete [LICENSE.txt:1-202]() file
- [ ] Respect Chinese comment authority per [LEGAL.md:3-7]()
- [ ] Add modification notices to changed files
- [ ] Preserve all copyright and attribution notices
- [ ] Do not use trademark names without permission
- [ ] Accept "AS IS" warranty disclaimer
- [ ] Understand patent license termination conditions

### File Header Template

When adding the Apache license to new files, use the template from [LICENSE.txt:180-201]():

```
Copyright [yyyy] [name of copyright owner]

Licensed under the Apache License, Version 2.0 (the "License");
you may not use this file except in compliance with the License.
You may obtain a copy of the License at

    http://www.apache.org/licenses/LICENSE-2.0
```

**Sources:** [LICENSE.txt:178-201]()

---

# Page: Project Configuration

# Project Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [asset/EchoMimicV3_logo.png.jpg](asset/EchoMimicV3_logo.png.jpg)

</details>



This document covers the project configuration aspects of EchoMimicV3, including version control setup, development environment configuration, asset management, and project organization. For information about runtime configuration parameters and inference settings, see [Configuration Options](#4.1). For details about distributed training configuration, see [Multi-GPU Setup](#5.1).

## Version Control Configuration

The project uses Git for version control with a comprehensive `.gitignore` configuration that excludes generated files, temporary data, and environment-specific content.

### Ignored File Categories

The version control configuration excludes several categories of files:

| Category | Patterns | Purpose |
|----------|----------|---------|
| **Generated Outputs** | `output*`, `logs*`, `samples*` | Model outputs and training logs |
| **Datasets** | `datasets*` | Large dataset files (stored separately) |
| **Temporary Files** | `taming*`, `_*`, `scripts_demo*` | Experimental and temporary content |
| **Python Runtime** | `__pycache__/`, `*.py[cod]`, `*.so` | Compiled Python files |
| **Development Environment** | `.env`, `.venv`, `env/`, `venv/` | Virtual environments and secrets |
| **Documentation Build** | `docs/_build/`, `.ipynb_checkpoints` | Generated documentation |

```mermaid
graph TD
    subgraph "Version Control Structure"
        GIT[".gitignore"]
        SRC["Source Code"]
        CFG["Configuration Files"]
        DOC["Documentation"]
        AST["Asset Files"]
    end
    
    subgraph "Excluded Content"
        OUT["output*/"]
        LOG["logs*/"]
        DAT["datasets*/"]
        TMP["_*, taming*"]
        ENV[".env, venv/"]
        PYC["__pycache__/"]
    end
    
    subgraph "Development Artifacts"
        SCRIPTS["scripts_demo*"]
        BUILD["docs/_build/"]
        JUPYTER[".ipynb_checkpoints"]
    end
    
    GIT --> OUT
    GIT --> LOG  
    GIT --> DAT
    GIT --> TMP
    GIT --> ENV
    GIT --> PYC
    GIT --> SCRIPTS
    GIT --> BUILD
    GIT --> JUPYTER
    
    SRC --> GIT
    CFG --> GIT
    DOC --> GIT
    AST --> GIT
```

**Sources:** [.gitignore:1-169]()

### Project-Specific Exclusions

The configuration includes several EchoMimicV3-specific exclusions that indicate the project's structure:

- **Output Management**: `output*` patterns suggest the system generates various types of output files
- **Dataset Isolation**: `datasets*` exclusion indicates large dataset files are managed separately from the codebase
- **Experimental Code**: `scripts_demo*` and `_*` patterns suggest development workflow includes demo scripts and experimental files
- **Model Artifacts**: `taming*` exclusion may relate to model training or fine-tuning processes

**Sources:** [.gitignore:2-12]()

## Asset Management

The project includes branded assets for documentation and presentation purposes.

### Visual Identity Assets

```mermaid
graph LR
    subgraph "Asset Structure"
        ASSET_DIR["asset/"]
        LOGO["EchoMimicV3_logo.png.jpg"]
    end
    
    subgraph "Usage Context"
        DOC["Documentation"]
        README["README Files"]
        DEMO["Demo Applications"]
        WEB["Web Interface"]
    end
    
    ASSET_DIR --> LOGO
    LOGO --> DOC
    LOGO --> README
    LOGO --> DEMO
    LOGO --> WEB
```

The logo file uses a compound extension (`.png.jpg`) which may indicate:
- Image format conversion artifacts
- Compatibility considerations for different display contexts
- Asset processing pipeline requirements

**Sources:** [asset/EchoMimicV3_logo.png.jpg:1]()

## Development Environment Structure

Based on the `.gitignore` patterns, the project follows standard Python development practices with specific accommodations for AI/ML workflows.

### Environment Isolation

The configuration supports multiple environment management approaches:

```mermaid
graph TD
    subgraph "Environment Management"
        VENV["venv/ (virtualenv)"]
        CONDA["ENV/ (Conda)"]
        POETRY[".venv (Poetry)"]
        PDM[".pdm.toml (PDM)"]
    end
    
    subgraph "Configuration Files"
        REQ["requirements.txt"]
        ENV_FILE[".env"]
        SETUP["setup.py/pyproject.toml"]
    end
    
    subgraph "Excluded Runtime"
        PYCACHE["__pycache__/"]
        COMPILED["*.py[cod], *.so"]
        TEMP["*.egg-info/"]
    end
    
    VENV --> REQ
    CONDA --> REQ
    POETRY --> REQ
    PDM --> REQ
    
    REQ --> PYCACHE
    REQ --> COMPILED
    REQ --> TEMP
```

**Sources:** [.gitignore:130-138](), [.gitignore:9-35]()

## Project Organization Patterns

The `.gitignore` configuration reveals organizational patterns typical of large-scale AI projects:

### Data and Output Separation

- **Datasets**: Excluded from version control, suggesting external data management
- **Outputs**: Generated content isolated from source code
- **Logs**: Training and inference logs managed separately
- **Samples**: Generated samples stored outside main codebase

### Development Workflow Support

- **Demo Scripts**: `scripts_demo*` exclusion suggests structured demo development
- **Experimental Code**: `_*` pattern for temporary experimental files
- **Documentation**: Support for Sphinx, Jupyter, and other documentation tools

```mermaid
graph TB
    subgraph "Project Structure"
        SRC["Source Code<br/>(Versioned)"]
        CFG["Configuration<br/>(Versioned)"]
        DOC["Documentation<br/>(Versioned)"]
    end
    
    subgraph "Generated Content"
        OUT["Output Files<br/>(output*)"]
        LOG["Training Logs<br/>(logs*)"]
        SAMP["Generated Samples<br/>(samples*)"]
    end
    
    subgraph "External Data"
        DATA["Datasets<br/>(datasets*)"]
        MODEL["Model Weights<br/>(External)"]
    end
    
    subgraph "Development"
        DEMO["Demo Scripts<br/>(scripts_demo*)"]
        TEMP["Experimental<br/>(_*)"]
        ENV["Environments<br/>(venv/, .env)"]
    end
    
    SRC --> OUT
    SRC --> LOG
    SRC --> SAMP
    
    CFG --> ENV
    CFG --> DATA
    
    DOC --> DEMO
    DEMO --> TEMP
```

**Sources:** [.gitignore:2-7](), [.gitignore:12]()

## Build and Distribution Configuration

The project supports multiple Python packaging and distribution mechanisms:

### Package Management

| Tool | Configuration | Exclusion Pattern |
|------|---------------|-------------------|
| **setuptools** | `setup.py`, `setup.cfg` | `*.egg-info/`, `dist/`, `build/` |
| **pip** | `requirements.txt` | `pip-log.txt`, `pip-delete-this-directory.txt` |
| **Poetry** | `pyproject.toml` | `.venv/` |
| **PDM** | `pdm.lock` | `.pdm.toml` |
| **Conda** | `environment.yml` | `ENV/`, `env.bak/` |

**Sources:** [.gitignore:17-35](), [.gitignore:99-118]()

### Testing and Quality Assurance

The configuration includes exclusions for common testing and code quality tools:

- **Coverage**: `htmlcov/`, `.coverage*`, `cover/`
- **Testing**: `.pytest_cache/`, `.tox/`, `.nox/`
- **Type Checking**: `.mypy_cache/`, `.pytype/`
- **Linting**: `.hypothesis/`

**Sources:** [.gitignore:47-61](), [.gitignore:149-158]()

This configuration structure supports the complex requirements of a large-scale multi-modal AI system while maintaining clean version control and enabling distributed development workflows.