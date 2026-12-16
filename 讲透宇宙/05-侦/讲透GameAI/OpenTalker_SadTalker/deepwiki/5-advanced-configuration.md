<!-- source: DeepWiki mcp.deepwiki.com · repo OpenTalker/SadTalker · page 5 Advanced Configuration · fetched 2026-11-12 -->

# Advanced Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/best_practice.md
- docs/example_crop.gif
- docs/example_crop_still.gif
- inference.py
- src/utils/paste_pic.py
- src/utils/videoio.py

</details>



This page covers advanced configuration options for fine-tuning SadTalker's output quality, animation behavior, and visualization capabilities. These settings allow you to customize the generated talking head videos beyond the default behavior to achieve specific effects or improve results for challenging inputs.

For basic usage instructions, see [Usage](#3). For information about the underlying system architecture, see [System Architecture](#4).

## Configuration Overview

SadTalker offers numerous configuration options that affect different stages of the processing pipeline. These options can be set through command-line arguments in the `inference.py` script or through the equivalent UI controls in the graphical interfaces.

```mermaid
flowchart TD
    subgraph "Configuration Categories"
        direction LR
        A["Preprocessing Options"] --> |affects| F1["Input Handling"]
        B["Animation Control"] --> |affects| F2["Motion Generation"]
        C["Visual Enhancement"] --> |affects| F3["Output Quality"]
        D["Visualization Modes"] --> |affects| F4["Output Type"]
        E["Output Settings"] --> |affects| F5["File Handling"]
    end

    subgraph "Pipeline Stages"
        direction TB
        F1 --> F2 --> F3 --> F4 --> F5
    end
```

Sources: [inference.py:97-120](), [docs/best_practice.md:5-19]()

## Preprocessing Options

The `--preprocess` parameter controls how SadTalker handles the input image before processing, significantly affecting the final result.

| Mode | Description | Best Use Case |
|------|-------------|--------------|
| `crop` (default) | Crops the face region using facial keypoints | Standard talking head generation |
| `resize` | Resizes the entire image | ID photo-style images without backgrounds |
| `full` | Processes cropped region and pastes back to original | Full body images, use with `--still` |
| `extcrop` | Extended cropping for more context | When you need more face context |
| `extfull` | Extended full mode | Full body with more face context |

```mermaid
flowchart LR
    subgraph "Input Image"
        I["Source Image"]
    end

    subgraph "Preprocessing Options"
        P1["crop"] 
        P2["resize"]
        P3["full"]
        P4["extcrop"]
        P5["extfull"]
    end

    subgraph "CropAndExtract Function"
        CP["preprocess_model.generate()"]
    end

    subgraph "Output"
        O1["Cropped Face"]
        O2["Resized Full Image"]
        O3["Processed & Pasted Back"]
    end

    I --> P1 & P2 & P3 & P4 & P5
    P1 & P4 --> CP
    P2 --> O2
    P3 & P5 --> CP --> O1 --> O3
```

The `extcrop` and `extfull` modes provide extended cropping, which is implemented in the `paste_pic` function with the `extended_crop` parameter.

Sources: [inference.py:118](), [docs/best_practice.md:21-49](), [src/utils/paste_pic.py:8-54]()

## Animation Control

SadTalker provides several options to control the animation behavior of the generated talking head.

### Expression Control

The `--expression_scale` parameter (default: 1.0) controls the intensity of facial expressions. Higher values produce more pronounced expressions.

```bash
# Example: Generate video with more exaggerated expressions
python inference.py --source_image input.jpg --driven_audio input.wav --expression_scale 1.5
```

### Pose Control

#### Still Mode

The `--still` flag maintains the original head pose from the input image, resulting in minimal head movement.

```bash
# Example: Generate video with minimal head movement
python inference.py --source_image input.jpg --driven_audio input.wav --still
```

#### Reference Video Modes

Reference videos can be used to borrow realistic eye blink patterns or head pose movements.

| Parameter | Description |
|-----------|-------------|
| `--ref_eyeblink` | Path to a reference video for eye blink patterns |
| `--ref_pose` | Path to a reference video for head pose movements |

```mermaid
flowchart TD
    subgraph "Animation Control Parameters"
        direction LR
        E["--expression_scale"] 
        S["--still"]
        RE["--ref_eyeblink"]
        RP["--ref_pose"]
    end

    subgraph "Code Implementation"
        A2C["Audio2Coeff"]
        AFC["AnimateFromCoeff"]
        GD["get_data()"]
        GFD["get_facerender_data()"]
    end

    E --> |"affects expression_scale parameter"| GFD
    S --> |"sets still=True"| GD
    RE --> |"provides ref_eyeblink_coeff_path"| GD
    RP --> |"provides ref_pose_coeff_path"| A2C

    GD --> A2C
    A2C --> |"generates coefficients"| GFD
    GFD --> AFC
```

Sources: [inference.py:74-85](), [docs/best_practice.md:12-17]()

### Free-view Control

The `--input_yaw`, `--input_pitch`, and `--input_roll` parameters allow for generating novel view or free-view talking heads by controlling the head rotation.

```bash
# Example: Generate video with changing head yaw from -20 to 30 to 10 degrees
python inference.py --source_image input.jpg --driven_audio input.wav --input_yaw -20 30 10
```

Each parameter can take multiple values to specify a sequence of head rotations throughout the video.

Sources: [inference.py:110-112](), [docs/best_practice.md:82-95]()

## Visual Enhancement

SadTalker integrates with external enhancement models to improve the visual quality of the generated videos.

### Face Enhancement

The `--enhancer` parameter enables face enhancement using one of the following models:

| Enhancer | Description |
|----------|-------------|
| `gfpgan` | General face restoration model |
| `RestoreFormer` | Alternative face restoration model |

```bash
# Example: Generate video with GFPGAN face enhancement
python inference.py --source_image input.jpg --driven_audio input.wav --enhancer gfpgan
```

### Background Enhancement

The `--background_enhancer` parameter enables enhancement of the entire video (including background) using:

| Enhancer | Description |
|----------|-------------|
| `realesrgan` | Super-resolution model for the entire frame |

```mermaid
flowchart TD
    subgraph "Enhancement Options"
        FE["--enhancer (Face)"]
        BE["--background_enhancer (Background)"]
    end

    subgraph "Animation Pipeline"
        AFC["AnimateFromCoeff.generate()"]
    end

    subgraph "Post-processing"
        PP["save_video_with_watermark()"]
    end

    FE --> |"passed as enhancer parameter"| AFC
    BE --> |"passed as background_enhancer parameter"| AFC
    AFC --> |"processes enhancements"| PP
```

Sources: [inference.py:87-88](), [inference.py:113-114](), [docs/best_practice.md:51-59]()

## Advanced Visualization Modes

### 3D Face Visualization

The `--face3dvis` flag enables generating 3D face renderings and 3D facial landmarks alongside the talking head video.

```bash
# Example: Generate video with 3D face visualization
python inference.py --source_image input.jpg --driven_audio input.wav --face3dvis
```

When enabled, this generates a `3dface.mp4` file that shows the 3D face model being animated.

```mermaid
flowchart LR
    subgraph "3D Visualization"
        F3D["--face3dvis"]
    end

    subgraph "Implementation"
        GCV["gen_composed_video()"]
    end

    F3D --> |"enables"| GCV
    GCV --> |"generates"| OUT["3dface.mp4"]
```

Sources: [inference.py:78-80](), [docs/best_practice.md:61-70]()

## Output Configuration

### Result Directory

The `--result_dir` parameter (default: `./results`) specifies where the output files will be saved.

### Verbose Mode

The `--verbose` flag prevents temporary files from being deleted, which can be useful for debugging or examining intermediate results.

```bash
# Example: Keep all intermediate files
python inference.py --source_image input.jpg --driven_audio input.wav --verbose
```

Sources: [inference.py:20-21](), [inference.py:93-94](), [inference.py:104](), [inference.py:119]()

## Configuration Parameter Reference

Below is a comprehensive table of all advanced configuration parameters available in SadTalker:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--preprocess` | String | `crop` | Image preprocessing method (`crop`, `resize`, `full`, `extcrop`, `extfull`) |
| `--still` | Flag | False | Minimize head motion by using original pose |
| `--expression_scale` | Float | 1.0 | Control expression intensity (higher = stronger) |
| `--ref_eyeblink` | String | None | Path to reference video for eye blink patterns |
| `--ref_pose` | String | None | Path to reference video for head pose |
| `--input_yaw` | List of Int | None | Sequence of yaw rotation angles in degrees |
| `--input_pitch` | List of Int | None | Sequence of pitch rotation angles in degrees |
| `--input_roll` | List of Int | None | Sequence of roll rotation angles in degrees |
| `--enhancer` | String | None | Face enhancement model (`gfpgan`, `RestoreFormer`) |
| `--background_enhancer` | String | None | Background enhancement model (`realesrgan`) |
| `--face3dvis` | Flag | False | Generate 3D face visualization |
| `--result_dir` | String | `./results` | Output directory for saving results |
| `--verbose` | Flag | False | Keep intermediate files |
| `--size` | Int | 256 | Image size for face rendering (256 or 512) |
| `--pose_style` | Int | 0 | Pose style index (0-45) |
| `--batch_size` | Int | 2 | Batch size for face rendering |

Sources: [inference.py:97-120](), [docs/best_practice.md:5-19]()

## Configuration Effects on Processing Pipeline

The following diagram illustrates how different configuration options affect various stages of the SadTalker processing pipeline:

```mermaid
flowchart TD
    subgraph "Input"
        IMG["Source Image"]
        AUD["Audio File"]
    end

    subgraph "Preprocessing Stage"
        PE["CropAndExtract"]
        PR["--preprocess"] --> PE
    end

    subgraph "Audio Processing Stage"
        A2C["Audio2Coeff"]
        PS["--pose_style"] --> A2C
        REF_E["--ref_eyeblink"] --> A2C
        REF_P["--ref_pose"] --> A2C
        STILL["--still"] --> A2C
    end

    subgraph "Animation Stage"
        AFC["AnimateFromCoeff"]
        EXP["--expression_scale"] --> AFC
        YAW["--input_yaw"] --> AFC
        PITCH["--input_pitch"] --> AFC
        ROLL["--input_roll"] --> AFC
        SZ["--size"] --> AFC
    end

    subgraph "Post-Processing Stage"
        PP["paste_pic"]
        ENH["--enhancer"] --> PP
        BENH["--background_enhancer"] --> PP
        F3D["--face3dvis"] -.-> VIS["gen_composed_video"]
    end

    subgraph "Output Stage"
        OUT["save_video_with_watermark"]
        RES["--result_dir"] --> OUT
        VRB["--verbose"] --> OUT
    end

    IMG --> PE
    AUD --> A2C
    PE --> A2C
    PE --> AFC
    A2C --> AFC
    AFC --> PP
    PP --> OUT
    F3D --> VIS --> OUT
```

Sources: [inference.py:15-94]()

## Best Practices

### For Full-Body Images

1. Use `--preprocess full` to preserve the entire original image
2. Use `--still` to maintain the original head pose 
3. Consider using `--enhancer gfpgan` for better face quality
4. If needed, use `--background_enhancer realesrgan` for overall video quality

### For Portrait Images

1. Use default `--preprocess crop` for focused facial animation
2. Adjust `--expression_scale` based on desired expression intensity
3. Consider reference videos with `--ref_eyeblink` for natural eye movements

### For Artistic Images

1. Use `--enhancer gfpgan` to improve face quality
2. Reduce `--expression_scale` to avoid exaggerated expressions
3. Use `--still` to minimize potentially unnatural head movements

Sources: [docs/best_practice.md:21-70]()

---

