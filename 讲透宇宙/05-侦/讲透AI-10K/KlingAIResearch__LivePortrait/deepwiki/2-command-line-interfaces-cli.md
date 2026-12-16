<!-- source: DeepWiki mcp.deepwiki.com · repo KlingAIResearch/LivePortrait · page 2 Command-Line Interfaces (CLI) · fetched 2026-11-19 -->

# Command-Line Interfaces (CLI)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [app_animals.py](app_animals.py)
- [assets/examples/source/s33.jpg](assets/examples/source/s33.jpg)
- [inference.py](inference.py)
- [inference_animals.py](inference_animals.py)
- [readme.md](readme.md)
- [readme_zh_cn.md](readme_zh_cn.md)
- [src/config/argument_config.py](src/config/argument_config.py)
- [src/utils/check_windows_port.py](src/utils/check_windows_port.py)
- [src/utils/video.py](src/utils/video.py)

</details>



This document details the command-line interfaces (CLIs) provided by the LivePortrait project for animating human and animal portraits. It covers the usage, arguments, and specific functionalities of the `inference.py` and `inference_animals.py` scripts. For information on the graphical user interfaces, see [3](3). For details on the underlying configuration system, refer to [5](5).

## 2.1 Human Portrait Animation CLI

The `inference.py` script provides the command-line interface for animating human portraits. It allows users to specify source images or videos and driving videos or motion templates to generate animated outputs.

### Usage

To run the human portrait animation CLI, execute the `inference.py` script with Python:

```bash
python inference.py [OPTIONS]
```

### Core Arguments

The `inference.py` script utilizes arguments defined in the `ArgumentConfig` dataclass [src/config/argument_config.py:14-51](). These arguments control input/output paths, inference parameters, and cropping options.

| Argument | Alias | Type | Default Value | Description |
| :------- | :---- | :--- | :------------ | :---------- |
| `--source` | `-s` | `str` | `assets/examples/source/s0.jpg` | Path to the source portrait (image or video). |
| `--driving` | `-d` | `str` | `assets/examples/driving/d0.mp4` | Path to the driving video or motion template (`.pkl` format). |
| `--output_dir` | `-o` | `str` | `animations/` | Directory to save the generated output video. |
| `--flag_use_half_precision` | | `bool` | `True` | Whether to use half-precision (FP16) for inference. Set to `False` if black boxes appear due to GPU incompatibility. |
| `--flag_crop_driving_video` | | `bool` | `False` | Whether to automatically crop the driving video. |
| `--device_id` | | `int` | `0` | GPU device ID to use. |
| `--flag_force_cpu` | | `bool` | `False` | Force CPU inference (Work In Progress). |
| `--flag_stitching` | | `bool` | `True` | Whether to enable stitching. Recommended `True` for small head movements, `False` for large movements or animal sources. |
| `--flag_relative_motion` | | `bool` | `True` | Whether to use relative motion. |
| `--flag_pasteback` | | `bool` | `True` | Whether to paste the animated face back to the original image space. |
| `--flag_do_crop` | | `bool` | `True` | Whether to crop the source portrait or video to the face-cropping space. |
| `--driving_option` | | `Literal["expression-friendly", "pose-friendly"]` | `"expression-friendly"` | Controls how driving motion is adapted. `"expression-friendly"` is suitable for human images. |
| `--driving_multiplier` | | `float` | `1.0` | Multiplier for driving motion, effective when `driving_option` is `"expression-friendly"`. |
| `--audio_priority` | | `Literal['source', 'driving']` | `'driving'` | Determines whether audio is taken from the source or driving video. |
| `--animation_region` | | `Literal["exp", "pose", "lip", "eyes", "all"]` | `"all"` | Specifies the region for animation (expression, pose, lip, eyes, or all). |
| `--det_thresh` | | `float` | `0.15` | Detection threshold for face cropping. |
| `--scale` | | `float` | `2.3` | Scale factor for source image cropping. Larger values result in smaller face areas. |
| `--vy_ratio` | | `float` | `-0.125` | Vertical offset ratio for source image cropping. |
| `--scale_crop_driving_video` | | `float` | `2.2` | Scale factor for driving video cropping. |
| `--vy_ratio_crop_driving_video` | | `float` | `-0.1` | Vertical offset ratio for driving video cropping. |

