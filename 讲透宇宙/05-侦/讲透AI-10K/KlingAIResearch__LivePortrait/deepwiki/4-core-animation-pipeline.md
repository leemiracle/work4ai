<!-- source: DeepWiki mcp.deepwiki.com · repo KlingAIResearch/LivePortrait · page 4 Core Animation Pipeline · fetched 2026-11-19 -->

# Core Animation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [speed.py](speed.py)
- [src/config/inference_config.py](src/config/inference_config.py)
- [src/live_portrait_pipeline.py](src/live_portrait_pipeline.py)
- [src/live_portrait_wrapper.py](src/live_portrait_wrapper.py)
- [src/utils/cropper.py](src/utils/cropper.py)

</details>



This document details the internal workings of the LivePortrait animation pipeline, focusing on the core components responsible for processing inputs, generating animated frames, and producing the final output. It covers the `LivePortraitPipeline` and `LivePortraitWrapper` classes, their interactions, and the flow of data during the animation process. For information on configuring these components, see [Configuration System](#5). For details on the specific implementations for human and animal subjects, refer to [LivePortraitPipeline (Human)](#4.1) and [LivePortraitPipelineAnimal and Wrapper](#4.3).

## Overview of the Animation Pipeline

The core animation pipeline orchestrates the entire process from raw input (source image/video and driving video/motion template) to the final animated output. It involves several stages: input loading, preprocessing (cropping and landmark detection), motion template generation, core inference (feature extraction, keypoint transformation, retargeting, stitching, warping, and decoding), and post-processing (pasting back, video concatenation, and audio merging).

The primary classes involved are:
*   `LivePortraitPipeline`: The high-level orchestrator that manages the overall flow.
*   `LivePortraitWrapper`: Encapsulates the neural network models and their inference logic.
*   `Cropper`: Handles face detection, landmark extraction, and image/video cropping.

The following diagram illustrates the high-level data flow and component interaction within the core animation pipeline.

```mermaid
graph TD
    subgraph "Input Stage"
        A[("Source Image/Video")]
        B[("Driving Video/Motion Template")]
    end

    subgraph "Preprocessing Stage"
        C["Cropper.crop_source_image/video"]
        D["Cropper.crop_driving_video"]
        E["LivePortraitPipeline.make_motion_template"]
    end

    subgraph "Core Inference Stage"
        F["LivePortraitWrapper.prepare_source/videos"]
        G["LivePortraitWrapper.extract_feature_3d<br/>(Appearance)"]
        H["LivePortraitWrapper.get_kp_info<br/>(Motion/Keypoints)"]
        I["LivePortraitWrapper.transform_keypoint<br/>(Pose/Exp/Scale)"]
        J["LivePortraitWrapper.retarget_eye"]
        K["LivePortraitWrapper.retarget_lip"]
        L["LivePortraitWrapper.stitching"]
        M["LivePortraitWrapper.warp_decode<br/>(Warping & Generation)"]
    end

    subgraph "Post-processing & Output Stage"
        N["LivePortraitWrapper.parse_output"]
        O["utils.crop.paste_back"]
        P["utils.video.concat_frames"]
        Q["utils.video.images2video"]
        R["utils.video.add_audio_to_video"]
        S[("Final Animated Output")]
    end

    A --> C
    B --> D
    D --> E

    C --> F
    D --> F
    E --> F

    F --> G
    F --> H

    H --> I
    I --> J
    J --> K
    K --> L

    G --> M
    L --> M

    M --> N
    N --> O
    O --> P
    O --> Q
    Q --> R

    R --> S
    P --> S
```
Sources:
* [src/live_portrait_pipeline.py](src/live_portrait_pipeline.py)
* [src/live_portrait_wrapper.py](src/live_portrait_wrapper.py)
* [src/utils/cropper.py](src/utils/cropper.py)

## LivePortraitPipeline Class

The `LivePortraitPipeline` class [src/live_portrait_pipeline.py:35-519]() is the central orchestrator for the animation process. It initializes the necessary components (`LivePortraitWrapper` and `Cropper`) and defines the `execute` method, which drives the entire animation sequence.

### Initialization

The `LivePortraitPipeline` is initialized with an `InferenceConfig` and a `CropConfig` object. These configuration objects dictate the behavior of the underlying models and preprocessing steps.

```python
class LivePortraitPipeline(object):
    def __init__(self, inference_cfg: InferenceConfig, crop_cfg: CropConfig):
        self.live_portrait_wrapper: LivePortraitWrapper = LivePortraitWrapper(inference_cfg=inference_cfg)
        self.cropper: Cropper = Cropper(crop_cfg=crop_cfg)
```
Sources:
* [src/live_portrait_pipeline.py:35-40]()

### `make_motion_template` Method

This method [src/live_portrait_pipeline.py:42-75]() is responsible for generating a motion template from a sequence of images. It extracts keypoint information, rotation, expression, scale, and translation for each frame using the `LivePortraitWrapper` and stores them along with eye and lip ratios. This template can then be saved and reused, avoiding redundant processing of driving videos and offering privacy benefits.

### `execute` Method

The `execute` method [src/live_portrait_pipeline.py:77-518]() is the main entry point for running the animation. It performs the following steps:

1.  **Load Source Input**: Loads the source image or video, resizing it to specified limits.
    *   If `args.source` is an image, it's loaded as a single frame.
    *   If `args.source` is a video, all frames are loaded.
    *   Relevant code: [src/live_portrait_pipeline.py:84-99]()

2.  **Process Driving Information**:
    *   **Motion Template Loading**: Checks if `args.driving` is a pre-existing motion template (`.pkl` file). If so, it loads the motion data directly.
        *   Relevant code: [src/live_portrait_pipeline.py:106-127]()
    *   **Driving Video Processing**: If `args.driving` is a video or image, it loads the frames and then uses the `Cropper` to extract landmarks and crop the driving frames.
        *   Relevant code: [src/live_portrait_pipeline.py:129-163]()
    *   **Motion Template Generation**: If a driving video is provided, a motion template is generated using `make_motion_template` and optionally saved for future use.
        *   Relevant code: [src/live_portrait_pipeline.py:144-172]()

3.  **Prepare for Pasteback**: If `flag_pasteback` is enabled in `InferenceConfig`, a mask is prepared for pasting the animated face back onto the original background.
    *   Relevant code: [src/live_portrait_pipeline.py:180-183]()

4.  **Process Source Information (for video input)**: If the source is a video, a source motion template is generated, similar to the driving video. This allows for relative motion calculations.
    *   Relevant code: [src/live_portrait_pipeline.py:192-240]()

5.  **Process Source Information (for image input)**: If the source is an image, it's cropped, and its keypoint information and appearance features are extracted once.
    *   Relevant code: [src/live_portrait_pipeline.py:242-268]()

6.  **Animation Loop**: Iterates through each frame to be animated.
    *   **Keypoint Transformation**: Calculates the transformed keypoints (`x_d_i_new`) based on the source keypoints (`x_s`), driving keypoints (`x_d_i_info`), and various animation parameters (relative motion, animation region, etc.).
        *   Relevant code: [src/live_portrait_pipeline.py:319-387]()
    *   **Retargeting and Stitching**: Applies eye retargeting, lip retargeting, and stitching based on the `InferenceConfig` flags. These operations adjust the keypoints to achieve desired facial expressions and seamless integration.
        *   Relevant code: [src/live_portrait_pipeline.py:398-438]()
    *   **Warping and Decoding**: The `LivePortraitWrapper.warp_decode` method uses the appearance features of the source and the transformed driving keypoints to generate the animated frame.
        *   Relevant code: [src/live_portrait_pipeline.py:439-440]()
    *   **Output Parsing**: The raw output from the generator is converted into an image format.
        *   Relevant code: [src/live_portrait_pipeline.py:441-442]()
    *   **Pasteback**: If enabled, the animated face is pasted back onto the original background.
        *   Relevant code: [src/live_portrait_pipeline.py:444-451]()

7.  **Output Generation**: The generated frames are assembled into a video or saved as an image.
    *   **Concatenated Output**: An optional concatenated video/image showing driving, source, and animated output side-by-side is generated.
        *   Relevant code: [src/live_portrait_pipeline.py:456-464]()
    *   **Final Output**: The animated frames are converted into a video (`.mp4`) or saved as an image (`.jpg`). Audio from the source or driving video is optionally merged.
        *   Relevant code: [src/live_portrait_pipeline.py:466-517]()

Sources:
* [src/live_portrait_pipeline.py](src/live_portrait_pipeline.py)
* [src/config/inference_config.py](src/config/inference_config.py)
* [src/utils/cropper.py](src/utils/cropper.py)

## LivePortraitWrapper Class

The `LivePortraitWrapper` class [src/live_portrait_wrapper.py:22-335]() is responsible for loading and managing the core neural network models and providing methods for their inference. It acts as an interface between the `LivePortraitPipeline` and the deep learning models.

### Initialization

During initialization, `LivePortraitWrapper` loads the following models based on the provided `InferenceConfig`:
*   **Appearance Feature Extractor (F)**: Extracts 3D appearance features from the source image.
*   **Motion Extractor (M)**: Extracts implicit keypoint information (pose, expression, scale, translation) from an image.
*   **Warping Module (W)**: Warps the appearance features based on source and driving keypoints.
*   **SPADE Generator (G)**: Decodes the warped features into an animated image.
*   **Stitching and Retargeting Module (S)**: Handles stitching, eye retargeting, and lip retargeting.

Models are loaded to the specified device (CPU, CUDA, or MPS) and can be optionally compiled using `torch.compile` for performance optimization.

```python
class LivePortraitWrapper(object):
    def __init__(self, inference_cfg: InferenceConfig):
        # ... device setup ...
        # init F
        self.appearance_feature_extractor = load_model(inference_cfg.checkpoint_F, model_config, self.device, 'appearance_feature_extractor')
        # init M
        self.motion_extractor = load_model(inference_cfg.checkpoint_M, model_config, self.device, 'motion_extractor')
        # init W
        self.warping_module = load_model(inference_cfg.checkpoint_W, model_config, self.device, 'warping_module')
        # init G
        self.spade_generator = load_model(inference_cfg.checkpoint_G, model_config, self.device, 'spade_generator')
        # init S and R
        if inference_cfg.checkpoint_S is not None and osp.exists(inference_cfg.checkpoint_S):
            self.stitching_retargeting_module = load_model(inference_cfg.checkpoint_S, model_config, self.device, 'stitching_retargeting_module')
        else:
            self.stitching_retargeting_module = None
        # Optimize for inference
        if self.compile:
            torch._dynamo.config.suppress_errors = True
            self.warping_module = torch.compile(self.warping_module, mode='max-autotune')
            self.spade_generator = torch.compile(self.spade_generator, mode='max-autotune')
```
Sources:
* [src/live_portrait_wrapper.py:28-67]()
* [src/config/inference_config.py:20-27]()

### Core Methods

The `LivePortraitWrapper` provides several key methods that are called by the `LivePortraitPipeline`:

*   **`prepare_source(img: np.ndarray) -> torch.Tensor`**: [src/live_portrait_wrapper.py:83-102]()
    Converts a NumPy image array into a PyTorch tensor, resizes it to the model's input shape (256x256), normalizes pixel values, and moves it to the appropriate device.

*   **`prepare_videos(imgs) -> torch.Tensor`**: [src/live_portrait_wrapper.py:104-120]()
    Similar to `prepare_source`, but handles a list or array of images (video frames), preparing them for batch processing.

*   **`extract_feature_3d(x: torch.Tensor) -> torch.Tensor`**: [src/live_portrait_wrapper.py:122-129]()
    Passes the prepared source image tensor `x` through the appearance feature extractor (F) to obtain 3D appearance features.

*   **`get_kp_info(x: torch.Tensor, **kwargs) -> dict`**: [src/live_portrait_wrapper.py:131-155]()
    Passes an image tensor `x` through the motion extractor (M) to obtain implicit keypoint information, including pitch, yaw, roll, translation (t), expression (exp), scale, and keypoints (kp). It refines the pose information into degrees and reshapes keypoints.

*   **`transform_keypoint(kp_info: dict)`**: [src/live_portrait_wrapper.py:184-212]()
    Transforms the implicit keypoints using the extracted pose (rotation matrix), expression deformation, scale, and translation. This step calculates `s * (R * x_c,s + exp) + t` as described in the paper.

*   **`retarget_eye(kp_source: torch.Tensor, eye_close_ratio: torch.Tensor) -> torch.Tensor`**: [src/live_portrait_wrapper.py:214-225]()
    Uses the stitching and retargeting module (S) to calculate a delta for eye movement based on source keypoints and eye closure ratio.

*   **`retarget_lip(kp_source: torch.Tensor, lip_close_ratio: torch.Tensor) -> torch.Tensor`**: [src/live_portrait_wrapper.py:227-238]()
    Similar to `retarget_eye`, but calculates a delta for lip movement based on source keypoints and lip closure ratio.

*   **`stitching(kp_source: torch.Tensor, kp_driving: torch.Tensor) -> torch.Tensor`**: [src/live_portrait_wrapper.py:253-275]()
    Applies the stitching component of the stitching and retargeting module (S) to blend the source and driving keypoints, ensuring a seamless transition.

*   **`warp_decode(feature_3d: torch.Tensor, kp_source: torch.Tensor, kp_driving: torch.Tensor) -> torch.Tensor`**: [src/live_portrait_wrapper.py:277-298]()
    This is a critical step where the appearance features (`feature_3d`) are warped using the `warping_module` based on the source and driving keypoints. The warped features are then passed to the `spade_generator` to produce the final animated image.

*   **`parse_output(out: torch.Tensor) -> np.ndarray`**: [src/live_portrait_wrapper.py:300-308]()
    Converts the raw PyTorch tensor output from the generator back into a NumPy image array, clips pixel values, and converts to `uint8` format.

*   **`calc_ratio(lmk_lst)`**: [src/live_portrait_wrapper.py:310-318]()
    Calculates eye and lip closure ratios from a list of landmarks.

*   **`calc_combined_eye_ratio(c_d_eyes_i, source_lmk)`**: [src/live_portrait_wrapper.py:320-326]()
    Combines source and driving eye ratios for retargeting.

*   **`calc_combined_lip_ratio(c_d_lip_i, source_lmk)`**: [src/live_portrait_wrapper.py:328-334]()
    Combines source and driving lip ratios for retargeting.

Sources:
* [src/live_portrait_wrapper.py](src/live_portrait_wrapper.py)
* [src/config/inference_config.py](src/config/inference_config.py)
* [speed.py](speed.py)

## Cropper Module

The `Cropper` class [src/utils/cropper.py:41-311]() is responsible for detecting faces/subjects, extracting landmarks, and cropping images or video frames to prepare them for the core animation models. It supports both human and animal subjects.

### Initialization

The `Cropper` is initialized with a `CropConfig` object and determines the appropriate face/landmark detection models based on the `image_type` (human or animal).

*   **Face Detection**: Uses `FaceAnalysisDIY` (an InsightFace wrapper) for human face detection.
*   **Human Landmark Detection**: Uses `HumanLandmark` for 106-point human landmark detection.
*   **Animal Landmark Detection**: If `image_type` is "animal_face", it initializes `XPoseRunner` for animal keypoint detection.

```python
class Cropper(object):
    def __init__(self, **kwargs) -> None:
        self.crop_cfg: CropConfig = kwargs.get("crop_cfg", None)
        self.image_type = kwargs.get("image_type", 'human_face')
        # ... device setup ...
        self.face_analysis_wrapper = FaceAnalysisDIY(...) # for face detection
        self.human_landmark_runner = HumanLandmark(...) # for human landmarks
        if self.image_type == "animal_face":
            from .animal_landmark_runner import XPoseRunner as AnimalLandmarkRunner
            self.animal_landmark_runner = AnimalLandmarkRunner(...) # for animal landmarks
```
Sources:
* [src/utils/cropper.py:41-87]()

### Core Methods

*   **`crop_source_image(img_rgb_: np.ndarray, crop_cfg: CropConfig)`**: [src/utils/cropper.py:93-151]()
    Detects a face in a single source image, extracts landmarks (106 for human, N for animal), and crops the image based on these landmarks and `crop_cfg` parameters. It also resizes the cropped image to 256x256 for network input.

*   **`crop_source_video(source_rgb_lst, crop_cfg: CropConfig, **kwargs)`**: [src/utils/cropper.py:172-223]()
    Processes a list of source video frames. It performs face detection and landmark extraction for the first frame, then tracks landmarks in subsequent frames. Each frame is cropped, and the cropped frames and landmarks are returned.

*   **`crop_driving_video(driving_rgb_lst, **kwargs)`**: [src/utils/cropper.py:225-283]()
    Processes a list of driving video frames. Similar to `crop_source_video`, it detects and tracks landmarks. However, for driving videos, it calculates a "global bbox" by averaging bounding boxes across frames to ensure consistent cropping throughout the video.

*   **`calc_lmks_from_cropped_video(driving_rgb_crop_lst, **kwargs)`**: [src/utils/cropper.py:285-311]()
    Given an already cropped video (e.g., from a square driving video), this method extracts landmarks for each frame without performing additional cropping.

Sources:
* [src/utils/cropper.py](src/utils/cropper.py)
* [src/config/crop_config.py](src/config/crop_config.py)

---

