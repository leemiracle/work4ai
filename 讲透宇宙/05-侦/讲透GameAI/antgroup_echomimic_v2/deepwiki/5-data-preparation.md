<!-- source: DeepWiki mcp.deepwiki.com · repo antgroup/echomimic_v2 · page 5 Data Preparation · fetched 2026-11-12 -->

# Data Preparation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- configs/prompts/infer_acc.yaml
- src/models/dwpose/preprocess.py

</details>



## Introduction

This document provides comprehensive guidance on preparing input data for the EchoMimicV2 system. Proper data preparation is critical for generating high-quality audio-driven animations. We'll cover the three essential input data types: reference images, audio files, and pose data, explaining how to prepare and align them for optimal results. For information about the EMTD dataset used for training and evaluation, see [EMTD Dataset](#6).

## Data Flow Overview

The following diagram illustrates how the three main data types are processed in the EchoMimicV2 pipeline:

```mermaid
graph TD
    A["Reference Image\n(PNG/JPEG)"] --> D["Image Processing"]
    B["Audio File\n(WAV/MP3)"] --> E["Audio Processing"]
    C["Video/Pose Data"] --> F["Pose Extraction/Processing"]
    
    D --> G["VAE Encoding"]
    E --> H["Whisper Model Feature Extraction"]
    F --> I["Pose Processing"]
    
    I --> J["get_video_pose_with_refimg"]
    D --> J
    
    G --> K["EchoMimicV2Pipeline"]
    H --> K
    J --> K
    
    K --> L["Generated Animation"]
```

Sources: [README.md:140-146]()

## Required Data Types

### Reference Image
- **Format**: PNG or JPEG
- **Resolution**: Minimum 512×512 pixels recommended
- **Content**: Clear facial features, neutral expression, semi-body (waist-up) view
- **Location**: Sample images in `assets/halfbody_demo/refimag/`

### Audio File
- **Format**: WAV (preferred) or MP3
- **Quality**: Clear audio with minimal background noise
- **Language**: English and Mandarin Chinese well-supported
- **Location**: Sample audio in `assets/halfbody_demo/audio/`

### Pose Data
- **Source**: Extracted from videos or use provided samples
- **Format**: Sequence of keypoints for body, face, and hands
- **Location**: Sample pose data in `assets/halfbody_demo/pose/`

## Reference Image Preparation

The reference image serves as the visual foundation for the animated character. For optimal results:

- Use high-resolution images with clear facial features
- Choose images with neutral expressions or a natural pose
- Ensure good lighting and minimal background distractions
- Frame the image to show the person from the waist up (for semi-body animations)
- Standard sizes of 512×512 pixels or larger work best

The reference image will be processed by the VAE encoder component before being used in the animation pipeline.

Sources: [README.md:18-20](), [configs/prompts/infer_acc.yaml:17-41]()

## Audio Preparation

Audio files drive the lip movements and facial expressions in the animation:

1. **Quality Requirements**:
   - Use clear audio with minimal background noise
   - Ensure consistent volume levels for natural animation
   - Properly articulated speech provides better lip-sync results

2. **Processing Pipeline**:
   - The system uses the Whisper model (`audio_processor/tiny.pt`) to extract audio features
   - These features are synchronized with the animation frames
   - Features directly influence facial expressions and lip movements

3. **Language Support**:
   - Both English and Mandarin Chinese are well-supported
   - Sample files for both languages are provided in the repository:
     - English samples: `assets/halfbody_demo/audio/english/`
     - Chinese samples: `assets/halfbody_demo/audio/chinese/`

Sources: [README.md:59-67](), [README.md:103-138](), [configs/prompts/infer_acc.yaml:14]()

## Pose Data Preparation

Pose data provides the body movements for the animation. There are two main approaches:

### Using Provided Pose Data

For quick testing, use the sample pose data provided in the repository:

1. Browse the available pose sequences in `assets/halfbody_demo/pose/`
2. Select a sequence that suits your animation needs
3. Reference the pose directory in your configuration file

### Extracting Custom Pose Data

To extract pose data from your own videos:

1. **Video Requirements**:
   - Clear visibility of the person's body movements
   - Stable lighting and minimal background distractions
   - Movements that match the intended animation style

2. **Pose Extraction Process**:

```mermaid
graph TD
    A["Input Video"] --> B["decord.VideoReader"]
    B --> C["Frame Extraction"]
    C --> D["dwpose_detector"]
    
    D --> E["Body Keypoint Detection"]
    D --> F["Face Landmark Detection"]
    D --> G["Hand Keypoint Detection"]
    
    E --> H["Pose Data Structure"]
    F --> H
    G --> H
    
    I["Reference Image"] --> J["Reference Pose Extraction"]
    
    H --> K["get_video_pose_with_refimg"]
    J --> K
    
    K --> L["Scale and Align Pose"]
    L --> M["draw_pose Visualization"]
    L --> N["Final Pose Sequence"]
```

The system uses the `dwpose_detector` from the `src/models/dwpose` module. Key functions include:

- `get_video_pose_with_refimg`: Extracts and aligns pose data with a reference image
- `get_image_pose`: Extracts pose data from a single image
- `get_video_pose`: Extracts pose data from a video without alignment

