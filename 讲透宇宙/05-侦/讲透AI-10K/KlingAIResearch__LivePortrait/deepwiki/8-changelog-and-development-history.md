<!-- source: DeepWiki mcp.deepwiki.com · repo KlingAIResearch/LivePortrait · page 8 Changelog and Development History · fetched 2026-11-19 -->

# Changelog and Development History

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/docs/LivePortrait-Gradio-2024-07-19.jpg](assets/docs/LivePortrait-Gradio-2024-07-19.jpg)
- [assets/docs/changelog/2024-07-10.md](assets/docs/changelog/2024-07-10.md)
- [assets/docs/changelog/2024-07-19.md](assets/docs/changelog/2024-07-19.md)
- [assets/docs/changelog/2024-07-24.md](assets/docs/changelog/2024-07-24.md)
- [assets/docs/changelog/2024-08-02.md](assets/docs/changelog/2024-08-02.md)
- [assets/docs/changelog/2024-08-05.md](assets/docs/changelog/2024-08-05.md)
- [assets/docs/changelog/2024-08-06.md](assets/docs/changelog/2024-08-06.md)
- [assets/docs/changelog/2025-01-01.md](assets/docs/changelog/2025-01-01.md)
- [assets/docs/pose-edit-2024-07-24.jpg](assets/docs/pose-edit-2024-07-24.jpg)
- [assets/examples/driving/d20.mp4](assets/examples/driving/d20.mp4)
- [assets/examples/source/s22.jpg](assets/examples/source/s22.jpg)
- [assets/examples/source/s23.jpg](assets/examples/source/s23.jpg)

</details>



This document provides a chronological overview of the significant updates, new features, and improvements implemented in the LivePortrait project. It serves as a historical record of the project's evolution, highlighting key milestones and community contributions. For detailed information on specific functionalities, refer to the relevant wiki pages, such as [Core Animation Pipeline](#4) or [Configuration System](#5).

## 2024/08/06: Precise Portrait Editing

This update introduced a precise portrait editing feature within the Gradio interface. This functionality allows real-time adjustment of portrait parameters via sliders, with an option to reset all parameters.

Sources:
- [assets/docs/changelog/2024-08-06.md]()

## 2024/08/05: One-click Windows Installer

A one-click installer for Windows users was released, simplifying the setup process for both Human and Animal modes.

Sources:
- [assets/docs/changelog/2024-08-05.md]()

## 2024/08/02: Animals Mode and Driving Options

This release marked a major expansion with the introduction of an "Animals mode," enabling portrait animation for animal subjects. Alongside this, new driving options and a video retargeting feature were added for human portraits.

### Updates on Animals Mode

The Animals mode was fine-tuned on approximately 230K frames of various animals. Pre-trained weights are available for download.
To run the Animals mode, the X-Pose keypoint detector is required, which involves building a custom `MultiScaleDeformableAttention` operation.

**Running Animals Mode:**
*   **CLI:** Use `inference_animals.py` with `--no_flag_stitching` as stitching and retargeting modules are not trained for animal models.
*   **Gradio UI:** Launch `app_animals.py`.

**X-Pose Installation:**
The `MultiScaleDeformableAttention` OP needs to be built:
```bash
cd src/utils/dependencies/XPose/models/UniPose/ops
python setup.py build install
cd -
```

### Updates on Humans Mode

*   **Driving Options:** Introduced `expression-friendly` (default, reduces head wobbling) and `pose-friendly` options via `--driving_option`. A `--driving_multiplier` was added to adjust driving intensity.
*   **Video Retargeting in Gradio:** A feature to adjust the `target lip-open ratio` in source videos was implemented.

Sources:
- [assets/docs/changelog/2024-08-02.md]()

## 2024/07/24: Portrait Pose Editing and Detection Threshold

This update enhanced control over portrait pose and improved face detection capabilities.

### Updates

*   **Portrait Pose Editing:** Users can now adjust `relative pitch`, `relative yaw`, and `relative roll` directly within the Gradio interface.
*   **Detection Threshold:** A `--det_thresh` argument (default 0.15) was added to `inference.py` and `app.py` to increase recall for face detection, allowing more diverse subjects to be recognized.

Sources:
- [assets/docs/changelog/2024-07-24.md]()

## 2024/07/19: Portrait Video Editing (v2v)

A significant feature, Portrait Video Editing (also known as video-to-video or v2v), was implemented, allowing animation of source videos.

### Updates

