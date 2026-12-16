<!-- source: DeepWiki mcp.deepwiki.com · repo KlingAIResearch/LivePortrait · page 3 Gradio Web Interfaces · fetched 2026-11-19 -->

# Gradio Web Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app.py](app.py)
- [app_animals.py](app_animals.py)
- [assets/examples/source/s33.jpg](assets/examples/source/s33.jpg)
- [inference_animals.py](inference_animals.py)
- [readme.md](readme.md)
- [readme_zh_cn.md](readme_zh_cn.md)
- [src/config/argument_config.py](src/config/argument_config.py)
- [src/utils/video.py](src/utils/video.py)

</details>



## Purpose and Scope

This page documents the Gradio-based web user interfaces provided by LivePortrait for interactive portrait animation. The Gradio interfaces expose the core animation pipeline through a browser-based graphical interface, allowing users to upload source images or videos, select driving inputs, configure animation parameters, and perform real-time retargeting operations without writing code.

LivePortrait provides two main Gradio interfaces: one for human portrait animation ([app.py](#3.1)) and one for animal portrait animation ([app_animals.py](#3.2)). Both interfaces are built on top of the `GradioPipeline` and `GradioPipelineAnimal` classes, which orchestrate the underlying animation logic.

For information about command-line interfaces, see [Command-Line Interfaces (CLI)](#2). For details about the core animation pipeline that powers these interfaces, see [Core Animation Pipeline](#4).

---

## Overview of Gradio Interface Architecture

The Gradio interfaces follow a consistent architectural pattern: they parse command-line arguments using `tyro`, instantiate configuration objects, initialize a pipeline wrapper, and then define interactive Gradio components that bind user inputs to pipeline execution functions.

### High-Level Flow

```mermaid
graph TD
    A["User launches app.py<br/>or app_animals.py"]
    B["tyro.cli parses<br/>ArgumentConfig"]
    C["partial_fields creates<br/>InferenceConfig & CropConfig"]
    D["GradioPipeline or<br/>GradioPipelineAnimal<br/>instantiated"]
    E["Gradio Blocks interface<br/>defined with components"]
    F["User interacts with<br/>web UI in browser"]
    G["Component callbacks invoke<br/>pipeline execution methods"]
    H["Results displayed in<br/>Gradio output components"]
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H --> F
    
    style B fill:none,stroke:black
    style C fill:none,stroke:black
    style D fill:none,stroke:black
    style E fill:none,stroke:black
    style G fill:none,stroke:black
```

Sources: [app.py:1-56](), [app_animals.py:1-56]()

---

## Human Portrait Gradio Interface (app.py)

The human portrait interface is launched via `python app.py` and provides comprehensive controls for portrait animation, image retargeting, and video retargeting.

### Initialization and Configuration

[app.py:31-56]() shows the initialization sequence:

1. `tyro.cli(ArgumentConfig)` parses command-line arguments
2. `partial_fields()` utility extracts relevant fields to create `InferenceConfig` and `CropConfig`
3. `GradioPipeline` is instantiated with these configurations
4. Optional Gradio temp directory is configured

### Interface Structure

The human interface is organized into three main sections:

| Section | Purpose | Key Components |
|---------|---------|-----------------|
| **Portrait Animation** | Animate static images or videos with driving video/image/template | Source image/video tabs, driving video/image/pickle tabs, animation options |
| **Image Retargeting** | Apply precise facial expression and pose edits to a single image | Facial movement sliders, expression sliders, retargeting input/output |
| **Video Retargeting** | Apply lip-sync and smoothing to source video | Video input, lip retargeting slider, motion smoothing control |

### Portrait Animation Tab

The animation section [app.py:129-306]() provides:

**Source Input Options** [app.py:135-178]():
- Tab-based selection between source image and source video
- Example galleries for quick testing
- Cropping options: `flag_do_crop_input`, `scale`, `vx_ratio`, `vy_ratio`

**Driving Input Options** [app.py:180-239]():
- Three tabs for driving input types:
  - Driving video (`driving_video_input`)
  - Driving image (`driving_image_input`)
  - Motion template pickle file (`driving_video_pickle_input`)
- Cropping options for driving video: `scale_crop_driving_video`, `vx_ratio_crop_driving_video`, `vy_ratio_crop_driving_video`

**Animation Controls** [app.py:241-251]():
- `flag_normalize_lip`: Normalize lip to closed state before animation
- `flag_relative_input`: Use relative motion
- `flag_remap_input`: Paste-back animated face to original image space
- `flag_stitching_input`: Enable stitching for small head movements
- `animation_region`: Control which facial regions animate ("exp", "pose", "lip", "eyes", "all")
- `driving_option_input`: "expression-friendly" or "pose-friendly" mode
- `driving_multiplier`: Scale driving motion intensity (image-to-video only)
- `driving_smooth_observation_variance`: Motion smoothing strength (video-to-video only)

**Output Components** [app.py:254-266]():
- `output_video_i2v`: Animated video in cropped space
- `output_video_concat_i2v`: Animated video with driving/source concatenation
- `output_image_i2i`: Animated image in cropped space (for image-driven mode)
- `output_image_concat_i2i`: Animated image with concatenation

**Execution Binding** [app.py:431-460]():
The "🚀 Animate" button binds to `gpu_wrapped_execute_video()`, which calls `gradio_pipeline.execute_video()` with all input parameters.

### Image Retargeting Tab

The image retargeting section [app.py:308-386]() enables precise facial editing through sliders:

**Facial Movement Sliders** [app.py:318-326]():
- `head_pitch_slider`: Relative pitch adjustment (-15 to +15 degrees)
- `head_yaw_slider`: Relative yaw adjustment (-25 to +25 degrees)
- `head_roll_slider`: Relative roll adjustment (-15 to +15 degrees)
- `mov_x`, `mov_y`, `mov_z`: 3D position adjustments

**Facial Expression Sliders** [app.py:328-340]():
- `lip_variation_zero`: Pouting adjustment
- `lip_variation_one`: Pursing adjustment
- `lip_variation_two`: Grin adjustment
- `lip_variation_three`: Lip open/close adjustment
- `smile`: Smile intensity
- `wink`: Wink animation
- `eyebrow`: Eyebrow position
- `eyeball_direction_x`, `eyeball_direction_y`: Eye gaze direction

**Retargeting Controls** [app.py:310-315]():
- `flag_do_crop_input_retargeting_image`: Enable source cropping
- `flag_stitching_retargeting_input`: Enable stitching
- `retargeting_source_scale`: Crop scale adjustment
- `eye_retargeting_slider`: Target eye-open ratio
- `lip_retargeting_slider`: Target lip-open ratio

**Slider Change Binding** [app.py:469-480]():
Each slider is bound to `gpu_wrapped_execute_image_retargeting()`, which calls `gradio_pipeline.execute_image_retargeting()` to update the output in real-time.

**Reset Functionality** [app.py:71-72](), [app.py:342-351]():
The reset button restores all sliders to default values via `reset_sliders()`.

### Video Retargeting Tab

The video retargeting section [app.py:387-428]() applies modifications to source videos:

**Controls** [app.py:389-394]():
- `flag_do_crop_input_retargeting_video`: Enable source cropping
- `video_retargeting_source_scale`: Crop scale
- `video_lip_retargeting_slider`: Target lip-open ratio
- `driving_smooth_observation_variance_retargeting`: Motion smoothing strength
- `video_retargeting_silence`: Keep lips silent (no lip movement)

**Execution** [app.py:482-487]():
The "🚗 Retargeting Video" button invokes `gpu_wrapped_execute_video_retargeting()`, which calls `gradio_pipeline.execute_video_retargeting()`.

### Component Definitions

[app.py:97-127]() pre-defines all Gradio components used throughout the interface:

```
retargeting_source_scale = gr.Number(...)
eye_retargeting_slider = gr.Slider(...)
lip_retargeting_slider = gr.Slider(...)
head_pitch_slider = gr.Slider(...)
... (and many more)
```

This approach allows components to be reused and rendered in multiple locations within the interface.

Sources: [app.py:1-494]()

---

## Animal Portrait Gradio Interface (app_animals.py)

The animal portrait interface is launched via `python app_animals.py` and provides a simplified interface optimized for animal subjects. It does not support stitching or retargeting features, as these are not applicable to animal animation.

### Initialization

[app_animals.py:31-55]() follows the same initialization pattern as the human interface:

1. Parse `ArgumentConfig` via `tyro.cli()`
2. Create `InferenceConfig` and `CropConfig` via `partial_fields()`
3. Instantiate `GradioPipelineAnimal`
4. Configure Gradio temp directory if specified

### Interface Structure

The animal interface is simpler than the human interface, with a single main animation section:

| Section | Purpose | Key Components |
|---------|---------|-----------------|
| **Animal Portrait Animation** | Animate animal images with driving video or motion template | Source image input, driving pickle/video tabs, animation options |

### Source Input

[app_animals.py:91-115]() provides:
- Single source image input (animals mode does not support video sources)
- Example gallery with animal images (cats and dogs)
- Cropping options: `flag_do_crop_input`, `scale`, `vx_ratio`, `vy_ratio`

### Driving Input

[app_animals.py:118-159]() offers two driving input modes:

**Driving Pickle Tab** [app_animals.py:119-134]():
- Motion template files (`.pkl` format)
- Examples: "wink.pkl", "shy.pkl", "aggrieved.pkl", "open_lip.pkl", "laugh.pkl", "talking.pkl", "shake_face.pkl"

**Driving Video Tab** [app_animals.py:135-149]():
- Standard video files for driving animation
- Cropping options: `scale_crop_driving_video`, `vx_ratio_crop_driving_video`, `vy_ratio_crop_driving_video`

### Animation Options

[app_animals.py:161-166]() provides minimal animation controls:
- `flag_stitching`: Disabled by default (not recommended for animals)
- `flag_remap_input`: Paste-back option (not recommended for animals)
- `driving_multiplier`: Scale driving motion intensity

### Output Components

[app_animals.py:77-82]() defines:
- `output_video_i2v`: Animated video in cropped space
- `output_video_concat_i2v`: Concatenated result with source
- `output_video_i2v_gif`: GIF version of animated result

### Execution Binding

[app_animals.py:222-243]() binds the "🚀 Animate" button to `gpu_wrapped_execute_video()`, which calls `gradio_pipeline_animal.execute_video()` with all parameters.

Sources: [app_animals.py:1-250]()

---

## GradioPipeline and GradioPipelineAnimal Classes

The `GradioPipeline` and `GradioPipelineAnimal` classes encapsulate the logic for executing animation operations triggered by Gradio interface callbacks.

### Key Methods

Both pipeline classes provide the following execution methods:

| Method | Purpose | Called By |
|--------|---------|-----------|
| `execute_video()` | Animate source image/video with driving video/image/template | "🚀 Animate" button |
| `execute_image_retargeting()` | Apply facial edits to image via sliders | Slider change events (human only) |
| `execute_video_retargeting()` | Apply lip-sync and smoothing to video | "🚗 Retargeting Video" button (human only) |
| `init_retargeting_image()` | Initialize retargeting sliders based on source image | Source image upload (human only) |

These methods handle:
- Input validation and preprocessing
- Calling the underlying `LivePortraitPipeline` or `LivePortraitPipelineAnimal`
- Post-processing and formatting results for Gradio output components
- Error handling and user feedback

Sources: [app.py:59-68](), [app_animals.py:57-58]()

---

## Configuration Flow

The configuration system bridges command-line arguments and Gradio UI inputs to the core pipeline.

### Configuration Classes

```mermaid
graph LR
    A["ArgumentConfig<br/>All CLI/UI parameters"]
    B["partial_fields utility"]
    C["InferenceConfig<br/>Model & runtime params"]
    D["CropConfig<br/>Face detection params"]
    E["GradioPipeline<br/>or GradioPipelineAnimal"]
    
    A -->|extract relevant fields| B
    B -->|create| C
    B -->|create| D
    C --> E
    D --> E
    
    style A fill:none,stroke:black
    style B fill:none,stroke:black
    style C fill:none,stroke:black
    style D fill:none,stroke:black
    style E fill:none,stroke:black
```

The `partial_fields()` utility [app.py:19-20]() extracts only the fields relevant to each configuration class:

```python
def partial_fields(target_class, kwargs):
    return target_class(**{k: v for k, v in kwargs.items() if hasattr(target_class, k)})
```

This allows `ArgumentConfig` to contain all possible parameters while each specialized config receives only its relevant subset.

Sources: [app.py:19-20](), [app_animals.py:19-20](), [src/config/argument_config.py:1-58]()

---

## Input/Output Data Flow

The following diagram shows how data flows through a typical animation operation:

```mermaid
graph LR
    A["User uploads<br/>source image/video"]
    B["User selects<br/>driving video/image/pkl"]
    C["User configures<br/>animation parameters"]
    D["User clicks<br/>Animate button"]
    E["gpu_wrapped_execute_video<br/>collects all inputs"]
    F["GradioPipeline.execute_video<br/>processes inputs"]
    G["LivePortraitPipeline.execute<br/>core animation logic"]
    H["Results formatted<br/>for Gradio output"]
    I["Output components<br/>display results"]
    
    A --> E
    B --> E
    C --> E
    D --> E
    E --> F
    F --> G
    G --> H
    H --> I
    
    style E fill:none,stroke:black
    style F fill:none,stroke:black
    style G fill:none,stroke:black
    style H fill:none,stroke:black
```

Sources: [app.py:431-460](), [app_animals.py:222-243]()

---

## FFmpeg Dependency Check

Both interfaces verify FFmpeg availability before launching [app.py:23-42](), [app_animals.py:23-42]():

```python
def fast_check_ffmpeg():
    try:
        subprocess.run(["ffmpeg", "-version"], capture_output=True, check=True)
        return True
    except:
        return False

if not fast_check_ffmpeg():
    raise ImportError(
        "FFmpeg is not installed. Please install FFmpeg (including ffmpeg and ffprobe) before running this script. https://ffmpeg.org/download.html"
    )
```

This ensures that video processing operations will succeed. The interfaces also check for a local `ffmpeg` directory and add it to the system PATH if present [app.py:35-37](), [app_animals.py:35-37]().

Sources: [app.py:23-42](), [app_animals.py:23-42]()

---

## Launching the Interfaces

### Human Interface

```bash
python app.py
```

Optional arguments:
- `--server_port PORT`: Specify port (default: 8890)
- `--share`: Create public shareable link
- `--server_name NAME`: Set server name (default: "127.0.0.1", use "0.0.0.0" for broadcast)
- `--flag_do_torch_compile`: Enable torch.compile optimization (Linux/Windows only)
- `--gradio_temp_dir DIR`: Directory for temporary Gradio files

### Animal Interface

```bash
python app_animals.py
```

Supports the same optional arguments as the human interface.

Sources: [readme.md:222-246](), [src/config/argument_config.py:52-57]()

---

## Example Galleries

Both interfaces include pre-configured example galleries to help users quickly test the system without uploading their own files.

### Human Interface Examples

**Portrait Animation Examples** [app.py:79-94]():
- Image-to-video (i2v) examples: pairs of source images and driving videos
- Video-to-video (v2v) examples: source videos with driving videos

**Retargeting Examples** [app.py:356-370](), [app.py:401-412]():
- Image retargeting: example source images for facial editing
- Video retargeting: example source videos for lip-sync and smoothing

### Animal Interface Examples

**Animal Animation Examples** [app_animals.py:65-74]():
- Pickle-based examples: animal images with motion templates
- Video-based examples: animal images with driving videos

Sources: [app.py:79-94](), [app.py:139-226](), [app_animals.py:65-74](), [app_animals.py:93-149]()

---

## Theme and Styling

Both interfaces use Gradio's "Soft" theme with the "Plus Jakarta Sans" Google Font [app.py:129](), [app_animals.py:85]():

```python
with gr.Blocks(theme=gr.themes.Soft(font=[gr.themes.GoogleFont("Plus Jakarta Sans")])) as demo:
```

This provides a consistent, modern appearance across both interfaces.

Sources: [app.py:129](), [app_animals.py:85]()

---

## Summary of Key Differences: Human vs. Animal

| Feature | Human | Animal |
|---------|-------|--------|
| Source input | Image or video | Image only |
| Driving input | Video, image, or pickle | Video or pickle |
| Stitching | Supported (default: True) | Not supported (default: False) |
| Retargeting | Full support (eyes, lips, pose, expression) | Not supported |
| Image retargeting tab | Yes | No |
| Video retargeting tab | Yes | No |
| Animation region control | Yes | No |
| Driving option modes | expression-friendly, pose-friendly | Single mode |
| Output formats | Video, image, concatenated | Video, GIF, concatenated |

Sources: [app.py:1-494](), [app_animals.py:1-250]()

---

