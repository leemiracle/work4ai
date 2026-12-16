<!-- source: DeepWiki mcp.deepwiki.com · repo TMElyralab/MuseTalk · page 7 Sample Data and Examples · fetched 2026-11-12 -->

# Sample Data and Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- data/audio/eng.wav
- data/audio/yongen.wav
- data/video/yongen.mp4

</details>



This page provides an overview of the sample data included in the MuseTalk repository and demonstrates how to use these samples for inference. It covers the available example files, how to run inference on sample data, and how to adjust parameters for optimal results. For information about training with your own data, see [Training](#6).

## Available Sample Data

MuseTalk includes several sample files to help you get started with testing the system without requiring additional downloads.

### Audio Samples

The repository contains sample audio files in the `data/audio` directory:

| File | Description | Duration |
|------|-------------|----------|
| `eng.wav` | English sample audio | ~30 seconds |

### Sample Videos

Example videos are included for testing and demonstration purposes:

| Category | Location | Description |
|----------|----------|-------------|
| Reference Videos | `assets/demo/*/*.png` <br> `assets/demo/*/*.jpeg` | Sample images and videos in various directories |
| Test Cases | Shown in README.md | Multiple examples showing input video, MuseTalk 1.0 output, and MuseTalk 1.5 output |

Sources: [README.md:54-124](). [data/audio/eng.wav](). 

## Sample Data Flow

The following diagram illustrates how sample data flows through the MuseTalk system during inference:

```mermaid
flowchart TD
    subgraph "Input Samples"
        refVideo["Reference Video/Image\n(assets/demo/*/*)"]
        audioSample["Audio Sample\n(data/audio/eng.wav)"]
    end

    subgraph "Inference Process"
        inference["scripts.inference or\nscripts.realtime_inference"]
        
        subgraph "Processing Stages"
            faceDetect["Face Detection & Landmarks"]
            audioProc["Audio Feature Extraction\n(Whisper model)"]
            vaeEncode["VAE Encoding\n(Latent Space)"]
            unetInfer["UNet Inference\n(Audio-driven Generation)"]
            vaeDecode["VAE Decoding\n(Generated Faces)"]
            blending["Image Blending\n(Final Output)"]
        end
    end

    subgraph "Output Results"
        output["Generated Lip-synced Video\n(results/test or results/realtime)"]
    end

    refVideo --> inference
    audioSample --> inference
    
    inference --> faceDetect
    inference --> audioProc
    
    faceDetect --> vaeEncode
    audioProc --> unetInfer
    vaeEncode --> unetInfer
    unetInfer --> vaeDecode
    vaeDecode --> blending
    faceDetect --> blending
    refVideo --> blending
    
    blending --> output
    audioSample --> output
```

Sources: [README.md:138-200]().

## Running Inference with Sample Data

### Basic Command Structure

The inference commands follow this basic structure:

```mermaid
flowchart LR
    subgraph "Command Components"
        script["Inference Script\n(inference.sh)"]
        version["Version\n(v1.0 or v1.5)"]
        mode["Mode\n(normal or realtime)"]
    end
    
    script --> version
    version --> mode
```

Sources: [README.md:257-304]().

### Normal Inference Example

This example demonstrates running normal inference using MuseTalk 1.5 on the sample data:

```bash
# Linux
sh inference.sh v1.5 normal

# Windows
python -m scripts.inference --inference_config configs\inference\test.yaml --result_dir results\test --unet_model_path models\musetalkV15\unet.pth --unet_config models\musetalkV15\musetalk.json --version v15 --ffmpeg_path [path_to_ffmpeg]
```

The script will use the configuration from `configs/inference/test.yaml`, which specifies the input video and audio paths. The output will be saved in the `results/test` directory.

Sources: [README.md:271-293]().

### Real-time Inference Example

To run real-time inference on the sample data:

```bash
# Linux
sh inference.sh v1.5 realtime

# Windows
python -m scripts.realtime_inference --inference_config configs\inference\realtime.yaml --result_dir results\realtime --unet_model_path models\musetalkV15\unet.pth --unet_config models\musetalkV15\musetalk.json --version v15 --fps 25 --ffmpeg_path [path_to_ffmpeg]
```

For faster generation without saving intermediate images:

```bash
python -m scripts.realtime_inference --inference_config configs/inference/realtime.yaml --skip_save_images
```

Sources: [README.md:295-331]().

## Configuration File Structure

The inference configuration files control which sample data is used and how it's processed:

```mermaid
classDiagram
    class "test.yaml" {
        video_path: Input video/image path
        audio_path: Input audio file path
        bbox_shift: Face bounding box adjustment
        other_parameters: Various processing options
    }
    
    class "realtime.yaml" {
        preparation: Boolean (process new avatar)
        video_path: Avatar video/image path
        audio_clips: List of audio files
        other_parameters: Various processing options
    }
```

Sources: [README.md:316-326]().

## Parameter Tuning for Sample Data

### Adjusting `bbox_shift` Parameter

The `bbox_shift` parameter significantly affects lip-syncing results. It controls the face mask region:

| Parameter Value | Effect |
|-----------------|--------|
| Positive values | Increase mouth openness (moves toward lower half) |
| Negative values | Decrease mouth openness (moves toward upper half) |

Example usage:

```bash
python -m scripts.inference --inference_config configs/inference/test.yaml --bbox_shift -7
```

The adjustable range typically falls between -9 and 9, depending on the specific face in the sample.

```mermaid
flowchart TD
    subgraph "bbox_shift Parameter Effect"
        original["Original Bounding Box"]
        
        subgraph "Adjustments"
            direction LR
            negative["Negative values\n(Smaller mouth openness)"]
            zero["Zero\n(Default)"]
            positive["Positive values\n(Larger mouth openness)"]
        end
        
        result["Final Generated Face"]
    end
    
    original --> negative & zero & positive
    negative & zero & positive --> result
```

Sources: [README.md:499-508]().

## Example Test Cases

The repository includes several test cases demonstrating MuseTalk's capabilities. Here are some examples from the README:

| Input Type | Processing | Result |
|------------|------------|--------|
| Static image | Image → MuseV (for video) → MuseTalk | Talking video from still image |
| Video | Video → MuseTalk (audio dubbing) | Lip-synced video with new audio |
| Animated character | Character video → MuseTalk | Animated character with synchronized lip movements |

Each of these examples demonstrates the flexibility of the system with different types of input samples.

```mermaid
flowchart LR
    subgraph "Example Workflow"
        input["Input Samples\n(Various formats)"]
        museV["MuseV\n(Optional for still images)"]
        museTalk["MuseTalk\n(Lip-syncing)"]
        output["Output\n(Synchronized video)"]
    end
    
    input -->|"For still images"| museV
    museV --> museTalk
    input -->|"For videos"| museTalk
    museTalk --> output
```

Sources: [README.md:413-497](), [README.md:511-514]().

## Version Comparison with Sample Data

The repository demonstrates differences between MuseTalk versions 1.0 and 1.5 using the same sample inputs:

| Feature | MuseTalk 1.0 | MuseTalk 1.5 |
|---------|-------------|--------------|
| Model Weight | `models/musetalk/pytorch_model.bin` | `models/musetalkV15/unet.pth` |
| Loss Function | Basic Loss | Enhanced Loss (Perceptual + GAN + Sync) |
| Blending | Standard Blending | Enhanced Blending with Configurable Cheeks |
| Sample Results | Shown in README.md middle column | Shown in README.md right column |

The comparison examples in the README visually demonstrate the improved clarity, identity preservation, and lip-sync accuracy in version 1.5.

Sources: [README.md:23-26](), [README.md:54-124]().

## Gradio Web Interface Examples

The Gradio web interface allows interactive testing with sample data and parameter adjustment:

```mermaid
flowchart TD
    subgraph "Gradio Web Interface Workflow"
        uploadVideo["Upload Reference Video/Image"]
        uploadAudio["Upload Audio File"]
        adjustParams["Adjust Parameters\n(bbox_shift, etc.)"]
        generateFirst["Generate First Frame\n(Parameter Tuning)"]
        generateFull["Generate Full Video"]
        downloadResult["Download Result"]
    end
    
    uploadVideo --> adjustParams
    uploadAudio --> adjustParams
    adjustParams --> generateFirst
    generateFirst -->|"Iterative Tuning"| adjustParams
    adjustParams -->|"Final Parameters"| generateFull
    generateFull --> downloadResult
```

To launch the Gradio interface with the samples:

```bash
python app.py --use_float16 --ffmpeg_path [path_to_ffmpeg]
```

Sources: [README.md:333-342]().

## Combining MuseV and MuseTalk with Sample Data

For complete virtual human generation, you can combine MuseV and MuseTalk:

1. Use MuseV to generate a video from text, image, or pose
2. Apply frame interpolation if needed to increase frame rate
3. Use MuseTalk to generate lip-synced video with your audio

```mermaid
flowchart LR
    subgraph "Combined Pipeline"
        input["Input\n(Text, Image, or Pose)"]
        museV["MuseV\n(Video Generation)"]
        frameInterp["Frame Interpolation\n(Optional)"]
        audioInput["Audio Input"]
        museTalk["MuseTalk\n(Lip-syncing)"]
        output["Final Output\n(Talking Avatar)"]
    end
    
    input --> museV
    museV --> frameInterp
    frameInterp --> museTalk
    audioInput --> museTalk
    museTalk --> output
```

Sources: [README.md:511-514]().

## Performance Considerations

When running inference on the sample data, note these performance characteristics:

| Configuration | Hardware | Performance |
|---------------|----------|-------------|
| Real-time Mode | NVIDIA Tesla V100 | 30+ FPS |
| Web UI (fp16) | NVIDIA GeForce RTX 3050 Ti (4GB VRAM) | ~5 minutes for 8-second video |

For optimal results with sample data, use videos with 25fps frame rate, which matches the model's training data. If your video has a different frame rate, consider using frame interpolation or convert it to 25fps using ffmpeg.

Sources: [README.md:319-320](), [README.md:334-336]().

---

