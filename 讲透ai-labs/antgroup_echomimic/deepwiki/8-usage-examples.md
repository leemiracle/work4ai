<!-- source: DeepWiki mcp.deepwiki.com · repo antgroup/echomimic · page 8 Usage Examples · fetched 2026-11-19 -->

# Usage Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [infer_audio2vid.py](infer_audio2vid.py)
- [infer_audio2vid_pose.py](infer_audio2vid_pose.py)
- [webgui.py](webgui.py)

</details>



This page provides practical examples of how to use EchoMimic, an audio-driven portrait animation system, for different scenarios. It covers both command-line usage and web interface options, with examples for audio-only, pose-only, and combined audio-pose animation generation. For system architecture details, see [System Architecture](#2), and for installation instructions, see [Installation Guide](#7).

## Prerequisites

Before using EchoMimic, ensure you have:

1. Installed the required dependencies (see [Installation Guide](#7))
2. Downloaded the pretrained weights
3. Set up ffmpeg by exporting its path:
   ```bash
   export FFMPEG_PATH=/path/to/ffmpeg-4.4-amd64-static
   ```

## Audio-Driven Animation

### Basic Command Line Usage

The simplest way to generate an animation is using the `infer_audio2vid.py` script, which takes a reference image and audio file as inputs:

```bash
python -u infer_audio2vid.py
```

This uses the default configuration file at `./configs/prompts/animation.yaml`.

Sources: [infer_audio2vid.py:1-53](), [README.md:200-221]()

### Customizing Your Input

To use your own reference image and audio:

1. Edit the configuration file `./configs/prompts/animation.yaml`:
   ```yaml
   test_cases:
     "path/to/your/image":
       - "path/to/your/audio"
   ```

2. Run the inference script:
   ```bash
   python -u infer_audio2vid.py
   ```

The output video will be saved in the `output` directory with the current date and time in the filename.

Sources: [README.md:208-221](), [infer_audio2vid.py:180-182]()

### Audio-Driven Animation Workflow

```mermaid
flowchart TD
    A["Reference Image (.jpg/.png)"] --> |"MTCNN Face Detection"| B["Face Cropping"]
    C["Audio File (.wav/.mp3)"] --> |"Whisper Audio Processing"| D["Audio Features"]
    
    B --> E["Face Mask Generation"]
    B --> F["Audio2VideoPipeline"]
    D --> F
    E --> F
    
    F --> |"Diffusion Process"| G["Generated Video"]
    C --> |"Add Original Audio"| G
    
    subgraph "Configuration Parameters"
        H1["W/H: Image Size"]
        H2["steps: Diffusion Steps"]
        H3["cfg: Guidance Scale"]
        H4["context_frames: Frame Window"]
    end
    
    H1 & H2 & H3 & H4 --> F
```

Sources: [infer_audio2vid.py:54-253]()

## Pose-Controlled Animation

### Audio and Pose Combined Animation

For animations controlled by both audio and facial landmarks:

1. Edit the configuration file `./configs/prompts/animation_pose.yaml`
2. Run the inference script:
   ```bash
   python -u infer_audio2vid_pose.py
   ```

Sources: [README.md:232-237](), [infer_audio2vid_pose.py:1-53]()

### Pose-Only Animation

To create animations driven only by facial poses (without audio sync):

1. Edit `infer_audio2vid_pose.py` to set `draw_mouse=True` (around line 136)
2. Edit `./configs/prompts/animation_pose.yaml` with your inputs
3. Run the inference script:
   ```bash
   python -u infer_audio2vid_pose.py
   ```

Sources: [README.md:238-242](), [infer_audio2vid_pose.py:136]()

### Motion Alignment Between Reference Image and Driving Video

To synchronize motion between a reference image and driving video:

```bash
python -u demo_motion_sync.py
```

Make sure to edit the `driver_video` and `ref_image` paths in the script before running.

Sources: [README.md:224-230]()

### Pose-Controlled Animation Workflow

```mermaid
flowchart TD
    A["Reference Image"] --> |"MTCNN Face Detection"| B["Face Cropping"]
    C["Audio File (.wav)"] --> |"Whisper Audio Processing"| D["Audio Features"]
    E["Pose Data (.pkl)"] --> |"FaceMeshVisualizer"| F["Landmark Visualization"]
    
    B --> G["AudioPose2VideoPipeline"]
    D --> G
    F --> G
    
    G --> |"Diffusion Process"| H["Generated Video"]
    C --> |"Add Original Audio"| H
    
    subgraph "Pipeline Components"
        I1["reference_unet"]
        I2["denoising_unet"]
        I3["vae"]
        I4["face_locator"]
    end
    
    I1 & I2 & I3 & I4 --> G
```

Sources: [infer_audio2vid_pose.py:70-248]()

## Web GUI Interface

EchoMimic provides a user-friendly web interface for those who prefer not to use the command line:

```bash
python -u webgui.py --server_port=3000
```

The interface allows you to:
1. Upload a reference image
2. Upload an audio file
3. Configure generation parameters
4. Generate and preview the output video

Sources: [README.md:246-252](), [webgui.py:203-269]()

### Web GUI Workflow

```mermaid
flowchart TD
    A["Upload Reference Image"] --> D["Gradio UI"]
    B["Upload Audio File"] --> D
    C["Configure Parameters"] --> D
    
    D --> |"process_video() function"| E["Audio2VideoPipeline"]
    
    E --> F["Generated Video"]
    F --> G["Add Audio to Video"]
    G --> H["Download Final Result"]
    
    subgraph "Adjustable Parameters"
        P1["Width/Height"]
        P2["Length"]
        P3["Seed"]
        P4["Face Mask Dilation"]
        P5["CFG/Steps"]
    end
    
    P1 & P2 & P3 & P4 & P5 --> D
```

Sources: [webgui.py:141-202](), [webgui.py:214-227]()

## Key Configuration Parameters

The following table lists important parameters that you can adjust to fine-tune your animations:

| Parameter | Description | Typical Values | Impact |
|-----------|-------------|----------------|--------|
| W, H | Width and height of output video | 512×512 | Higher values increase quality but require more memory |
| L | Maximum length in frames | 240-1200 | Longer videos require more memory and processing time |
| seed | Random seed for reproducibility | Any integer | Same seed produces consistent results |
| facemask_dilation_ratio | Controls face mask size | 0.1 | Higher values include more of the face |
| facecrop_dilation_ratio | Controls face crop area | 0.5 | Higher values include more of the surrounding area |
| context_frames | Number of frames processed together | 12 | Higher values improve temporal consistency |
| context_overlap | Overlap between processed chunks | 3 | Higher values improve transitions between chunks |
| cfg | Classifier-free guidance scale | 2.5 | Higher values increase adherence to audio/pose |
| steps | Number of denoising steps | 30 | More steps increase quality but take longer |
| fps | Frames per second of output video | 24 | Standard for smooth animation |

Sources: [infer_audio2vid.py:53-68](), [infer_audio2vid_pose.py:34-56](), [webgui.py:30-44]()

## Accelerated Inference

For faster generation, EchoMimic provides accelerated pipelines that can improve inference speed by approximately 10x:

```bash
# For audio-only acceleration
python -u infer_audio2vid_acc.py

# For audio+pose acceleration
python -u infer_audio2vid_pose_acc.py
```

The accelerated models can process approximately 240 frames in 50 seconds on a V100 GPU, compared to about 7 minutes with the standard pipelines.

Sources: [README.md:34-35](), [README.md:37-38]()

## Output Files

Generated videos are saved in the `output` directory with the following naming convention:

```
output/YYYYMMDD/HHMM--seed_[SEED]-[WIDTH]x[HEIGHT]/[REF_NAME]_[AUDIO_NAME]_[HEIGHT]x[WIDTH]_[CFG]_[TIME]_withaudio.mp4
```

Two versions of each video are saved:
- Without audio (raw output from the model)
- With audio added (using ffmpeg)

Sources: [infer_audio2vid.py:180-253](), [infer_audio2vid_pose.py:161-248]()

## Common Use Cases

### Speaking Animation (English/Chinese)

Best used for talking head videos, presentations, or virtual assistants:
1. Use a clear frontal reference image
2. Use clean audio with minimal background noise
3. Use the standard audio-driven pipeline (`infer_audio2vid.py`)

### Singing Animation

Optimized for musical performances:
1. Use a well-lit reference image
2. Use high-quality audio recording
3. Consider using a higher cfg value (3.0-3.5) for better lip sync

### Expression Transfer with Landmarks

For transferring facial expressions from one person to another:
1. Use the pose-driven pipeline (`infer_audio2vid_pose.py`)
2. Prepare landmark data from the source video
3. Apply to the target reference image

Sources: [README.md:47-135]()

## Integration with Other Tools

### ComfyUI Integration

EchoMimic can be integrated with ComfyUI:

```bash
# See the ComfyUI EchoMimic repository
# https://github.com/smthemex/ComfyUI_EchoMimic
```

This provides a node-based interface for creating more complex workflows involving EchoMimic.

Sources: [README.md:39-40]()

### Hugging Face and ModelScope Demos

Online demos are available on:
- Hugging Face: https://huggingface.co/spaces/BadToBest/EchoMimic
- ModelScope: https://www.modelscope.cn/studios/BadToBest/BadToBest

These platforms allow you to try EchoMimic without local installation.

Sources: [README.md:18-23](), [README.md:34-37]()