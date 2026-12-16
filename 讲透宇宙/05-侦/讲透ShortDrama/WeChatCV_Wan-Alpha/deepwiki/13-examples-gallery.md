<!-- source: DeepWiki mcp.deepwiki.com · repo WeChatCV/Wan-Alpha · page 13 Examples Gallery · fetched 2026-11-12 -->

# Examples Gallery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- assets/girl.gif
- assets/girl_pha.gif
- readme.md

</details>



This page showcases example outputs from Wan-Alpha with their corresponding prompts and generation settings. Each example demonstrates different capabilities of the system, including realistic scenes, semi-transparent objects, glowing effects, and fine-grained details like hair and bubbles. 

For detailed guidance on writing effective prompts, see [Prompt Engineering](#6). For information about configuring generation parameters, see [CLI Usage Guide](#4) and [ComfyUI Integration](#5).

---

## Example Categories

Wan-Alpha specializes in generating RGBA videos across several key categories that leverage its dual-VAE architecture and alpha channel capabilities:

| Category | Key Characteristics | Example Subjects |
|----------|---------------------|------------------|
| **Realistic Style** | Natural lighting, accurate physics, photorealistic rendering | People, animals, everyday objects |
| **Semi-Transparent Objects** | Complex alpha channel gradients, translucent materials | Bubbles, glass, water droplets, fabric |
| **Glowing Effects** | Luminous objects with soft alpha boundaries | Fireflies, neon lights, magical effects |
| **Fine-Grained Details** | Hair strands, fur, feathers with precise alpha edges | Human hair, animal fur, dandelion seeds |
| **Complex Compositions** | Multiple transparent elements interacting | Underwater scenes, particle effects |

**Sources**: [readme.md:19-22]()

---

## Prompt-to-Parameter Mapping

```mermaid
graph TB
    subgraph "Prompt Components"
        BG["Background Requirement<br/>'transparent background'"]
        SHOT["Shot Type<br/>'Medium shot'<br/>'Close-up'<br/>'Wide shot'"]
        SUBJECT["Subject Description<br/>'little girl with bubbles'<br/>'colorful parrot flying'"]
        STYLE["Visual Style<br/>'Realistic style'<br/>'Cartoon style'"]
    end
    
    subgraph "Generation Parameters"
        FRAME["--frame_num<br/>81 frames default<br/>~5 seconds @ 16 FPS"]
        STEPS["--sample_steps<br/>4 steps with LightX2V<br/>50+ without"]
        CFG["--sample_guide_scale<br/>1.0 default<br/>Higher = more prompt adherence"]
        SIZE["--size<br/>832*480<br/>720*480<br/>1280*720"]
        SEED["--seed<br/>Optional fixed seed<br/>Random if not specified"]
    end
    
    subgraph "Model Configuration"
        LORA_RATIO["--lora_ratio<br/>1.0 = full strength<br/>0.0-1.0 range"]
        LIGHTX2V["--lightx2v_path<br/>LightX2V LoRA file<br/>Enables 4-step sampling"]
        DORA["--lora_path<br/>RGBA Dora LoRA file<br/>Enables alpha channel"]
        VAE["--vae_lora_checkpoint<br/>decoder.bin<br/>Dual RGB+Alpha VAE"]
    end
    
    BG -.-> DORA
    BG -.-> VAE
    SHOT -.-> SIZE
    SUBJECT -.-> FRAME
    STYLE -.-> CFG
    
    DORA --> VAE
    LIGHTX2V --> STEPS
    
    style BG fill:#f9f9f9
    style SHOT fill:#f9f9f9
    style SUBJECT fill:#f9f9f9
    style STYLE fill:#f9f9f9
```

This diagram shows how natural language prompt components map to specific code parameters in the generation script. The background requirement necessitates the RGBA Dora LoRA, while shot type influences resolution selection.

**Sources**: [readme.md:76-89](), [readme.md:92-97](), [generate_dora_lightx2v.py]()

---

## Detailed Examples with Settings

### Example 1: Little Girl with Bubbles (Realistic + Semi-Transparent)

**Prompt:**
```
Medium shot. A little girl holds a bubble wand and blows out colorful bubbles 
that float and pop in the air. The background of this video is transparent. 
Realistic style.
```

**CLI Command:**
```bash
torchrun --nproc_per_node=8 --master_port=29501 generate_dora_lightx2v.py \
    --size 832*480 \
    --ckpt_dir "path/to/Wan2.1-T2V-14B" \
    --dit_fsdp --t5_fsdp --ulysses_size 8 \
    --vae_lora_checkpoint "path/to/decoder.bin" \
    --lora_path "path/to/epoch-13-1500.safetensors" \
    --lightx2v_path "path/to/lightx2v_T2V_14B_cfg_step_distill_v2_lora_rank64_bf16.safetensors" \
    --sample_guide_scale 1.0 \
    --frame_num 81 \
    --sample_steps 4 \
    --lora_ratio 1.0 \
    --prompt_file prompt.txt \
    --output_dir ./output
```

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `--size` | `832*480` | Standard resolution for medium shots |
| `--frame_num` | `81` | Approximately 5 seconds at 16 FPS |
| `--sample_steps` | `4` | LightX2V-accelerated inference |
| `--sample_guide_scale` | `1.0` | Balanced prompt adherence |
| `--lora_ratio` | `1.0` | Full RGBA Dora strength |
| `--dit_fsdp` | enabled | Distributed inference across 8 GPUs |
| `--ulysses_size` | `8` | Sequence parallelism for frame dimension |

**Key Features Demonstrated:**
- **Semi-transparent bubbles** with complex iridescent colors and varying opacity
- **Fine-grained hair detail** with individual strands clearly rendered against transparent background
- **Realistic motion physics** for both character and bubbles
- **Clean alpha channel separation** between subject and background

**Sources**: [readme.md:44-46](), [readme.md:76-89]()

---

### Example 2: Colorful Parrot Flying (Fine-Grained Details)

**Prompt:**
```
This video has a transparent background. Close-up shot. A colorful parrot flying. 
Realistic style.
```

**ComfyUI Node Configuration:**

| Node | Parameter | Value |
|------|-----------|-------|
| `EmptyHunyuanLatentVideo` | `width` | `832` |
| `EmptyHunyuanLatentVideo` | `height` | `480` |
| `EmptyHunyuanLatentVideo` | `length` | `33` |
| `KSampler` | `seed` | Random or fixed |
| `KSampler` | `steps` | `4` |
| `KSampler` | `cfg` | `1.0` |
| `KSampler` | `sampler_name` | `dpmpp_2m` or `uni_pc` |
| `LoraLoaderModelOnly` (LightX2V) | `strength_model` | `1.0` |
| `LoraLoaderModelOnly` (RGBA Dora) | `strength_model` | `1.0` |

**Key Features Demonstrated:**
- **Feather detail preservation** with individual feather edges maintaining clean alpha
- **Wing motion blur** handled correctly with semi-transparent motion trails
- **Close-up framing** capturing fine detail while maintaining clean background separation
- **Vibrant color rendering** through RGB VAE while alpha channel remains crisp

**Sources**: [readme.md:95-97](), [comfyui/wan_alpha_t2v_14B.json]()

---

## CLI Generation Parameter Reference

```mermaid
graph LR
    subgraph "generate_dora_lightx2v.py Arguments"
        INPUT["Input Arguments"]
        MODEL["Model Paths"]
        SAMPLING["Sampling Config"]
        OUTPUT["Output Config"]
        DIST["Distribution Config"]
    end
    
    INPUT --> PROMPT["--prompt_file<br/>Text file with prompts<br/>One per line"]
    INPUT --> SIZE_ARG["--size<br/>Resolution string<br/>Format: width*height"]
    INPUT --> FRAMES["--frame_num<br/>Number of frames<br/>Default: 81"]
    
    MODEL --> CKPT["--ckpt_dir<br/>Wan2.1-T2V-14B<br/>Base model directory"]
    MODEL --> T5_PATH["--t5_path<br/>Text encoder<br/>UMT5-XXL"]
    MODEL --> VAE_PATH["--vae_lora_checkpoint<br/>decoder.bin<br/>Dual VAE weights"]
    MODEL --> LORA_PATH["--lora_path<br/>epoch-13-1500.safetensors<br/>RGBA Dora LoRA"]
    MODEL --> LIGHTX2V_PATH["--lightx2v_path<br/>lightx2v_*.safetensors<br/>Acceleration LoRA"]
    
    SAMPLING --> STEPS_ARG["--sample_steps<br/>4 with LightX2V<br/>50+ without"]
    SAMPLING --> CFG_ARG["--sample_guide_scale<br/>1.0 default<br/>Range: 0.0-2.0"]
    SAMPLING --> SOLVER["--solver<br/>uni_pc or dpmpp<br/>Sampling algorithm"]
    SAMPLING --> LORA_RATIO_ARG["--lora_ratio<br/>0.0-1.0<br/>LoRA strength"]
    
    OUTPUT --> OUT_DIR["--output_dir<br/>Directory path<br/>Creates if not exists"]
    OUTPUT --> OUT_PREFIX["--lora_prefix<br/>Optional filename prefix<br/>For organizing outputs"]
    
    DIST --> FSDP_DIT["--dit_fsdp<br/>Enable DiT FSDP<br/>For memory efficiency"]
    DIST --> FSDP_T5["--t5_fsdp<br/>Enable T5 FSDP<br/>For memory efficiency"]
    DIST --> ULYSSES["--ulysses_size<br/>Sequence parallelism<br/>Typically 8"]
    
    style INPUT fill:#f9f9f9
    style MODEL fill:#f9f9f9
    style SAMPLING fill:#f9f9f9
    style OUTPUT fill:#f9f9f9
    style DIST fill:#f9f9f9
```

This diagram maps all CLI arguments in `generate_dora_lightx2v.py` to their purposes, showing how they control different aspects of the generation pipeline.

**Sources**: [generate_dora_lightx2v.py](), [readme.md:76-89]()

---

## Example Parameter Combinations

### High-Quality Standard Generation

| Parameter | Value | Rationale |
|-----------|-------|-----------|
| `--size` | `832*480` | Standard 16:9 aspect ratio with good detail |
| `--frame_num` | `81` | 5 seconds at 16 FPS, sufficient for most actions |
| `--sample_steps` | `4` | Optimal quality/speed tradeoff with LightX2V |
| `--sample_guide_scale` | `1.0` | Balanced between prompt adherence and quality |
| `--lora_ratio` | `1.0` | Full RGBA Dora strength for best alpha quality |
| `--solver` | `uni_pc` | Default, good balance of speed and quality |

### Fast Preview Generation

| Parameter | Value | Rationale |
|-----------|-------|-----------|
| `--size` | `720*480` | Slightly lower resolution for speed |
| `--frame_num` | `33` | ~2 seconds, quick preview |
| `--sample_steps` | `4` | Already minimal with LightX2V |
| `--sample_guide_scale` | `1.0` | Standard setting |
| `--lora_ratio` | `1.0` | Full strength still needed for alpha |
| `--solver` | `dpmpp` | Slightly faster than uni_pc |

### High-Resolution Long Video

| Parameter | Value | Rationale |
|-----------|-------|-----------|
| `--size` | `1280*720` | HD resolution |
| `--frame_num` | `161` | ~10 seconds at 16 FPS |
| `--sample_steps` | `4` | LightX2V required for feasibility |
| `--sample_guide_scale` | `1.0` | Standard setting |
| `--lora_ratio` | `1.0` | Full alpha channel strength |
| `--dit_fsdp` + `--t5_fsdp` | enabled | Required for large dimensions |
| `--ulysses_size` | `8` | Sequence parallelism for many frames |

**Sources**: [readme.md:76-89](), [test_lightx2v_dora.sh]()

---

## ComfyUI Workflow Parameter Mapping

```mermaid
graph TB
    subgraph "ComfyUI Node Chain"
        UNET["UNETLoader<br/>wan2.1_t2v_14B_fp16.safetensors"]
        CLIP["CLIPLoader<br/>umt5_xxl_fp8_e4m3fn_scaled.safetensors"]
        LORA1["LoraLoaderModelOnly<br/>lightx2v_*.safetensors<br/>strength_model: 1.0"]
        LORA2["LoraLoaderModelOnly<br/>epoch-13-1500_changed.safetensors<br/>strength_model: 1.0"]
        VAE_RGB["VAELoader<br/>wan_alpha_2.1_vae_rgb_channel"]
        VAE_ALPHA["VAELoader<br/>wan_alpha_2.1_vae_alpha_channel"]
    end
    
    subgraph "Generation Nodes"
        TEXT_POS["CLIPTextEncode<br/>Positive prompt input"]
        TEXT_NEG["CLIPTextEncode<br/>Negative prompt<br/>(not used with cfg=1.0)"]
        LATENT_INIT["EmptyHunyuanLatentVideo<br/>width: 832<br/>height: 480<br/>length: 33"]
        SAMPLER["KSampler<br/>steps: 4<br/>cfg: 1.0<br/>sampler_name: dpmpp_2m"]
    end
    
    subgraph "Decode and Save"
        DECODE_RGB_NODE["VAEDecode<br/>Uses RGB VAE"]
        DECODE_ALPHA_NODE["VAEDecode<br/>Uses Alpha VAE"]
        SAVE_NODE["SavePNGZIP_and_Preview_RGBA<br/>Outputs animated WebP + ZIP"]
    end
    
    UNET --> LORA1
    LORA1 --> LORA2
    LORA2 --> SAMPLER
    
    CLIP --> TEXT_POS
    CLIP --> TEXT_NEG
    TEXT_POS --> SAMPLER
    TEXT_NEG --> SAMPLER
    
    LATENT_INIT --> SAMPLER
    
    SAMPLER --> DECODE_RGB_NODE
    SAMPLER --> DECODE_ALPHA_NODE
    
    VAE_RGB --> DECODE_RGB_NODE
    VAE_ALPHA --> DECODE_ALPHA_NODE
    
    DECODE_RGB_NODE --> SAVE_NODE
    DECODE_ALPHA_NODE --> SAVE_NODE
    
    style UNET fill:#f9f9f9
    style CLIP fill:#f9f9f9
    style SAMPLER fill:#f9f9f9
    style SAVE_NODE fill:#f9f9f9
```

This diagram shows the complete ComfyUI node chain with actual node class names and parameter values from the workflow JSON.

**Sources**: [comfyui/wan_alpha_t2v_14B.json](), [comfyui/RGBA_save_tools.py]()

---

## Prompt Structure Best Practices

The following table shows how prompt components relate to generation quality for different example types:

| Example Type | Required Components | Optional Enhancements | Common Issues |
|--------------|---------------------|----------------------|---------------|
| **Realistic Humans** | "transparent background", shot type, action, "realistic style" | Lighting description, clothing details | Missing "transparent background" leads to dark/black background |
| **Animals/Birds** | "transparent background", species, action, shot type | Color description, environment context | Close-up shots work best for feather/fur detail |
| **Semi-Transparent Objects** | "transparent background", object type, "realistic style" | Material properties (glass, water, bubble) | Need explicit transparency mention in object |
| **Glowing Effects** | "transparent background", light source, "glowing" keyword | Color of glow, intensity | Glow should be part of subject, not background |
| **Multiple Subjects** | "transparent background", all subjects listed, spatial relationship | Individual actions for each subject | Complex scenes may need higher frame_num |

**Example Template:**
```
[Shot Type]. [Subject] [Action] [Additional Details]. 
The background of this video is transparent. [Style].
```

**Concrete Example:**
```
Medium shot. A golden retriever puppy jumps and catches a frisbee in mid-air, 
with fur moving naturally in the wind. The background of this video is 
transparent. Realistic style.
```

**Sources**: [readme.md:92-97]()

---

## Output File Organization

Generated outputs follow a consistent naming and organization pattern:

### CLI Output Structure

```
output_dir/
├── video_0_prompt_text.mp4        # RGBA video with checkerboard background
├── video_0_prompt_text.zip        # PNG frame sequence (lossless)
├── video_1_prompt_text.mp4
├── video_1_prompt_text.zip
└── ...
```

### ComfyUI Output Structure

```
ComfyUI/output/
├── video_00001.webp               # Animated WebP preview (with checkerboard)
├── video_00001.zip                # PNG frames ZIP
├── video_00002.webp
├── video_00002.zip
└── ...
```

**File Format Details:**

| Format | Use Case | Properties |
|--------|----------|------------|
| **MP4 (CLI)** | Quick preview, web sharing | H.264 codec, 16 FPS, checkerboard background for transparency visualization |
| **WebP (ComfyUI)** | Browser preview, smaller size | Animated format, lossy compression, includes checkerboard |
| **ZIP (PNG frames)** | Production compositing | Lossless PNG files, full RGBA data, sequential numbering |

The PNG frames in the ZIP archive are numbered sequentially (`0000.png`, `0001.png`, etc.) and contain full 4-channel RGBA data suitable for professional video editing and compositing workflows.

**Sources**: [readme.md:90](), [generate_dora_lightx2v.py](), [comfyui/RGBA_save_tools.py]()

---

## Troubleshooting Example Generation

### Common Issues and Solutions

| Issue | Symptom | Solution |
|-------|---------|----------|
| **Black/Dark Background** | Background is not transparent, appears black | Add explicit "transparent background" to prompt |
| **Poor Alpha Quality** | Jagged edges, incorrect transparency | Ensure `--lora_ratio 1.0` and correct RGBA Dora LoRA loaded |
| **Subject Cropped** | Important parts of subject cut off | Choose appropriate shot type or adjust `--size` aspect ratio |
| **Motion Artifacts** | Blurry, inconsistent motion | Increase `--frame_num` for smoother temporal consistency |
| **Low Detail** | Fuzzy or low-resolution output | Use higher `--size` (e.g., `1280*720`), enable FSDP if OOM |
| **Generation Too Slow** | Takes very long time | Ensure `--lightx2v_path` is loaded for 4-step generation |

**Quality Checklist:**
- [ ] Prompt includes "transparent background" explicitly
- [ ] Shot type specified (close-up, medium, wide)
- [ ] Visual style mentioned (realistic, cartoon, etc.)
- [ ] Subject and action clearly described
- [ ] LightX2V LoRA loaded (`--sample_steps 4` only works with it)
- [ ] RGBA Dora LoRA at full strength (`--lora_ratio 1.0`)
- [ ] Appropriate resolution for subject (832*480 minimum)
- [ ] Sufficient frames for action (81+ for complex motion)

**Sources**: [readme.md:92-97](), [generate_dora_lightx2v.py]()

---

## Advanced Example Techniques

### Controlling Alpha Channel Strength

While `--lora_ratio 1.0` is recommended for standard use, adjusting this value can create interesting effects:

| `--lora_ratio` | Effect | Use Case |
|----------------|--------|----------|
| `0.0` | No alpha channel, opaque background | Not useful for Wan-Alpha |
| `0.3-0.5` | Soft, semi-transparent effect | Artistic/ethereal looks |
| `0.7-0.9` | Mostly transparent with slight background | Subtle compositing |
| `1.0` | Full transparency strength | Standard production use |

**Note**: Values below 0.7 may produce unreliable alpha channels and are not recommended for production use.

### Multi-Prompt Batch Generation

Create a prompt file with multiple prompts for batch processing:

```
# prompts.txt
Medium shot. A butterfly with colorful wings lands on a flower. The background of this video is transparent. Realistic style.
Close-up shot. A hummingbird hovers and drinks nectar. The background of this video is transparent. Realistic style.
Wide shot. A school of tropical fish swims in formation. The background of this video is transparent. Realistic style.
```

Then generate all at once:
```bash
torchrun --nproc_per_node=8 --master_port=29501 generate_dora_lightx2v.py \
    --prompt_file prompts.txt \
    --output_dir ./batch_output \
    # ... other parameters ...
```

Each prompt generates a separate video numbered sequentially.

**Sources**: [generate_dora_lightx2v.py](), [readme.md:87-88]()

---

## Example Gallery Access

For a comprehensive visual gallery of example outputs, visit the [official project website](https://donghaotian123.github.io/Wan-Alpha/), which showcases:

- High-resolution video examples with play controls
- Side-by-side RGB and alpha channel visualization
- Diverse subject categories (humans, animals, objects, effects)
- Various visual styles and shot types
- Complex multi-element compositions

Additional community-contributed examples can be found in the project's [GitHub Issues](https://github.com/WeChatCV/Wan-Alpha/issues) section.

**Sources**: [readme.md:48](), [readme.md:165]()