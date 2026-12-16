<!-- source: DeepWiki mcp.deepwiki.com · repo TMElyralab/MuseTalk · page 4 Inference Modes · fetched 2026-11-12 -->

# Inference Modes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- inference.sh

</details>



MuseTalk provides two distinct inference modes, each designed for different use cases and performance requirements. This page explains how these modes work, their configuration options, command-line usage, and provides guidance on when to use each mode.

For information about the user interfaces that utilize these inference modes, see [User Interfaces](#5).

## Overview of Inference Modes

MuseTalk supports two primary inference modes:

1. **Normal Inference Mode**: Batch processing for high-quality offline dubbing
2. **Real-time Inference Mode**: Streaming processing for interactive applications

```mermaid
flowchart TB
    User["User"] --> InferenceScript["inference.sh"]
    InferenceScript --> VersionCheck{"Version?"}
    VersionCheck -->|"v1.0"| ModelV1["models/musetalk/pytorch_model.bin"]
    VersionCheck -->|"v1.5"| ModelV15["models/musetalkV15/unet.pth"]
    ModelV1 --> ModeCheck{"Mode?"}
    ModelV15 --> ModeCheck
    ModeCheck -->|"normal"| Normal["scripts.inference"]
    ModeCheck -->|"realtime"| Realtime["scripts.realtime_inference"]
    Normal --> TestYAML["configs/inference/test.yaml"]
    Realtime --> RealtimeYAML["configs/inference/realtime.yaml"]
    TestYAML --> NormalOutput["Batch Processed Output"]
    RealtimeYAML --> RealtimeOutput["Real-time Output"]
```

Sources: [inference.sh:1-73]()

## Normal Inference Mode

Normal inference mode processes entire videos in batch, offering high-quality dubbing but requiring complete processing time before results are available. It's ideal for pre-recorded content where real-time performance isn't required.

### Configuration

The normal inference mode uses `configs/inference/test.yaml` for configuration, including:

- `video_path`: Path to the input video, image file, or directory of images
- `audio_path`: Path to the input audio file
- `bbox_shift`: Parameter to adjust mouth openness (positive values increase openness)
- `face_det_batch_size`: Batch size for face detection
- `fs_input_size`: Input size for face segmentation
- `det_face_scale`: Face scale factor for detection

### Normal Inference Workflow

```mermaid
flowchart TB
    Input[/"Input Video & Audio"/] --> scripts_inference["scripts/inference.py"]
    scripts_inference --> face_detector["face_detector.get_landmarks()"]
    scripts_inference --> audio_processor["audio_processor.get_feature()"]
    face_detector --> FaceCropper["Face Cropping"]
    FaceCropper --> vae_encoder["VAEModel.encode()"]
    audio_processor --> whisper_model["WhisperModel.get_feature()"]
    vae_encoder --> unet_model["UNetModel.forward()"]
    whisper_model --> unet_model
    unet_model --> vae_decoder["VAEModel.decode()"]
    vae_decoder --> FaceGenerator["Generated Faces"]
    FaceGenerator --> image_blending["image_blending.blend_images()"]
    face_detector --> image_blending
    Input --> image_blending
    image_blending --> OutputVideo["Final Output Video"]
    audio_processor --> OutputVideo
```

Sources: [README.md:269-320](), [scripts/inference.py]()

### Command-line Usage

For MuseTalk 1.5 (recommended):
```bash
sh inference.sh v1.5 normal
```

For MuseTalk 1.0:
```bash
sh inference.sh v1.0 normal
```

For Windows systems:
```bash
python -m scripts.inference --inference_config configs\inference\test.yaml --result_dir results\test --unet_model_path models\musetalkV15\unet.pth --unet_config models\musetalkV15\musetalk.json --version v15 --ffmpeg_path <path_to_ffmpeg>
```

Sources: [inference.sh:20-55](), [README.md:273-294]()

## Real-time Inference Mode

Real-time inference mode is designed for interactive applications and streaming scenarios. It consists of two phases:

1. **Avatar Preparation**: A one-time process to prepare the reference face
2. **Streaming Inference**: Processing audio input in real-time to generate synchronized face movements

This mode can achieve 30+ FPS on high-end GPUs like NVIDIA Tesla V100.

### Configuration

The real-time inference mode uses `configs/inference/realtime.yaml` for configuration, including:

- `video_path`: Path to the reference video for avatar preparation
- `audio_clips`: Directory containing audio clips for streaming inference
- `preparation`: Boolean flag to enable/disable avatar preparation phase
- `fps`: Frames per second for rendering (default: 25)

### Real-time Inference Workflow

```mermaid
flowchart TB
    subgraph "Avatar Preparation"
        RefVideo["Reference Video"] --> face_detector["face_detector.get_landmarks()"]
        face_detector --> FaceCropper["Face Cropping"]
        FaceCropper --> vae_encoder["VAEModel.encode()"]
        face_detector --> face_parser["face_parsing.get_mask()"]
        face_parser --> BlendMaskGen["Blending Mask Generation"]
        vae_encoder --> SavedLatents["Saved Face Latents"]
        BlendMaskGen --> SavedMasks["Saved Blending Masks"]
    end
    
    subgraph "Real-time Processing"
        AudioInput["Audio Input Stream"] --> audio_processor["audio_processor.get_feature()"]
        audio_processor --> whisper_model["WhisperModel.get_feature()"]
        SavedLatents --> unet_model["UNetModel.forward()"]
        whisper_model --> unet_model
        unet_model --> vae_decoder["VAEModel.decode()"]
        vae_decoder --> FaceGenerator["Generated Faces"]
        FaceGenerator --> image_blending["image_blending.blend_images()"]
        SavedMasks --> image_blending
        image_blending --> RealTimeOutput["Real-time Output"]
    end
```

Sources: [scripts/realtime_inference.py](), [README.md:321-331]()

### Command-line Usage

For MuseTalk 1.5 (recommended):
```bash
sh inference.sh v1.5 realtime
```

For MuseTalk 1.0:
```bash
sh inference.sh v1.0 realtime
```

For faster generation without saving intermediate images:
```bash
python -m scripts.realtime_inference --inference_config configs/inference/realtime.yaml --skip_save_images
```

Sources: [inference.sh:56-70](), [README.md:297-331]()

## Comparison of Inference Modes

| Feature | Normal Inference | Real-time Inference |
|---------|------------------|---------------------|
| Processing Style | Batch processing of entire video | Streaming with pre-prepared avatar |
| Configuration File | configs/inference/test.yaml | configs/inference/realtime.yaml |
| Primary Use Case | High-quality offline dubbing | Live applications requiring immediate response |
| Preparation Step | Not required | Required (one-time avatar preparation) |
| Performance | Processing entire video at once | 30fps+ on NVIDIA Tesla V100 |
| Script | scripts.inference.py | scripts.realtime_inference.py |
| Output Quality | Highest possible quality | Optimized for real-time performance |
| Memory Usage | Higher (processes all frames) | Lower (streaming processing) |

Sources: [README.md:269-331](), [inference.sh:1-73]()

## Performance and Usage Recommendations

### Hardware Requirements

- **Normal Inference**: Any NVIDIA GPU with at least 4GB VRAM (higher VRAM allows larger batch sizes)
- **Real-time Inference**: NVIDIA GPU with at least 8GB VRAM recommended for 30+ FPS

### Best Practices

1. **For Normal Inference**:
   - Use input videos with 25fps (same as model training) for optimal results
   - Adjust `bbox_shift` parameter to fine-tune mouth openness
   - For longer videos, ensure sufficient disk space for intermediate frames

2. **For Real-time Inference**:
   - Always set `preparation` to `True` when processing a new avatar
   - After preparation, set `preparation` to `False` for generating more videos with the same avatar
   - Use `--skip_save_images` flag for better performance if intermediate frames aren't needed

3. **Version Selection**:
   - MuseTalk 1.5 is recommended over 1.0 for better quality in both modes
   - v1.5 integrates perceptual loss, GAN loss, and sync loss for improved results
   - v1.5 uses a two-stage training strategy and spatio-temporal data sampling

Sources: [README.md:23-26](), [README.md:321-331]()

## Web Interface for Real-time Inference

MuseTalk provides a Gradio web interface that primarily uses the real-time inference mode. The web interface allows for:

- Visual parameter adjustment
- First frame generation for parameter tuning before full rendering
- Real-time progress tracking

For more details on using the web interface, see [Gradio Web Interface](#5.2).

Sources: [README.md:332-344](), [app.py]()

---

