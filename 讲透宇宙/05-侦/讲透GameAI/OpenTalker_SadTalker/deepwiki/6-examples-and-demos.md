<!-- source: DeepWiki mcp.deepwiki.com · repo OpenTalker/SadTalker · page 6 Examples and Demos · fetched 2026-11-12 -->

# Examples and Demos

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/example_full_crop.gif
- docs/example_full_enhanced.gif
- docs/resize_good.gif
- docs/resize_no.gif
- examples/driven_audio/bus_chinese.wav
- examples/driven_audio/chinese_news.wav
- examples/driven_audio/chinese_poem1.wav
- examples/driven_audio/chinese_poem2.wav
- examples/source_image/full_body_1.png
- examples/source_image/full_body_2.png
- src/facerender/modules/dense_motion.py

</details>



This page showcases example outputs from SadTalker and demonstrates how to create your own talking head animations. It covers sample results, required inputs, and common usage patterns to help users understand what SadTalker can produce and how to achieve similar results with their own content.

For detailed installation instructions, see [Installation](#2). For usage options across different interfaces, see [Usage](#3).

## Example Outputs

SadTalker can produce a variety of talking head animations from a single image and audio input. Below are examples showing different capabilities of the system.

### Standard Face Animations

These examples show the default mode where SadTalker animates the face of a person in a portrait image to match the provided speech audio.

```mermaid
graph LR
    subgraph "Standard Face Animation"
        direction TB
        PortraitImage["Portrait Image"] --> |"CropAndExtract"| FaceAnim["Face Animation"]
        AudioInput["Speech Audio"] --> |"Audio2Coeff"| FaceAnim
        FaceAnim --> |"paste_pic"| FinalVideo["Talking Head Video"]
    end
    
    style PortraitImage fill:#f5f5f5,stroke:#333
    style AudioInput fill:#f5f5f5,stroke:#333
    style FaceAnim fill:#f5f5f5,stroke:#333
    style FinalVideo fill:#f5f5f5,stroke:#333
```

Sources: docs/resize_good.gif, docs/example_full_crop.gif

### Full Body Animations

SadTalker can also animate portraits showing more of the subject's body, maintaining natural head movements while animating the face.

```mermaid
graph LR
    subgraph "Full Body Animation"
        direction TB
        FullBodyImage["Full Body Image"] --> |"CropAndExtract"| BodyAnim["Body Animation"]
        AudioInput["Speech Audio"] --> |"Audio2Coeff"| BodyAnim
        BodyAnim --> |"paste_pic with full body"| FinalVideo["Talking Full Body Video"]
    end
    
    style FullBodyImage fill:#f5f5f5,stroke:#333
    style AudioInput fill:#f5f5f5,stroke:#333
    style BodyAnim fill:#f5f5f5,stroke:#333
    style FinalVideo fill:#f5f5f5,stroke:#333
```

Sources: examples/source_image/full_body_1.png, examples/source_image/full_body_2.png

### Enhanced Results

With post-processing options, SadTalker can provide higher quality results with improved facial details and background enhancements.

```mermaid
graph LR
    subgraph "Enhanced Animation"
        direction TB
        PortraitImage["Portrait Image"] --> |"CropAndExtract"| FaceAnim["Face Animation"]
        AudioInput["Speech Audio"] --> |"Audio2Coeff"| FaceAnim
        FaceAnim --> |"paste_pic"| RawVideo["Raw Video"]
        RawVideo --> |"GFPGAN"| EnhancedVideo["Enhanced Video"]
    end
    
    style PortraitImage fill:#f5f5f5,stroke:#333
    style AudioInput fill:#f5f5f5,stroke:#333
    style FaceAnim fill:#f5f5f5,stroke:#333
    style RawVideo fill:#f5f5f5,stroke:#333
    style EnhancedVideo fill:#f5f5f5,stroke:#333
```

Sources: docs/example_full_enhanced.gif

## Input Requirements

Successful generation of talking head animations requires appropriate input images and audio.

### Image Requirements

| Image Type | Requirements | Notes |
|------------|-------------|-------|
| Portrait | Front-facing, clear face | Best results when face is unobstructed |
| Full Body | Clear upper body, face visible | Allows for more natural head movements |
| Cartoon/Art | Clear facial features | May require adjustment of expression intensity |

Sources: examples/source_image/full_body_1.png, examples/source_image/full_body_2.png

### Audio Requirements

| Audio Format | Requirements | Notes |
|--------------|-------------|-------|
| WAV | 16kHz sample rate, mono | Recommended for best results |
| MP3 | Will be converted to WAV | Quality may affect results |
| Languages | Any language supported | Different languages may require different expression settings |

Sources: examples/driven_audio/bus_chinese.wav, examples/driven_audio/chinese_news.wav

## Creating Your Own Demos

### Command Line Examples

Below are command-line examples for generating talking head animations:

**Basic Animation:**
```bash
python inference.py --driven_audio examples/driven_audio/bus_chinese.wav --source_image examples/source_image/full_body_1.png --result_dir results
```

**Enhanced Animation:**
```bash
python inference.py --driven_audio examples/driven_audio/chinese_news.wav --source_image examples/source_image/full_body_2.png --result_dir results --enhancer gfpgan
```

**Full Body Animation with Pose Control:**
```bash
python inference.py --driven_audio examples/driven_audio/bus_chinese.wav --source_image examples/source_image/full_body_1.png --result_dir results --still --pose_style 1
```

Sources: docs/resize_good.gif, docs/example_full_crop.gif, docs/example_full_enhanced.gif

### Web UI Examples

The SadTalker Web UI provides a more visual interface for creating demos:

```mermaid
flowchart TB
    subgraph "Web UI Demo Creation Flow"
        A["1. Upload Source Image"] --> B["2. Upload Audio or Enter Text"]
        B --> C["3. Configure Parameters"]
        C --> D["4. Generate Animation"]
        D --> E["5. Download Result"]
    end
```

**Example Web UI Parameters:**

| Parameter | Options | Effect |
|------------|---------|--------|
| Enhancer | None, GFPGAN | Apply face enhancement |
| Expression Scale | 0.0 - 1.0 | Control intensity of facial expressions |
| Pose Style | 0, 1, 2 | Different head motion patterns |
| Size | 256, 512 | Resolution of generated face |
| Batch Size | 1-8 | Higher values need more GPU memory |

Sources: docs/resize_good.gif, docs/example_full_enhanced.gif

## Technical Workflow

The following diagram shows how the examples and demos connect to SadTalker's core components:

```mermaid
graph TD
    subgraph "Demo Input"
        img["Source Image"]
        audio["Audio File"]
    end
    
    subgraph "SadTalker Core Pipeline"
        preprocess["CropAndExtract"]
        a2c["Audio2Coeff"]
        a2p["Audio2Pose"]
        a2e["Audio2Exp"]
        afc["AnimateFromCoeff"]
        paste["paste_pic"]
        enhance["Face Enhancer (Optional)"]
    end
    
    subgraph "Demo Output"
        result["Generated Video"]
    end
    
    img --> preprocess
    audio --> a2c
    
    preprocess --> |"first_coeff_path"| a2c
    preprocess --> |"crop_pic_path"| afc
    preprocess --> |"crop_info"| paste
    
    a2c --> a2p
    a2c --> a2e
    
    a2p --> |"pose_coefficients"| afc
    a2e --> |"expression_coefficients"| afc
    
    afc --> paste
    paste --> enhance
    enhance --> result
    paste --> |"if no enhancer"| result
    
    style img fill:#f5f5f5,stroke:#333
    style audio fill:#f5f5f5,stroke:#333
    style preprocess fill:#f5f5f5,stroke:#333
    style a2c fill:#f5f5f5,stroke:#333
    style afc fill:#f5f5f5,stroke:#333
    style paste fill:#f5f5f5,stroke:#333
    style result fill:#f5f5f5,stroke:#333
```

Sources: src/facerender/modules/dense_motion.py

## Code Entity Mapping

The following diagram maps natural language concepts to actual code entities in the SadTalker repository:

```mermaid
graph LR
    subgraph "Natural Language Concepts"
        face["Face Detection"]
        motion["Motion Generation"]
        audio_proc["Audio Processing"]
        render["Face Rendering"]
        enhance["Enhancement"]
    end
    
    subgraph "Code Entities"
        crop["CropAndExtract Class"]
        audio2coeff["Audio2Coeff Class"]
        dense["DenseMotionNetwork Class"]
        animate["AnimateFromCoeff Class"]
        paste_pic["paste_pic Function"]
        gfpgan["GFPGAN Enhancer"]
    end
    
    face --> crop
    audio_proc --> audio2coeff
    motion --> dense
    motion --> animate
    render --> paste_pic
    enhance --> gfpgan
    
    style face fill:#f5f5f5,stroke:#333
    style motion fill:#f5f5f5,stroke:#333
    style audio_proc fill:#f5f5f5,stroke:#333
    style render fill:#f5f5f5,stroke:#333
    style enhance fill:#f5f5f5,stroke:#333
    
    style crop fill:#f5f5f5,stroke:#333
    style audio2coeff fill:#f5f5f5,stroke:#333
    style dense fill:#f5f5f5,stroke:#333
    style animate fill:#f5f5f5,stroke:#333
    style paste_pic fill:#f5f5f5,stroke:#333
    style gfpgan fill:#f5f5f5,stroke:#333
```

Sources: src/facerender/modules/dense_motion.py

## Demo Results Comparison

Below is a comparison of different parameter settings and their effects on the generated videos:

| Setting | Default | Enhanced | Still Pose |
|---------|---------|----------|------------|
| Appearance | Basic animation | Improved facial details | Reduced head motion |
| Quality | Standard | Higher quality | Standard |
| File Size | Smaller | Larger | Smaller |
| Generation Time | Faster | Slower | Faster |
| Best Use Case | Quick demos | Presentation quality | Focus on lip sync |

Sources: docs/resize_good.gif, docs/example_full_enhanced.gif, docs/resize_no.gif

## Troubleshooting Demos

Common issues when generating demos and their solutions:

| Issue | Possible Cause | Solution |
|-------|---------------|----------|
| Face not detected | Unclear or small face in image | Use an image with a clearer, front-facing face |
| Unnatural expressions | Expression scale too high | Reduce expression scale parameter |
| Distorted output | Incompatible input image | Try different image or adjust crop settings |
| Low quality result | No enhancement applied | Use GFPGAN enhancer option |
| Misaligned mouth movements | Poor quality audio | Use clear audio with minimal background noise |

Sources: docs/resize_good.gif, docs/example_full_crop.gif

## Example Output Directory Structure

When you generate demos, results are organized in the output directory as follows:

```
results/
├── [VideoName]/
│   ├── [VideoName].mp4          # Final video output
│   ├── [VideoName]_enhanced.mp4 # Enhanced video (if enhancer used)
│   ├── [VideoName]_raw.mp4      # Raw video before enhancement
│   ├── crop/                    # Directory containing cropped face images
│   │   └── ...
│   └── first_frame_det/         # Directory containing face detection results
│       └── ...
```

This structure helps you understand the processing steps and access intermediate results if needed.

Sources: docs/resize_good.gif, docs/example_full_enhanced.gif

---

