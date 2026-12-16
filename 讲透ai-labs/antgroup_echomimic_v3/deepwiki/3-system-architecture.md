<!-- source: DeepWiki mcp.deepwiki.com · repo antgroup/echomimic_v3 · page 3 System Architecture · fetched 2026-11-19 -->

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

