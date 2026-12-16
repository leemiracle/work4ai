<!-- source: DeepWiki mcp.deepwiki.com · repo meituan-longcat/LongCat-Video · page 3 Core Architecture · fetched 2026-11-12 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- assets/LongCat-Video-Avatar-1.5-Tech-Report.pdf
- longcat_video/modules/longcat_video_dit.py
- longcat_video/pipeline_longcat_video.py

</details>



This document describes the overall system architecture of LongCat-Video, including the central `LongCatVideoPipeline` class, core model components, and their interactions during video generation. For detailed information about specific topics, see: [System Design Overview](#3.1), [LongCatVideoPipeline](#3.2), [Model Components](#3.3), and [Latent Diffusion Process](#3.4).

## System Overview

LongCat-Video implements a unified video generation framework built around a 13.6 billion parameter diffusion transformer architecture. The system operates in latent space using a variational autoencoder (VAE) for compression, enabling efficient generation of high-resolution videos across three primary tasks: Text-to-Video (T2V), Image-to-Video (I2V), and Video Continuation (VC).

The architecture follows a pipeline design pattern where `LongCatVideoPipeline` orchestrates five core components, manages the diffusion sampling process, and coordinates distributed computation across multiple GPUs when needed.

## Component Architecture

The following diagram illustrates the primary classes and their relationships in the codebase:

```mermaid
graph TB
    subgraph "Pipeline Class"
        Pipeline["LongCatVideoPipeline<br/>pipeline_longcat_video.py:59"]
    end
    
    subgraph "Core Model Components"
        Tokenizer["AutoTokenizer<br/>from transformers"]
        TextEncoder["UMT5EncoderModel<br/>from transformers"]
        VAE["AutoencoderKLWan<br/>modules/autoencoder_kl_wan.py"]
        Scheduler["FlowMatchEulerDiscreteScheduler<br/>modules/scheduling_flow_match_euler_discrete.py"]
        DiT["LongCatVideoTransformer3DModel<br/>modules/longcat_video_dit.py"]
    end
    
    subgraph "Generation Methods"
        T2V["generate_t2v()<br/>:402-609"]
        I2V["generate_i2v()<br/>:613-833"]
        VC["generate_vc()<br/>:837-1094"]
        Refine["generate_refine()<br/>:1098-1337"]
    end
    
    subgraph "Supporting Systems"
        VideoProc["VideoProcessor<br/>from diffusers"]
        ContextParallel["context_parallel_util<br/>context_parallel/"]
        KVCache["KV Cache System<br/>:327-350"]
    end
    
    Pipeline --> Tokenizer
    Pipeline --> TextEncoder
    Pipeline --> VAE
    Pipeline --> Scheduler
    Pipeline --> DiT
    Pipeline --> VideoProc
    
    Pipeline --> T2V
    Pipeline --> I2V
    Pipeline --> VC
    Pipeline --> Refine
    
    T2V -.uses.-> ContextParallel
    I2V -.uses.-> ContextParallel
    VC -.uses.-> ContextParallel
    VC -.uses.-> KVCache
    Refine -.uses.-> ContextParallel
    
    DiT -.distributed via.-> ContextParallel
```

**Sources:** [longcat_video/pipeline_longcat_video.py:59-86]()

## Pipeline Initialization

The `LongCatVideoPipeline` class is initialized with five required components, each serving a distinct role in the generation process:

| Component | Type | Purpose | Initialized At |
|-----------|------|---------|----------------|
| `tokenizer` | `AutoTokenizer` | Converts text prompts into token IDs | [longcat_video/pipeline_longcat_video.py:78]() |
| `text_encoder` | `UMT5EncoderModel` | Encodes tokenized text into embedding space | [longcat_video/pipeline_longcat_video.py:77]() |
| `vae` | `AutoencoderKLWan` | Encodes/decodes between pixel and latent space | [longcat_video/pipeline_longcat_video.py:76]() |
| `scheduler` | `FlowMatchEulerDiscreteScheduler` | Manages timestep scheduling for diffusion | [longcat_video/pipeline_longcat_video.py:79]() |
| `dit` | `LongCatVideoTransformer3DModel` | Core 13.6B parameter diffusion transformer | [longcat_video/pipeline_longcat_video.py:80]() |

The pipeline stores key configuration parameters derived from component configs:

- `vae_scale_factor_temporal`: Temporal compression factor (default: 4) from [longcat_video/pipeline_longcat_video.py:83]()
- `vae_scale_factor_spatial`: Spatial compression factor (default: 8) from [longcat_video/pipeline_longcat_video.py:84]()
- `video_processor`: Handles video preprocessing/postprocessing from [longcat_video/pipeline_longcat_video.py:85]()

**Sources:** [longcat_video/pipeline_longcat_video.py:68-86]()

## Core Data Flow

The following diagram shows how data flows through the pipeline during video generation:

```mermaid
graph LR
    subgraph "Input Processing"
        TextIn["Text Prompt<br/>str or List[str]"]
        ImageIn["Image Input<br/>PipelineImageInput"]
        VideoIn["Video Input<br/>List[Image.Image]"]
        
        TextIn --> TokenizeEncode["encode_prompt()<br/>:126-189"]
        TokenizeEncode --> Tokenizer["tokenizer<br/>:104-112"]
        Tokenizer --> TextEnc["text_encoder<br/>:115"]
        
        ImageIn --> PrepLatents["prepare_latents()<br/>:215-283"]
        VideoIn --> PrepLatents
        PrepLatents --> VAEEncode["vae.encode()<br/>:274"]
    end
    
    subgraph "Latent Space Operations"
        TextEnc --> PromptEmbeds["prompt_embeds<br/>torch.Tensor"]
        VAEEncode --> CondLatents["cond_latents<br/>torch.Tensor"]
        
        RandomNoise["Random Noise<br/>torch.randn()<br/>:251"]
        CondLatents --> Latents["latents<br/>B×C×T×H÷8×W÷8"]
        RandomNoise --> Latents
        
        TimestepSched["Scheduler<br/>get_timesteps_sigmas()<br/>:313-325"]
    end
    
    subgraph "Denoising Loop"
        Latents --> DiTForward["dit.forward()<br/>:568-573"]
        PromptEmbeds --> DiTForward
        TimestepSched --> DiTForward
        
        DiTForward --> NoisePred["noise_pred<br/>torch.Tensor"]
        NoisePred --> CFG["Classifier-Free Guidance<br/>optimized_scale()<br/>:368-377"]
        CFG --> SchedStep["scheduler.step()<br/>:593"]
        SchedStep --> Latents
    end
    
    subgraph "Output Decoding"
        SchedStep --> FinalLatents["Final Latents"]
        FinalLatents --> Denorm["denormalize_latents()<br/>:390-399"]
        Denorm --> VAEDecode["vae.decode()<br/>:604"]
        VAEDecode --> PostProc["video_processor<br/>postprocess_video()<br/>:605"]
        PostProc --> Output["Output Video<br/>np.ndarray"]
    end
```

**Sources:** [longcat_video/pipeline_longcat_video.py:90-124](), [longcat_video/pipeline_longcat_video.py:215-283](), [longcat_video/pipeline_longcat_video.py:556-598](), [longcat_video/pipeline_longcat_video.py:601-608]()

## Generation Method Dispatcher

The pipeline provides four primary generation methods, each tailored for specific video generation tasks:

```mermaid
graph TB
    Pipeline["LongCatVideoPipeline"]
    
    Pipeline --> T2V["generate_t2v()<br/>Text-to-Video<br/>:402-609"]
    Pipeline --> I2V["generate_i2v()<br/>Image-to-Video<br/>:613-833"]
    Pipeline --> VC["generate_vc()<br/>Video Continuation<br/>:837-1094"]
    Pipeline --> Refine["generate_refine()<br/>Super-Resolution<br/>:1098-1337"]
    
    T2V --> T2VInput["Inputs:<br/>- prompt<br/>- height, width<br/>- num_frames<br/>- guidance_scale"]
    I2V --> I2VInput["Inputs:<br/>- image<br/>- prompt<br/>- resolution<br/>- num_frames"]
    VC --> VCInput["Inputs:<br/>- video<br/>- prompt<br/>- num_cond_frames<br/>- use_kv_cache"]
    Refine --> RefineInput["Inputs:<br/>- stage1_video<br/>- prompt<br/>- spatial_refine_only<br/>- t_thresh"]
    
    T2VInput --> CommonFlow["Common Flow:<br/>1. encode_prompt()<br/>2. prepare_latents()<br/>3. Denoising Loop<br/>4. VAE Decode"]
    I2VInput --> CommonFlow
    VCInput --> CommonFlow
    RefineInput --> CommonFlow
    
    T2VOutput["Output:<br/>480p @ 15fps<br/>93 frames"]
    I2VOutput["Output:<br/>480p @ 15fps<br/>93 frames"]
    VCOutput["Output:<br/>480p @ 15fps<br/>93 frames"]
    RefineOutput["Output:<br/>720p @ 30fps<br/>Upscaled"]
    
    CommonFlow --> T2VOutput
    CommonFlow --> I2VOutput
    CommonFlow --> VCOutput
    CommonFlow --> RefineOutput
```

**Sources:** [longcat_video/pipeline_longcat_video.py:402-1337]()

### Method-Specific Characteristics

Each generation method implements specialized handling for its task:

**`generate_t2v`** [longcat_video/pipeline_longcat_video.py:402-609]():
- Generates video from pure text prompts without visual conditioning.
- Uses random latent initialization [longcat_video/pipeline_longcat_video.py:538-548]().
- Applies classifier-free guidance with optimized scaling [longcat_video/pipeline_longcat_video.py:575-587]().

**`generate_i2v`** [longcat_video/pipeline_longcat_video.py:613-833]():
- Conditions generation on a single input image.
- Encodes image through VAE into first latent frame [longcat_video/pipeline_longcat_video.py:752-769]().
- Sets first frame timestep to 0 during denoising [longcat_video/pipeline_longcat_video.py:788-789]().
- Only denoises frames after the first [longcat_video/pipeline_longcat_video.py:817]().

**`generate_vc`** [longcat_video/pipeline_longcat_video.py:837-1094]():
- Extends existing video with new frames.
- Uses configurable number of conditioning frames [longcat_video/pipeline_longcat_video.py:844]().
- Supports KV caching for efficiency via `_cache_clean_latents()` [longcat_video/pipeline_longcat_video.py:330-342]().
- Optional `enhance_hf` parameter adjusts timestep schedule [longcat_video/pipeline_longcat_video.py:984-993]().

**`generate_refine`** [longcat_video/pipeline_longcat_video.py:1098-1337]():
- Upscales low-resolution videos to high-resolution.
- Interpolates stage1 video to target resolution [longcat_video/pipeline_longcat_video.py:1230-1234]().
- Uses Block Sparse Attention (BSA) with 4-frame granularity [longcat_video/pipeline_longcat_video.py:1238-1251]().

**Sources:** [longcat_video/pipeline_longcat_video.py:402-1337]()

## Latent Space Operations

The system operates primarily in compressed latent space to reduce computational cost:

```mermaid
graph LR
    subgraph "Pixel Space"
        PixelVideo["Video Tensor<br/>B×C×T×H×W<br/>Range: [-1, 1]"]
    end
    
    subgraph "Latent Space"
        EncodedLatents["Encoded Latents<br/>B×16×T÷4×H÷8×W÷8<br/>Raw Output"]
        NormLatents["Normalized Latents<br/>normalize_latents()<br/>:379-388"]
        DenormLatents["Denormalized Latents<br/>denormalize_latents()<br/>:390-399"]
    end
    
    subgraph "Diffusion Process"
        NoisyLatents["Noisy Latents<br/>Timestep t"]
        DenoisedLatents["Denoised Latents<br/>Timestep t-1"]
    end
    
    PixelVideo -->|"vae.encode()<br/>8x spatial, 4x temporal"| EncodedLatents
    EncodedLatents -->|"Apply mean/std<br/>from config"| NormLatents
    
    NormLatents --> NoisyLatents
    NoisyLatents -->|"DiT + Scheduler"| DenoisedLatents
    DenoisedLatents -->|"Iterate"| NoisyLatents
    
    DenoisedLatents -->|"After all steps"| DenormLatents
    DenormLatents -->|"vae.decode()<br/>Upsample 8x, 4x"| PixelVideo
```

The VAE applies normalization using mean and standard deviation values from its config [longcat_video/pipeline_longcat_video.py:379-399](). The spatial compression factor of 8 and temporal compression factor of 4 reduce a 480×832×93 video to 60×104×24 latents.

**Sources:** [longcat_video/pipeline_longcat_video.py:83-85](), [longcat_video/pipeline_longcat_video.py:379-399]()

## Prompt Encoding Pipeline

Text prompts are processed through multiple stages before reaching the transformer:

```mermaid
graph TD
    RawPrompt["Raw Text Prompt<br/>str or List[str]"]
    
    RawPrompt --> Clean["prompt_clean()<br/>:55-57"]
    Clean --> CleanedPrompt["Cleaned Prompt<br/>whitespace + ftfy"]
    
    CleanedPrompt --> TokenizeStep["tokenizer()<br/>:104-112"]
    TokenizeStep --> TokenIDs["input_ids<br/>torch.LongTensor<br/>Max Length: 512"]
    TokenizeStep --> AttentionMask["attention_mask<br/>torch.LongTensor"]
    
    TokenIDs --> TextEncoderStep["text_encoder()<br/>:115"]
    AttentionMask --> TextEncoderStep
    
    TextEncoderStep --> PromptEmbeds["prompt_embeds<br/>B×1×512×4096<br/>:116"]
    
    subgraph "Classifier-Free Guidance"
        PromptEmbeds --> ConcatCFG["torch.cat()<br/>:527-528"]
        NegativePrompt["negative_prompt<br/>empty string or custom"] --> NegTokenize["Tokenize + Encode<br/>:178-184"]
        NegTokenize --> NegEmbeds["negative_prompt_embeds<br/>B×1×512×4096"]
        NegEmbeds --> ConcatCFG
        ConcatCFG --> FinalEmbeds["Combined Embeds<br/>2B×1×512×4096<br/>[neg, pos]"]
    end
    
    FinalEmbeds --> DiT["DiT Transformer<br/>Cross-Attention"]
```

The `_get_t5_prompt_embeds()` method [longcat_video/pipeline_longcat_video.py:90-124]() handles text encoding, including padding to `max_sequence_length` (default 512 tokens).

**Sources:** [longcat_video/pipeline_longcat_video.py:43-57](), [longcat_video/pipeline_longcat_video.py:90-124](), [longcat_video/pipeline_longcat_video.py:126-189]()

## Diffusion Timestep Scheduling

The scheduler manages the denoising process across multiple timesteps:

```mermaid
graph TB
    subgraph "Scheduler Configuration"
        NumSteps["num_inference_steps<br/>int (e.g., 50)"]
        UseDistill["use_distill<br/>bool"]
        
        NumSteps --> GetTimesteps["get_timesteps_sigmas()<br/>:313-325"]
        UseDistill --> GetTimesteps
    end
    
    subgraph "Standard Schedule"
        GetTimesteps --> StandardPath["use_distill=False<br/>:323"]
        StandardPath --> LinearSigmas["torch.linspace(1, 0.001)<br/>50 steps"]
    end
    
    subgraph "Distillation Schedule"
        GetTimesteps --> DistillPath["use_distill=True<br/>:314-321"]
        DistillPath --> DistillIndices["50 fixed indices<br/>in [0, 1000]"]
        DistillIndices --> SubsampleIndices["Subsample to<br/>num_inference_steps"]
        SubsampleIndices --> DistillSigmas["Reduced sigmas<br/>16 steps typical"]
    end
    
    LinearSigmas --> SetTimesteps["scheduler.set_timesteps()<br/>:532"]
    DistillSigmas --> SetTimesteps
    
    SetTimesteps --> Timesteps["self.scheduler.timesteps<br/>torch.Tensor"]
    
    Timesteps --> Loop["Denoising Loop<br/>:557"]
    Loop --> DiTForward["dit(latents, t)<br/>:568-573"]
    DiTForward --> SchedulerStep["scheduler.step()<br/>:593"]
    SchedulerStep --> UpdatedLatents["Updated Latents<br/>x_t -> x_t-1"]
    UpdatedLatents -->|"Next iteration"| Loop
```

The distillation schedule [longcat_video/pipeline_longcat_video.py:314-321]() enables faster inference with fewer steps. For video continuation with `enhance_hf=True`, a custom schedule is applied [longcat_video/pipeline_longcat_video.py:984-993]().

**Sources:** [longcat_video/pipeline_longcat_video.py:313-325](), [longcat_video/pipeline_longcat_video.py:530-534](), [longcat_video/pipeline_longcat_video.py:984-993]()

## Classifier-Free Guidance Implementation

The pipeline implements an optimized variant of classifier-free guidance:

```mermaid
graph TB
    subgraph "Input Preparation"
        Latents["latents<br/>B×C×T×H×W"]
        PosPrompt["prompt_embeds<br/>B×1×512×4096"]
        NegPrompt["negative_prompt_embeds<br/>B×1×512×4096"]
        
        Latents --> Duplicate["torch.cat([latents] * 2)<br/>:563"]
        PosPrompt --> CombinePrompts["torch.cat([neg, pos])<br/>:527-528"]
        NegPrompt --> CombinePrompts
        
        Duplicate --> LatentInput["latent_model_input<br/>2B×C×T×H×W"]
        CombinePrompts --> PromptInput["Combined Prompts<br/>2B×1×512×4096"]
    end
    
    subgraph "Model Forward Pass"
        LatentInput --> DiT["dit.forward()<br/>:568-573"]
        PromptInput --> DiT
        Timestep["timestep"] --> DiT
        
        DiT --> NoisePred["noise_pred<br/>2B×C×T×H×W"]
    end
    
    subgraph "CFG Computation"
        NoisePred --> Split["chunk(2)<br/>:576"]
        Split --> Uncond["noise_pred_uncond<br/>B×C×T×H×W"]
        Split --> Cond["noise_pred_cond<br/>B×C×T×H×W"]
        
        Uncond --> Flatten1["reshape(B, -1)<br/>:580"]
        Cond --> Flatten2["reshape(B, -1)<br/>:579"]
        
        Flatten1 --> OptScale["optimized_scale()<br/>:368-377"]
        Flatten2 --> OptScale
        
        OptScale --> StStar["st_star<br/>B×1<br/>Optimal rescaling"]
    end
    
    subgraph "Final Prediction"
        StStar --> Formula["noise_pred_uncond * st_star +<br/>guidance_scale *<br/>(noise_pred_cond - noise_pred_uncond * st_star)<br/>:587"]
        Uncond --> Formula
        Cond --> Formula
        GuidanceScale["guidance_scale<br/>(e.g., 4.0)"] --> Formula
        
        Formula --> FinalPred["Final noise_pred<br/>B×C×T×H×W"]
    end
```

The `optimized_scale()` method [longcat_video/pipeline_longcat_video.py:368-377]() implements the CFG-Zero optimization, computing an optimal rescaling factor `st_star`.

**Sources:** [longcat_video/pipeline_longcat_video.py:368-377](), [longcat_video/pipeline_longcat_video.py:575-587]()

## KV Cache System for Video Continuation

Video continuation uses KV caching to avoid recomputing attention for conditioning frames:

```mermaid
graph TB
    subgraph "Cache Creation Phase"
        CondLatents["cond_latents<br/>First num_cond_latents<br/>:1023"]
        ZeroTimestep["timestep = 0<br/>:331"]
        EmptyEmbeds["empty_embeds<br/>Placeholder<br/>:333"]
        
        CondLatents --> CacheForward["dit.forward()<br/>return_kv=True<br/>skip_crs_attn=True<br/>:334-341"]
        ZeroTimestep --> CacheForward
        EmptyEmbeds --> CacheForward
        
        CacheForward --> KVDict["kv_cache_dict<br/>Dict[str, Tuple]<br/>:341"]
    end
    
    subgraph "Denoising with Cache"
        NewLatents["latents<br/>Only new frames<br/>:1026"]
        KVDict --> DenoisingLoop["Denoising Loop<br/>:1030-1079"]
        NewLatents --> DenoisingLoop
        
        DenoisingLoop --> DiTCached["dit.forward()<br/>kv_cache_dict=kv_cache_dict<br/>:1045-1052"]
        DiTCached --> NoisePred["noise_pred<br/>Only for new frames"]
        
        NoisePred --> UpdateNew["Update new latents<br/>:1073"]
    end
    
    subgraph "Final Concatenation"
        CondLatents --> ConcatFinal["torch.cat([cond, new])<br/>:1082"]
        UpdateNew --> FinalLatents["Final latents<br/>All frames"]
        FinalLatents --> ConcatFinal
    end
    
    ConcatFinal --> Decode["VAE Decode<br/>:1089"]
```

The `_cache_clean_latents()` method [longcat_video/pipeline_longcat_video.py:330-342]() computes and caches self-attention key-value pairs for conditioning frames.

**Sources:** [longcat_video/pipeline_longcat_video.py:327-350](), [longcat_video/pipeline_longcat_video.py:1022-1082]()

## Memory Management

The pipeline implements explicit memory management utilities:

```python
def torch_gc():
    torch.cuda.empty_cache()
    torch.cuda.ipc_collect()
```

The `torch_gc()` function [longcat_video/pipeline_longcat_video.py:26-28]() is called at critical points, such as after VAE decoding of stage1 video in refinement [longcat_video/pipeline_longcat_video.py:1260-1261]().

**Sources:** [longcat_video/pipeline_longcat_video.py:26-28](), [longcat_video/pipeline_longcat_video.py:1260-1261](), [longcat_video/pipeline_longcat_video.py:1340-1361]()

---