Sources: [src/models/dwpose/preprocess.py:9-58](), [src/models/dwpose/preprocess.py:75-91]()

## Pose-Reference Alignment

Proper alignment between the reference image and pose data is crucial for realistic animations:

### Alignment Process

```mermaid
sequenceDiagram
    participant RefImg as "Reference Image"
    participant Video as "Input Video"
    participant Processor as "get_video_pose_with_refimg"
    participant Output as "Aligned Pose Sequence"
    
    RefImg->>Processor: Extract reference keypoints
    Note over Processor: ref_keypoint_id = [0, 1, 2, 5, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17]
    Video->>Processor: Extract frames with decord.VideoReader
    Processor->>Processor: Apply dwpose_detector to each frame
    
    Processor->>Processor: Calculate scale parameters (ax, ay)
    Processor->>Processor: Calculate translation parameters (bx, by)
    
    loop For each detected pose
        Processor->>Processor: Apply transformation: pose * a + b
        Processor->>Processor: Visualize with draw_pose
    end
    
    Processor->>Output: Return transformed pose sequence
```

### Technical Implementation

The alignment process in `get_video_pose_with_refimg` [src/models/dwpose/preprocess.py:9-58]() performs these key steps:

1. **Extract reference keypoints**:
   - Select specific keypoints from the reference image pose
   - These serve as anchors for the alignment

2. **Process video frames**:
   - Extract frames using `decord.VideoReader`
   - Detect pose in each frame using `dwpose_detector`

3. **Calculate transformation parameters**:
   - Compute scale factors (`ax`, `ay`) using polynomial fitting
   - Determine translation parameters (`bx`, `by`) to match positions

4. **Apply transformation**:
   - Transform each detected pose using the calculated parameters
   - Apply the same transformation to face and hand keypoints

5. **Visualize results**:
   - Generate pose visualization using `draw_pose` function
   - Return the aligned pose sequence

Sources: [src/models/dwpose/preprocess.py:9-58]()

## Configuration for Inference

After preparing your data, configure the inference process using YAML files:

### Configuration Structure

The system uses a test case structure where each reference image is associated with an audio file and a pose directory:

```yaml
test_cases:
  "<reference_image_path>":
    - "<audio_file_path>"
    - "<pose_directory_path>"
```

### Example Configuration

From `configs/prompts/infer_acc.yaml`:

```yaml
test_cases:
  "./assets/halfbody_demo/refimag/natural_bk_openhand/0014.png":
    - "./assets/halfbody_demo/audio/chinese/echomimicv2_woman.wav"
    - "./assets/halfbody_demo/pose/01/"
  "./assets/halfbody_demo/refimag/natural_bk_openhand/0077.png":
    - "./assets/halfbody_demo/audio/chinese/ultraman.wav"
    - "./assets/halfbody_demo/pose/ultraman/"
```

This configuration specifies two test cases, each with a different reference image, audio file, and pose directory.

Sources: [configs/prompts/infer_acc.yaml:17-41]()

## Tools for Data Preparation

The repository includes several tools to assist with data preparation:

### Jupyter Notebook Demo

A Jupyter notebook (`demo.ipynb`) is provided to demonstrate the process of:
- Aligning reference images with pose data
- Extracting pose from driving videos
- Generating animations

Run this notebook to understand the data preparation workflow.

### Gradio UI

For interactive data preparation and testing:

1. Standard version:
   ```bash
   python app.py
   ```

2. Accelerated version:
   ```bash
   python app_acc.py
   ```

The UI allows you to upload and test your reference images, audio files, and pose data without editing configuration files.

Sources: [README.md:38](), [README.md:214-216](), [README.md:36]()

## Troubleshooting Common Issues

| Issue | Problem | Solution |
|-------|---------|----------|
| Reference Image Quality | Blurry or low-detail animation | Use higher-resolution images with clear facial features |
| Pose Misalignment | Body parts in wrong positions | Check alignment between reference image and pose data |
| Audio Synchronization | Lip movements don't match speech | Ensure clean audio with clear articulation |
| Animation Jerkiness | Sudden or unrealistic movements | Use smoother pose sequences or increase frame sampling |
| Missing Body Parts | Hands or face not animated correctly | Verify that the pose data contains all required keypoints |

For more detailed troubleshooting help, refer to:
- [English Common Problems](https://github.com/antgroup/echomimic_v2/discussions/53)
- [Chinese Common Problems](https://github.com/antgroup/echomimic_v2/discussions/40)

Sources: [README.md:25-26]()

## EMTD Dataset Processing

If you're using the EMTD dataset for testing or training, the repository provides scripts for downloading and processing:

1. Download the dataset:
   ```bash
   python ./EMTD_dataset/download.py
   ```

2. Slice the dataset:
   ```bash
   bash ./EMTD_dataset/slice.sh
   ```

3. Process the dataset:
   ```bash
   python ./EMTD_dataset/preprocess.py
   ```

These steps prepare the EMTD dataset for use with EchoMimicV2. For more details about the dataset itself, see [EMTD Dataset](#6).

Sources: [README.md:229-240]()

---