*   **Portrait Video Editing (v2v):** This feature enables animating a source video. It requires the `pykalman` package. Key options include:
    *   `--source`: Specifies the source video.
    *   `--driving_smooth_observation_variance`: Adjusts temporal smoothness of motion.
    *   `--flag_video_editing_head_rotation`: Enables head pose motion transfer.
    *   `--flag_source_video_eye_retargeting`: Ensures eye-open scalar matches the first source frame.
*   **More Options in Gradio:** The Gradio interface was upgraded to include `Cropping Options for Source Image or Video` and `Cropping Options for Driving Video`.

Sources:
- [assets/docs/changelog/2024-07-19.md]()

## 2024/07/10: Audio/Video Concatenating, Auto-cropping, and Motion Templates

This update focused on improving video processing, user convenience, and privacy.

### Updates

*   **Audio and Video Concatenating:** If a driving video contains audio, it is now automatically included in the generated video. The output video also maintains the same FPS as the driving video. For Windows users, `ffprobe` and `ffmpeg` executables are required.
*   **Driving Video Auto-cropping:** Automatic cropping for driving videos was implemented, tracking facial landmarks to calculate a global 1:1 aspect ratio cropping box. This feature is enabled by `--flag_crop_driving_video`.
*   **Motion Template Making:** The ability to create motion templates (`.pkl` files) was added to protect privacy. These templates contain only motion data, making it impossible to reconstruct the original face. They can be generated and saved with the same name as the driving video (e.g., `d0.mp4` -> `d0.pkl`) and then used via `-d` or `--driving`.

### Others

*   **Black Box Problem:** A common issue where a black box appears in the output can be resolved by disabling half-precision inference using `--no_flag_use_half_precision`.

Sources:
- [assets/docs/changelog/2024-07-10.md]()

## 2025/01/01: Animals Model v1.1 Improvement

This update focused on enhancing the performance of the Animals model.

### Updates

*   **Animals Model v1.1:** The Animals model was improved with additional training data. While improvements for cats are subtle, dogs show better mouth recognition. The updated weights (v1.1) are available on HuggingFace and are enabled by default. Users can revert to the original version by modifying `version_animals` in [src/config/inference_config.py:26-29]().

Sources:
- [assets/docs/changelog/2025-01-01.md]()

## Development History Overview

The LivePortrait project has undergone continuous development, expanding its capabilities from human portrait animation to include animal subjects and advanced video editing features. The development has focused on improving user experience through Gradio UIs, enhancing control over animation parameters, and optimizing performance.

### Key Milestones

The following diagram illustrates the evolution of key features and their introduction over time.

```mermaid
gantt
    dateFormat  YYYY-MM-DD
    title LivePortrait Development Timeline

    section Core Features
    Initial Release                 : 2024-07-01, 2024-07-09
    Audio/Video Concatenating       : 2024-07-10, 2024-07-10
    Driving Video Auto-cropping     : 2024-07-10, 2024-07-10
    Motion Template Generation      : 2024-07-10, 2024-07-10
    Portrait Video Editing (v2v)    : 2024-07-19, 2024-07-19
    Portrait Pose Editing           : 2024-07-24, 2024-07-24
    Animals Mode Introduction       : 2024-08-02, 2024-08-02
    Driving Options (Human)         : 2024-08-02, 2024-08-02
    Video Retargeting (Human)       : 2024-08-02, 2024-08-02
    Windows One-click Installer     : 2024-08-05, 2024-08-05
    Precise Portrait Editing        : 2024-08-06, 2024-08-06
    Animals Model v1.1 Improvement  : 2025-01-01, 2025-01-01

    section User Interfaces
    CLI (Human)                     : 2024-07-01, 2024-07-09
    Gradio UI (Human)               : 2024-07-01, 2024-07-09
    Gradio UI Options Expansion     : 2024-07-19, 2024-07-19
    CLI (Animal)                    : 2024-08-02, 2024-08-02
    Gradio UI (Animal)              : 2024-08-02, 2024-08-02

    section Infrastructure & Dependencies
    FFmpeg/FFprobe Integration      : 2024-07-10, 2024-07-10
    X-Pose Integration              : 2024-08-02, 2024-08-02
```

Sources:
- [assets/docs/changelog/2024-08-06.md]()
- [assets/docs/changelog/2024-08-05.md]()
- [assets/docs/changelog/2024-08-02.md]()
- [assets/docs/changelog/2024-07-24.md]()
- [assets/docs/changelog/2024-07-19.md]()
- [assets/docs/changelog/2024-07-10.md]()
- [assets/docs/changelog/2025-01-01.md]()

---

