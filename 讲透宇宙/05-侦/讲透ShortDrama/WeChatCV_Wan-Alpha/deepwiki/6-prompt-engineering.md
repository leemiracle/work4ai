<!-- source: DeepWiki mcp.deepwiki.com · repo WeChatCV/Wan-Alpha · page 6 Prompt Engineering · fetched 2026-11-12 -->

# Prompt Engineering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- data/prompt.txt
- generate_dora_lightx2v.py
- readme.md

</details>



This document provides comprehensive guidance on crafting effective prompts for Wan-Alpha's RGBA video generation system. Proper prompt engineering is critical for achieving high-quality outputs with accurate transparency and visual fidelity.

**Scope**: This page covers prompt structure, required components, writing techniques, and optimization strategies. For information about the text encoding implementation, see [Text Encoder (T5)](#7.2). For details on how prompts flow through the generation pipeline, see [Text-to-Video Generation Pipeline](#1.1).

---

## Overview

Wan-Alpha requires **structured prompts** that explicitly describe four key components. Unlike general text-to-video models, the alpha channel generation capability depends heavily on the training data distribution, which followed specific prompt patterns. Deviating from this structure significantly degrades output quality and transparency accuracy.

The system processes prompts through the UMT5-XXL text encoder, which tokenizes and encodes text into 512-token embeddings that condition the diffusion process. Both English and Chinese prompts are supported.

**Sources**: [readme.md:92-97](), [generate_dora_lightx2v.py:139-145]()

---

## Required Prompt Components

### Component Specification

All prompts **must** include the following four elements:

| Component | Purpose | Required | Examples |
|-----------|---------|----------|----------|
| **Transparent Background Declaration** | Activates alpha channel generation | ✓ | "transparent background", "the background of this video is transparent" |
| **Shot Type** | Controls framing and composition | ✓ | "close-up shot", "medium shot", "wide shot", "extreme close-up" |
| **Visual Style** | Defines rendering aesthetic | ✓ | "realistic style", "cartoon style", "anime style", "3D rendered" |
| **Subject Description** | Specifies what to generate | ✓ | "a colorful parrot flying", "a little girl blowing bubbles" |

**Sources**: [readme.md:92-93]()

### Prompt Validation Flow

```mermaid
flowchart TB
    INPUT["User Prompt Input"]
    
    CHECK_BG{"Contains transparent<br/>background mention?"}
    CHECK_SHOT{"Contains shot type<br/>(close-up/medium/wide)?"}
    CHECK_STYLE{"Contains visual style<br/>(realistic/cartoon/etc)?"}
    CHECK_SUBJECT{"Contains subject<br/>description?"}
    
    PREFIX["Apply lora_prefix<br/>if specified"]
    ENCODE["Pass to T5 Encoder<br/>wan_t2v.generate()"]
    
    ERROR_BG["Warning: May not generate<br/>proper alpha channel"]
    ERROR_SHOT["Warning: Unpredictable<br/>framing"]
    ERROR_STYLE["Warning: Inconsistent<br/>visual quality"]
    ERROR_SUBJECT["Error: No subject<br/>to generate"]
    
    INPUT --> CHECK_BG
    CHECK_BG -->|No| ERROR_BG
    CHECK_BG -->|Yes| CHECK_SHOT
    CHECK_SHOT -->|No| ERROR_SHOT
    CHECK_SHOT -->|Yes| CHECK_STYLE
    CHECK_STYLE -->|No| ERROR_STYLE
    CHECK_STYLE -->|Yes| CHECK_SUBJECT
    CHECK_SUBJECT -->|No| ERROR_SUBJECT
    CHECK_SUBJECT -->|Yes| PREFIX
    PREFIX --> ENCODE
    
    ERROR_BG -.->|Proceed anyway| PREFIX
    ERROR_SHOT -.->|Proceed anyway| PREFIX
    ERROR_STYLE -.->|Proceed anyway| PREFIX
```

**Note**: The code does not enforce validation programmatically. Missing components will not cause errors but will produce degraded results.

**Sources**: [readme.md:92-97](), [generate_dora_lightx2v.py:343-362]()

---

## Prompt Structure Templates

### Basic Template

```
[Transparent Background Statement]. [Shot Type]. [Subject Description]. [Visual Style].
```

### Example Implementations

**Template 1 - Background First**:
```
This video has a transparent background. Close-up shot. A colorful parrot is flying. Realistic style.
```

**Template 2 - Background Last**:
```
Medium shot. A little girl holds a bubble wand and blows out colorful bubbles that float and pop in the air. The background of this video is transparent. Realistic style.
```

**Template 3 - Integrated Statement**:
```
Wide shot of a majestic eagle soaring through the sky, transparent background, 3D rendered style.
```

### Component Order Flexibility

The order of components is **flexible**. The T5 encoder understands semantic relationships regardless of sequence. However, the transparent background declaration should appear early or late in the prompt for clarity.

**Sources**: [readme.md:96-97](), [data/prompt.txt:1]()

---

## Shot Types and Framing

### Supported Shot Types

```mermaid
graph LR
    SHOT["Shot Type Specification"]
    
    ECU["Extreme Close-Up<br/>Very tight framing<br/>Detail focus"]
    CU["Close-Up<br/>Head/upper body<br/>Intimate view"]
    MS["Medium Shot<br/>Waist up<br/>Balanced composition"]
    WS["Wide Shot<br/>Full body/scene<br/>Environmental context"]
    
    SHOT --> ECU
    SHOT --> CU
    SHOT --> MS
    SHOT --> WS
    
    ECU --> EXAMPLE_ECU["Example: Extreme close-up shot<br/>of a butterfly's wings"]
    CU --> EXAMPLE_CU["Example: Close-up shot<br/>of a person's face"]
    MS --> EXAMPLE_MS["Example: Medium shot<br/>of a dancer performing"]
    WS --> EXAMPLE_WS["Example: Wide shot<br/>of a car driving"]
```

### Shot Type Selection Guide

| Shot Type | When to Use | Subject Visibility | Background Complexity |
|-----------|-------------|-------------------|----------------------|
| **Extreme Close-Up** | Fine details, textures, small objects | Partial subject | Minimal |
| **Close-Up** | Faces, upper body, emphasis on subject | 70-100% of frame | Low |
| **Medium Shot** | Actions, interactions, balanced view | 50-70% of frame | Moderate |
| **Wide Shot** | Full subject, environment, context | 30-50% of frame | High |

**Best Practice**: Match shot type to subject size. Small subjects (insects, jewelry) work better with close-up shots, while large subjects (vehicles, buildings) benefit from wide shots.

**Sources**: [readme.md:92-93]()

---

## Visual Styles

### Style Categories

The model supports various visual styles trained in the dataset:

| Style | Description | Typical Use Cases |
|-------|-------------|-------------------|
| **Realistic style** | Photorealistic rendering | Product demos, nature, portraits |
| **Cartoon style** | Simplified, exaggerated features | Characters, animation, playful content |
| **Anime style** | Japanese animation aesthetic | Stylized characters, fantasy |
| **3D rendered** | CGI/computer graphics look | Technical visualization, modern design |
| **Watercolor style** | Painted, artistic rendering | Artistic projects, soft aesthetics |
| **Oil painting style** | Classical painting aesthetic | Elegant, traditional looks |

### Style Consistency

**Important**: The visual style declaration affects **both** RGB and alpha channel quality. Realistic styles tend to produce more accurate transparency, especially for complex subjects like hair, glass, or smoke.

**Sources**: [readme.md:92-93]()

---

## Transparent Background Specification

### Background Declaration Phrases

The model recognizes several variations for specifying transparency:

**Recommended Phrases**:
- `"This video has a transparent background"`
- `"The background of this video is transparent"`
- `"transparent background"`
- `"with transparent backdrop"`

**Chinese Variations**:
- `"这个视频有透明背景"`
- `"背景透明"`
- `"透明背景"`

### Alpha Channel Generation Mechanism

```mermaid
flowchart TB
    PROMPT["Prompt with transparent<br/>background mention"]
    
    T5["T5 Text Encoder<br/>UMT5-XXL"]
    EMBEDDING["Text Embedding<br/>512 tokens"]
    
    DIT["DiT Model<br/>with RGBA Dora LoRA"]
    LATENT["Unified Latent Space<br/>RGB+Alpha representation"]
    
    VAE_RGB["RGB VAE Decoder<br/>wan_alpha_2.1_vae_rgb_channel"]
    VAE_ALPHA["Alpha VAE Decoder<br/>wan_alpha_2.1_vae_alpha_channel"]
    
    OUTPUT_RGB["RGB Channels<br/>Color information"]
    OUTPUT_ALPHA["Alpha Channel<br/>Transparency mask"]
    
    PROMPT --> T5
    T5 --> EMBEDDING
    EMBEDDING --> DIT
    DIT --> LATENT
    LATENT --> VAE_RGB
    LATENT --> VAE_ALPHA
    VAE_RGB --> OUTPUT_RGB
    VAE_ALPHA --> OUTPUT_ALPHA
```

**Critical**: The transparent background phrase is not merely a semantic instruction—it **activates the learned distribution** in the RGBA Dora LoRA weights. Without this phrase, the model defaults to generating opaque backgrounds, and the alpha channel will be uniformly white (fully opaque).

**Sources**: [readme.md:92-97](), [generate_dora_lightx2v.py:318-332]()

---

## Subject Description Techniques

### Descriptive Depth

Subject descriptions should be **concise but specific**. The model performs best with 10-30 word descriptions.

**Good Examples**:
```
A colorful parrot flying
A little girl holds a bubble wand and blows out colorful bubbles that float and pop in the air
A majestic eagle soaring through clouds
```

**Poor Examples** (too vague):
```
A bird
Something moving
An animal
```

**Poor Examples** (too verbose):
```
A extremely detailed, photorealistic, high-quality, professional-grade rendering of a magnificently beautiful parrot with vibrant rainbow-colored feathers including red, blue, green, yellow, and orange plumage, flying gracefully through the air with its wings fully extended
```

### Subject Motion and Action

Include **action verbs** to specify motion:

| Static Subjects | Dynamic Subjects |
|----------------|------------------|
| "A cat sitting" | "A cat running" |
| "A flower" | "A flower blooming" |
| "A person standing" | "A person dancing" |
| "A car" | "A car drifting" |

The model generates **~5 seconds** of video (81 frames at 16 FPS), so actions should be completable within this duration.

### Complex Subjects

For subjects with challenging transparency (hair, fur, smoke, glass):

**Enhanced Descriptions**:
```
Close-up shot. A woman with long flowing hair in the wind. The background of this video is transparent. Realistic style.

Medium shot. Colorful smoke swirling upward. transparent background. 3D rendered style.

Wide shot. A glass bottle filled with glowing liquid. transparent background. Realistic style.
```

**Sources**: [readme.md:96-97](), [data/prompt.txt:1]()

---

## Negative Prompting

### Default Negative Prompt

The system includes a comprehensive Chinese negative prompt by default:

```python
"色调艳丽，过曝，静态，细节模糊不清，字幕，画面，静止，整体发灰，最差质量，低质量，JPEG压缩残留，丑陋的，残缺的，多余的手指，画得不好的手部，画得不好的脸部，畸形的，毁容的，形态畸形的肢体，手指融合，静止不动的画面，杂乱的背景，三条腿，背景人很多，倒着走"
```

**Translation/Meaning**:
- Oversaturated colors
- Overexposure
- Static/frozen frames
- Blurry details
- Subtitles/text overlays
- Worst quality, low quality
- JPEG compression artifacts
- Anatomical errors (extra fingers, fused limbs, malformed body parts)
- Messy backgrounds
- Multiple people in background
- Walking backwards

**Sources**: [generate_dora_lightx2v.py:149-150]()

### Classifier-Free Guidance

The negative prompt's effectiveness depends on the CFG scale:

| CFG Scale | Negative Prompt Effect | Use Case |
|-----------|------------------------|----------|
| `1.0` | **None** (negative prompt ignored) | LightX2V distilled 4-step generation |
| `3.0-7.0` | Moderate guidance | Standard 50-step generation |
| `7.0+` | Strong guidance | Emphasized style control |

**Important**: When using LightX2V with 4-step generation and `cfg=1.0`, the negative prompt is **functionally useless** because classifier-free guidance is disabled. This is the default configuration for Wan-Alpha.

**Code Reference**: The CFG scale is controlled by `--sample_guide_scale` parameter, passed to `guide_scale` in the generate call.

**Sources**: [generate_dora_lightx2v.py:170-173](), [generate_dora_lightx2v.py:359]()

---

## Command-Line Integration

### Prompt Input Methods

```mermaid
flowchart TB
    METHOD["Prompt Input Method"]
    
    FILE["--prompt_file<br/>Text file with prompts<br/>One per line"]
    SINGLE["--prompt<br/>Single prompt string<br/>Direct argument"]
    
    READ["Read prompts from file<br/>all_prompts = fin.read().splitlines()"]
    LOOP["Iterate through prompts<br/>for args.prompt in all_prompts"]
    
    PREFIX_CHECK{"--lora_prefix<br/>specified?"}
    ADD_PREFIX["Prepend prefix<br/>args.prompt = lora_prefix + args.prompt"]
    
    GENERATE["Call wan_t2v.generate()<br/>with final prompt"]
    
    METHOD --> FILE
    METHOD --> SINGLE
    
    FILE --> READ
    READ --> LOOP
    SINGLE --> LOOP
    
    LOOP --> PREFIX_CHECK
    PREFIX_CHECK -->|Yes| ADD_PREFIX
    PREFIX_CHECK -->|No| GENERATE
    ADD_PREFIX --> GENERATE
```

**Sources**: [generate_dora_lightx2v.py:138-151](), [generate_dora_lightx2v.py:343-362]()

### Prompt File Format

Create a text file with one prompt per line:

**Example `prompts.txt`**:
```
This video has a transparent background. Close-up shot. A colorful parrot is flying. Realistic style.
Medium shot. A dancer performing ballet. transparent background. Realistic style.
Wide shot. A sports car drifting. The background of this video is transparent. 3D rendered style.
```

**Usage**:
```bash
torchrun --nproc_per_node=8 generate_dora_lightx2v.py \
  --prompt_file ./prompts.txt \
  --output_dir ./outputs
```

**Sources**: [generate_dora_lightx2v.py:142-145](), [data/prompt.txt:1]()

### LoRA Prefix

The `--lora_prefix` parameter prepends text to every prompt, useful for style conditioning:

```bash
torchrun --nproc_per_node=8 generate_dora_lightx2v.py \
  --prompt_file ./prompts.txt \
  --lora_prefix "high quality, cinematic lighting, " \
  --output_dir ./outputs
```

**Result**: Each prompt becomes:
```
high quality, cinematic lighting, This video has a transparent background. Close-up shot...
```

**Sources**: [generate_dora_lightx2v.py:180-182](), [generate_dora_lightx2v.py:349]()

---

## Multi-Language Support

### Language Detection

The T5 text encoder (UMT5-XXL) is multilingual and automatically detects the input language. Both English and Chinese prompts are explicitly supported.

### Chinese Prompt Examples

```
这个视频有透明背景。特写镜头。一只五彩斑斓的鹦鹉在飞翔。写实风格。

中景镜头。一个小女孩拿着泡泡棒吹出彩色泡泡。背景透明。写实风格。

远景镜头。一只威风凛凛的老鹰翱翔天际。透明背景。3D渲染风格。
```

### Mixed Language Prompts

The encoder can handle mixed Chinese-English prompts, though consistency within a single prompt is recommended for optimal results:

```
This video has transparent background. 特写镜头. A colorful dragon flying. 写实风格.
```

**Sources**: [readme.md:92-93]()

---

## Advanced Techniques

### Temporal Consistency Prompts

For actions spanning the full video duration, specify continuous motion:

```
Medium shot. A bird flying from left to right across the frame. transparent background. Realistic style.
```

Avoid prompts suggesting multiple discrete actions that cannot complete in 5 seconds:
```
❌ A person walks, then sits, then stands up, then waves
✓ A person walking forward
```

### Lighting and Effects

Include lighting descriptions for better alpha channel quality:

```
Close-up shot. A glowing light bulb with visible filament. The background of this video is transparent. Realistic style, soft lighting.

Medium shot. A candle flame flickering, casting warm light. transparent background. Realistic style.
```

### Material Properties

Specify material transparency for semi-transparent subjects:

```
Wide shot. A translucent jellyfish swimming gracefully. transparent background. Realistic style.

Close-up shot. A glass of water with ice cubes. transparent background. Photorealistic style.
```

**Sources**: [readme.md:21]()

---

## Example Prompts with Analysis

### Example 1: Flying Parrot

**Prompt**:
```
This video has a transparent background. Close-up shot. A colorful parrot is flying. Realistic style.
```

**Analysis**:

| Component | Value | Rationale |
|-----------|-------|-----------|
| Background | "transparent background" (explicit, early) | Clear activation of alpha generation |
| Shot Type | "Close-up shot" | Suitable for single bird subject |
| Subject | "colorful parrot is flying" | Specific species, clear action |
| Style | "Realistic style" | Photorealistic feather detail |

**Expected Output**: High-quality RGB video of a parrot with accurate wing transparency and feather detail in the alpha channel.

**Sources**: [data/prompt.txt:1]()

### Example 2: Bubble Blowing

**Prompt**:
```
Medium shot. A little girl holds a bubble wand and blows out colorful bubbles that float and pop in the air. The background of this video is transparent. Realistic style.
```

**Analysis**:

| Component | Value | Rationale |
|-----------|-------|-----------|
| Background | "transparent" (explicit, late) | Clear but placed at end |
| Shot Type | "Medium shot" | Shows full action and bubbles |
| Subject | "little girl...bubbles" (detailed) | Complex action sequence, multiple elements |
| Style | "Realistic style" | Natural bubble transparency |

**Expected Output**: Girl occupying center frame with semi-transparent bubbles, accurate alpha on both subject and bubble edges.

**Sources**: [readme.md:46]()

### Example 3: Complex Subject

**Prompt**:
```
Extreme close-up shot. A woman's hair flowing in the wind, individual strands visible. This video has a transparent background. Realistic style, cinematic lighting.
```

**Analysis**:

| Component | Value | Rationale |
|-----------|-------|-----------|
| Background | "transparent background" (explicit, middle) | Clear specification |
| Shot Type | "Extreme close-up shot" | Focus on hair detail |
| Subject | "hair flowing...individual strands" | Challenging transparency test |
| Style | "Realistic style, cinematic lighting" | Enhanced quality |

**Expected Output**: Fine-grained hair transparency, challenging test for alpha VAE decoder quality.

---

## Common Pitfalls

### Pitfall 1: Missing Transparent Background

**Problem**:
```
Close-up shot. A colorful parrot is flying. Realistic style.
```

**Result**: Model generates opaque white background. Alpha channel is uniform white (fully opaque).

**Solution**: Always include transparent background declaration.

### Pitfall 2: Vague Shot Type

**Problem**:
```
A transparent background video of a bird flying. Realistic.
```

**Result**: Unpredictable framing, potentially cropped subject.

**Solution**: Use specific shot type keywords: "Close-up shot", "Medium shot", "Wide shot".

### Pitfall 3: Missing Visual Style

**Problem**:
```
This video has a transparent background. Close-up shot. A colorful parrot is flying.
```

**Result**: Inconsistent rendering quality, potentially mixed styles.

**Solution**: Always specify style: "Realistic style", "Cartoon style", etc.

### Pitfall 4: Overly Complex Actions

**Problem**:
```
Medium shot. A person walks into frame, picks up a box, opens it, takes out an object, examines it, puts it back, closes the box, and walks away. transparent background. Realistic style.
```

**Result**: Rushed animation, incomplete actions, temporal artifacts.

**Solution**: Focus on a single simple action completable in 5 seconds.

---

## Optimization Workflow

```mermaid
flowchart TB
    START["Initial Prompt Draft"]
    
    CHECK_REQ["Check: All 4 components present?<br/>1. Transparent background<br/>2. Shot type<br/>3. Style<br/>4. Subject"]
    
    CHECK_LEN["Check: 10-30 words<br/>for subject description?"]
    
    CHECK_ACTION["Check: Single action<br/>completable in 5 seconds?"]
    
    TEST_GEN["Generate test video<br/>4 steps, cfg=1.0"]
    
    EVAL_ALPHA{"Alpha channel<br/>quality good?"}
    EVAL_RGB{"RGB quality<br/>good?"}
    EVAL_MOTION{"Motion smooth<br/>and complete?"}
    
    REFINE_BG["Strengthen background declaration<br/>Place earlier or more explicit"]
    REFINE_STYLE["Adjust style specification<br/>Add lighting/quality keywords"]
    REFINE_SUBJECT["Simplify action<br/>Add motion descriptors"]
    
    FINAL["Final optimized prompt"]
    
    START --> CHECK_REQ
    CHECK_REQ -->|Missing| START
    CHECK_REQ -->|Complete| CHECK_LEN
    CHECK_LEN -->|No| START
    CHECK_LEN -->|Yes| CHECK_ACTION
    CHECK_ACTION -->|No| START
    CHECK_ACTION -->|Yes| TEST_GEN
    
    TEST_GEN --> EVAL_ALPHA
    EVAL_ALPHA -->|No| REFINE_BG
    EVAL_ALPHA -->|Yes| EVAL_RGB
    EVAL_RGB -->|No| REFINE_STYLE
    EVAL_RGB -->|Yes| EVAL_MOTION
    EVAL_MOTION -->|No| REFINE_SUBJECT
    EVAL_MOTION -->|Yes| FINAL
    
    REFINE_BG --> TEST_GEN
    REFINE_STYLE --> TEST_GEN
    REFINE_SUBJECT --> TEST_GEN
```

**Sources**: [readme.md:92-97](), [generate_dora_lightx2v.py:352-362]()

---

## Quick Reference

### Minimal Valid Prompt Template

```
[This video has a transparent background]. [Shot type]. [Subject action]. [Style].
```

### Shot Types Quick List

- Extreme close-up shot
- Close-up shot  
- Medium shot
- Wide shot

### Style Keywords Quick List

- Realistic style
- Cartoon style
- Anime style
- 3D rendered style
- Watercolor style
- Oil painting style

### Background Phrases Quick List

- "This video has a transparent background"
- "The background of this video is transparent"
- "transparent background"

**Sources**: [readme.md:92-97](), [data/prompt.txt:1]()

---

