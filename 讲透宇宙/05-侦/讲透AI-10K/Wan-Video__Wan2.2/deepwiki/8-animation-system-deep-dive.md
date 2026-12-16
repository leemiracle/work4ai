<!-- source: DeepWiki mcp.deepwiki.com · repo Wan-Video/Wan2.2 · page 8 Animation System Deep Dive · fetched 2026-11-19 -->

# Animation System Deep Dive

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [wan/animate.py](wan/animate.py)

</details>



## Purpose and Scope

This document provides comprehensive technical documentation of the Wan-Animate character animation system. It covers the `WanAnimate` class architecture, preprocessing pipeline integration, dual-mode generation (animation and replacement), and specialized components including CLIP visual encoding, face processing, and temporal guidance mechanisms.

For general usage instructions and examples, see [Animation and Character Replacement](#6.5). For SAM2 preprocessing details, see [SAM2 Video Preprocessing](#8.2). For animation-specific utilities and helper functions, see [Animation Components and Utilities](#8.3).

## System Overview

The animation system (`WanAnimate`) is a specialized 14B-parameter video generation pipeline designed for character-driven animation. Unlike the general-purpose T2V/I2V pipelines that use MoE architecture, `WanAnimate` employs a single dense 14B DiT model with domain-specific conditioning:

| Feature | T2V/I2V | WanAnimate |
|---------|---------|------------|
| Architecture | MoE (27B total, 14B active) | Dense 14B |
| Primary Input | Text or Image | Pose + Face + Reference Image |
| Conditioning | T5 Text Embeddings | T5 + CLIP Visual + Face Encoder |
| VAE | Wan2.1-VAE (8×8×4) | Wan2.1-VAE (8×8×4) |
| Preprocessing | Minimal | Required (SAM2-based) |
| Modes | Single | Dual (Animation/Replacement) |
| Temporal Guidance | None | Configurable (refert_num) |

The animation system operates on preprocessed inputs rather than raw images/videos, requiring a separate preprocessing stage using SAM2 video segmentation and pose extraction (see [#8.2](#8.2)).

Sources: [wan/animate.py:36-51]()

## Core Architecture Components

The `WanAnimate` system comprises six primary components that work together to generate character animations:

```mermaid
graph TB
    subgraph "WanAnimate Class"
        Init["__init__<br/>[wan/animate.py:38-142]"]
        Generate["generate()<br/>[wan/animate.py:297-648]"]
    end
    
    subgraph "Text Encoding"
        T5["T5EncoderModel<br/>[wan/animate.py:93-100]<br/>text_len from config<br/>t5_dtype, t5_checkpoint"]
    end
    
    subgraph "Visual Encoding"
        CLIP["CLIPModel<br/>[wan/animate.py:102-107]<br/>checkpoint: clip_checkpoint<br/>dtype: float16"]
        FaceEnc["Face Encoder<br/>Embedded in WanAnimateModel<br/>Processes face_pixel_values"]
    end
    
    subgraph "Diffusion Core"
        DiT["WanAnimateModel<br/>[wan/animate.py:116-122]<br/>from_pretrained()<br/>14B parameters<br/>param_dtype"]
    end
    
    subgraph "VAE System"
        VAE["Wan2_1_VAE<br/>[wan/animate.py:109-111]<br/>8x8x4 compression<br/>vae_checkpoint"]
    end
    
    subgraph "Optional Enhancement"
        LoRA["Relighting LoRA<br/>[wan/animate.py:179-189]<br/>rank=128, alpha=128<br/>lora_checkpoint"]
    end
    
    Init --> T5
    Init --> CLIP
    Init --> DiT
    Init --> VAE
    Init -.->|use_relighting_lora| LoRA
    
    Generate --> T5
    Generate --> CLIP
    Generate --> DiT
    Generate --> VAE
    
    LoRA -.-> DiT
    
    style DiT fill:#f9f9f9,stroke:#333,stroke-width:2px
    style CLIP fill:#f0f0f0,stroke:#333,stroke-width:2px
```

**Component Details:**

- **`WanAnimate`**: Main orchestrator class in [wan/animate.py:36](), manages model initialization, preprocessing integration, and generation loop
- **`T5EncoderModel`**: Shared text encoder for prompt conditioning, configured via `config.t5_checkpoint` and `config.text_len`
- **`CLIPModel`**: Visual feature extractor in [wan/animate.py:102-107](), encodes reference image for content consistency
- **`WanAnimateModel`**: 14B DiT transformer from `wan.modules.animate`, includes embedded face encoder for facial feature extraction
- **`Wan2_1_VAE`**: Latent encoder/decoder with 8×8×4 compression ratio (spatial: 8×8, temporal: 4)
- **Relighting LoRA**: Optional adapter in [wan/animate.py:179-189]() for character replacement lighting consistency, configured via `get_loraconfig()` with rank=128

Sources: [wan/animate.py:36-142](), [wan/animate.py:102-122]()

## Preprocessing Integration

The animation system requires structured preprocessing outputs, unlike T2V/I2V which accept raw inputs. The preprocessing stage (documented in [#8.2](#8.2)) produces a directory structure that `WanAnimate` consumes:

```mermaid
graph LR
    subgraph "Preprocessing Output Directory"
        SrcRoot["src_root_path/"]
        Pose["src_pose.mp4<br/>Body pose sequence"]
        Face["src_face.mp4<br/>Facial features"]
        Ref["src_ref.png<br/>Reference image"]
        BG["src_bg.mp4<br/>(Replacement mode)"]
        Mask["src_mask.mp4<br/>(Replacement mode)"]
    end
    
    subgraph "Data Loading Methods"
        PrepStd["prepare_source()<br/>[wan/animate.py:269-282]"]
        PrepRepl["prepare_source_for_replace()<br/>[wan/animate.py:284-295]"]
    end
    
    subgraph "Loaded Data"
        CondImg["cond_images<br/>NumPy array (T, H, W, 3)"]
        FaceImg["face_images<br/>NumPy array (T, H, W, 3)"]
        RefImg["refer_images<br/>NumPy array (H, W, 3)"]
        BGImg["bg_images<br/>(replacement)"]
        MaskImg["mask_images<br/>(replacement)"]
    end
    
    SrcRoot --> Pose
    SrcRoot --> Face
    SrcRoot --> Ref
    SrcRoot -.->|replace_flag=True| BG
    SrcRoot -.->|replace_flag=True| Mask
    
    Pose --> PrepStd
    Face --> PrepStd
    Ref --> PrepStd
    BG --> PrepRepl
    Mask --> PrepRepl
    
    PrepStd --> CondImg
    PrepStd --> FaceImg
    PrepStd --> RefImg
    PrepRepl --> BGImg
    PrepRepl --> MaskImg
    
    style PrepStd fill:#f9f9f9,stroke:#333,stroke-width:2px
    style PrepRepl fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**File Specifications:**

| File | Purpose | Format | Dimensions |
|------|---------|--------|------------|
| `src_pose.mp4` | Body pose guidance | Video | Variable (matched to target) |
| `src_face.mp4` | Facial features | Video | Resized to 512×512 |
| `src_ref.png` | Reference appearance | Image | Variable (padded to pose dims) |
| `src_bg.mp4` | Background for replacement | Video | Matched to pose dims |
| `src_mask.mp4` | Character segmentation | Video (grayscale) | Matched to pose dims |

The `prepare_source()` method in [wan/animate.py:269-282]() loads standard inputs using `decord.VideoReader`, while `prepare_source_for_replace()` in [wan/animate.py:284-295]() additionally loads background and mask for replacement mode. Reference images are padded to match pose video dimensions via `padding_resize()` in [wan/animate.py:237-267]().

Sources: [wan/animate.py:269-295](), [wan/animate.py:362-392]()

## Dual-Mode Operation

`WanAnimate` supports two distinct generation modes controlled by the `replace_flag` parameter:

### Animation Mode (replace_flag=False)

Standard character animation that generates motion while preserving character appearance from the reference image. The system combines:

1. **Pose Guidance**: Encoded from `src_pose.mp4` via VAE → `pose_latents`
2. **Face Features**: Encoded from `src_face.mp4` via embedded face encoder
3. **Reference Appearance**: CLIP encoding of `src_ref.png` for content consistency
4. **Temporal Guidance**: Previous frames (controlled by `refert_num`) constrain motion continuity

```mermaid
graph TB
    subgraph "Animation Mode Inputs"
        PoseVid["src_pose.mp4"]
        FaceVid["src_face.mp4"]
        RefImg["src_ref.png"]
        PrevFrames["Previous Frames<br/>(after first clip)"]
    end
    
    subgraph "Encoding Stage"
        VAEPose["VAE.encode()<br/>[wan/animate.py:508-510]<br/>→ pose_latents"]
        VAERef["VAE.encode()<br/>[wan/animate.py:513-514]<br/>→ ref_latents"]
        CLIPEnc["CLIP.visual()<br/>[wan/animate.py:520]<br/>→ clip_context"]
        VAETemp["VAE.encode()<br/>[wan/animate.py:536-547]<br/>→ y_reft"]
    end
    
    subgraph "Conditioning Assembly"
        MaskRef["get_i2v_mask()<br/>[wan/animate.py:516]<br/>mask_len=1"]
        MaskTemp["get_i2v_mask()<br/>[wan/animate.py:548]<br/>mask_len=refert_num"]
        Concat["torch.concat()<br/>[wan/animate.py:517-581]<br/>y_ref + y_reft"]
    end
    
    subgraph "Model Forward"
        DiTForward["noise_model()<br/>[wan/animate.py:610]<br/>context, clip_fea, y,<br/>pose_latents, face_pixel_values"]
    end
    
    PoseVid --> VAEPose
    RefImg --> VAERef
    RefImg --> CLIPEnc
    PrevFrames -.->|refert_num>0| VAETemp
    
    VAERef --> MaskRef
    VAETemp --> MaskTemp
    MaskRef --> Concat
    MaskTemp --> Concat
    
    Concat --> DiTForward
    VAEPose --> DiTForward
    CLIPEnc --> DiTForward
    FaceVid --> DiTForward
    
    style DiTForward fill:#f9f9f9,stroke:#333,stroke-width:2px
```

Sources: [wan/animate.py:508-610]()

### Replacement Mode (replace_flag=True)

Character replacement mode composites a new character into an existing background video. This mode requires additional inputs and uses the optional relighting LoRA for lighting consistency:

```mermaid
graph TB
    subgraph "Replacement Mode Inputs"
        AnimInputs["Standard Animation Inputs"]
        BGVid["src_bg.mp4<br/>Background video"]
        MaskVid["src_mask.mp4<br/>Character mask"]
    end
    
    subgraph "Mask Processing"
        MaskLoad["Load mask_images<br/>[wan/animate.py:294]<br/>Grayscale / 255"]
        MaskInvert["1 - mask_pixel_values<br/>[wan/animate.py:530-533]"]
        MaskResize["F.interpolate()<br/>[wan/animate.py:532-533]<br/>size=(H//8, W//8)"]
    end
    
    subgraph "Background Integration"
        BGEncode["VAE.encode()<br/>[wan/animate.py:524-529]<br/>Combine refer_t + bg"]
        MaskApply["get_i2v_mask()<br/>[wan/animate.py:534]<br/>mask_pixel_values"]
    end
    
    subgraph "Relighting"
        LoRAAdapter["Relighting LoRA<br/>[wan/animate.py:179-189]<br/>rank=128<br/>Lighting consistency"]
    end
    
    AnimInputs --> BGEncode
    BGVid --> BGEncode
    MaskVid --> MaskLoad
    MaskLoad --> MaskInvert
    MaskInvert --> MaskResize
    MaskResize --> MaskApply
    
    BGEncode --> MaskApply
    
    LoRAAdapter -.->|Applied to DiT| DiTForward["noise_model()<br/>With replaced background"]
    MaskApply --> DiTForward
    
    style DiTForward fill:#f9f9f9,stroke:#333,stroke-width:2px
    style LoRAAdapter fill:#f0f0f0,stroke:#333,stroke-width:2px
```

**Replacement Mode Processing:**

1. **Mask Inversion**: Masks are inverted (`1 - mask`) in [wan/animate.py:530]() so that character region = 0, background = 1
2. **Downsampling**: Masks are resized to latent space resolution (H//8, W//8) using nearest-neighbor interpolation [wan/animate.py:532-533]()
3. **Background Blending**: Previous temporal reference frames are blended with background video based on mask [wan/animate.py:524-529]()
4. **Relighting LoRA**: Optional adapter ensures lighting consistency between replaced character and background [wan/animate.py:179-189]()

Sources: [wan/animate.py:386-392](), [wan/animate.py:438-448](), [wan/animate.py:522-566]()

## Temporal Guidance Mechanism

The `refert_num` parameter controls temporal consistency by using previous generated frames as conditioning for subsequent clips. This implements a sliding window approach:

```mermaid
graph LR
    subgraph "Clip 0: Initialization"
        C0Init["Generate first clip<br/>clip_len frames<br/>refert_num = 0"]
        C0Out["Output: frames[0:clip_len]"]
    end
    
    subgraph "Clip 1: With Guidance"
        C1Ref["Use last refert_num frames<br/>from Clip 0 as reference"]
        C1Gen["Generate next<br/>clip_len - refert_num<br/>new frames"]
        C1Out["Output: frames[refert_num:clip_len]"]
    end
    
    subgraph "Clip 2: Continued"
        C2Ref["Use last refert_num frames<br/>from Clip 1 as reference"]
        C2Gen["Generate next<br/>clip_len - refert_num<br/>new frames"]
        C2Out["Output: frames[refert_num:clip_len]"]
    end
    
    C0Init --> C0Out
    C0Out --> C1Ref
    C1Ref --> C1Gen
    C1Gen --> C1Out
    C1Out --> C2Ref
    C2Ref --> C2Gen
    C2Gen --> C2Out
    
    style C1Ref fill:#f9f9f9,stroke:#333,stroke-width:2px
    style C2Ref fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Implementation Details:**

- **`refert_num` Constraint**: Must be 1 or 5 (asserted in [wan/animate.py:351]())
- **Clip Length**: Configurable via `clip_len` parameter (default: 77), must satisfy `4n+1` for VAE alignment
- **Frame Padding**: Input sequences are padded to valid length using `inputs_padding()` in [wan/animate.py:201-213](), which implements bidirectional mirroring
- **Overlap Handling**: Each clip after the first generates `clip_len - refert_num` new frames, with `refert_num` frames overlapping with previous clip
- **Mask Configuration**: First clip uses `mask_reft_len=0` [wan/animate.py:402-404](), subsequent clips use `mask_reft_len=refert_num` [wan/animate.py:404]()

**Temporal Reference Encoding:**

For clips after the first (start > 0), the system extracts previous frames and encodes them:

| Step | Code Location | Operation |
|------|---------------|-----------|
| Extract | [wan/animate.py:429-432]() | `out_frames[0, :, -refert_num:]` |
| Rearrange | [wan/animate.py:434-436]() | `c t h w -> 1 c t h w` |
| Encode | [wan/animate.py:536-547]() | VAE encode (animation) or blend with background (replacement) |
| Mask | [wan/animate.py:548]() or [wan/animate.py:534]() | `get_i2v_mask()` with appropriate mask_len |

The temporal guidance mechanism ensures smooth transitions between clips while avoiding error accumulation over long sequences.

Sources: [wan/animate.py:351](), [wan/animate.py:394-404](), [wan/animate.py:428-436](), [wan/animate.py:536-578]()

## Generation Loop Architecture

The `generate()` method implements a multi-clip diffusion sampling loop with dynamic conditioning:

```mermaid
graph TB
    subgraph "Initialization [wan/animate.py:353-393]"
        SetSeed["torch.Generator<br/>manual_seed(seed)"]
        LoadInputs["prepare_source()<br/>Load pose/face/ref"]
        PadInputs["inputs_padding()<br/>Extend to valid length"]
        EncodeText["T5.encode()<br/>context + context_null"]
    end
    
    subgraph "Clip Loop [wan/animate.py:397-646]"
        ClipCheck{"start + refert_num<br/>< len(cond_images)?"}
        PrepBatch["Prepare batch dict<br/>[wan/animate.py:406-453]<br/>conditioning_pixel_values<br/>face_pixel_values<br/>refer_pixel_values<br/>refer_t_pixel_values"]
        EncodeInputs["Encode inputs<br/>[wan/animate.py:508-581]<br/>VAE, CLIP, masks"]
        InitScheduler["Initialize Scheduler<br/>[wan/animate.py:485-504]<br/>UniPC or DPM++"]
    end
    
    subgraph "Diffusion Loop [wan/animate.py:603-635]"
        DiffCheck{"timestep<br/>remaining?"}
        ModelForward["noise_model()<br/>[wan/animate.py:610-623]<br/>Conditional + Unconditional"]
        CFG["Classifier-Free Guidance<br/>[wan/animate.py:619-623]<br/>guide_scale"]
        SchedulerStep["scheduler.step()<br/>[wan/animate.py:625-632]<br/>Update latents"]
    end
    
    subgraph "Decode & Advance"
        VAEDecode["VAE.decode()<br/>[wan/animate.py:637]<br/>Exclude first frame"]
        TrimOverlap["Trim refert_num frames<br/>[wan/animate.py:639-640]<br/>(if not first clip)"]
        Accumulate["Append to all_out_frames<br/>[wan/animate.py:642]"]
        AdvanceWindow["start += clip_len - refert_num<br/>[wan/animate.py:644-645]"]
    end
    
    SetSeed --> LoadInputs
    LoadInputs --> PadInputs
    PadInputs --> EncodeText
    EncodeText --> ClipCheck
    
    ClipCheck -->|Yes| PrepBatch
    ClipCheck -->|No| Concatenate["torch.cat(all_out_frames)<br/>[wan/animate.py:647]"]
    
    PrepBatch --> EncodeInputs
    EncodeInputs --> InitScheduler
    InitScheduler --> DiffCheck
    
    DiffCheck -->|Yes| ModelForward
    DiffCheck -->|No| VAEDecode
    
    ModelForward --> CFG
    CFG --> SchedulerStep
    SchedulerStep --> DiffCheck
    
    VAEDecode --> TrimOverlap
    TrimOverlap --> Accumulate
    Accumulate --> AdvanceWindow
    AdvanceWindow --> ClipCheck
    
    style ModelForward fill:#f9f9f9,stroke:#333,stroke-width:2px
    style CFG fill:#f0f0f0,stroke:#333,stroke-width:2px
```

**Key Loop Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `clip_len` | int | 77 | Frames per clip (must be 4n+1) |
| `refert_num` | int | 1 | Temporal guidance frames (1 or 5) |
| `sampling_steps` | int | 20 | Diffusion steps per clip |
| `guide_scale` | float | 1.0 | CFG scale (>1 for expression control) |
| `shift` | float | 5.0 | Noise schedule shift parameter |
| `sample_solver` | str | 'dpm++' | Scheduler: 'unipc' or 'dpm++' |

**Conditional Inputs Assembly:**

The `arg_c` dictionary in [wan/animate.py:583-590]() combines all conditioning signals:

- `context`: T5 text embeddings
- `seq_len`: Maximum sequence length (aligned to `sp_size` for sequence parallelism)
- `clip_fea`: CLIP visual features from reference image
- `y`: Combined reference and temporal latents with masks
- `pose_latents`: VAE-encoded pose guidance
- `face_pixel_values`: Raw face images (processed internally by face encoder)

For CFG when `guide_scale > 1`, an unconditional version `arg_null` is constructed with zeroed face features [wan/animate.py:592-601]().

Sources: [wan/animate.py:297-648](), [wan/animate.py:583-623]()

## Model Distribution and Memory Management

The animation system supports FSDP sharding and CPU offloading to enable generation on consumer GPUs:

```mermaid
graph TB
    subgraph "Initialization Options"
        InitCPU["init_on_cpu=True<br/>[wan/animate.py:48]<br/>Models start on CPU"]
        T5CPU["t5_cpu=True<br/>[wan/animate.py:47]<br/>Keep T5 on CPU"]
        T5FSDP["t5_fsdp=True<br/>[wan/animate.py:44]<br/>Shard T5 with FSDP"]
        DiTFSDP["dit_fsdp=True<br/>[wan/animate.py:45]<br/>Shard DiT with FSDP"]
        UseSP["use_sp=True<br/>[wan/animate.py:46]<br/>Sequence Parallelism"]
    end
    
    subgraph "Model Configuration [wan/animate.py:144-199]"
        ShardFn["shard_fn = partial(shard_model)<br/>[wan/animate.py:92]"]
        T5Config["T5 Configuration<br/>device=cpu initially<br/>Apply shard_fn if t5_fsdp"]
        DiTConfig["DiT Configuration<br/>Apply SP if use_sp<br/>Apply FSDP if dit_fsdp<br/>Apply dtype conversion"]
        LoRALoad["LoRA Loading<br/>lora_checkpoint<br/>set_peft_model_state_dict"]
    end
    
    subgraph "Runtime Offloading [wan/animate.py:368-378]"
        T5Offload{"t5_cpu?"}
        T5OnGPU["text_encoder.model.to(device)<br/>Encode on GPU"]
        T5OnCPU["Encode on CPU<br/>Move tensors to device"]
        FreeT5["text_encoder.model.cpu()<br/>[wan/animate.py:373]"]
    end
    
    InitCPU -.->|Disabled if FSDP/SP| T5Config
    T5CPU --> T5Config
    T5FSDP --> ShardFn
    DiTFSDP --> ShardFn
    UseSP --> DiTConfig
    
    ShardFn --> T5Config
    ShardFn --> DiTConfig
    T5Config --> LoRALoad
    DiTConfig --> LoRALoad
    
    T5Offload -->|No| T5OnGPU
    T5Offload -->|Yes| T5OnCPU
    T5OnGPU -.->|offload_model=True| FreeT5
    
    style DiTConfig fill:#f9f9f9,stroke:#333,stroke-width:2px
    style FreeT5 fill:#f0f0f0,stroke:#333,stroke-width:2px
```

**FSDP Configuration:**

- **T5 Sharding**: Applied via `shard_fn` if `t5_fsdp=True` [wan/animate.py:99](), reduces per-GPU memory for text encoder
- **DiT Sharding**: Applied via `shard_fn` if `dit_fsdp=True` [wan/animate.py:192](), shards 14B transformer parameters across GPUs
- **LoRA Handling**: FSDP-compatible loading via `set_peft_model_state_dict()` [wan/animate.py:189]() when `use_relighting_lora=True`

**Sequence Parallelism:**

When `use_sp=True`, the system modifies attention forward passes [wan/animate.py:169-174]():
- Replaces `block.self_attn.forward` with `sp_attn_forward` for all transformer blocks
- Sets `model.use_context_parallel = True` flag
- Requires `sp_size` to divide sequence length [wan/animate.py:477-479]()

**Memory Optimization:**

The `offload_model` parameter [wan/animate.py:310]() controls T5 CPU offloading during generation:
- **Encoding Stage**: T5 moved to GPU if not `t5_cpu`, then immediately moved back to CPU [wan/animate.py:368-378]()
- **VAE/DiT**: Remain on GPU throughout generation
- **CLIP**: Remains on GPU, called once per clip [wan/animate.py:520]()

This strategy enables 14B model generation on ~24GB VRAM.

Sources: [wan/animate.py:38-142](), [wan/animate.py:144-199](), [wan/animate.py:368-378]()

## Latent Space and Mask Design

The animation system uses a specialized latent space structure with integrated masking for temporal guidance:

```mermaid
graph TB
    subgraph "Input Dimensions"
        PixelSpace["Pixel Space<br/>H × W × T frames<br/>e.g., 720 × 1280 × 77"]
    end
    
    subgraph "VAE Compression [wan/animate.py:461-464]"
        SpatialComp["Spatial: 8×8<br/>lat_h = H // 8<br/>lat_w = W // 8"]
        TemporalComp["Temporal: 4<br/>lat_t = T // 4 + 1<br/>(with frame 0 special)"]
        Channels["16 channels"]
    end
    
    subgraph "Latent Structure [wan/animate.py:464-475]"
        TargetShape["target_shape<br/>[lat_t+1, lat_h, lat_w]<br/>Extra frame for reference"]
        NoiseInit["torch.randn()<br/>16 × (lat_t+1) × lat_h × lat_w"]
    end
    
    subgraph "Mask Construction [wan/animate.py:226-236]"
        MaskMethod["get_i2v_mask()<br/>lat_t, lat_h, lat_w, mask_len"]
        MaskInit["torch.zeros(1, (lat_t-1)*4+1, lat_h, lat_w)"]
        MaskFill["msk[:, :mask_len] = 1<br/>Mark conditioning frames"]
        MaskReshape["view + transpose<br/>→ [4, lat_t, lat_h, lat_w]"]
    end
    
    subgraph "Conditioning Assembly"
        RefMask["Reference Mask<br/>mask_len=1<br/>First frame only"]
        TempMask["Temporal Mask<br/>mask_len=refert_num<br/>Previous frames"]
        CombinedY["y = concat([y_ref, y_reft])<br/>[wan/animate.py:581]<br/>[20, lat_t+N, lat_h, lat_w]"]
    end
    
    PixelSpace --> SpatialComp
    PixelSpace --> TemporalComp
    SpatialComp --> TargetShape
    TemporalComp --> TargetShape
    Channels --> NoiseInit
    TargetShape --> NoiseInit
    
    TargetShape --> MaskMethod
    MaskMethod --> MaskInit
    MaskInit --> MaskFill
    MaskFill --> MaskReshape
    
    MaskMethod --> RefMask
    MaskMethod --> TempMask
    RefMask --> CombinedY
    TempMask --> CombinedY
    
    style CombinedY fill:#f9f9f9,stroke:#333,stroke-width:2px
    style MaskReshape fill:#f0f0f0,stroke:#333,stroke-width:2px
```

**Mask Structure Details:**

The `get_i2v_mask()` method in [wan/animate.py:226-236]() constructs masks for image-to-video style conditioning:

1. **Initial Shape**: Creates mask with shape `[1, (lat_t-1)*4+1, lat_h, lat_w]` matching pixel-space temporal dimension
2. **Conditioning Mark**: Sets first `mask_len` frames to 1, rest to 0
3. **Temporal Expansion**: First frame repeated 4× (temporal downsampling alignment)
4. **Reshape**: Converts to latent temporal structure via `view` and `transpose` → `[4, lat_t, lat_h, lat_w]`

**Conditioning Tensor `y` Composition:**

The conditioning tensor combines masked reference and temporal latents [wan/animate.py:517-581]():

| Component | Shape | Description |
|-----------|-------|-------------|
| `mask_ref` | [4, 1, lat_h, lat_w] | Reference frame mask (mask_len=1) |
| `ref_latents` | [16, 1, lat_h, lat_w] | VAE-encoded reference image |
| `y_ref` | [20, 1, lat_h, lat_w] | Concatenation of mask + latents |
| `msk_reft` | [4, lat_t, lat_h, lat_w] | Temporal guidance mask |
| `y_reft` | [20, lat_t, lat_h, lat_w] | Temporal latents (previous frames or zeros) |
| `y` (final) | [20, lat_t+1, lat_h, lat_w] | Combined reference + temporal conditioning |

The 20-channel structure (4 mask + 16 latents) is consistent with other Wan models' conditional input format.

Sources: [wan/animate.py:226-236](), [wan/animate.py:461-464](), [wan/animate.py:516-581]()

## Scheduler Configuration

The animation system supports two sampling schedulers with flow matching formulation:

```mermaid
graph TB
    subgraph "Scheduler Selection [wan/animate.py:485-504]"
        SolverCheck{"sample_solver"}
        UniPCPath["sample_solver='unipc'"]
        DPMPath["sample_solver='dpm++'"]
    end
    
    subgraph "UniPC Configuration [wan/animate.py:486-492]"
        UniPCInit["FlowUniPCMultistepScheduler<br/>num_train_timesteps<br/>shift=1<br/>use_dynamic_shifting=False"]
        UniPCSet["set_timesteps()<br/>sampling_steps<br/>shift parameter"]
        UniPCTime["timesteps = scheduler.timesteps"]
    end
    
    subgraph "DPM++ Configuration [wan/animate.py:494-502]"
        DPMInit["FlowDPMSolverMultistepScheduler<br/>num_train_timesteps<br/>shift=1<br/>use_dynamic_shifting=False"]
        SigmaCalc["get_sampling_sigmas()<br/>sampling_steps<br/>shift"]
        DPMTime["retrieve_timesteps()<br/>scheduler, sigmas"]
    end
    
    subgraph "Scheduler Step [wan/animate.py:625-632]"
        StepCall["scheduler.step()<br/>noise_pred<br/>timestep t<br/>latents<br/>generator"]
        StepOut["Returns: prev_sample<br/>Updated latents"]
    end
    
    SolverCheck -->|'unipc'| UniPCPath
    SolverCheck -->|'dpm++'| DPMPath
    
    UniPCPath --> UniPCInit
    UniPCInit --> UniPCSet
    UniPCSet --> UniPCTime
    
    DPMPath --> DPMInit
    DPMInit --> SigmaCalc
    SigmaCalc --> DPMTime
    
    UniPCTime --> StepCall
    DPMTime --> StepCall
    StepCall --> StepOut
    
    style SigmaCalc fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Scheduler Comparison:**

| Feature | UniPC | DPM++ |
|---------|-------|-------|
| Class | `FlowUniPCMultistepScheduler` | `FlowDPMSolverMultistepScheduler` |
| Timestep Setup | Direct `set_timesteps()` | Via `get_sampling_sigmas()` |
| Multistep Order | Higher-order predictor-corrector | Solver++ variant |
| Typical Steps | 20-40 | 20-40 |
| Speed | Faster per step | Slightly slower |
| Quality | Good for most cases | Better for complex motion |

**Shift Parameter:**

The `shift` parameter (default: 5.0) in [wan/animate.py:324]() controls the noise schedule:
- Applied in `set_timesteps()` for UniPC [wan/animate.py:491]()
- Applied in `get_sampling_sigmas()` for DPM++ [wan/animate.py:498]()
- Higher values → more noise at early steps, better for layout generation
- Lower values → cleaner start, better for refinement

Both schedulers use `num_train_timesteps` from config (typically 1000) and disable dynamic shifting for consistency.

Sources: [wan/animate.py:485-504](), [wan/animate.py:625-632]()

## Classifier-Free Guidance for Expression Control

The animation system implements optional CFG for fine-grained expression control:

```mermaid
graph TB
    subgraph "CFG Decision [wan/animate.py:592-601]"
        GuideCheck{"guide_scale > 1?"}
        BuildNull["Construct arg_null<br/>face_pixel_values_uncond<br/>= face_pixel_values * 0 - 1<br/>(all pixels set to -1)"]
    end
    
    subgraph "Dual Forward Pass [wan/animate.py:609-623]"
        CondForward["noise_pred_cond<br/>= noise_model(latents, t, **arg_c)"]
        UncondForward["noise_pred_uncond<br/>= noise_model(latents, t, **arg_null)"]
        CFGFormula["noise_pred = uncond<br/>+ guide_scale * (cond - uncond)"]
    end
    
    subgraph "Single Forward [guide_scale <= 1]"
        DirectForward["noise_pred<br/>= noise_pred_cond"]
    end
    
    GuideCheck -->|Yes| BuildNull
    GuideCheck -->|No| CondForward
    
    BuildNull --> CondForward
    BuildNull --> UncondForward
    
    CondForward --> CFGFormula
    UncondForward --> CFGFormula
    
    CondForward -.->|guide_scale <= 1| DirectForward
    
    style CFGFormula fill:#f9f9f9,stroke:#333,stroke-width:2px
    style BuildNull fill:#f0f0f0,stroke:#333,stroke-width:2px
```

**CFG Implementation Details:**

1. **Conditional Branch** [wan/animate.py:583-590]():
   - Full conditioning: text context, CLIP features, pose latents, face images
   - Used for guided generation

2. **Unconditional Branch** [wan/animate.py:593-601]():
   - **Text**: Uses `context_null` (negative prompt encoded by T5)
   - **CLIP**: Unchanged (reference image features preserved)
   - **Pose**: Unchanged (pose guidance preserved)
   - **Face**: Zeroed and offset by -1 (`face_pixel_values * 0 - 1`) - this removes facial expression guidance

3. **CFG Formula** [wan/animate.py:619-623]():
   ```
   noise_pred = noise_pred_uncond + guide_scale * (noise_pred_cond - noise_pred_uncond)
   ```

**Usage Recommendation:**

The documentation in [wan/animate.py:330-333]() states:
> "We only use it for expression control. In most cases, it's not necessary and faster generation can be achieved without it. When expression adjustments are needed, you may consider using this feature."

With `guide_scale=1.0` (default), CFG is disabled, and generation proceeds with single forward passes, halving computational cost.

Sources: [wan/animate.py:330-333](), [wan/animate.py:592-623]()

## Output Decoding and Assembly

The final stage converts latent representations to pixel-space video with overlap handling:

```mermaid
graph TB
    subgraph "Per-Clip Decoding [wan/animate.py:636-642]"
        LatentCast["x0.to(dtype=torch.float32)<br/>[wan/animate.py:636]"]
        VAEDecode["vae.decode([x0[0][:, 1:]])<br/>[wan/animate.py:637]<br/>Exclude first frame"]
        TrimCheck{"start != 0?"}
        TrimFrames["out_frames[:, :, refert_num:]<br/>[wan/animate.py:640]<br/>Remove overlap"]
        AppendCPU["all_out_frames.append(out_frames.cpu())<br/>[wan/animate.py:642]"]
    end
    
    subgraph "Final Assembly [wan/animate.py:647-648]"
        Concatenate["torch.cat(all_out_frames, dim=2)<br/>Concatenate along temporal dim"]
        TrimTotal["[:, :, :real_frame_len]<br/>Trim to original length"]
        RankCheck{"rank == 0?"}
        Return["Return videos[0]<br/>Shape: [C, T, H, W]"]
    end
    
    LatentCast --> VAEDecode
    VAEDecode --> TrimCheck
    
    TrimCheck -->|Yes| TrimFrames
    TrimCheck -->|No| AppendCPU
    TrimFrames --> AppendCPU
    
    AppendCPU --> Concatenate
    Concatenate --> TrimTotal
    TrimTotal --> RankCheck
    
    RankCheck -->|Yes| Return
    RankCheck -->|No| ReturnNone["Return None"]
    
    style VAEDecode fill:#f9f9f9,stroke:#333,stroke-width:2px
    style TrimTotal fill:#f0f0f0,stroke:#333,stroke-width:2px
```

**Decoding Process:**

1. **Type Conversion**: Latents converted from bfloat16 to float32 for VAE compatibility [wan/animate.py:636]()

2. **VAE Decode**: [wan/animate.py:637]()
   - Input: `x0[0][:, 1:]` - excludes first latent frame (reference frame)
   - Output: Pixel-space tensor with shape `[1, 3, T, H, W]`
   - Temporal expansion: `lat_t-1` latent frames → `(lat_t-1)*4` pixel frames

3. **Overlap Removal**: [wan/animate.py:639-640]()
   - First clip (start=0): Keep all frames
   - Subsequent clips: Remove first `refert_num` frames (overlap with previous clip)

4. **CPU Offload**: Decoded frames immediately moved to CPU to free GPU memory [wan/animate.py:642]()

**Final Assembly:**

The concatenation in [wan/animate.py:647]() merges all clips along temporal dimension (dim=2), then trims to `real_frame_len` to remove padding frames added by `inputs_padding()`. The function returns:
- **Rank 0**: `videos[0]` tensor with shape `[C, T, H, W]` (channels-first)
- **Other Ranks**: `None` (distributed inference uses rank 0 for output)

This output format is compatible with `save_video()` utility for MP4 encoding.

Sources: [wan/animate.py:636-648]()

---