### Examples

**Basic Animation (Image Source, Video Driving):**
```bash
python inference.py -s assets/examples/source/s9.jpg -d assets/examples/driving/d0.mp4
```

**Video-to-Video Editing (Video Source, Video Driving):**
```bash
python inference.py -s assets/examples/source/s13.mp4 -d assets/examples/driving/d0.mp4
```

**Driving Video Auto-Cropping:**
```bash
python inference.py -s assets/examples/source/s9.jpg -d assets/examples/driving/d13.mp4 --flag_crop_driving_video
```
If auto-cropping results are not optimal, adjust `--scale_crop_driving_video`, `--vx_ratio_crop_driving_video`, and `--vy_ratio_crop_driving_video`.

**Using Motion Templates (for privacy and faster inference):**
```bash
python inference.py -s assets/examples/source/s9.jpg -d assets/examples/driving/d5.pkl
```
Motion templates (`.pkl` files) can be generated from driving videos and reused.

### CLI Execution Flow (Human Mode)

The following diagram illustrates the high-level execution flow of the `inference.py` script:

```mermaid
graph TD
    A[User executes inference.py] --> B{tyro.cli(ArgumentConfig)};
    B --> C[ArgumentConfig object];
    C --> D{partial_fields(InferenceConfig, args.__dict__)};
    C --> E{partial_fields(CropConfig, args.__dict__)};
    D --> F[InferenceConfig instance];
    E --> G[CropConfig instance];
    F & G --> H[LivePortraitPipeline(inference_cfg, crop_cfg)];
    H --> I[live_portrait_pipeline.execute(args)];
    I --> J[Generated Animated Video];

    style A fill:#b3e5fc
    style B fill:#c8e6c9
    style C fill:#f0f4c3
    style D fill:#c8e6c9
    style E fill:#c8e6c9
    style F fill:#f0f4c3
    style G fill:#f0f4c3
    style H fill:#ffe0b2
    style I fill:#ffe0b2
    style J fill:#a5d6a7
```
Title: "CLI Execution Flow for Human Portrait Animation"

Sources:
- [inference.py:39-63]()
- [src/config/argument_config.py:14-51]()
- [src/config/inference_config.py]()
- [src/config/crop_config.py]()
- [src/live_portrait_pipeline.py]()

## 2.2 Animal Portrait Animation CLI

The `inference_animals.py` script provides the command-line interface for animating animal portraits. This mode has specific requirements and limitations compared to human portrait animation.

### Requirements

*   **Operating System:** Currently tested and supported on Linux and Windows with NVIDIA GPUs. macOS is not supported due to the X-Pose dependency.
*   **X-Pose Dependency:** The `MultiScaleDeformableAttention` operator, used by the X-Pose keypoint detection framework, must be built manually. This is typically done once after environment setup.

    ```bash
    cd src/utils/dependencies/XPose/models/UniPose/ops
    python setup.py build install
    cd - # returns to the previous directory
    ```

### Usage

To run the animal portrait animation CLI, execute the `inference_animals.py` script with Python:

```bash
python inference_animals.py [OPTIONS]
```

### Core Arguments

Similar to the human mode, `inference_animals.py` uses arguments defined in `ArgumentConfig` [src/config/argument_config.py:14-51](). However, some features like eye/lip retargeting and stitching are generally not recommended or supported for animal subjects.

