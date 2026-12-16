<!-- source: DeepWiki mcp.deepwiki.com · repo lllyasviel/FramePack · page 2 Architecture · fetched 2026-11-19 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [diffusers_helper/models/hunyuan_video_packed.py](diffusers_helper/models/hunyuan_video_packed.py)

</details>



This page provides a comprehensive overview of FramePack's system architecture, explaining the core components, data flow, and key innovations. The architecture is designed to enable efficient video generation with constant memory usage regardless of output video length, a key innovation that distinguishes FramePack from other video generation systems.

For details on installing and setting up FramePack, see [Installation & Setup](#3). For usage guidelines, refer to [Usage Guide](#4).

## System Components Overview

FramePack implements a layered architecture with the core `HunyuanVideoTransformer3DModelPacked` transformer handling next-frame-section prediction. The system is designed around progressive video generation with constant context compression to maintain memory efficiency regardless of video length.

### High-Level Architecture

```mermaid
graph TB
    subgraph "User Interface Layer"
        GradioUI[demo_gradio.py]
        F1UI[demo_gradio_f1.py]
    end
    
    subgraph "Core FramePack Engine"
        Engine[FramePack Engine]
        Memory[DynamicSwapInstaller]
        Pipeline[sample_hunyuan]
    end
    
    subgraph "AI Models & Processing"
        Transformer[HunyuanVideoTransformer3DModelPacked]
        TextEnc[LlamaModel + CLIPTextModel]
        ImgEnc[SiglipVisionModel]
        VAE[AutoencoderKLHunyuanVideo]
    end
    
    subgraph "Optimization Systems"
        TeaCache[TeaCache Optimization]
        Attention[Flash/Sage/PyTorch Attention]
        Quant[Mixed Precision Support]
    end
    
    subgraph "Infrastructure"
        HF[HuggingFace Integration]
        Utils[Utility Functions]
        Threading[AsyncStream]
    end
    
    GradioUI --> Engine
    F1UI --> Engine
    Engine --> Memory
    Engine --> Pipeline
    Pipeline --> Transformer
    Pipeline --> TextEnc
    Pipeline --> ImgEnc
    Pipeline --> VAE
    
    Transformer --> TeaCache
    Transformer --> Attention
    Engine --> Quant
    
    Engine --> HF
    Engine --> Utils
    GradioUI --> Threading
    F1UI --> Threading
```

Sources: [README.md:1-50](), [diffusers_helper/models/hunyuan_video_packed.py:727-804]()

The diagram above illustrates the main components of FramePack:

1. **Gradio Web Interface**: Provides user interaction for uploading images, entering prompts, and configuring generation parameters.
2. **Demo Orchestrator**: Manages the overall generation process, including model loading and memory management.
3. **Model Loader**: Handles loading pre-trained models from Hugging Face.
4. **Pre-trained Models**: Includes text encoders, VAE, image encoder, and the video transformer.
5. **Video Generation Pipeline**: Coordinates the generation process using the FramePack architecture.
6. **Helper Systems**: Provide auxiliary functionality like Hugging Face authentication, utility functions, image bucket system, TeaCache optimization, and memory management.

The architecture is implemented to work efficiently across different hardware configurations, with special optimizations for low-VRAM environments.

## Core Models and Their Functions

FramePack integrates multiple specialized models through the `HunyuanVideoTransformer3DModelPacked` architecture. Each model handles specific aspects of the video generation pipeline:

| Model Component | Implementation Class | Primary Function | Code Location |
|----------------|---------------------|------------------|---------------|
| **Video Transformer** | `HunyuanVideoTransformer3DModelPacked` | Next-frame-section prediction with context compression | [diffusers_helper/models/hunyuan_video_packed.py:727-1036]() |
| **Text Encoder 1** | `LlamaModel` | Encodes prompts into Llama embeddings | Loaded from `hunyuanvideo-community/HunyuanVideo` |
| **Text Encoder 2** | `CLIPTextModel` | Encodes prompts into CLIP embeddings | Loaded from `hunyuanvideo-community/HunyuanVideo` |
| **VAE** | `AutoencoderKLHunyuanVideo` | Latent space encoding/decoding | Loaded from `hunyuanvideo-community/HunyuanVideo` |
| **Image Encoder** | `SiglipVisionModel` | Visual context encoding | Loaded from `lllyasviel/flux_redux_bfl` |

### Core Transformer Architecture

The `HunyuanVideoTransformer3DModelPacked` implements several key innovations:

```mermaid
graph TD
    Input[Input] --> PatchEmbed[HunyuanVideoPatchEmbed]
    PatchEmbed --> ContextEmbed[HunyuanVideoTokenRefiner]
    ContextEmbed --> TimeEmbed[CombinedTimestepGuidanceTextProjEmbeddings]
    
    subgraph "Dual Stream Processing"
        DualBlocks[HunyuanVideoTransformerBlock]
        DualBlocks --> Attention1[HunyuanAttnProcessorFlashAttnDouble]
    end
    
    subgraph "Single Stream Processing"
        SingleBlocks[HunyuanVideoSingleTransformerBlock]
        SingleBlocks --> Attention2[HunyuanAttnProcessorFlashAttnSingle]
    end
    
    TimeEmbed --> DualBlocks
    DualBlocks --> SingleBlocks
    SingleBlocks --> NormOut[AdaLayerNormContinuous]
    NormOut --> ProjOut[proj_out]
    ProjOut --> Output[Output]
    
    subgraph "Optimization Components"
        TeaCacheOpt[TeaCache System]
        RoPE[HunyuanVideoRotaryPosEmbed]
        CleanEmbed[HunyuanVideoPatchEmbedForCleanLatents]
    end
    
    TeaCacheOpt -.-> DualBlocks
    TeaCacheOpt -.-> SingleBlocks
    RoPE -.-> Attention1
    RoPE -.-> Attention2
    CleanEmbed -.-> PatchEmbed
```

Sources: [diffusers_helper/models/hunyuan_video_packed.py:727-804](), [diffusers_helper/models/hunyuan_video_packed.py:534-605](), [diffusers_helper/models/hunyuan_video_packed.py:608-681]()

## Generation Pipeline

The video generation process in FramePack follows a sequential pipeline that progressively creates video frames:

```mermaid
flowchart LR
    Input["Input Image + Text Prompt"] --> Encoding["Encoding"]
    
    subgraph "Encoding"
        IMG["image_encoder (SiglipVisionModel)"] --> LatentImage["Image Embeddings"]
        TXT1["text_encoder (LlamaModel)"] --> TextEmbeddings1["Llama Embeddings"]
        TXT2["text_encoder_2 (CLIPTextModel)"] --> TextEmbeddings2["CLIP Embeddings"]
        InpImg["Input Image"] --> VAEEnc["vae_encode()"]
        VAEEnc --> StartLatent["start_latent"]
    end
    
    subgraph "FramePack Generation"
        StartLatent --> FirstFrame["First Frame"]
        TextEmbeddings1 --> NextFramePredictor["sample_hunyuan()"]
        TextEmbeddings2 --> NextFramePredictor
        LatentImage --> NextFramePredictor
        FirstFrame --> NextFramePredictor
        NextFramePredictor --> LatentFrames["Generated Latent Frames"]
    end
    
    LatentFrames --> VAEDecode["vae_decode()"]
    VAEDecode --> PixelFrames["Pixel Space Frames"]
    PixelFrames --> MP4Encoding["save_bcthw_as_mp4()"]
    MP4Encoding --> FinalVideo["Final Video"]
    
    LatentPreview["Latent Preview"] -.-> NextFramePredictor
    LatentPreview -.-> UI["User Interface"]
```

Sources: [demo_gradio.py:120-134](), [demo_gradio.py:140-165](), [demo_gradio.py:241-270](), [demo_gradio.py:284-301]()

The generation pipeline consists of these key steps:

1. **Encoding**: The input image and text prompt are encoded using specialized encoders:
   - The input image is encoded by the VAE to obtain the starting latent representation
   - The text prompt is encoded by both LlamaModel and CLIPTextModel
   - The input image is also encoded by SiglipVisionModel to obtain visual context

2. **Next-Frame-Section Prediction**: The core of FramePack's innovation, where the transformer model generates the next section of frames based on the previous frames and text guidance.

3. **Progressive Generation**: The system generates video frames section by section, maintaining a history of generated frames to provide context for subsequent sections.

4. **Decoding and Output**: The generated latent frames are decoded through the VAE and encoded as an MP4 file for display to the user.

## Memory Management System

FramePack implements a sophisticated memory management architecture that adapts to available GPU memory, enabling operation from 6GB consumer GPUs to 60GB+ workstation cards. The system uses the `DynamicSwapInstaller` pattern for intelligent model loading/unloading.

### Memory Architecture

```mermaid
flowchart TD
    MemInit[Memory Initialization] --> VRAMCheck{VRAM Detection}
    
    VRAMCheck -->|">60GB"| HighMode[High VRAM Mode]
    VRAMCheck -->|"≤60GB"| LowMode[Low VRAM Mode]
    
    subgraph "High VRAM Strategy"
        HighMode --> LoadAll[Load All Models to GPU]
        LoadAll --> KeepResident[Keep Models GPU-Resident]
        KeepResident --> FastExecution[Fast Execution Path]
    end
    
    subgraph "Low VRAM Strategy"  
        LowMode --> DynamicSwap[DynamicSwapInstaller]
        DynamicSwap --> VAESlicing[vae.enable_slicing]
        DynamicSwap --> VAETiling[vae.enable_tiling]
        
        VAESlicing --> SeqLoad[Sequential Model Loading]
        VAETiling --> SeqLoad
        
        SeqLoad --> TextEncoders[load_model_as_complete - Text]
        TextEncoders --> ProcessText[encode_prompt_conds]
        ProcessText --> UnloadText[unload_complete_models - Text]
        
        UnloadText --> VAELoad[load_model_as_complete - VAE]
        VAELoad --> EncodeImg[vae_encode]
        EncodeImg --> UnloadVAE1[unload_complete_models - VAE]
        
        UnloadVAE1 --> ImgEncLoad[load_model_as_complete - ImageEnc]
        ImgEncLoad --> ProcessVision[hf_clip_vision_encode]
        ProcessVision --> UnloadImgEnc[unload_complete_models - ImageEnc]
        
        UnloadImgEnc --> TransLoad[load_model_as_complete - Transformer]
        TransLoad --> SampleGen[sample_hunyuan]
        SampleGen --> UnloadTrans[unload_complete_models - Transformer]
        
        UnloadTrans --> VAELoad2[load_model_as_complete - VAE]
        VAELoad2 --> DecodeLatents[vae_decode]
        DecodeLatents --> UnloadVAE2[unload_complete_models - VAE]
    end
    
    FastExecution --> VideoOutput[MP4 Generation]
    UnloadVAE2 --> VideoOutput
```

### Progressive Generation Memory Pattern

The constant context compression mechanism maintains fixed memory usage:

```mermaid
graph LR
    subgraph "Traditional Approach"
        T1[Frame 1] --> T2[Frame 1-2]
        T2 --> T3[Frame 1-3]
        T3 --> T4[Frame 1-4]
        T4 --> TN[Frame 1-N]
        TMemory[Memory: O(N)]
    end
    
    subgraph "FramePack Approach"
        F1[Source Frame] --> FC1[Constant Context]
        FC1 --> FS1[Section 1]
        FS1 --> FC2[Constant Context]
        FC2 --> FS2[Section 2]
        FS2 --> FC3[Constant Context]
        FC3 --> FSN[Section N]
        FMemory[Memory: O(1)]
    end
```

Sources: [README.md:32-46](), [diffusers_helper/models/hunyuan_video_packed.py:794-830]()

FramePack detects available VRAM and automatically switches between two memory management strategies:

1. **High-VRAM Mode** (>60GB):
   - All models are loaded into GPU memory simultaneously
   - Maximum speed but requires high-end GPUs

2. **Low-VRAM Mode** (<60GB):
   - Dynamic model swapping using `DynamicSwapInstaller`
   - Models are loaded only when needed and unloaded afterward
   - VAE slicing and tiling for memory-efficient processing
   - Allows running on GPUs with as little as 6GB VRAM

The implementation uses the `unload_complete_models()` and `load_model_as_complete()` functions to manage model loading and unloading, ensuring that only the necessary models are in GPU memory at any given time.

## FramePack's Context Compression Mechanism

The cornerstone of FramePack's architecture is its innovative context compression mechanism, which enables the generation of videos of arbitrary length with constant memory usage:

```mermaid
graph TD
    subgraph "Traditional Video Diffusion Models"
        A["Source Frame"] --> B["Frame 2"]
        B --> C["Frame 3"]
        C --> D["Frame 4"]
        D --> E["Frame 5"]
        E --> F["..."]
        F --> G["Frame N"]
        
        H["VRAM usage increases with video length"]
    end
    
    subgraph "FramePack Architecture"
        I["Source Frame"] --> J["Context Compression"]
        J --> K["Constant-size Context"]
        K --> L["Next Frame Section 1"]
        
        M["Next Frame Section 1"] --> N["Context Compression"]
        N --> O["Constant-size Context"]
        O --> P["Next Frame Section 2"]
        
        Q["Next Frame Section 2"] --> R["Context Compression"]
        R --> S["Constant-size Context"]
        S --> T["Next Frame Section 3"]
        
        U["VRAM usage remains constant regardless of video length"]
    end
```

Sources: [demo_gradio.py:183-195](), [demo_gradio.py:206-212]()

FramePack's approach differs from traditional video diffusion models in several key ways:

1. **Section-based Processing**: Instead of generating frames sequentially, FramePack generates sections of frames (controlled by the `latent_window_size` parameter).

2. **Context Compression**: Previous frames are compressed into a constant-size context, represented by `history_latents` in the code.

3. **Padding and Indices**: The system uses sophisticated padding and indexing mechanisms to maintain context between sections, as shown in the code with `latent_padding_size` and various indices.

This approach allows FramePack to generate videos of arbitrary length while maintaining constant memory usage, making it possible to create minute-long videos even on consumer-grade GPUs.

## User Interaction and Workflow

The user interaction with FramePack follows a specific workflow, managed through the Gradio interface:

```mermaid
sequenceDiagram
    actor User
    participant UI as "Gradio UI"
    participant Process as "process() function"
    participant Worker as "worker() function"
    participant Models as "ML Models"
    
    User->>UI: Upload image
    User->>UI: Enter text prompt
    User->>UI: Configure parameters
    User->>UI: Click "Start Generation"
    
    UI->>Process: Call process() function
    Process->>Worker: Create AsyncStream
    Process->>Worker: Launch worker thread
    
    Worker->>Models: Load models if needed
    Worker->>Models: Encode input image & prompt
    
    loop For each video section
        Worker->>Models: Generate next section of frames
        Models-->>Worker: Return latent frames
        Worker->>Worker: Decode latent frames
        Worker->>UI: Update progress & preview
        UI-->>User: Show current progress
    end
    
    Worker->>Worker: Create final video file
    Worker-->>Process: Return video path
    Process-->>UI: Display completed video
    UI-->>User: Show final result
    
    alt User wants to stop early
        User->>UI: Click "End Generation"
        UI->>Worker: Send termination signal
        Worker->>Worker: Clean up resources
        Worker-->>Process: Return partial result
    end
```

Sources: [demo_gradio.py:318-347](), [demo_gradio.py:102-315]()

The workflow is implemented through two main functions:

1. **`process()`**: Handles user inputs from the Gradio interface, creates an `AsyncStream` for communication, and launches the worker function asynchronously.

2. **`worker()`**: Performs the actual video generation, encodes the input image and text, generates video sections, and provides progress updates to the user interface.

The system also provides a mechanism for users to terminate the generation process early, implemented through the `end_process()` function.

## TeaCache Optimization System

FramePack implements a sophisticated TeaCache system within `HunyuanVideoTransformer3DModelPacked` that provides computational skipping based on relative L1 distance thresholds. This optimization can reduce generation time from ~2.5s to ~1.5s per frame.

### TeaCache Implementation

```mermaid
flowchart TD
    InitCache[initialize_teacache] --> SetParams{Set Parameters}
    SetParams --> EnableFlag[enable_teacache = True]
    SetParams --> StepCount[num_steps = 25]
    SetParams --> Threshold[rel_l1_thresh = 0.15]
    
    EnableFlag --> ForwardPass[transformer.forward]
    
    subgraph "TeaCache Forward Logic"
        ForwardPass --> ModulatedInput[modulated_inp = norm1]
        ModulatedInput --> StepCheck{cnt == 0 or cnt == num_steps-1?}
        
        StepCheck -->|Yes| ForceCalc[should_calc = True]
        StepCheck -->|No| L1Calc[curr_rel_l1 = abs distance]
        
        L1Calc --> Accumulate[accumulated_rel_l1_distance += rescale_func]
        Accumulate --> ThreshCheck{distance >= rel_l1_thresh?}
        
        ThreshCheck -->|Yes| DoCalc[should_calc = True]
        ThreshCheck -->|No| SkipCalc[should_calc = False]
        
        ForceCalc --> FullCompute[Run Transformer Blocks]
        DoCalc --> FullCompute
        SkipCalc --> ReuseResult[hidden_states += previous_residual]
        
        FullCompute --> SaveResidual[previous_residual = delta]
        ReuseResult --> NextStep[Continue Generation]
        SaveResidual --> NextStep
    end
    
    NextStep --> IncrementCount[cnt += 1]
    IncrementCount --> ForwardPass
```

### TeaCache Configuration Parameters

| Parameter | Default | Function | Impact |
|-----------|---------|----------|---------|
| `enable_teacache` | `False` | Enables/disables system | Speed vs Quality trade-off |
| `num_steps` | `25` | Number of diffusion steps | Step counting for cache decisions |
| `rel_l1_thresh` | `0.15` | L1 distance threshold | Higher = more skipping, less quality |
| `teacache_rescale_func` | Polynomial | Rescaling function | Calibrates distance measurements |

Sources: [diffusers_helper/models/hunyuan_video_packed.py:822-996](), [README.md:142-207]()

The TeaCache optimization is controlled through a user-configurable checkbox in the Gradio interface. When enabled, it initializes the transformer's TeaCache system with the specified number of steps, which can provide approximately 40% faster generation speed at the cost of occasional quality degradation, particularly in fine details like hands and fingers.

## Memory Requirements and Performance

FramePack's architecture is designed to work efficiently across a wide range of hardware configurations:

| Configuration | VRAM Required | Performance |
|---------------|--------------|-------------|
| High-VRAM Mode | >60GB | Fastest (~1.5s/frame with TeaCache) |
| Low-VRAM Mode | 6GB-60GB | Variable speed depending on VRAM |
| TeaCache Enabled | Same as above | ~40% speedup, slight quality reduction |
| TeaCache Disabled | Same as above | Highest quality, standard speed |

Sources: [demo_gradio.py:43-46](), [README.md:32-37]()

The system automatically detects available VRAM and adjusts its memory management strategy accordingly. Even on a laptop GPU with 6GB VRAM, FramePack can generate minute-long videos at 30fps, though at a reduced speed compared to high-end GPUs.

## Attention Mechanisms and Backend Support

FramePack supports multiple attention backends for optimal performance across different hardware configurations. The system automatically detects and configures available attention implementations.

### Attention Backend Architecture

```mermaid
graph TD
    AttentionInit[Attention Initialization] --> BackendDetect[Detect Available Backends]
    
    BackendDetect --> NativeSDPCheck[torch.backends.cuda checks]
    BackendDetect --> XformersCheck[Import xformers.ops]
    BackendDetect --> FlashAttnCheck[Import flash_attn]
    BackendDetect --> SageAttnCheck[Import sageattention]
    
    subgraph "Backend Priority Order"
        Priority1[sageattn / sageattn_varlen]
        Priority2[flash_attn_func / flash_attn_varlen_func]
        Priority3[xformers_attn_func]
        Priority4[torch.nn.functional.scaled_dot_product_attention]
    end
    
    subgraph "Attention Processors"
        FlashDouble[HunyuanAttnProcessorFlashAttnDouble]
        FlashSingle[HunyuanAttnProcessorFlashAttnSingle]
        VarlenFunc[attn_varlen_func]
    end
    
    Priority1 --> VarlenFunc
    Priority2 --> VarlenFunc
    Priority3 --> VarlenFunc
    Priority4 --> VarlenFunc
    
    VarlenFunc --> FlashDouble
    VarlenFunc --> FlashSingle
    
    FlashDouble --> DualStreamAttn[Dual Stream Transformer Blocks]
    FlashSingle --> SingleStreamAttn[Single Stream Transformer Blocks]
```

### Supported Attention Backends

| Backend | Implementation | Performance | Hardware Requirements |
|---------|----------------|-------------|----------------------|
| **SageAttention** | `sageattn`, `sageattn_varlen` | Highest performance | Modern CUDA GPUs |
| **Flash Attention** | `flash_attn_func`, `flash_attn_varlen_func` | High performance | CUDA GPUs with compute capability 7.5+ |
| **xFormers** | `memory_efficient_attention` | Good performance | Most CUDA GPUs |
| **PyTorch Native** | `scaled_dot_product_attention` | Baseline performance | All PyTorch installations |

Sources: [diffusers_helper/models/hunyuan_video_packed.py:21-59](), [diffusers_helper/models/hunyuan_video_packed.py:108-141](), [diffusers_helper/models/hunyuan_video_packed.py:143-217]()

The system uses Hugging Face's model repositories to load the necessary pre-trained models. The models are cached locally in the `./hf_download` directory, set through the `HF_HOME` environment variable, to avoid redownloading models on subsequent runs.

The authentication is handled by the `login()` function from the `diffusers_helper.hf_login` module, which manages the credentials for accessing the Hugging Face model repositories.

## Summary

FramePack's architecture represents a significant innovation in video generation, enabling the creation of long videos with constant memory usage. The key architectural components include:

1. A modular system with clearly defined components for user interaction, model management, and video generation
2. A sophisticated memory management system that adapts to available hardware resources
3. A novel context compression mechanism that maintains constant memory usage regardless of video length
4. Integration with external services like Hugging Face for model loading and authentication
5. Optional optimizations like TeaCache for improved performance

This architecture allows FramePack to generate high-quality videos up to 60 seconds long at 30fps, even on consumer-grade GPUs with limited memory.

Sources: [demo_gradio.py](), [README.md]()

---

