<!-- source: DeepWiki mcp.deepwiki.com · repo OpenTalker/SadTalker · page 3 Usage · fetched 2026-11-12 -->

# Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- docs/best_practice.md
- docs/example_crop.gif
- docs/example_crop_still.gif
- inference.py
- src/utils/paste_pic.py
- src/utils/videoio.py

</details>



This page provides an overview of the different ways to use SadTalker to generate talking head videos from a single image and audio. It covers the main usage interfaces and basic parameters. For more detailed instructions on specific interfaces, see their dedicated pages: [Command Line Interface](#3.1), [Web UI](#3.2), [Stable Diffusion WebUI Extension](#3.3), and [Colab Demo](#3.4).

## Available Interfaces

SadTalker provides multiple ways to generate talking head videos, catering to different user preferences and technical requirements:

```mermaid
flowchart TD
    User([User])
    
    subgraph "SadTalker Interfaces"
        CLI["Command Line Interface
        (inference.py)"]
        WebUI["Gradio Web UI
        (app_sadtalker.py)"]
        SDExt["Stable Diffusion WebUI
        Extension"]
        Colab["Google Colab
        Notebook"]
    end
    
    subgraph "Core Processing"
        Core["SadTalker Core Pipeline"]
    end
    
    User --> CLI
    User --> WebUI
    User --> SDExt
    User --> Colab
    
    CLI --> Core
    WebUI --> Core
    SDExt --> Core
    Colab --> Core
    
    Core --> Output["Generated Video"]
```

Sources: [README.md:197-217](), [README.md:219-227]()

### Command Line Interface

The command line interface is provided through `inference.py` and offers the most direct access to SadTalker's parameters and options. It's ideal for batch processing or integration into other applications.

Basic usage:
```bash
python inference.py --driven_audio <audio.wav> --source_image <image.jpg> --enhancer gfpgan
```

The results will be saved in `results/$TIMESTAMP/` directory.

Sources: [inference.py:1-146](), [README.md:219-227]()

### Web UI

The Gradio-based web interface provides a user-friendly way to interact with SadTalker without requiring command line knowledge. Start it using:

```bash
python app_sadtalker.py
```

Or on Windows, double-click `webui.bat`, and on Linux/Mac, run `bash webui.sh`.

Sources: [README.md:202-217]()

### Stable Diffusion WebUI Extension

SadTalker can be used as an extension to the Stable Diffusion WebUI, allowing seamless integration with image generation workflows.

Sources: [README.md:45-45](), [README.md:204-204]()

### Colab Notebook

For users without access to a GPU or who don't want to install the software locally, SadTalker provides a Google Colab notebook:
[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/Winfredy/SadTalker/blob/main/quick_demo.ipynb)

Sources: [README.md:8-8](), [README.md:205-205]()

## Basic Workflow

The following diagram illustrates the fundamental workflow when using SadTalker:

```mermaid
flowchart LR
    subgraph "Inputs"
        SourceImage["Source Image"]
        Audio["Audio File"]
    end
    
    subgraph "Processing Pipeline"
        CropExtract["CropAndExtract
        (Face Preprocessing)"]
        Audio2Coeff["Audio2Coeff
        (Audio Processing)"]
        AnimateFromCoeff["AnimateFromCoeff
        (Animation Generation)"]
        PastePic["paste_pic
        (Post-processing)"]
    end
    
    subgraph "Optional Components"
        TTS["Text-to-Speech"]
        Enhancer["Face Enhancer (GFPGAN)"]
        BgEnhancer["Background Enhancer
        (RealESRGAN)"]
    end
    
    SourceImage --> CropExtract
    Audio --> Audio2Coeff
    TTS -.-> Audio
    
    CropExtract --> |"first_coeff_path,
    crop_pic_path"| Audio2Coeff
    CropExtract --> |"crop_info"| PastePic
    
    Audio2Coeff --> |"coeff_path"| AnimateFromCoeff
    AnimateFromCoeff --> |"generated_video"| PastePic
    
    PastePic --> Enhancer
    PastePic --> BgEnhancer
    
    Enhancer --> FinalVideo["Final Video"]
    BgEnhancer --> FinalVideo
```

Sources: [inference.py:35-40](), [inference.py:43-95](), [src/utils/paste_pic.py:8-69]()

The workflow consists of the following steps:

1. **Preprocessing**: The input image is processed using `CropAndExtract` to detect faces, extract landmarks, and generate 3DMM coefficients
2. **Audio Processing**: The `Audio2Coeff` module converts audio into facial motion coefficients
3. **Animation Generation**: The `AnimateFromCoeff` module generates the animated face video using the extracted coefficients
4. **Post-processing**: The `paste_pic` function pastes the animated face back onto the original image and applies optional enhancements

Sources: [inference.py:35-95]()

## Key Parameters

The following table lists the most important parameters that control SadTalker's behavior:

| Parameter | CLI Flag | Description | Default | 
|-----------|----------|-------------|---------|
| Source Image | `--source_image` | Path to the source image or video | N/A |
| Audio | `--driven_audio` | Path to the audio file | N/A |
| Enhancer | `--enhancer` | Face enhancement method (`gfpgan`, `RestoreFormer`) | None |
| Background Enhancer | `--background_enhancer` | Background enhancement method (`realesrgan`) | None |
| Still Mode | `--still` | Use the same pose as the original image | False |
| Expression Scale | `--expression_scale` | Control strength of facial expressions | 1.0 |
| Preprocess Mode | `--preprocess` | How to preprocess images (`crop`, `resize`, `full`, `extcrop`, `extfull`) | `crop` |
| Reference Eyeblink | `--ref_eyeblink` | Path to reference video for eye blinking | None |
| Reference Pose | `--ref_pose` | Path to reference video for head pose | None |
| Head Pose Control | `--input_yaw`, `--input_pitch`, `--input_roll` | Control head rotation angles | None |

Sources: [inference.py:97-146](), [docs/best_practice.md:5-19]()

### Preprocess Modes

SadTalker offers different preprocessing modes to handle various types of images:

- **`crop`**: Crops the face region and animates only that area
- **`resize`**: Resizes the entire image for animation (suitable for portrait/ID photos)
- **`full`**: Processes the cropped face region and pastes it back into the original image
- **`extcrop`/`extfull`**: Extended crop modes for special cases

The choice of preprocess mode significantly affects the final output quality and appearance.

Sources: [docs/best_practice.md:21-49](), [inference.py:118-118]()

## Enhancement Options

SadTalker integrates several enhancement models to improve output quality:

- **GFPGAN**: Enhances facial details and quality
- **RestoreFormer**: Alternative face enhancement method
- **RealESRGAN**: Enhances the full video/background quality

To use these enhancers, you must install the required packages:

```bash
pip install gfpgan
pip install realesrgan
```

Sources: [docs/best_practice.md:51-59](), [src/utils/videoio.py:20-41]()

## Example Commands

### Basic Animation

```bash
python inference.py --driven_audio examples/driven_audio/bus_chinese.wav \
                   --source_image examples/source_image/full_body_1.png
```

### Full Body Animation with Enhancement

```bash
python inference.py --driven_audio examples/driven_audio/bus_chinese.wav \
                   --source_image examples/source_image/full_body_1.png \
                   --still \
                   --preprocess full \
                   --enhancer gfpgan
```

### Animation with Custom Head Poses

```bash
python inference.py --driven_audio examples/driven_audio/bus_chinese.wav \
                   --source_image examples/source_image/full_body_1.png \
                   --input_yaw -20 30 10
```

Sources: [README.md:219-242](), [docs/best_practice.md:86-90]()

For detailed information about each interface, please refer to the specific documentation: [Command Line Interface](#3.1), [Web UI](#3.2), [Stable Diffusion WebUI Extension](#3.3), and [Colab Demo](#3.4).

---

