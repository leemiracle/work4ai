<!-- source: DeepWiki mcp.deepwiki.com · repo Wan-Video/Wan2.2 · page 6 Task-Specific Usage Guides · fetched 2026-11-19 -->

# Task-Specific Usage Guides

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides practical, hands-on instructions for generating videos using the five task-specific models in Wan2.2. Each section includes command-line examples, parameter explanations, hardware requirements, and optimization strategies.

For architectural details about these models, see [Model Implementations](#5). For CLI orchestration and configuration internals, see [Core Generation Pipeline](#4). For installation and setup, see [Getting Started](#3).

---

## Overview of Supported Tasks

Wan2.2 supports five distinct video generation tasks, each implemented as a separate model variant:

| Task | Model | Description | Resolution Support | Key Parameters |
|------|-------|-------------|-------------------|----------------|
| **T2V** | T2V-A14B | Generate video from text prompt | 480P, 720P | `--task t2v-A14B` |
| **I2V** | I2V-A14B | Generate video from image + text | 480P, 720P (aspect ratio from image) | `--task i2v-A14B --image` |
| **TI2V** | TI2V-5B | Text/Image-to-Video with high-compression VAE | 720P (1280×704 or 704×1280) | `--task ti2v-5B` |
| **S2V** | S2V-14B | Generate video from audio/speech + image | 480P, 720P (aspect ratio from image) | `--task s2v-14B --audio` |
| **Animate** | Animate-14B | Character animation and replacement | 720P (1280×720) | `--task animate-14B --src_root_path` |

All tasks are invoked through `generate.py` with task-specific arguments. The system automatically routes to the appropriate model implementation based on the `--task` parameter.

**Sources:** [README.md:106-112](), [README.md:132-291]()

---

## Common Parameters and Patterns

### Universal CLI Parameters

These parameters apply across all tasks:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--task` | string | **Required** | Task identifier: `t2v-A14B`, `i2v-A14B`, `ti2v-5B`, `s2v-14B`, `animate-14B` |
| `--ckpt_dir` | path | **Required** | Directory containing model checkpoints |
| `--prompt` | string | **Required** (except Animate) | Text description of desired video content |
| `--size` | string | Varies by task | Resolution as `width*height` (e.g., `1280*720`) |
| `--seed` | int | 42 | Random seed for reproducible generation |
| `--sampling_steps` | int | Task-specific | Number of diffusion denoising steps |
| `--guide_scale` | float | Task-specific | Classifier-free guidance scale |

**Sources:** [README.md:132-291]()

### Memory Optimization Flags

For deployment on consumer GPUs or memory-constrained systems:

| Flag | Effect | Recommended For | VRAM Savings |
|------|--------|-----------------|--------------|
| `--offload_model True` | Offload inactive models to CPU | Single-GPU with <80GB VRAM | ~40-50% |
| `--convert_model_dtype` | Convert parameters to config.param_dtype (typically bfloat16) | All single-GPU scenarios | ~50% |
| `--t5_cpu` | Place T5 encoder on CPU during inference | TI2V-5B on 24GB GPUs | ~10GB |

**Memory Optimization Pattern:**
```bash
# Minimal VRAM (24GB GPUs like RTX 4090)
--offload_model True --convert_model_dtype --t5_cpu

# Moderate VRAM (40-80GB GPUs)
--offload_model True --convert_model_dtype

# High VRAM (>80GB GPUs)
# No flags needed, faster execution
```

**Sources:** [README.md:147-149](), [README.md:226-233]()

### Distributed Inference Flags

For multi-GPU acceleration:

| Flag | Type | Description |
|------|------|-------------|
| `--dit_fsdp` | bool | Enable FSDP sharding for DiT model |
| `--t5_fsdp` | bool | Enable FSDP sharding for T5 encoder |
| `--ulysses_size` | int | Number of GPUs for Ulysses sequence parallelism (typically equals GPU count) |

Launch with `torchrun`:
```bash
torchrun --nproc_per_node=8 generate.py [task_args] --dit_fsdp --t5_fsdp --ulysses_size 8
```

**Sources:** [README.md:153-159](), [README.md:203-207]()

### Prompt Extension Configuration

Prompt extension enhances video quality by enriching input prompts:

| Method | Parameter | Requirements | Use Case |
|--------|-----------|--------------|----------|
| **DashScope API** | `--prompt_extend_method 'dashscope'` | `DASH_API_KEY` environment variable | Production, best quality |
| **Local Qwen** | `--prompt_extend_method 'local_qwen'` | Hugging Face model (3B-14B) | Offline, no API costs |

Common flags:
```bash
--use_prompt_extend                           # Enable extension
--prompt_extend_method 'dashscope'            # or 'local_qwen'
--prompt_extend_target_lang 'zh'              # Target language (e.g., 'zh', 'en')
--prompt_extend_model 'qwen-plus'             # For dashscope
--prompt_extend_model 'Qwen/Qwen2.5-7B-Instruct'  # For local_qwen
```

**DashScope Setup:**
```bash
export DASH_API_KEY=your_api_key
# For international users:
export DASH_API_URL='https://dashscope-intl.aliyuncs.com/api/v1'
```

**Sources:** [README.md:162-185]()

---

## Task 1: Text-to-Video (T2V) Generation

The T2V-A14B model generates videos from text prompts using a MoE architecture with 27B total parameters (14B active).

### Resolution Options

T2V supports two standard aspect ratios:

| Resolution | Aspect Ratio | Pixel Area | Use Case |
|------------|--------------|------------|----------|
| `1280*720` or `720*1280` | 16:9 | 921,600 | Standard HD, horizontal/vertical |
| `832*480` or `480*832` | 5:3 | 399,360 | Compact, lower memory |

**Sources:** [README.md:134]()

### Basic T2V Generation

#### Single-GPU Inference (Requires 80GB VRAM)

```bash
python generate.py \
  --task t2v-A14B \
  --size 1280*720 \
  --ckpt_dir ./Wan2.2-T2V-A14B \
  --prompt "Two anthropomorphic cats in comfy boxing gear and bright gloves fight intensely on a spotlighted stage."
```

**Sources:** [README.md:143-145]()

#### Single-GPU with Memory Optimization

```bash
python generate.py \
  --task t2v-A14B \
  --size 1280*720 \
  --ckpt_dir ./Wan2.2-T2V-A14B \
  --offload_model True \
  --convert_model_dtype \
  --prompt "Two anthropomorphic cats in comfy boxing gear and bright gloves fight intensely on a spotlighted stage."
```

This configuration enables generation on GPUs with less VRAM by offloading inactive models to CPU and converting parameters to bfloat16.

**Sources:** [README.md:143-149]()

#### Multi-GPU Inference (8 GPUs)

```bash
torchrun --nproc_per_node=8 generate.py \
  --task t2v-A14B \
  --size 1280*720 \
  --ckpt_dir ./Wan2.2-T2V-A14B \
  --dit_fsdp \
  --t5_fsdp \
  --ulysses_size 8 \
  --prompt "Two anthropomorphic cats in comfy boxing gear and bright gloves fight intensely on a spotlighted stage."
```

**Sources:** [README.md:157-159]()

### T2V with Prompt Extension

#### Using DashScope API

```bash
DASH_API_KEY=your_key torchrun --nproc_per_node=8 generate.py \
  --task t2v-A14B \
  --size 1280*720 \
  --ckpt_dir ./Wan2.2-T2V-A14B \
  --dit_fsdp \
  --t5_fsdp \
  --ulysses_size 8 \
  --prompt "Two anthropomorphic cats in comfy boxing gear and bright gloves fight intensely on a spotlighted stage" \
  --use_prompt_extend \
  --prompt_extend_method 'dashscope' \
  --prompt_extend_target_lang 'zh'
```

The DashScope method uses `qwen-plus` by default for T2V tasks. Only rank 0 calls the API to avoid redundant requests.

**Sources:** [README.md:171-173]()

#### Using Local Qwen Model

```bash
torchrun --nproc_per_node=8 generate.py \
  --task t2v-A14B \
  --size 1280*720 \
  --ckpt_dir ./Wan2.2-T2V-A14B \
  --dit_fsdp \
  --t5_fsdp \
  --ulysses_size 8 \
  --prompt "Two anthropomorphic cats in comfy boxing gear and bright gloves fight intensely on a spotlighted stage" \
  --use_prompt_extend \
  --prompt_extend_method 'local_qwen' \
  --prompt_extend_model 'Qwen/Qwen2.5-7B-Instruct' \
  --prompt_extend_target_lang 'zh'
```

Available local models:
- `Qwen/Qwen2.5-3B-Instruct` (lowest VRAM, faster)
- `Qwen/Qwen2.5-7B-Instruct` (balanced)
- `Qwen/Qwen2.5-14B-Instruct` (highest quality, more VRAM)

**Sources:** [README.md:176-185]()

### T2V Parameter Tuning

Default parameters from WAN_CONFIGS for T2V-A14B:

| Parameter | Default | Range | Effect |
|-----------|---------|-------|--------|
| `sampling_steps` | 40 | 20-50 | More steps = higher quality, slower |
| `guide_scale` | 5.0 | 1.0-10.0 | Higher = stronger prompt adherence |
| `frame_num` | 81 | Fixed | Number of frames generated |
| `sample_shift` | 5.0 | 1.0-10.0 | Noise schedule shift parameter |

**Sources:** [README.md:134-159]()

---

## Task 2: Image-to-Video (I2V) Generation

The I2V-A14B model generates videos from an input image and optional text prompt. The output video maintains the aspect ratio of the input image.

### Key Differences from T2V

1. **Aspect Ratio Preservation:** The `--size` parameter specifies the target pixel area, not exact dimensions. Final dimensions are computed to preserve the input image's aspect ratio.
2. **Conditional Image Input:** Requires `--image` parameter pointing to input image file.
3. **Optional Prompt:** Can generate with or without text prompt. Prompt extension can generate descriptions from the image.

**Sources:** [README.md:188-218]()

### Basic I2V Generation

#### Single-GPU Inference

```bash
python generate.py \
  --task i2v-A14B \
  --size 1280*720 \
  --ckpt_dir ./Wan2.2-I2V-A14B \
  --offload_model True \
  --convert_model_dtype \
  --image examples/i2v_input.JPG \
  --prompt "Summer beach vacation style, a white cat wearing sunglasses sits on a surfboard. The fluffy-furred feline gazes directly at the camera with a relaxed expression. Blurred beach scenery forms the background featuring crystal-clear waters, distant green hills, and a blue sky dotted with white clouds."
```

**Sources:** [README.md:194-196]()

#### Multi-GPU Inference

```bash
torchrun --nproc_per_node=8 generate.py \
  --task i2v-A14B \
  --size 1280*720 \
  --ckpt_dir ./Wan2.2-I2V-A14B \
  --dit_fsdp \
  --t5_fsdp \
  --ulysses_size 8 \
  --image examples/i2v_input.JPG \
  --prompt "Summer beach vacation style, a white cat wearing sunglasses sits on a surfboard..."
```

**Sources:** [README.md:205-207]()

### I2V Without Text Prompt

The model can generate motion from the image alone using prompt extension:

```bash
DASH_API_KEY=your_key torchrun --nproc_per_node=8 generate.py \
  --task i2v-A14B \
  --size 1280*720 \
  --ckpt_dir ./Wan2.2-I2V-A14B \
  --dit_fsdp \
  --t5_fsdp \
  --ulysses_size 8 \
  --prompt '' \
  --image examples/i2v_input.JPG \
  --use_prompt_extend \
  --prompt_extend_method 'dashscope'
```

The DashScope API uses `qwen-vl-max` for I2V tasks (vision-language model) to generate image descriptions.

**Sources:** [README.md:209-213]()

### I2V Resolution Calculation

The system computes output dimensions using the `best_output_size` utility:

```mermaid
graph TB
    InputImage["Input Image<br/>Original Width × Height"]
    SizeParam["--size Parameter<br/>e.g., '1280*720'<br/>(921,600 pixels)"]
    AspectRatio["Calculate Aspect Ratio<br/>ar = width / height"]
    
    MaxArea["MAX_AREA_CONFIGS<br/>Get max_area for task"]
    PatchAlign["Patch Alignment<br/>patch_size = (1,2,2)"]
    VAEAlign["VAE Stride Alignment<br/>vae_stride = (4,8,8)"]
    
    Optimize["Optimize Dimensions:<br/>- Divisible by patch/VAE strides<br/>- Preserve aspect ratio<br/>- Area ≤ max_area"]
    
    FinalDims["Final Latent Dimensions<br/>lat_h, lat_w"]
    OutputVideo["Output Video<br/>Maintains Input Aspect Ratio"]
    
    InputImage --> AspectRatio
    SizeParam --> MaxArea
    AspectRatio --> Optimize
    MaxArea --> Optimize
    PatchAlign --> Optimize
    VAEAlign --> Optimize
    Optimize --> FinalDims
    FinalDims --> OutputVideo
```

**Example:** For a 1920×1080 input image with `--size 1280*720`:
- Aspect ratio: 16:9
- Target area: 921,600 pixels
- After alignment: Output dimensions preserve 16:9 ratio within max area constraint

**Sources:** [README.md:200]()

---

## Task 3: Text-Image-to-Video (TI2V) Generation

The TI2V-5B model is a 5B dense model using Wan2.2-VAE with 16×16×4 compression, enabling 720P@24fps generation on consumer GPUs (24GB VRAM).

### Resolution Constraints

TI2V uses **fixed resolutions** optimized for Wan2.2-VAE:

| Orientation | Resolution | Aspect Ratio | Description |
|-------------|-----------|--------------|-------------|
| Landscape | `1280*704` | ~16:9 | Horizontal video |
| Portrait | `704*1280` | ~9:16 | Vertical video |

**Note:** Unlike I2V, TI2V does **not** automatically adjust aspect ratio from input images. Always specify `1280*704` or `704*1280`.

**Sources:** [README.md:219-252]()

### Text-to-Video with TI2V-5B

#### Single-GPU Inference (Requires ≥24GB VRAM)

```bash
python generate.py \
  --task ti2v-5B \
  --size 1280*704 \
  --ckpt_dir ./Wan2.2-TI2V-5B \
  --offload_model True \
  --convert_model_dtype \
  --t5_cpu \
  --prompt "Two anthropomorphic cats in comfy boxing gear and bright gloves fight intensely on a spotlighted stage"
```

This configuration runs on RTX 4090 (24GB) or similar GPUs. The `--t5_cpu` flag is essential for 24GB GPUs.

**Sources:** [README.md:224-227]()

#### High-VRAM Single-GPU (≥80GB)

```bash
python generate.py \
  --task ti2v-5B \
  --size 1280*704 \
  --ckpt_dir ./Wan2.2-TI2V-5B \
  --prompt "Two anthropomorphic cats in comfy boxing gear and bright gloves fight intensely on a spotlighted stage"
```

Remove memory optimization flags for faster execution on high-VRAM GPUs.

**Sources:** [README.md:233]()

### Image-to-Video with TI2V-5B

```bash
python generate.py \
  --task ti2v-5B \
  --size 1280*704 \
  --ckpt_dir ./Wan2.2-TI2V-5B \
  --offload_model True \
  --convert_model_dtype \
  --t5_cpu \
  --image examples/i2v_input.JPG \
  --prompt "Summer beach vacation style, a white cat wearing sunglasses sits on a surfboard..."
```

When `--image` is provided, the task switches to Image-to-Video mode. The aspect ratio logic is similar to I2V, but output dimensions are constrained to `1280*704` or `704*1280`.

**Sources:** [README.md:236-239]()

### Multi-GPU Inference with TI2V-5B

```bash
torchrun --nproc_per_node=8 generate.py \
  --task ti2v-5B \
  --size 1280*704 \
  --ckpt_dir ./Wan2.2-TI2V-5B \
  --dit_fsdp \
  --t5_fsdp \
  --ulysses_size 8 \
  --image examples/i2v_input.JPG \
  --prompt "Summer beach vacation style, a white cat wearing sunglasses sits on a surfboard..."
```

**Sources:** [README.md:248-250]()

### TI2V-5B Performance Characteristics

| GPU Configuration | Generation Time (5s@720P) | Peak VRAM | Notes |
|-------------------|---------------------------|-----------|-------|
| Single RTX 4090 (24GB) | ~9 minutes | ~22GB | With `--t5_cpu --offload_model --convert_model_dtype` |
| Single H100 (80GB) | ~3 minutes | ~40GB | No optimization flags |
| 8× H100 (FSDP+Ulysses) | ~1 minute | ~10GB per GPU | Fastest configuration |

**Sources:** [README.md:423-438]()

---

## Task 4: Speech-to-Video (S2V) Generation

The S2V-14B model generates audio-driven videos from audio input, reference image, and optional text prompt. It supports lip-sync, pose-driven generation, and TTS synthesis.

### Input Requirements

| Input | Required | Parameter | Description |
|-------|----------|-----------|-------------|
| **Audio** | Yes | `--audio` | Path to .wav or .mp3 audio file |
| **Reference Image** | Yes | `--image` | Portrait or character reference image |
| **Text Prompt** | Optional | `--prompt` | Description of scene/context |
| **Pose Video** | Optional | `--pose_video` | Drive character motion with pose sequence |

**Sources:** [README.md:254-290]()

### Basic S2V Generation

#### Single-GPU Inference

```bash
python generate.py \
  --task s2v-14B \
  --size 1024*704 \
  --ckpt_dir ./Wan2.2-S2V-14B/ \
  --offload_model True \
  --convert_model_dtype \
  --prompt "Summer beach vacation style, a white cat wearing sunglasses sits on a surfboard." \
  --image "examples/i2v_input.JPG" \
  --audio "examples/talk.wav"
```

The generated video length automatically adjusts to the audio duration (controlled by `--num_clip` if specified).

**Sources:** [README.md:258-262]()

#### Multi-GPU Inference

```bash
torchrun --nproc_per_node=8 generate.py \
  --task s2v-14B \
  --size 1024*704 \
  --ckpt_dir ./Wan2.2-S2V-14B/ \
  --dit_fsdp \
  --t5_fsdp \
  --ulysses_size 8 \
  --prompt "Summer beach vacation style, a white cat wearing sunglasses sits on a surfboard." \
  --image "examples/i2v_input.JPG" \
  --audio "examples/talk.wav"
```

**Sources:** [README.md:272-274]()

### Text-to-Speech (TTS) Integration

S2V integrates CosyVoice for speech synthesis, enabling generation from text:

```bash
python generate.py \
  --task s2v-14B \
  --size 1024*704 \
  --ckpt_dir ./Wan2.2-S2V-14B/ \
  --offload_model True \
  --convert_model_dtype \
  --prompt "Summer beach vacation style, a white cat wearing sunglasses sits on a surfboard." \
  --image "examples/i2v_input.JPG" \
  --enable_tts \
  --tts_prompt_audio "examples/zero_shot_prompt.wav" \
  --tts_prompt_text "希望你以后能够做的比我还好呦。" \
  --tts_text "收到好友从远方寄来的生日礼物，那份意外的惊喜与深深的祝福让我心中充满了甜蜜的快乐，笑容如花儿般绽放。"
```

**TTS Parameters:**
- `--enable_tts`: Enable CosyVoice TTS synthesis
- `--tts_prompt_audio`: Reference audio for voice cloning (3-10 seconds)
- `--tts_prompt_text`: Transcript of reference audio
- `--tts_text`: Text to synthesize into speech

**Sources:** [README.md:265-266]()

### Pose-Driven Generation

Provide a pose video to drive character motion while synchronizing with audio:

```bash
torchrun --nproc_per_node=8 generate.py \
  --task s2v-14B \
  --size 1024*704 \
  --ckpt_dir ./Wan2.2-S2V-14B/ \
  --dit_fsdp \
  --t5_fsdp \
  --ulysses_size 8 \
  --prompt "a person is singing" \
  --image "examples/pose.png" \
  --audio "examples/sing.MP3" \
  --pose_video "./examples/pose.mp4"
```

The model extracts pose information from `--pose_video` and applies it to the character in `--image`, synchronized with the audio input.

**Sources:** [README.md:278-280]()

### S2V Resolution Options

S2V supports multiple aspect ratios:

| Resolution | Aspect Ratio | Use Case |
|------------|--------------|----------|
| `1280*720` / `720*1280` | 16:9 | Standard HD |
| `832*480` / `480*832` | 5:3 | Compact |
| `1280*704` / `704*1280` | ~16:9 | Extended |
| `1024*704` / `704*1024` | 16:11 | Square-ish |

Like I2V, the `--size` parameter represents target area; final dimensions preserve input image aspect ratio.

**Sources:** [README.md:282]()

### S2V Workflow

```mermaid
graph LR
    subgraph "Input Processing"
        Audio["Audio File<br/>(.wav/.mp3)"]
        RefImg["Reference Image<br/>(Portrait)"]
        Pose["Pose Video<br/>(Optional)"]
        TTS["TTS Synthesis<br/>(Optional)"]
    end
    
    subgraph "Audio Encoding"
        Wav2Vec["AudioEncoder<br/>wav2vec2-large-xlsr-53"]
        BucketAlign["Bucket to FPS<br/>Frame Alignment"]
    end
    
    subgraph "Visual Encoding"
        VAEEnc["VAE Encoding<br/>Reference Image"]
        PoseProc["Pose Extraction<br/>From pose_video"]
    end
    
    subgraph "Generation"
        DiT["S2V-14B DiT<br/>Audio-Conditioned"]
        VAEDec["VAE Decoding"]
    end
    
    subgraph "Output"
        VideoOut["Video Output"]
        AudioMerge["Merge Video + Audio<br/>ffmpeg"]
        Final["Final Video with Audio"]
    end
    
    Audio --> Wav2Vec
    TTS --> Wav2Vec
    Wav2Vec --> BucketAlign
    
    RefImg --> VAEEnc
    Pose --> PoseProc
    
    BucketAlign --> DiT
    VAEEnc --> DiT
    PoseProc --> DiT
    
    DiT --> VAEDec
    VAEDec --> VideoOut
    VideoOut --> AudioMerge
    Audio --> AudioMerge
    TTS --> AudioMerge
    AudioMerge --> Final
```

**Sources:** [README.md:254-290]()

### Multi-Clip Generation

Control video length with `--num_clip` parameter:

```bash
python generate.py \
  --task s2v-14B \
  --size 1024*704 \
  --ckpt_dir ./Wan2.2-S2V-14B/ \
  --offload_model True \
  --convert_model_dtype \
  --prompt "Summer beach vacation style, a white cat wearing sunglasses sits on a surfboard." \
  --image "examples/i2v_input.JPG" \
  --audio "examples/talk.wav" \
  --num_clip 2
```

`--num_clip` specifies number of clips to generate. Without this parameter, video length automatically matches audio duration.

**Sources:** [README.md:288]()

---

## Task 5: Animation and Character Replacement

The Animate-14B model supports two modes:
1. **Animation Mode:** Generates video of reference character mimicking human motion from input video
2. **Replacement Mode:** Replaces character in input video with reference character

Both modes require preprocessing of input video before generation.

**Sources:** [README.md:292-421]()

### Preprocessing Requirements

All inputs must be preprocessed using `preprocess_data.py` before generation. This step extracts pose, face, and segmentation information.

#### Animation Mode Preprocessing

```bash
python ./wan/modules/animate/preprocess/preprocess_data.py \
    --ckpt_path ./Wan2.2-Animate-14B/process_checkpoint \
    --video_path ./examples/wan_animate/animate/video.mp4 \
    --refer_path ./examples/wan_animate/animate/image.jpeg \
    --save_path ./examples/wan_animate/animate/process_results \
    --resolution_area 1280 720 \
    --retarget_flag \
    --use_flux
```

**Animation Preprocessing Parameters:**
- `--retarget_flag`: Enable motion retargeting to reference character
- `--use_flux`: Use FLUX model for preprocessing (recommended)

**Sources:** [README.md:304-314]()

#### Replacement Mode Preprocessing

```bash
python ./wan/modules/animate/preprocess/preprocess_data.py \
    --ckpt_path ./Wan2.2-Animate-14B/process_checkpoint \
    --video_path ./examples/wan_animate/replace/video.mp4 \
    --refer_path ./examples/wan_animate/replace/image.jpeg \
    --save_path ./examples/wan_animate/replace/process_results \
    --resolution_area 1280 720 \
    --iterations 3 \
    --k 7 \
    --w_len 1 \
    --h_len 1 \
    --replace_flag
```

**Replacement Preprocessing Parameters:**
- `--replace_flag`: Enable replacement mode preprocessing
- `--iterations`: SAM2 tracking iterations
- `--k`: Number of frames for tracking
- `--w_len`, `--h_len`: Spatial window parameters for tracking

**Sources:** [README.md:315-328]()

### Preprocessing Workflow

```mermaid
graph TB
    subgraph "Input Files"
        InputVideo["Input Video<br/>(.mp4)"]
        RefImage["Reference Image<br/>(.jpeg/.png)"]
    end
    
    subgraph "Preprocessing Pipeline"
        SAM2["SAM2VideoPredictor<br/>Video Segmentation"]
        PoseExt["Pose Extraction<br/>Keypoint Detection"]
        FaceExt["Face Detection<br/>Facial Features"]
        BGSep["Background Separation<br/>(Replacement Mode)"]
        FLUX["FLUX Processing<br/>(Optional)"]
    end
    
    subgraph "Output Materials"
        PoseVideo["src_pose.mp4<br/>Pose Sequence"]
        FaceVideo["src_face.mp4<br/>Face Sequence"]
        RefProc["src_ref.png<br/>Processed Reference"]
        MaskVideo["src_mask.mp4<br/>(Replacement)"]
        BGVideo["src_bg.mp4<br/>(Replacement)"]
    end
    
    InputVideo --> SAM2
    InputVideo --> PoseExt
    InputVideo --> FaceExt
    RefImage --> RefProc
    
    SAM2 --> MaskVideo
    SAM2 --> BGSep
    BGSep --> BGVideo
    
    PoseExt --> PoseVideo
    FaceExt --> FaceVideo
    
    RefImage --> FLUX
    FLUX --> RefProc
```

**Sources:** [README.md:301-328]()

### Animation Mode Generation

After preprocessing, generate animated video:

#### Single-GPU Inference

```bash
python generate.py \
  --task animate-14B \
  --ckpt_dir ./Wan2.2-Animate-14B/ \
  --src_root_path ./examples/wan_animate/animate/process_results/ \
  --refert_num 1
```

**Sources:** [README.md:333-335]()

#### Multi-GPU Inference

```bash
python -m torch.distributed.run \
  --nnodes 1 \
  --nproc_per_node 8 \
  generate.py \
  --task animate-14B \
  --ckpt_dir ./Wan2.2-Animate-14B/ \
  --src_root_path ./examples/wan_animate/animate/process_results/ \
  --refert_num 1 \
  --dit_fsdp \
  --t5_fsdp \
  --ulysses_size 8
```

**Sources:** [README.md:339-341]()

### Replacement Mode Generation

Replacement mode requires additional `--replace_flag` and optional `--use_relighting_lora`:

#### Single-GPU Inference

```bash
python generate.py \
  --task animate-14B \
  --ckpt_dir ./Wan2.2-Animate-14B/ \
  --src_root_path ./examples/wan_animate/replace/process_results/ \
  --refert_num 1 \
  --replace_flag \
  --use_relighting_lora
```

**Sources:** [README.md:382-384]()

#### Multi-GPU Inference

```bash
python -m torch.distributed.run \
  --nnodes 1 \
  --nproc_per_node 8 \
  generate.py \
  --task animate-14B \
  --ckpt_dir ./Wan2.2-Animate-14B/ \
  --src_root_path ./examples/wan_animate/replace/process_results/ \
  --refert_num 1 \
  --replace_flag \
  --use_relighting_lora \
  --dit_fsdp \
  --t5_fsdp \
  --ulysses_size 8
```

**Sources:** [README.md:388-390]()

### Animation-Specific Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--src_root_path` | path | **Required** | Path to preprocessing output directory |
| `--refert_num` | int | 1 | Number of previous frames for temporal guidance |
| `--replace_flag` | bool | False | Enable replacement mode |
| `--use_relighting_lora` | bool | False | Apply relighting LoRA for better lighting consistency |
| `--clip_len` | int | 77 | Number of frames per clip |

**Temporal Guidance (`refert_num`):**
- `refert_num=1`: Use 1 previous frame for temporal consistency (default)
- Higher values increase temporal coherence but require more memory
- Configured via `prev_segment_conditioning_frames` in Diffusers pipeline

**Relighting LoRA:**
- Recommended for replacement mode
- Improves lighting consistency between reference character and background
- Requires LoRA weights in checkpoint directory

**Sources:** [README.md:333-390]()

### Diffusers Integration Example

#### Animation Mode

```python
from diffusers import WanAnimatePipeline
from diffusers.utils import export_to_video, load_image, load_video
import torch

device = "cuda:0"
dtype = torch.bfloat16
model_id = "Wan-AI/Wan2.2-Animate-14B-Diffusers"
pipe = WanAnimatePipeline.from_pretrained(model_id, torch_dtype=dtype)
pipe.to(device)

seed = 42
prompt = "People in the video are doing actions."

# Load preprocessing outputs
image = load_image("/path/to/animate/reference/image/src_ref.png")
pose_video = load_video("/path/to/animate/pose/video/src_pose.mp4")
face_video = load_video("/path/to/animate/face/video/src_face.mp4")

# Generate animation
animate_video = pipe(
    image=image,
    pose_video=pose_video,
    face_video=face_video,
    prompt=prompt,
    mode="animate",
    segment_frame_length=77,
    prev_segment_conditioning_frames=1,
    guidance_scale=1.0,
    num_inference_steps=20,
    generator=torch.Generator(device=device).manual_seed(seed),
).frames[0]

export_to_video(animate_video, "diffusers_animate.mp4", fps=30)
```

**Sources:** [README.md:345-376]()

#### Replacement Mode

```python
# create pipeline as in Animation Mode...

# Load preprocessing outputs for replacement
image = load_image("/path/to/replace/reference/image/src_ref.png")
pose_video = load_video("/path/to/replace/pose/video/src_pose.mp4")
face_video = load_video("/path/to/replace/face/video/src_face.mp4")
background_video = load_video("/path/to/replace/background/video/src_bg.mp4")
mask_video = load_video("/path/to/replace/mask/video/src_mask.mp4")

# Generate replacement
replace_video = pipe(
    image=image,
    pose_video=pose_video,
    face_video=face_video,
    background_video=background_video,
    mask_video=mask_video,
    prompt=prompt,
    mode="replace",
    segment_frame_length=77,
    prev_segment_conditioning_frames=1,
    guidance_scale=1.0,
    num_inference_steps=20,
    generator=torch.Generator(device=device).manual_seed(seed),
).frames[0]

export_to_video(replace_video, "diffusers_replace.mp4", fps=30)
```

**Sources:** [README.md:394-419]()

### Animation Compatibility Notes

**Important:** When using Wan-Animate, avoid using LoRA models trained on other Wan2.2 variants. Weight changes during LoRA training may cause unexpected behavior in the animation model.

**Sources:** [README.md:421]()

---

## Hardware Requirements Summary

| Model | Task | Minimum VRAM (Single-GPU) | Recommended Multi-GPU | Peak VRAM per GPU (Multi-GPU) |
|-------|------|---------------------------|------------------------|--------------------------------|
| T2V-A14B | Text-to-Video | 80GB (no optimization)<br/>~50GB (with optimization) | 8× 40GB+ | ~10-15GB with FSDP+Ulysses |
| I2V-A14B | Image-to-Video | 80GB (no optimization)<br/>~50GB (with optimization) | 8× 40GB+ | ~10-15GB with FSDP+Ulysses |
| TI2V-5B | Text/Image-to-Video | 24GB (with `--t5_cpu`) | 8× 24GB+ | ~8GB with FSDP+Ulysses |
| S2V-14B | Speech-to-Video | 80GB (no optimization)<br/>~50GB (with optimization) | 8× 40GB+ | ~10-15GB with FSDP+Ulysses |
| Animate-14B | Animation/Replacement | 80GB (no optimization) | 8× 40GB+ | ~10-15GB with FSDP+Ulysses |

**Optimization Strategies:**
- **Single-GPU <80GB:** Use `--offload_model True --convert_model_dtype --t5_cpu` (TI2V-5B)
- **Single-GPU 40-80GB:** Use `--offload_model True --convert_model_dtype`
- **Multi-GPU:** Use `--dit_fsdp --t5_fsdp --ulysses_size N` for optimal distribution

**Sources:** [README.md:423-438]()

---

## Output Management

All tasks save output to the current directory by default. Videos are saved with automatically generated filenames including timestamps and task identifiers.

### Video Output Format

- **Container:** MP4
- **FPS:** 
  - T2V/I2V/S2V: Configured via model (typically 30fps)
  - TI2V-5B: 24fps
  - Animate: 30fps
- **Audio Merging:** S2V automatically merges generated video with input audio using ffmpeg

### Custom Output Paths

The `generate.py` script accepts output path configuration through its implementation. Refer to [CLI Interface](#4.1) for detailed output path options.

**Sources:** [README.md:132-421]()

---