| Argument | Alias | Type | Default Value | Description |
| :------- | :---- | :--- | :------------ | :---------- |
| `--source` | `-s` | `str` | `assets/examples/source/s0.jpg` | Path to the source animal portrait (image). |
| `--driving` | `-d` | `str` | `assets/examples/driving/d0.mp4` | Path to the driving video or motion template (`.pkl` format). |
| `--output_dir` | `-o` | `str` | `animations/` | Directory to save the generated output video. |
| `--flag_stitching` | | `bool` | `True` | **Not recommended for animals.** Set to `False` using `--no_flag_stitching`. |
| `--flag_pasteback` | | `bool` | `True` | **Not recommended for animals.** Set to `False` using `--no_flag_pasteback`. |
| `--driving_multiplier` | | `float` | `1.0` | Multiplier for driving motion. |
| `--flag_use_half_precision` | | `bool` | `True` | Whether to use half-precision (FP16). |
| `--device_id` | | `int` | `0` | GPU device ID to use. |
| `--flag_crop_driving_video` | | `bool` | `False` | Whether to automatically crop the driving video. |
| `--scale_crop_driving_video` | | `float` | `2.2` | Scale factor for driving video cropping. |
| `--vy_ratio_crop_driving_video` | | `float` | `-0.1` | Vertical offset ratio for driving video cropping. |

### Examples

**Basic Animal Animation (Image Source, Motion Template Driving):**
```bash
python inference_animals.py -s assets/examples/source/s39.jpg -d assets/examples/driving/wink.pkl --driving_multiplier 1.75 --no_flag_stitching
```
Note the use of `--no_flag_stitching` as stitching is generally not suitable for animal subjects.

### CLI Execution Flow (Animal Mode)

The execution flow for animal portrait animation is similar to the human mode, but it instantiates `LivePortraitPipelineAnimal` instead of `LivePortraitPipeline`.

```mermaid
graph TD
    A[User executes inference_animals.py] --> B{tyro.cli(ArgumentConfig)};
    B --> C[ArgumentConfig object];
    C --> D{partial_fields(InferenceConfig, args.__dict__)};
    C --> E{partial_fields(CropConfig, args.__dict__)};
    D --> F[InferenceConfig instance];
    E --> G[CropConfig instance];
    F & G --> H[LivePortraitPipelineAnimal(inference_cfg, crop_cfg)];
    H --> I[live_portrait_pipeline_animal.execute(args)];
    I --> J[Generated Animated Animal Video];

    style A fill:#b3e5fc
    style B fill:#c8e6c9
    style C fill:#f0f4c3
    style D fill:#c8e6c9
    style E fill:#c8e6c9
    style F fill:#f0f4c3
    style G fill:#f0f4c3
    style H fill:#ffe0b2
    style I fill:#ffe0b2
    style J fill:#a5d6a7
```
Title: "CLI Execution Flow for Animal Portrait Animation"

Sources:
- [inference_animals.py:36-62]()
- [src/config/argument_config.py:14-51]()
- [src/config/inference_config.py]()
- [src/config/crop_config.py]()
- [src/live_portrait_pipeline_animal.py]()

## 2.3 Common Utilities and Checks

Both `inference.py` and `inference_animals.py` share common utility functions for initial setup and argument validation.

### FFmpeg Check

Both CLIs perform a quick check to ensure FFmpeg is installed and accessible in the system's PATH. FFmpeg is crucial for video processing tasks such as reading video frames, concatenating results, and merging audio.

The `fast_check_ffmpeg()` function [inference.py:21-26]() (and [inference_animals.py:21-26]()) verifies FFmpeg installation. If not found, an `ImportError` is raised.

### Argument Validation

The `fast_check_args(args: ArgumentConfig)` function [inference.py:29-34]() (and [inference_animals.py:29-34]()) validates the existence of the specified source and driving inputs. If either path does not exist, a `FileNotFoundError` is raised.

### Configuration Instantiation

The `partial_fields` utility function [inference.py:18-19]() (and [inference_animals.py:18-19]()) is used to extract relevant arguments from the main `ArgumentConfig` object and instantiate `InferenceConfig` and `CropConfig` objects. This modular approach ensures that each component receives only the configuration parameters it needs.

Sources:
- [inference.py:18-34]()
- [inference_animals.py:18-34]()
- [src/config/argument_config.py]()
- [src/config/inference_config.py]()
- [src/config/crop_config.py]()

---

