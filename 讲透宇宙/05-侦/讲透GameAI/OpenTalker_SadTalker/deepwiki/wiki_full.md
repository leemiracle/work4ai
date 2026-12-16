# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md

</details>



## Purpose and Scope

This document provides a comprehensive introduction to SadTalker, an open-source framework for generating realistic talking head videos from a single portrait image and an audio file. SadTalker can animate still images, making them appear to speak with natural facial expressions and head movements synchronized with the provided audio input. This overview explains SadTalker's core capabilities, architecture, key components, and primary use cases.

For installation instructions, see [Installation](#2). For usage details, see [Usage](#3).

Sources: [README.md:32-36]()

## What is SadTalker?

SadTalker is a cutting-edge talking face animation system that enables the creation of video content where a still portrait image is animated to appear as if the person is speaking the words from an audio track. The system was developed by researchers from Xi'an Jiaotong University and Tencent AI Lab and was presented at CVPR 2023.

The core capability of SadTalker can be summarized as:
- **Input**: A single portrait image (photo) and an audio file
- **Output**: A video of the portrait speaking the audio content with realistic lip movements, facial expressions, and optional head movements

```mermaid
graph LR
    A["Portrait Image"] --> C["SadTalker Pipeline"]
    B["Audio File"] --> C
    C --> D["Talking Head Video"]
```

Sources: [README.md:3-36]()

## System Architecture Overview

SadTalker follows a modular pipeline design with four main processing stages that transform the input image and audio into an animated talking head video:

```mermaid
graph TD
    subgraph "SadTalker Core Pipeline"
        direction LR
        A["Face Preprocessing"] --> B["Audio-to-Coefficients"]
        B --> C["Face Animation"]
        C --> D["Post-processing"]
    end

    subgraph "Code Components"
        A --> |"CropAndExtract"| A1["src/utils/preprocess.py"]
        B --> |"Audio2Coeff"| B1["src/audio2coeff/audio2coeff.py"]
        B --> |"Audio2Pose"| B2["src/audio2pose/audio2pose.py"]
        B --> |"Audio2Exp"| B3["src/audio2exp/audio2exp.py"]
        C --> |"AnimateFromCoeff"| C1["src/facerender/animate.py"]
        C --> |"make_animation"| C2["src/generate.py"]
        D --> |"paste_pic"| D1["src/utils/paste_pic.py"]
        D --> |"GFPGAN/Real-ESRGAN"| D2["src/utils/face_enhancer.py"]
    end
```

### 1. Face Preprocessing

The preprocessing stage extracts facial landmarks and 3D model coefficients from the source image, which serve as a foundation for animation.

Key components:
- Face detection and alignment
- Facial landmark extraction
- 3DMM coefficient extraction (shape, expression, pose)

Sources: [README.md:185-187]()

### 2. Audio-to-Coefficients

This stage analyzes the input audio to generate motion coefficients that will drive the facial animation:

- **Audio2Pose**: Converts audio features to head pose movements using a pose VAE model
- **Audio2Exp**: Converts audio features to facial expressions using an expression network

These components produce time-synchronized coefficients that represent how the face should move in response to the audio.

Sources: [README.md:177-178]()

### 3. Face Animation

The face animation stage uses the generated coefficients to animate the source image:

- **AnimateFromCoeff**: Core animation function that applies the generated motion coefficients
- **make_animation**: Coordinates the animation process, creating frame-by-frame video
- The system uses techniques derived from face-vid2vid and PIRender for realistic face rendering

Sources: [README.md:181]()

### 4. Post-processing

The final stage refines the raw animated video:

- **paste_pic**: Places the animated face back into the original image context
- **Face Enhancement**: Optional GFPGAN-based face enhancement for improved quality
- **Background Enhancement**: Optional Real-ESRGAN-based enhancement for full image quality

Sources: [README.md:264-266]()

## Data Flow Through SadTalker

The following diagram illustrates how data flows through the SadTalker system, showing the transformation from inputs to the final video output:

```mermaid
flowchart LR
    subgraph "Inputs"
        img["Source Image"]
        audio["Audio File/Text"]
    end
    
    subgraph "Preprocessing Pipeline"
        detect["detect_faces()"]
        crop["CropAndExtract()"]
        landmarks["LandmarkModel()"]
        reconstructor["Deep3DFaceRecon()"]
    end
    
    subgraph "Audio Processing"
        a2c["Audio2Coeff()"]
        a2p["Audio2Pose.convert_from_audio()"]
        a2e["Audio2Exp.convert_from_audio()"]
    end
    
    subgraph "Animation Generation"
        afc["AnimateFromCoeff()"]
        generator["Generator()"]
        kp["KPDetector()"]
    end
    
    subgraph "Post-processing"
        paste["paste_pic()"]
        enhance["face_enhancer.enhance()"]
    end
    
    img --> detect
    detect --> crop
    crop --> landmarks
    landmarks --> reconstructor
    reconstructor --> |"first_coeff_dict"| a2c
    
    audio --> a2c
    a2c --> a2p
    a2c --> a2e
    
    a2p --> |"pose_coeffs"| afc
    a2e --> |"exp_coeffs"| afc
    crop --> |"source_image"| afc
    
    afc --> generator
    afc --> kp
    generator --> |"frame_sequence"| paste
    
    crop --> |"crop_info"| paste
    paste --> enhance
    enhance --> output["Final Video"]
```

Sources: [README.md:181-187](), [README.md:264-266]()

## User Interfaces

SadTalker provides multiple interfaces to accommodate different user preferences and requirements:

| Interface | Description | File Path | Target User |
|-----------|-------------|-----------|------------|
| Command Line | Script-based interface with full parameter control | `inference.py` | Developers, technical users |
| Gradio WebUI | User-friendly web interface with visual controls | `app_sadtalker.py` | General users, non-technical users |
| SD-WebUI Extension | Integration with Stable Diffusion Web UI | `scripts/extension.py` | Stable Diffusion users |
| Colab Demo | Cloud-based notebook for quick testing | `quick_demo.ipynb` | Users without local hardware |

Sources: [README.md:196-217]()

## Key Features and Modes

SadTalker offers several operational modes to suit different animation requirements:

1. **Default Mode**: Standard head animation with lip synchronization
2. **Full Body/Image Mode**: Animates the face while preserving the full body/image background
3. **Still Mode**: Maintains head position while animating only facial expressions
4. **Reference Mode**: Uses a reference video to guide head movements
5. **Resize Mode**: Controls output resolution for quality vs. performance balance

Each mode can be combined with face enhancement options for improved visual quality.

Sources: [README.md:220-242]()

## Technical Highlights

### Audio-Driven Animation Pipeline

SadTalker's core technical innovation is its realistic 3D motion coefficient generation for audio-driven animation:

```mermaid
graph TD
    subgraph "Audio Processing"
        A["Audio Features"] --> B["PoseVAE"]
        A --> C["ExpNet"]
        B --> D["Head Pose Coefficients"]
        C --> E["Facial Expression Coefficients"]
    end
    
    subgraph "Source Image Processing"
        F["Source Image"] --> G["Face Detection"]
        G --> H["Landmark Extraction"]
        H --> I["3DMM Fitting"]
        I --> J["Identity Coefficients"]
    end
    
    subgraph "Animation Synthesis"
        D --> K["MappingNet"]
        E --> K
        J --> K
        K --> L["Face Renderer"]
        L --> M["Generated Video Frames"]
    end
```

Sources: [README.md:177-181]()

## Model Dependencies

SadTalker relies on several pre-trained models to achieve high-quality talking face animation:

| Model | Purpose | Location |
|-------|---------|----------|
| mapping_00109-model.pth.tar, mapping_00229-model.pth.tar | MappingNet for motion coefficient projection | checkpoints/ |
| SadTalker_V0.0.2_256.safetensors | Packaged model for 256px face rendering | checkpoints/ |
| SadTalker_V0.0.2_512.safetensors | Packaged model for 512px face rendering | checkpoints/ |
| GFPGAN weights | Face enhancement models | gfpgan/weights/ |

Sources: [README.md:166-171]()

## Use Cases

SadTalker is designed for a variety of applications:

1. **Content Creation**: Generate talking head videos for presentations, educational content, and entertainment
2. **Virtual Avatars**: Create speaking avatars from still images
3. **Speech Visualization**: Visualize speech or audio content with a human face
4. **Video Localization**: Adapt existing video content to speak in different languages
5. **Creative and Artistic Projects**: Create novel video content from historical photos or artwork

Sources: [README.md:32-36](), [README.md:247-255]()

## Limitations and Ethical Considerations

While SadTalker offers powerful capabilities, users should be aware of important ethical considerations:

- The system should not be used to create misleading or deceptive content
- Generated videos should be clearly labeled as synthetic when shared
- Users should respect copyright and portrait rights when selecting source images
- The technology should be used responsibly and in accordance with applicable laws

Sources: [README.md:280-290]()

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- req.txt
- requirements.txt
- requirements3d.txt
- scripts/download_models.sh
- scripts/test.sh

</details>



This page provides a comprehensive guide for installing SadTalker, including setting up the necessary environment, installing dependencies, and downloading required pre-trained models. For information on how to use SadTalker after installation, see [Usage](#3).

## System Requirements

Before installing SadTalker, ensure your system meets the following requirements:

- **Operating System**: Linux, Windows, or macOS
- **Python**: Version 3.8+
- **CUDA**: Version 10.2+ (for GPU acceleration)
- **GPU**: NVIDIA GPU with at least 4GB VRAM (8GB+ recommended for 512px resolution)
- **Storage**: At least 5GB of free disk space for pre-trained models

```mermaid
graph TD
    subgraph "Installation Requirements"
        OS["Operating Systems:
        - Linux
        - Windows
        - macOS"]
        PY["Python 3.8+"]
        CUDA["CUDA 10.2+"]
        GPU["NVIDIA GPU
        4GB+ VRAM"]
        STORAGE["5GB+ Storage"]
    end
    
    USER["User"] --> OS & PY & CUDA & GPU & STORAGE
```

Sources: [requirements.txt]()

## Installation Process

The complete installation process involves four main steps:

```mermaid
flowchart LR
    subgraph "Installation Process"
        direction TB
        CLONE["1. Clone Repository"]
        ENV["2. Setup Environment"]
        DEP["3. Install Dependencies"]
        MODELS["4. Download Models"]
    end
    
    CLONE --> ENV --> DEP --> MODELS --> READY["Ready to Use"]
```

### 1. Clone the Repository

First, clone the SadTalker repository from GitHub:

```bash
git clone https://github.com/OpenTalker/SadTalker.git
cd SadTalker
```

### 2. Environment Setup

You can set up a Python environment using either conda or venv:

#### Using Conda (Recommended)

```bash
conda create -n sadtalker python=3.8
conda activate sadtalker
```

#### Using venv

```bash
python -m venv sadtalker_env
# On Linux/Mac
source sadtalker_env/bin/activate
# On Windows
sadtalker_env\Scripts\activate
```

### 3. Install Dependencies

SadTalker requires several Python packages as dependencies. Install them using pip:

```bash
pip install -r requirements.txt
```

For 3D visualization features, install the additional dependencies:

```bash
pip install -r requirements3d.txt
```

#### Key Dependencies

SadTalker relies on several important packages:

| Category | Key Dependencies |
|----------|------------------|
| Computer Vision | face_alignment, kornia, scikit-image |
| Audio Processing | librosa, pydub, resampy |
| Video Processing | imageio, imageio-ffmpeg, av |
| Machine Learning | numpy, scipy, safetensors |
| Face Enhancement | basicsr, facexlib, gfpgan |
| Web Interface | gradio |

Sources: [requirements.txt](), [requirements3d.txt]()

### 4. Download Pre-trained Models

SadTalker requires several pre-trained models to operate. You can download them using the provided script:

```bash
bash scripts/download_models.sh
```

```mermaid
graph TD
    subgraph "Model Download Process"
        script["download_models.sh"]
        dir["Creates ./checkpoints directory"]
        
        subgraph "Core Models"
            mapping1["mapping_00109-model.pth.tar"]
            mapping2["mapping_00229-model.pth.tar"]
            st256["SadTalker_V0.0.2_256.safetensors"]
            st512["SadTalker_V0.0.2_512.safetensors"]
        end
        
        subgraph "Face Enhancement Models"
            dir2["Creates ./gfpgan/weights directory"]
            align["alignment_WFLW_4HG.pth"]
            detect["detection_Resnet50_Final.pth"]
            gfpgan["GFPGANv1.4.pth"]
            parse["parsing_parsenet.pth"]
        end
    end
    
    script --> dir
    script --> dir2
    dir --> mapping1 & mapping2 & st256 & st512
    dir2 --> align & detect & gfpgan & parse
```

Sources: [scripts/download_models.sh:1-32]()

#### Manual Model Download

If the automatic script fails, you can manually download the models from these URLs:

**Core Models** (place in `./checkpoints/`):
- [mapping_00109-model.pth.tar](https://github.com/OpenTalker/SadTalker/releases/download/v0.0.2-rc/mapping_00109-model.pth.tar)
- [mapping_00229-model.pth.tar](https://github.com/OpenTalker/SadTalker/releases/download/v0.0.2-rc/mapping_00229-model.pth.tar)
- [SadTalker_V0.0.2_256.safetensors](https://github.com/OpenTalker/SadTalker/releases/download/v0.0.2-rc/SadTalker_V0.0.2_256.safetensors)
- [SadTalker_V0.0.2_512.safetensors](https://github.com/OpenTalker/SadTalker/releases/download/v0.0.2-rc/SadTalker_V0.0.2_512.safetensors)

**Enhancement Models** (place in `./gfpgan/weights/`):
- [alignment_WFLW_4HG.pth](https://github.com/xinntao/facexlib/releases/download/v0.1.0/alignment_WFLW_4HG.pth)
- [detection_Resnet50_Final.pth](https://github.com/xinntao/facexlib/releases/download/v0.1.0/detection_Resnet50_Final.pth)
- [GFPGANv1.4.pth](https://github.com/TencentARC/GFPGAN/releases/download/v1.3.0/GFPGANv1.4.pth)
- [parsing_parsenet.pth](https://github.com/xinntao/facexlib/releases/download/v0.2.2/parsing_parsenet.pth)

Sources: [scripts/download_models.sh:16-31]()

## Installation Configuration and Dependencies

The following diagram shows the relationship between SadTalker's components and how they are installed:

```mermaid
graph TD
    subgraph "SadTalker Installation Structure"
        repo["GitHub Repository"]
        
        subgraph "Dependencies"
            direction LR
            reqTxt["requirements.txt"]
            req3dTxt["requirements3d.txt"]
            
            subgraph "Core Dependencies"
                face["face_alignment"]
                lib["librosa"]
                img["imageio"]
                sci["scipy, numpy"]
                kor["kornia"]
                gfp["gfpgan"]
            end
            
            subgraph "3D Dependencies"
                trim["trimesh"]
            end
        end
        
        subgraph "Pre-trained Models"
            direction LR
            downloadSh["download_models.sh"]
            
            subgraph "Model Files"
                map["Mapping Networks"]
                st["SadTalker Models"]
                enhance["Enhancement Models"]
            end
        end
    end
    
    repo --> reqTxt & req3dTxt & downloadSh
    reqTxt --> face & lib & img & sci & kor & gfp
    req3dTxt --> face & lib & img & sci & kor & gfp & trim
    downloadSh --> map & st & enhance
```

Sources: [requirements.txt](), [requirements3d.txt](), [scripts/download_models.sh]()

## Verifying the Installation

After completing the installation steps, you can verify that SadTalker is working correctly by running one of the test commands:

```bash
python inference.py --preprocess full --size 256 --enhancer gfpgan
```

This command will process a default example with:
- Full preprocessing mode
- 256px resolution
- GFPGAN face enhancement

If the command runs without errors and generates a video, your installation is successful.

Sources: [scripts/test.sh:17-21]()

## Docker Installation (Alternative)

For users who prefer Docker, a Dockerfile is provided in the repository. To build and run SadTalker in a Docker container:

```bash
# Build the Docker image
docker build -t sadtalker .

# Run the container
docker run --gpus all -it -v /path/to/your/data:/app/data sadtalker
```

## Troubleshooting

### Common Installation Issues

| Issue | Solution |
|-------|----------|
| `face_alignment` installation fails | Install cmake first: `pip install cmake` then retry |
| CUDA errors | Ensure compatible versions of PyTorch and CUDA |
| Memory errors | Try reducing batch size or video resolution |
| Model download failures | Download models manually using links provided |
| Missing Python packages | Check for conflicts in your environment and install missing packages individually |
| Unable to import `safetensors` | Install with `pip install safetensors` |

### Specific Version Requirements

If you're experiencing conflicts, try using these specific versions of key packages that are known to work well:

```bash
pip install numpy==1.23.4
pip install face_alignment==1.3.5
pip install kornia==0.6.8
pip install scipy==1.10.1
```

Sources: [requirements.txt:1-10](), [req.txt:1-22]()

## Next Steps

Once you have successfully installed SadTalker, you can proceed to:

1. [Using the command-line interface](#3.1)
2. [Running the Web UI](#3.2)
3. [Using the Stable Diffusion extension](#3.3)
4. [Experimenting with the Colab demo](#3.4)

For detailed usage instructions, see the [Usage](#3) page.

---

# Page: Usage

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

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/best_practice.md
- docs/example_crop.gif
- docs/example_crop_still.gif
- inference.py
- src/utils/paste_pic.py
- src/utils/videoio.py

</details>



This page documents the command line interface (CLI) for SadTalker, which allows users to generate talking face videos from a single image and audio file using a terminal or command prompt. For other usage methods, see [Web UI](#3.2), [Stable Diffusion WebUI Extension](#3.3), or [Colab Demo](#3.4).

## Overview

The SadTalker CLI provides access to all available parameters and options through the `inference.py` script. This command-line tool allows for detailed control over the video generation process, including preprocessing methods, animation style, enhancement options, and output configurations.

```mermaid
graph TD
    subgraph "Command Line Interface Flow"
        Input["User Inputs:
        - Source Image
        - Audio File
        - Parameters"]
        CLI["inference.py"]
        Process["Processing Pipeline"]
        Output["Generated Video"]
        
        Input --> CLI
        CLI --> Process
        Process --> Output
    end
```

Sources: [inference.py:1-145]()

## Basic Usage

The simplest way to use SadTalker via the command line is:

```bash
python inference.py --source_image <path_to_image> --driven_audio <path_to_audio>
```

This will use default settings for all other parameters. The generated video will be saved in the `./results` directory with a timestamp-based filename.

### Example with Default Parameters

```bash
python inference.py --source_image ./examples/source_image/full_body_1.png --driven_audio ./examples/driven_audio/bus_chinese.wav
```

Sources: [inference.py:97-144]()

## Command Line Parameters

SadTalker's CLI offers numerous parameters to customize the generation process. The parameters can be grouped into several categories:

```mermaid
graph LR
    CLI["inference.py CLI"]
    
    Input["Input Parameters"]
    Process["Processing Options"]
    Animation["Animation Control"]
    Enhancement["Enhancement Options"]
    Output["Output Options"]
    Misc["Miscellaneous"]
    
    CLI --- Input
    CLI --- Process
    CLI --- Animation
    CLI --- Enhancement
    CLI --- Output
    CLI --- Misc
    
    Input --- I1["--source_image"]
    Input --- I2["--driven_audio"]
    Input --- I3["--ref_eyeblink"]
    Input --- I4["--ref_pose"]
    
    Process --- P1["--preprocess"]
    Process --- P2["--batch_size"]
    Process --- P3["--size"]
    
    Animation --- A1["--pose_style"]
    Animation --- A2["--expression_scale"]
    Animation --- A3["--still"]
    Animation --- A4["--input_yaw/pitch/roll"]
    
    Enhancement --- E1["--enhancer"]
    Enhancement --- E2["--background_enhancer"]
    
    Output --- O1["--result_dir"]
    Output --- O2["--verbose"]
    
    Misc --- M1["--face3dvis"]
    Misc --- M2["--cpu"]
```

Sources: [inference.py:99-120](), [docs/best_practice.md:5-19]()

### Input Parameters

| Parameter | Description | Default | Example |
|-----------|-------------|---------|---------|
| `--source_image` | Path to the source image/video | `./examples/source_image/full_body_1.png` | `--source_image portrait.jpg` |
| `--driven_audio` | Path to the audio file | `./examples/driven_audio/bus_chinese.wav` | `--driven_audio speech.wav` |
| `--ref_eyeblink` | Path to a reference video for eye blinking (optional) | `None` | `--ref_eyeblink reference.mp4` |
| `--ref_pose` | Path to a reference video for head pose (optional) | `None` | `--ref_pose reference.mp4` |

Sources: [inference.py:100-103](), [docs/best_practice.md:74-79]()

### Processing Options

| Parameter | Description | Default | Options |
|-----------|-------------|---------|---------|
| `--preprocess` | How to preprocess the input image | `crop` | `crop`, `resize`, `full`, `extcrop`, `extfull` |
| `--batch_size` | Batch size for face rendering | `2` | Any positive integer |
| `--size` | Image size for face rendering | `256` | `256` or `512` |
| `--checkpoint_dir` | Path to model checkpoints | `./checkpoints` | Any valid directory path |

Sources: [inference.py:104-108](), [inference.py:118](), [docs/best_practice.md:21-49]()

### Animation Control Parameters

| Parameter | Description | Default | Example |
|-----------|-------------|---------|---------|
| `--pose_style` | Preset pose style | `0` | Integer from 0 to 45 |
| `--expression_scale` | Control the strength of facial expressions | `1.0` | Any positive float (e.g., `1.5` for stronger expressions) |
| `--still` | Reduce head movement | `False` | Flag with no value |
| `--input_yaw` | Specify yaw angles for head pose | `None` | `--input_yaw -20 30 10` |
| `--input_pitch` | Specify pitch angles for head pose | `None` | `--input_pitch -10 10` |
| `--input_roll` | Specify roll angles for head pose | `None` | `--input_roll 0 5` |

Sources: [inference.py:106-112](), [docs/best_practice.md:82-95]()

### Enhancement Options

| Parameter | Description | Default | Options |
|-----------|-------------|---------|---------|
| `--enhancer` | Face enhancement method | `None` | `gfpgan`, `RestoreFormer` |
| `--background_enhancer` | Background enhancement method | `None` | `realesrgan` |

Sources: [inference.py:113-114](), [docs/best_practice.md:51-59]()

### Output Options

| Parameter | Description | Default |
|-----------|-------------|---------|
| `--result_dir` | Directory to save results | `./results` |
| `--verbose` | Save intermediate outputs | `False` |

Sources: [inference.py:105](), [inference.py:119]()

### Miscellaneous Options

| Parameter | Description | Default |
|-----------|-------------|---------|
| `--face3dvis` | Generate 3D face visualization | `False` |
| `--cpu` | Use CPU instead of GPU | `False` |
| `--old_version` | Use older PTH models instead of safetensor | `False` |

Sources: [inference.py:115-120](), [docs/best_practice.md:61-67]()

## Processing Pipeline

When running `inference.py`, the CLI executes the following steps:

```mermaid
flowchart TD
    subgraph "SadTalker CLI Pipeline"
        start["Parse Command Line Arguments"]
        init["Initialize Models"]
        preprocess["Preprocess Image:
        CropAndExtract"]
        ref["Process Reference Videos
        (if provided)"]
        audio["Audio to Coefficients:
        Audio2Coeff"]
        face3d["Generate 3D Face Visualization
        (if --face3dvis)"]
        coeff2vid["Coefficients to Video:
        AnimateFromCoeff"]
        save["Save Final Video"]
        
        start --> init
        init --> preprocess
        preprocess --> |"first_coeff_path,
        crop_pic_path,
        crop_info"| ref
        ref --> audio
        audio --> |"coeff_path"| face3d
        face3d -.-> coeff2vid
        audio --> |"coeff_path"| coeff2vid
        coeff2vid --> |"paste_pic"| save
    end
```

Sources: [inference.py:15-95]()

## Preprocessing Options Explained

The `--preprocess` parameter controls how SadTalker handles the input image:

```mermaid
flowchart TD
    subgraph "Preprocessing Modes"
        img["Input Image"]
        
        crop["crop: Process only detected face region
        Good for any image type"]
        
        resize["resize: Resize entire image
        Good for portrait/ID photos
        Bad for full body images"]
        
        full["full: Process face and paste back
        Best with --still flag
        Good for preserving background"]
        
        ext["extcrop/extfull: Extended versions
        with larger face region"]
        
        img --> crop
        img --> resize
        img --> full
        img --> ext
    end
```

Sources: [docs/best_practice.md:21-49](), [src/utils/paste_pic.py:8-69]()

### Crop Mode
In this mode, only the detected face region is processed and animated. This is the default and works well for most images.

### Resize Mode
Resizes the entire image for processing. Works well for portrait/ID photos but produces poor results for full-body images.

### Full Mode
Processes the face region and pastes it back onto the original image. Best used with the `--still` flag to maintain the original head pose.

### Extended Modes
`extcrop` and `extfull` are variants that use a larger face region for processing.

Sources: [docs/best_practice.md:21-49](), [src/utils/paste_pic.py:51-54]()

## Animation Control Details

### Pose Style
The `--pose_style` parameter (0-45) selects from predefined head pose animations.

### Expression Scale
The `--expression_scale` parameter controls the intensity of facial expressions:
- Values > 1.0: Stronger expressions
- Values < 1.0: Subtler expressions

### Still Mode
The `--still` flag maintains the original head pose from the input image, reducing head movement.

### Free-view Control
The `--input_yaw`, `--input_pitch`, and `--input_roll` parameters allow precise control over head rotation:

```bash
# Example: Head turns from -20° to 30° then to 10° (yaw)
python inference.py --driven_audio speech.wav --source_image portrait.jpg --input_yaw -20 30 10
```

Sources: [inference.py:106-112](), [docs/best_practice.md:82-95]()

## Enhancement Options

SadTalker integrates two types of enhancers:

1. **Face Enhancers** (`--enhancer`):
   - `gfpgan`: Improves face quality and details
   - `RestoreFormer`: Alternative face enhancement model

2. **Background Enhancers** (`--background_enhancer`):
   - `realesrgan`: Enhances the entire video including background

These require installing additional packages:
```bash
pip install gfpgan
pip install realesrgan
```

Sources: [inference.py:113-114](), [docs/best_practice.md:51-59](), [src/utils/videoio.py:20-41]()

## Advanced Examples

### Basic Animation with Default Settings
```bash
python inference.py --source_image ./examples/source_image/full_body_1.png --driven_audio ./examples/driven_audio/bus_chinese.wav
```

### Enhanced Full-body Animation
```bash
python inference.py --source_image ./examples/source_image/full_body_1.png --driven_audio ./examples/driven_audio/bus_chinese.wav --preprocess full --still --enhancer gfpgan --background_enhancer realesrgan
```

### Animation with Reference Videos
```bash
python inference.py --source_image ./examples/source_image/full_body_1.png --driven_audio ./examples/driven_audio/bus_chinese.wav --ref_eyeblink ./examples/reference/eye_reference.mp4 --ref_pose ./examples/reference/pose_reference.mp4
```

### Free-view Animation
```bash
python inference.py --source_image ./examples/source_image/full_body_1.png --driven_audio ./examples/driven_audio/bus_chinese.wav --input_yaw -20 20 0 --input_pitch 10 -10 --expression_scale 1.5
```

### 3D Face Visualization
```bash
python inference.py --source_image ./examples/source_image/full_body_1.png --driven_audio ./examples/driven_audio/bus_chinese.wav --face3dvis
```

Sources: [inference.py:77-80](), [docs/best_practice.md:61-67]()

## Troubleshooting

If you encounter issues with the CLI:

1. **No Face Detected**: The message "Can't get the coeffs of the input" indicates that no face was detected in the source image. Try a different image or adjust the image quality.

2. **GPU/CUDA Issues**: Use the `--cpu` flag if you encounter GPU-related errors.

3. **Model Loading Errors**: Ensure all required models are downloaded. Run the model download script (`download_models.sh`) if necessary.

4. **Best Results**:
   - For full-body images, use `--preprocess full --still`
   - For portrait photos, `--preprocess crop` or `--preprocess resize` works best
   - Add `--enhancer gfpgan` for higher quality faces

Sources: [inference.py:48-50](), [inference.py:139-142]()

## Under the Hood

The CLI in `inference.py` orchestrates several key components of SadTalker:

1. `CropAndExtract`: Preprocesses the input image to extract facial features
2. `Audio2Coeff`: Converts audio to motion coefficients
3. `AnimateFromCoeff`: Generates animation from the motion coefficients
4. `paste_pic`: Pastes the animated face back onto the original image

The final video is created by combining the generated animation with the input audio using FFmpeg.

Sources: [inference.py:8-10](), [src/utils/videoio.py:20-41]()

---

# Page: Web UI

# Web UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/gradio_demo.py
- src/utils/text2speech.py

</details>



This page documents the Gradio-based web interface for SadTalker, which provides a user-friendly way to interact with the SadTalker system without requiring command-line knowledge. For information about using SadTalker through the command line, see [Command Line Interface](#3.1). For the Stable Diffusion extension, see [Stable Diffusion WebUI Extension](#3.3).

## Overview

The SadTalker Web UI is built using Gradio, a Python library for creating customizable web interfaces for machine learning models. It provides a simple way to upload source images, input audio (or text for text-to-speech conversion), adjust generation parameters, and view the resulting talking head videos without writing any code.

```mermaid
graph TD
    User["User"] --> WebUI["SadTalker Web UI"]
    WebUI --> |"Source Image"| Preprocess["Face Preprocessing"]
    WebUI --> |"Audio File"| AudioProcess["Audio Processing"]
    WebUI --> |"Text Input"| TTS["Text-to-Speech"]
    TTS --> |"Generated Audio"| AudioProcess
    Preprocess --> |"3DMM Coefficients"| Generate["Animation Generation"]
    AudioProcess --> |"Motion Coefficients"| Generate
    Generate --> |"Raw Video"| Postprocess["Post-processing"]
    Postprocess --> |"Final Video"| WebUI
    WebUI --> |"Display Result"| User
```

Sources: [src/gradio_demo.py:19-153](), [src/utils/text2speech.py:6-20]()

## Getting Started

### Prerequisites
- Complete the SadTalker installation as described in the [Installation](#2) section
- Download all required model checkpoints

### Launching the Web UI

The Web UI can be launched using the provided launcher script or by directly running the app file. When launched, the interface will be accessible through a local web address (typically http://127.0.0.1:7860).

## Interface Components

The SadTalker Web UI consists of several key components that correspond to the SadTalker pipeline:

```mermaid
graph TD
    subgraph "SadTalker Web UI"
        InputSection["Input Section"]
        ParameterSection["Parameter Section"]
        OutputSection["Output Section"]
        
        subgraph "Input Section"
            SourceImage["Source Image Upload"]
            AudioInput["Audio Input Options"]
            subgraph "Audio Input Options"
                AudioUpload["Audio File Upload"]
                TextInput["Text-to-Speech Input"]
                RefVideo["Reference Video Upload"]
            end
        end
        
        subgraph "Parameter Section"
            PreprocessOption["Preprocess Options"]
            EnhancerOption["Enhancer Toggle"]
            PoseStyle["Pose Style Control"]
            ExpScale["Expression Scale"]
            StillMode["Still Mode Toggle"]
            SizeOption["Size Selection (256/512)"]
            BlinkOption["Blink Option"]
        end
        
        subgraph "Output Section"
            ProgressBar["Progress Indicator"]
            ResultVideo["Result Video Display"]
            DownloadButton["Download Button"]
        end
    end
    
    InputSection --> SadTalkerBackend["SadTalker Backend"]
    ParameterSection --> SadTalkerBackend
    SadTalkerBackend --> OutputSection
```

Sources: [src/gradio_demo.py:36-44]()

## Key Features and Parameters

The Web UI exposes the following parameters and features from the SadTalker system:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| Preprocess | Method for face preprocessing (full, crop, or extcrop) | crop |
| Still Mode | Reduces head motion when enabled | False |
| Use Enhancer | Applies face enhancement to improve quality | False |
| Size | Resolution of the generated video (256 or 512) | 256 |
| Pose Style | Controls head movement style (0-45) | 0 |
| Expression Scale | Intensity of facial expressions (0.0-2.0) | 1.0 |
| Use Reference Video | Uses motion from another video | False |
| Use Blink | Enables eye blinking | True |

Sources: [src/gradio_demo.py:36-44](), [src/gradio_demo.py:94-141]()

## Processing Flow

When you use the Web UI, the following processing flow takes place behind the scenes:

```mermaid
sequenceDiagram
    participant User
    participant WebUI as "Gradio Web UI"
    participant SadTalker as "SadTalker Class"
    participant Preprocess as "CropAndExtract"
    participant Audio2Coeff as "Audio2Coeff"
    participant Animate as "AnimateFromCoeff"
    
    User->>WebUI: Upload image
    User->>WebUI: Provide audio (file or text)
    User->>WebUI: Set parameters
    User->>WebUI: Click "Generate"
    WebUI->>SadTalker: Call test() method with parameters
    
    SadTalker->>Preprocess: Initialize and process image
    Preprocess-->>SadTalker: Return coefficients and cropped image
    
    alt Text input provided
        SadTalker->>TTSTalker: Convert text to speech
        TTSTalker-->>SadTalker: Return audio file
    end
    
    SadTalker->>Audio2Coeff: Process audio to coefficients
    Audio2Coeff-->>SadTalker: Return motion coefficients
    
    SadTalker->>Animate: Generate animation from coefficients
    Animate-->>SadTalker: Return video path
    
    SadTalker-->>WebUI: Return generated video path
    WebUI-->>User: Display generated video
```

Sources: [src/gradio_demo.py:36-153](), [src/utils/text2speech.py:6-20]()

## Code Implementation Details

The Web UI is implemented through the integration of Gradio with the SadTalker class. The primary components of the implementation include:

### SadTalker Class

The `SadTalker` class in [src/gradio_demo.py:19-153]() is the core class that processes inputs and generates the talking head video. It:

1. Initializes with checkpoint and configuration paths
2. Provides a `test()` method that takes all inputs and parameters to generate the video
3. Handles the entire pipeline from preprocessing to animation generation

### Processing Steps

The key processing steps in the `test()` method include:

1. Setting up paths and creating temporary directories
2. Processing the source image to extract 3DMM coefficients and crop the face
3. Processing the audio (or reference video) to generate motion coefficients
4. Rendering the final animation by combining the coefficients with the cropped image
5. Optional enhancement with GFPGAN if enabled

```mermaid
graph TD
    subgraph "SadTalker.test() Method"
        Init["Initialize paths & models"]
        CreateDirs["Create temp directories"]
        ProcessImage["Process source image"]
        ProcessAudio["Process audio input"]
        GenerateCoeffs["Generate motion coefficients"]
        RenderAnimation["Render animation"]
        EnhanceOption["Apply enhancement (optional)"]
        Cleanup["Cleanup and return result"]
    end
    
    Init --> CreateDirs
    CreateDirs --> ProcessImage
    ProcessImage --> |"first_coeff_path, crop_pic_path"| ProcessAudio
    
    subgraph "Audio Processing"
        AudioFile["Handle audio file"]
        TTS["Handle text-to-speech"]
        RefVideo["Handle reference video"]
    end
    
    ProcessAudio --> AudioFile
    ProcessAudio --> TTS
    ProcessAudio --> RefVideo
    
    AudioFile --> GenerateCoeffs
    TTS --> GenerateCoeffs
    RefVideo --> GenerateCoeffs
    
    GenerateCoeffs --> RenderAnimation
    RenderAnimation --> EnhanceOption
    EnhanceOption --> Cleanup
```

Sources: [src/gradio_demo.py:36-153]()

### Text-to-Speech Integration

The Web UI also integrates text-to-speech capabilities through the `TTSTalker` class in [src/utils/text2speech.py:6-20](). This allows users to:

1. Input text directly instead of uploading an audio file
2. Generate speech audio from the text using the TTS library
3. Use the generated audio file as input to the SadTalker pipeline

## Using the Web UI

### Step 1: Upload a Source Image
Upload a portrait image containing a clearly visible face. The image will be processed to extract facial features.

### Step 2: Provide Audio Input
You have several options:
- Upload an audio file (WAV or MP3)
- Enter text in the text-to-speech input box
- Upload a reference video to extract motion from

### Step 3: Adjust Parameters
Customize the generation by adjusting parameters:
- Set the expression scale to control how expressive the face will be
- Adjust pose style to change head movement patterns
- Toggle enhancer for higher quality (but slower processing)
- Set resolution (higher resolution requires more GPU memory)

### Step 4: Generate
Click the "Generate" button to start the process. Progress will be displayed, and the resulting video will appear in the output section when complete.

### Step 5: Download Results
Once the video is generated, you can download it using the provided download button.

## Best Practices and Tips

1. **Image Quality**: For best results, use a high-quality portrait image with a clearly visible face.
2. **Audio Length**: Be aware that longer audio files will result in longer processing times.
3. **GPU Memory**: If you encounter out-of-memory errors, try:
   - Reducing the resolution from 512 to 256
   - Disabling the enhancer
   - Processing shorter audio clips
4. **Expression Control**: If facial expressions are too exaggerated, reduce the expression scale.
5. **Still Mode**: Enable still mode if you want less head movement in the result.

Sources: [src/gradio_demo.py:36-153]()

---

# Page: Stable Diffusion WebUI Extension

# Stable Diffusion WebUI Extension

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- scripts/extension.py

</details>



This document describes the Stable Diffusion WebUI extension for SadTalker, which allows users to create talking face animations directly within the Stable Diffusion environment. This integration enables seamless animation of portrait images (including those generated by Stable Diffusion) using audio input.

For information about the standalone SadTalker application, see [Web UI](#3.2). For command-line usage, see [Command Line Interface](#3.1).

## Overview

The SadTalker extension integrates the SadTalker animation system into the popular Stable Diffusion WebUI framework, allowing users to:

1. Use images created in Stable Diffusion as source images for SadTalker
2. Access SadTalker functionality through a dedicated tab within the familiar WebUI interface
3. Configure SadTalker parameters and save locations through WebUI settings

```mermaid
flowchart TD
    subgraph "Stable Diffusion WebUI"
        txt2img["txt2img Generation"]
        img2img["img2img Generation"]
        sd_output["SD Output Images"]
    end
    
    subgraph "SadTalker Extension"
        st_tab["SadTalker Tab"]
        img_fetch["Image Fetching"]
        sad_process["SadTalker Processing"]
        sad_output["Animation Output"]
    end
    
    audio["Audio Input"]
    
    txt2img --> sd_output
    img2img --> sd_output
    sd_output --> img_fetch
    img_fetch --> sad_process
    audio --> sad_process
    sad_process --> sad_output
```

*Diagram: SadTalker Extension Integration Flow*

Sources: [scripts/extension.py:65-79]()

## Installation and Setup

The extension is automatically installed when you install the SadTalker extension for Stable Diffusion WebUI. The extension handles dependency management and checkpoint detection automatically.

### Dependencies

The extension checks for and installs the following dependencies when initialized:

| Package | Version |
|---------|---------|
| face-alignment | 1.3.5 |
| imageio | 2.19.3 |
| imageio-ffmpeg | 0.4.7 |
| librosa | 0.8.0 |
| pydub | 0.25.1 |
| scipy | 1.8.1 |
| tqdm | latest |
| yacs | 0.1.8 |
| pyyaml | latest |
| av | latest |
| gfpgan | latest |

Sources: [scripts/extension.py:106-134]()

### Checkpoint Detection

The extension uses a multi-level approach to locate the required model checkpoints:

```mermaid
flowchart TD
    start["Extension Initialization"]
    envCheck{"Check SADTALKER_CHECKPOINTS\nenvironment variable"}
    getDefault["get_default_checkpoint_path()"]
    checkST1{"Check models/SadTalker\nfor safetensor files"}
    checkST2{"Check extensions/SadTalker/checkpoints\nfor safetensor files"}
    checkLegacy1{"Check models/SadTalker\nfor legacy files"}
    checkLegacy2{"Check extensions/SadTalker/checkpoints\nfor legacy files"}
    useEnv["Use environment path"]
    usePath1["Use models/SadTalker path"]
    usePath2["Use extensions path"]
    usePath3["Use models/SadTalker\n(legacy) path"]
    usePath4["Use extensions\n(legacy) path"]
    promptUser["Prompt user to set path"]
    
    start --> envCheck
    envCheck -- "Set" --> useEnv
    envCheck -- "Not Set" --> getDefault
    getDefault --> checkST1
    checkST1 -- "Files Found" --> usePath1
    checkST1 -- "Not Found" --> checkST2
    checkST2 -- "Files Found" --> usePath2
    checkST2 -- "Not Found" --> checkLegacy1
    checkLegacy1 -- "Files Found" --> usePath3
    checkLegacy1 -- "Not Found" --> checkLegacy2
    checkLegacy2 -- "Files Found" --> usePath4
    checkLegacy2 -- "Not Found" --> promptUser
```

*Diagram: Checkpoint Detection Process*

Sources: [scripts/extension.py:33-102](), [scripts/extension.py:136-160]()

The extension looks for the following required checkpoint files:

| Safetensors Format | Legacy Format |
|--------------------|---------------|
| SadTalker_V0.0.2_256.safetensors | auido2exp_00300-model.pth |
| SadTalker_V0.0.2_512.safetensors | auido2pose_00140-model.pth |
| mapping_00109-model.pth.tar | epoch_20.pth |
| mapping_00229-model.pth.tar | facevid2vid_00189-model.pth.tar |
|                    | wav2lip.pth |
|                    | shape_predictor_68_face_landmarks.dat |

Sources: [scripts/extension.py:14-31](), [scripts/extension.py:33-54]()

## Configuration

The extension adds the following configuration options to the Stable Diffusion WebUI settings:

| Setting | Description | Default Value |
|---------|-------------|---------------|
| Result Directory | Path to save generated videos | `[SD WebUI path]/outputs/SadTalker/` |

These settings are added in the WebUI settings panel under the "SadTalker" section.

Sources: [scripts/extension.py:183-186]()

## Usage

### Accessing the Extension

After installation, the extension adds a new tab labeled "SadTalker" to the Stable Diffusion WebUI interface. This tab provides access to all SadTalker functionality.

```mermaid
graph TD
    subgraph "Stable Diffusion WebUI"
        txt["txt2img Tab"]
        img["img2img Tab"]
        ext["Extensions Tab"]
        sad["SadTalker Tab"]
    end
    
    subgraph "Extension Integration"
        callback["script_callbacks.on_ui_tabs()"]
        ui_func["on_ui_tabs()"]
        app["app_sadtalker.py"]
        demo["sadtalker_demo()"]
    end
    
    callback --> ui_func
    ui_func --> app
    app --> demo
    demo --> sad
```

*Diagram: Extension Tab Registration*

Sources: [scripts/extension.py:162-181]()

### Using SD-Generated Images

The extension provides convenient functions to use images generated by Stable Diffusion:

1. **Latest txt2img Image**: Automatically retrieves the most recent image created in the txt2img tab
2. **Latest img2img Image**: Automatically retrieves the most recent image created in the img2img tab

```mermaid
graph LR
    subgraph "Stable Diffusion Output"
        txt_dir["outputs/txt2img-images/"]
        img_dir["outputs/img2img-images/"]
    end
    
    subgraph "Image Fetching Functions"
        get_txt["get_img_from_txt2img()"]
        get_img["get_img_from_img2img()"]
    end
    
    subgraph "SadTalker Process"
        sad["sadtalker_demo()"]
        result["Generated Video"]
    end
    
    txt_dir -- "sort by modified time" --> get_txt
    img_dir -- "sort by modified time" --> get_img
    get_txt --> sad
    get_img --> sad
    sad --> result
```

*Diagram: SD Image Fetching Process*

Sources: [scripts/extension.py:65-79]()

The image fetching functions work by:
1. Locating the appropriate output directory for txt2img or img2img
2. Finding all PNG files in that directory
3. Sorting them by modification time
4. Returning the path to the most recently modified image

## Technical Implementation

### Extension Integration

The extension integrates with Stable Diffusion WebUI through two main callback mechanisms:

1. `script_callbacks.on_ui_tabs(on_ui_tabs)` - Registers the SadTalker tab in the WebUI
2. `script_callbacks.on_ui_settings(on_ui_settings)` - Adds SadTalker configuration options to the settings panel

Sources: [scripts/extension.py:162-188]()

### Code Structure

```mermaid
classDiagram
    class ExtensionModule {
        +on_ui_tabs()
        +on_ui_settings()
        +install()
        +get_default_checkpoint_path()
        +check_all_files()
        +check_all_files_safetensor()
        +download_model()
        +get_img_from_txt2img()
        +get_img_from_img2img()
    }
    
    class ScriptCallbacks {
        +on_ui_tabs()
        +on_ui_settings()
    }
    
    class AppSadtalker {
        +sadtalker_demo()
    }
    
    ScriptCallbacks --> ExtensionModule : registers callbacks
    ExtensionModule --> AppSadtalker : imports and initializes
```

*Diagram: Extension Code Structure*

Sources: [scripts/extension.py:1-190]()

### Environment Configuration

The extension respects environment variables for custom configurations:

| Environment Variable | Purpose |
|----------------------|---------|
| SADTALKER_CHECKPOINTS | Custom path to SadTalker model checkpoints |

If this variable is not set, the extension searches in default locations and may prompt users to set the path manually.

Sources: [scripts/extension.py:136-160]()

## Troubleshooting

### Missing Model Checkpoints

If the extension cannot find the required model files, it will display a message instructing you to manually set the `SADTALKER_CHECKPOINTS` environment variable in either:
- `webui_user.bat` (Windows)
- `webui_user.sh` (Linux)

This should point to a directory containing all the required model files.

Sources: [scripts/extension.py:143-149]()

### Package Installation Issues

If there are issues with dependencies, you can manually install the required packages listed in the Dependencies section above. The extension uses the WebUI's built-in package manager to handle dependencies.

Sources: [scripts/extension.py:106-134]()

## Related Pages

- For the standalone web interface, see [Web UI](#3.2)
- For command-line usage, see [Command Line Interface](#3.1)
- For information on the animation process, see [Animation Generation](#4.3)

---

# Page: Colab Demo

# Colab Demo

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- quick_demo.ipynb

</details>



This document provides a comprehensive guide to using SadTalker through Google Colab. The Colab demo offers a quick way to experiment with SadTalker without installing the system locally on your machine. It's particularly useful for users who want to try out the system's capabilities before committing to a full local installation. For information about other usage methods, see [Command Line Interface](#3.1), [Web UI](#3.2), or [Stable Diffusion WebUI Extension](#3.3).

## Overview

The SadTalker Colab demo is a Jupyter notebook that runs in Google's cloud environment with GPU acceleration. It guides you through the process of setting up the SadTalker environment, downloading the necessary models, and generating a talking face video from a sample image and audio file.

```mermaid
flowchart TD
    subgraph "SadTalker Colab Demo Workflow"
        A["Environment Setup"] --> B["Model Download"]
        B --> C["Source Image Selection"]
        C --> D["Animation Generation"]
        D --> E["Result Visualization"]
    end
```

Sources: [quick_demo.ipynb:43-87](), [quick_demo.ipynb:100-110](), [quick_demo.ipynb:113-139](), [quick_demo.ipynb:152-165](), [quick_demo.ipynb:168-195]()

## Setting Up the Environment

The Colab notebook automatically handles the setup process, which includes:

1. Verifying GPU availability
2. Setting up Python 3.8 (required for SadTalker)
3. Cloning the SadTalker repository
4. Installing PyTorch and other dependencies
5. Setting up FFmpeg for video processing

```mermaid
flowchart LR
    subgraph "Environment Setup Process"
        A["Check GPU\navailability"] --> B["Configure\nPython 3.8"]
        B --> C["Clone SadTalker\nRepository"]
        C --> D["Install PyTorch\n& Dependencies"]
        D --> E["Setup FFmpeg"]
    end
```

Sources: [quick_demo.ipynb:43-87]()

The notebook runs a series of commands to check GPU availability and set up the correct Python version:

```
nvidia-smi --query-gpu=name,memory.total,memory.free --format=csv,noheader
```

It then configures Python 3.8 (which is required for SadTalker's dependencies) and installs the necessary packages:

```
python3.8 -m pip install torch==1.12.1+cu113 torchvision==0.13.1+cu113 torchaudio==0.12.1 --extra-index-url https://download.pytorch.org/whl/cu113
python3.8 -m pip install -r requirements.txt
```

Sources: [quick_demo.ipynb:50-52](), [quick_demo.ipynb:63-86]()

## Downloading Pre-trained Models

After setting up the environment, the notebook downloads the pre-trained models required by SadTalker. This is done using the `download_models.sh` script provided in the repository.

```mermaid
flowchart TD
    subgraph "Model Download Process"
        A["Clean existing\ncheckpoints"] --> B["Run download_models.sh"]
        B --> C1["Face Detection\nModels"]
        B --> C2["Audio-to-Motion\nModels"]
        B --> C3["Animation\nModels"]
        B --> C4["Enhancement\nModels"]
    end
```

Sources: [quick_demo.ipynb:100-110]()

The download process is initiated with:

```
bash scripts/download_models.sh
```

This script downloads all the necessary model files to the `checkpoints` directory, including face detection models, audio-to-motion conversion models, and face enhancement models.

Sources: [quick_demo.ipynb:107-109]()

## Running the Demo

### Selecting a Source Image

The Colab demo provides a dropdown interface to select from sample images included in the repository:

```mermaid
flowchart LR
    subgraph "Source Image Selection"
        A["Dropdown Widget\nDisplay"] --> B["Load Sample Images\nfrom examples/source_image"]
        B --> C["Preview Selected\nImage"]
        C --> D["Store Image Path\nfor Processing"]
    end
```

Sources: [quick_demo.ipynb:113-139]()

The notebook uses the `ipywidgets` library to create an interactive dropdown menu showing available sample images in the `examples/source_image` directory. When a user selects an image, it's displayed for preview and its path is stored for use in the animation step.

### Generating the Animation

The animation is generated using the SadTalker inference script, which takes the selected source image and a predefined audio file as inputs:

```mermaid
flowchart TD
    subgraph "Animation Generation Process"
        A["Select Source Image"] --> C
        B["Select Audio File"] --> C
        C["Run inference.py"] --> D["Process with Parameters:\n--still\n--preprocess full\n--enhancer gfpgan"]
        D --> E["Save Result to\nresults Directory"]
    end
```

Sources: [quick_demo.ipynb:152-165]()

The notebook runs the `inference.py` script with the following parameters:

```
python3.8 inference.py --driven_audio ./examples/driven_audio/RD_Radio31_000.wav \
           --source_image {img} \
           --result_dir ./results --still --preprocess full --enhancer gfpgan
```

Key parameters include:
- `--driven_audio`: The audio file used to drive the facial animation
- `--source_image`: The selected portrait image
- `--still`: Flag to maintain a still head pose
- `--preprocess full`: Use the full preprocessing pipeline
- `--enhancer gfpgan`: Apply GFPGAN face enhancement

Sources: [quick_demo.ipynb:160-164]()

### Visualizing Results

After generation, the notebook displays the resulting video:

```mermaid
flowchart LR
    subgraph "Result Visualization"
        A["Locate Generated Video\nin results Directory"] --> B["Convert Video\nto Base64 Format"]
        B --> C["Display Video\nin Notebook"]
    end
```

Sources: [quick_demo.ipynb:168-195]()

The notebook finds the most recently generated MP4 file in the results directory, encodes it as a base64 data URL, and displays it using HTML. This allows for in-notebook playback of the generated animation.

## Integration with Core SadTalker Pipeline

The Colab demo provides access to the full SadTalker pipeline through a simplified interface:

```mermaid
flowchart TD
    subgraph "SadTalker Colab Demo Integration"
        UI["Colab Notebook\nInteractive Interface"]
        
        subgraph "Core SadTalker Pipeline"
            Preprocess["Face Preprocessing\nCropAndExtract"]
            Audio2Coeff["Audio to Coefficients\nAudio2Coeff"]
            Animation["Face Animation\nAnimateFromCoeff"]
            PostProcess["Post-processing\nGFPGAN Enhancement"]
        end
        
        UI --> Preprocess
        UI --> Audio2Coeff
        Preprocess --> Animation
        Audio2Coeff --> Animation
        Animation --> PostProcess
        PostProcess --> Result["Generated Video"]
    end
```

Sources: [quick_demo.ipynb:152-165]()

## Limitations and Considerations

When using the Colab demo, be aware of:

1. **Runtime Limitations**: Google Colab sessions have time limits and will disconnect after periods of inactivity
2. **Resource Constraints**: The available GPU memory may limit the size and quality of generated videos
3. **Model Download Time**: The initial setup requires downloading large model files, which may take time depending on your connection speed
4. **Default Parameters**: The demo uses predefined parameters that work well for most cases but may not be optimal for all inputs

## Customization Options

While the basic demo uses predefined sample images and audio files, you can customize it by:

1. Uploading your own images to the Colab environment
2. Uploading your own audio files
3. Modifying the inference parameters to adjust the animation style

Example of customizing the inference command:

```
python3.8 inference.py --driven_audio /path/to/your/audio.wav \
           --source_image /path/to/your/image.jpg \
           --result_dir ./results --still --preprocess full --enhancer gfpgan
```

Sources: [quick_demo.ipynb:160-164]()

## Summary

The SadTalker Colab demo provides a convenient way to try out the SadTalker system without local installation. It offers a simplified interface while still utilizing the full capabilities of the underlying technology. The notebook handles environment setup, model downloading, and provides an interactive interface for selecting inputs and visualizing results.

This approach is particularly useful for:
- First-time users wanting to evaluate SadTalker's capabilities
- Users without suitable local hardware (GPU)
- Quick demonstrations and experiments
- Educational purposes

For more advanced usage or production deployment, consider the [Command Line Interface](#3.1) or [Web UI](#3.2) options.

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- inference.py
- src/utils/paste_pic.py
- src/utils/videoio.py

</details>



This document provides a technical overview of the SadTalker system architecture, describing its core components, data flow, and processing pipeline. It explains how SadTalker transforms a single portrait image and audio input into a synchronized talking head video through a series of specialized neural models and image processing techniques. For information about usage instructions, see [Usage](#3).

## 1. High-Level Architecture

SadTalker's architecture follows a pipeline design where data flows through a sequence of distinct processing stages, each handling a specific transformation of the input data. The system comprises four main components that form the core processing pipeline.

```mermaid
graph TD
    subgraph "Core Processing Pipeline"
        A["Preprocessing (CropAndExtract)"] --> B["Audio to Coefficients (Audio2Coeff)"]
        B --> C["Face Animation (AnimateFromCoeff)"]
        C --> D["Post-processing (paste_pic)"]
    end
    
    subgraph "Inputs"
        E["Source Image"]
        F["Audio File"]
    end
    
    subgraph "Optional Components"
        G["Text-to-Speech"]
        H["Face Enhancement (GFPGAN)"]
        I["Background Enhancement (RealESRGAN)"]
    end
    
    subgraph "Output"
        J["Generated Video"]
    end
    
    E --> A
    F --> G
    G -.-> F
    F --> B
    
    D --> H
    D --> I
    H --> J
    I --> J
    D --> J
```

Sources: [inference.py:15-91](), [README.md:40-76]()

## 2. Component Overview

### 2.1 Preprocessing (CropAndExtract)

The preprocessing module handles the initial preparation of the source image:

- Face detection and alignment
- 3D Morphable Model (3DMM) parameter extraction
- Face cropping for further processing

```mermaid
graph TD
    subgraph "Preprocessing (CropAndExtract)"
        A["Face Detection"] --> B["Landmark Extraction"]
        B --> C["3DMM Extraction"]
        A --> D["Image Cropping"]
    end
    
    E["Source Image"] --> A
    
    C --> F["first_coeff_path (3DMM Parameters)"]
    D --> G["crop_pic_path (Cropped Face)"]
    D --> H["crop_info (Cropping Information)"]
```

Sources: [inference.py:35-50]()

### 2.2 Audio to Coefficients (Audio2Coeff)

This component converts the input audio into facial motion coefficients:

- Audio2Pose: Generates head pose movements
- Audio2Exp: Creates facial expressions synchronized with speech

```mermaid
graph TD
    subgraph "Audio2Coeff"
        A["Audio Feature Extraction"] --> B["Audio2Pose (PoseVAE)"]
        A --> C["Audio2Exp (MappingNet)"]
    end
    
    D["Audio Input"] --> A
    E["first_coeff_path"] --> A
    
    B --> F["pose_coeff (Pose Coefficients)"]
    C --> G["exp_coeff (Expression Coefficients)"]
```

Sources: [inference.py:73-75](), [src/test_audio2coeff.py]()

### 2.3 Face Animation (AnimateFromCoeff)

The animation component takes the motion coefficients and cropped face to generate a video:

- Uses coefficients to drive the animation
- Renders realistic face movement based on pose and expression

```mermaid
graph TD
    subgraph "AnimateFromCoeff"
        A["Keypoint Detection"] --> B["Head Pose Estimation"]
        B --> C["SPADE Generator"]
    end
    
    D["crop_pic_path"] --> A
    E["pose_coeff"] --> B
    F["exp_coeff"] --> B
    
    C --> G["Generated Video Frames"]
```

Sources: [inference.py:82-88](), [src/facerender/animate.py]()

### 2.4 Post-processing

The post-processing stage handles:

- Reintegrating the animated face back into the original image
- Optional face and background enhancement
- Final video compilation with audio

```mermaid
graph TD
    subgraph "Post-processing"
        A["paste_pic (Face Reintegration)"] --> B["Optional Enhancement"]
        B --> C["Final Video Compilation"]
    end
    
    D["Generated Video Frames"] --> A
    E["Original Image/crop_info"] --> A
    F["Audio"] --> C
    
    C --> G["Final Output Video"]
```

Sources: [src/utils/paste_pic.py:8-69](), [src/utils/videoio.py:20-41]()

## 3. Data Flow Through the System

The following diagram illustrates the complete data flow through the SadTalker pipeline, showing how the input data is transformed at each stage.

```mermaid
flowchart LR
    subgraph "Inputs"
        img["Source Image"]
        audio["Audio File"]
    end
    
    subgraph "Preprocessing"
        face["CropAndExtract"]
    end
    
    subgraph "Audio Processing"
        a2c["Audio2Coeff"]
        pose["Audio2Pose"]
        exp["Audio2Exp"]
    end
    
    subgraph "Animation Generation"
        afc["AnimateFromCoeff"]
        gen["Video Generation"]
    end
    
    subgraph "Post-processing"
        paste["paste_pic"]
        enhance["Optional Enhancement"]
    end
    
    img --> face
    audio --> a2c
    
    face --> |"first_coeff_path"| a2c
    face --> |"crop_pic_path"| afc
    face --> |"crop_info"| paste
    
    a2c --> pose
    a2c --> exp
    pose --> |"pose_coeff"| afc
    exp --> |"exp_coeff"| afc
    
    afc --> gen
    gen --> |"raw_video"| paste
    
    paste --> enhance
    paste --> |"No Enhancement"| output["Final Video"]
    enhance --> output
```

Sources: [inference.py:15-91]()

## 4. Key Models and Technical Details

SadTalker employs several specialized models for different stages of the processing pipeline:

### 4.1 Face Preprocessing Models

- **Face Detection**: Detection models for locating faces in the input image
- **3DMM Extraction**: Deep3DFaceReconstruction for extracting 3D facial parameters

### 4.2 Audio-to-Motion Models

- **PoseVAE**: Variational autoencoder that generates natural head poses from audio
- **MappingNet**: Neural network that maps audio features to facial expressions

### 4.3 Rendering Models

- **SPADE Generator**: Spatially-adaptive normalization generator for creating realistic face animations

### 4.4 Enhancement Models

- **GFPGAN**: GAN-based face restoration model
- **RealESRGAN**: Enhanced super-resolution GAN for background enhancement

```mermaid
graph TD
    subgraph "Model Architecture"
        A["Deep3DFaceReconstruction"] 
        B["PoseVAE"]
        C["MappingNet"]
        D["SPADE Generator"]
        E["GFPGAN"]
        F["RealESRGAN"]
    end
    
    G["Source Image"] --> A
    H["Audio Features"] --> B
    H --> C
    
    A --> |"3DMM Coefficients"| I["Face Parameters"]
    B --> |"pose_coeff"| J["Motion Parameters"]
    C --> |"exp_coeff"| J
    
    I --> D
    J --> D
    
    D --> |"Generated Face"| K["Raw Video"]
    K --> E
    K --> F
    
    E --> |"Enhanced Face"| L["Final Video"]
    F --> |"Enhanced Background"| L
```

Sources: [inference.py:112-114]()

## 5. Implementation Details

### 5.1 Main Execution Flow

The main execution flow in `inference.py` orchestrates the entire pipeline:

1. Initialize models:
   ```python
   preprocess_model = CropAndExtract(sadtalker_paths, device)
   audio_to_coeff = Audio2Coeff(sadtalker_paths, device)
   animate_from_coeff = AnimateFromCoeff(sadtalker_paths, device)
   ```

2. Extract 3DMM coefficients from source image:
   ```python
   first_coeff_path, crop_pic_path, crop_info = preprocess_model.generate(pic_path, first_frame_dir, args.preprocess, source_image_flag=True, pic_size=args.size)
   ```

3. Generate motion coefficients from audio:
   ```python
   batch = get_data(first_coeff_path, audio_path, device, ref_eyeblink_coeff_path, still=args.still)
   coeff_path = audio_to_coeff.generate(batch, save_dir, pose_style, ref_pose_coeff_path)
   ```

4. Generate face animation:
   ```python
   data = get_facerender_data(coeff_path, crop_pic_path, first_coeff_path, audio_path, 
                          batch_size, input_yaw_list, input_pitch_list, input_roll_list,
                          expression_scale=args.expression_scale, still_mode=args.still)
   result = animate_from_coeff.generate(data, save_dir, pic_path, crop_info, enhancer=args.enhancer, background_enhancer=args.background_enhancer)
   ```

Sources: [inference.py:34-88]()

### 5.2 Post-processing Implementation

The `paste_pic` function in `src/utils/paste_pic.py` handles the reintegration of the animated face back into the original image:

1. Load the original image and animated face video
2. For each frame, resize the animated face and blend it with the original image using seamless cloning
3. Compile the frames into a video and add the audio

```python
# Key steps in post-processing
p = cv2.resize(crop_frame.astype(np.uint8), (ox2-ox1, oy2 - oy1))
mask = 255*np.ones(p.shape, p.dtype)
location = ((ox1+ox2) // 2, (oy1+oy2) // 2)
gen_img = cv2.seamlessClone(p, full_img, mask, location, cv2.NORMAL_CLONE)
```

Sources: [src/utils/paste_pic.py:57-64]()

### 5.3 Configuration Parameters

SadTalker offers numerous configuration parameters to control the generation process:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `size` | Image size for face rendering | 256 |
| `expression_scale` | Scale factor for facial expressions | 1.0 |
| `pose_style` | Style of head pose movement | 0 |
| `still` | Whether to maintain a still posture | False |
| `enhancer` | Face enhancement method | None |
| `background_enhancer` | Background enhancement method | None |
| `preprocess` | Image preprocessing method | 'crop' |

Sources: [inference.py:99-120]()

## 6. System Requirements and Dependencies

SadTalker depends on several core libraries and pre-trained models:

### 6.1 Core Dependencies

- PyTorch: Neural network framework
- OpenCV: Image and video processing
- face_alignment: Face detection and landmark extraction
- GFPGAN: Face enhancement
- RealESRGAN: Background enhancement

### 6.2 Pre-trained Models

```mermaid
graph TD
    subgraph "Required Pre-trained Models"
        A["mapping_00109-model.pth.tar (Expression Mapping)"]
        B["mapping_00229-model.pth.tar (Pose Mapping)"]
        C["SadTalker_V0.0.2_256.safetensors (Main Model)"]
        D["SadTalker_V0.0.2_512.safetensors (High-res Model)"]
        E["Deep3DFaceReconstruction (3DMM Extraction)"]
        F["GFPGANv1.4.pth (Face Enhancement)"]
    end
```

Sources: [README.md:132-185]()

## 7. Integration Points

SadTalker can be integrated into various workflows through its different interfaces:

```mermaid
graph TD
    subgraph "Integration Points"
        A["Command Line Interface (inference.py)"]
        B["Gradio WebUI (app_sadtalker.py)"]
        C["Stable Diffusion WebUI Extension"]
        D["Python API"]
    end
    
    E["External Applications"] --> A
    E --> B
    E --> C
    E --> D
    
    A --> F["SadTalker Core"]
    B --> F
    C --> F
    D --> F
```

Sources: [README.md:96-217]()

---

# Page: Preprocessing Pipeline

# Preprocessing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/face3d/extract_kp_videos_safe.py
- src/face3d/util/my_awing_arch.py
- src/utils/croper.py
- src/utils/preprocess.py

</details>



## Purpose and Scope

The Preprocessing Pipeline in SadTalker is responsible for preparing input images or videos before they can be used for facial animation. This pipeline handles face detection, cropping, landmark extraction, and 3D Morphable Model (3DMM) coefficient extraction. These preprocessing steps are critical for ensuring that the subsequent audio-to-motion conversion and animation generation produce high-quality results.

For information about audio processing after preprocessing, see [Audio Processing](#4.2). For animation generation using preprocessed outputs, see [Animation Generation](#4.3).

## Pipeline Overview

The preprocessing pipeline transforms raw input images into properly aligned facial data with extracted 3D face model parameters that the animation system can use.

```mermaid
flowchart TD
    subgraph "Preprocessing Pipeline"
        direction LR
        Input["Input Image/Video"] --> Detection["Face Detection"]
        Detection --> Cropping["Face Cropping"]
        Cropping --> Landmarks["Landmark Extraction"]
        Landmarks --> Alignment["Face Alignment"]
        Alignment --> Coefficients["3DMM Coefficient Extraction"]
        Coefficients --> Output["Preprocessed Outputs"]
    end

    Output --> |"coeff_path"| Next1["Audio2Coeff"]
    Output --> |"crop_pic_path"| Next2["AnimateFromCoeff"]
    Output --> |"crop_info"| Next3["Post-processing"]

    class Input,Output,Next1,Next2,Next3 emphasis
```

Sources: [src/utils/preprocess.py:46-170]()

## Key Components

The preprocessing pipeline consists of several integrated components that work together to prepare the input for the animation phase.

```mermaid
classDiagram
    direction LR
    class CropAndExtract {
        +net_recon
        +propress
        +lm3d_std
        +generate()
    }
    
    class Preprocesser {
        +predictor
        +get_landmark()
        +align_face()
        +crop()
    }
    
    class KeypointExtractor {
        +detector
        +det_net
        +extract_keypoint()
    }
    
    class FAN {
        +forward()
        +get_landmarks()
    }
    
    CropAndExtract --> Preprocesser: uses
    Preprocesser --> KeypointExtractor: uses
    KeypointExtractor --> FAN: uses for landmark detection
```

Sources: [src/utils/preprocess.py:46-62](), [src/utils/croper.py:19-22](), [src/face3d/extract_kp_videos_safe.py:34-46](), [src/face3d/util/my_awing_arch.py:269-282]()

## Initialization and Setup

When the preprocessing pipeline is initialized, it loads several pre-trained models:

1. **Face Detection Model**: Used to locate the face in the input image
2. **Facial Landmark Detection Model**: Used to identify key facial landmarks
3. **3DMM Reconstruction Model**: Used to extract 3D face model coefficients

```python
# CropAndExtract initialization
self.propress = Preprocesser(device)
self.net_recon = networks.define_net_recon(net_recon='resnet50', use_last_fc=False, init_path='')
self.net_recon.load_state_dict(checkpoint['net_recon'])
self.lm3d_std = load_lm3d(sadtalker_path['dir_of_BFM_fitting'])
```

Sources: [src/utils/preprocess.py:47-61]()

## Face Detection and Cropping

The first step in the preprocessing pipeline is to detect and crop the face from the input image or video.

### Process Flow

```mermaid
flowchart TB
    subgraph "Face Detection and Cropping"
        direction TB
        Input["Input Image"] --> LoadImage["Load Image/Video"]
        LoadImage --> RGB["Convert to RGB"]
        RGB --> DetectFace["Detect Face"]
        DetectFace --> CropFace["Crop Face Region"]
        CropFace --> Resize["Resize to Target Size"]
        Resize --> CroppedImg["Cropped Face Image"]
    end
```

Sources: [src/utils/preprocess.py:63-116](), [src/utils/croper.py:126-143]()

### Implementation Details

The face detection and cropping process is handled by the `Preprocesser.crop` method. This method:

1. Takes the input frame(s) and detects the face using a pre-trained face detection model
2. Determines the crop boundaries based on the detected face
3. Applies the crop and resizes the image to the target size

The cropping can be performed in different modes:
- `crop`: Standard cropping around the face (default)
- `crop_ext`: Extended cropping that includes more of the face and context
- `full`: Includes the full detected face region
- `resize`: Simply resizes the image without cropping

Sources: [src/utils/preprocess.py:94-111](), [src/utils/croper.py:126-143]()

## Landmark Detection

After face detection and cropping, the next step is to extract facial landmarks that will be used for face alignment and 3DMM coefficient extraction.

### Process Flow

```mermaid
flowchart LR
    subgraph "Landmark Detection"
        direction LR
        CroppedImg["Cropped Face Image"] --> FAN["FAN Neural Network"]
        FAN --> Heatmaps["Facial Heatmaps"]
        Heatmaps --> CalculatePoints["Calculate Landmark Points"]
        CalculatePoints --> Landmarks["68/98 Facial Landmarks"]
    end
```

Sources: [src/utils/preprocess.py:122-128](), [src/face3d/extract_kp_videos_safe.py:48-99](), [src/face3d/util/my_awing_arch.py:359-378]()

### Implementation Details

The landmark detection is performed by the `KeypointExtractor.extract_keypoint` method, which uses the `FAN` (Face Alignment Network) model to detect 98 facial landmarks, which are then converted to the standard 68-point format.

The `FAN` model:
1. Resizes the input image to 256x256
2. Passes the image through a stacked hourglass network
3. Generates heatmaps for each landmark
4. Calculates precise landmark positions from the heatmaps

For videos, the landmarks are extracted for each frame, and saved to a text file for potential reuse.

Sources: [src/face3d/extract_kp_videos_safe.py:48-99](), [src/face3d/util/my_awing_arch.py:269-378]()

## Face Alignment and 3DMM Coefficient Extraction

Once landmarks are detected, the face is aligned, and 3DMM coefficients are extracted using a deep neural network.

### Process Flow

```mermaid
flowchart TB
    subgraph "3DMM Coefficient Extraction"
        direction TB
        Landmarks["Facial Landmarks"] --> AlignFace["Align Face with 3DMM Template"]
        AlignFace --> AlignedFace["Aligned Face"]
        AlignedFace --> Tensor["Convert to Tensor"]
        Tensor --> NetRecon["ResNet-50 3DMM Network"]
        NetRecon --> FullCoeff["Full 3DMM Coefficients"]
        FullCoeff --> SplitCoeff["Split Coefficients"]
        SplitCoeff --> FinalCoeff["Expression, Pose, Translation Coefficients"]
    end
```

Sources: [src/utils/preprocess.py:130-168]()

### 3DMM Coefficient Structure

The 3DMM coefficients extracted by the pipeline represent different aspects of the face:

| Coefficient Type | Index Range | Description |
|-----------------|-------------|-------------|
| Identity (id) | 0-79 | Face shape identity parameters |
| Expression (exp) | 80-143 | Facial expression parameters |
| Texture (tex) | 144-223 | Skin texture parameters |
| Angles (angle) | 224-226 | Head rotation angles |
| Gamma (gamma) | 227-253 | Illumination parameters |
| Translation (trans) | 254-256 | 3D translation parameters |

The preprocessing pipeline extracts and saves a subset of these coefficients (expression, angles, translation) along with transformation parameters that are needed for the animation stage.

Sources: [src/utils/preprocess.py:22-43]()

## Output and Further Processing

The preprocessing pipeline produces several outputs that are used in subsequent stages of the SadTalker system:

1. **3DMM Coefficients** (`coeff_path`): A `.mat` file containing the extracted 3DMM coefficients
2. **Cropped Face Image** (`png_path`): A `.png` file containing the cropped and aligned face
3. **Crop Information** (`crop_info`): Information about how the face was cropped, used during the final compositing stage

```mermaid
flowchart LR
    subgraph "Preprocessing Outputs"
        direction TB
        CropAndExtract["CropAndExtract.generate()"] --> |"Return"| Outputs["Output Paths and Info"]
        Outputs --> CoeffPath["coeff_path (.mat file)"]
        Outputs --> PngPath["png_path (.png file)"]
        Outputs --> CropInfo["crop_info (tuple)"]
    end
    
    CoeffPath --> Audio2Coeff["Audio2Coeff Module"]
    PngPath --> AnimateFromCoeff["AnimateFromCoeff Module"]
    CropInfo --> PastePic["paste_pic Function"]
    
    Audio2Coeff --> |"Motion Coefficients"| AnimateFromCoeff
    AnimateFromCoeff --> |"Generated Video"| PastePic
    PastePic --> FinalVideo["Final Composite Video"]
```

Sources: [src/utils/preprocess.py:63-170]()

## Complete Pipeline Workflow

The entire preprocessing pipeline is orchestrated by the `CropAndExtract.generate` method, which:

1. Accepts an input image or video path and a save directory
2. Loads the input and converts it to RGB format
3. Crops the face using the `Preprocesser.crop` method
4. Extracts facial landmarks using the `KeypointExtractor.extract_keypoint` method
5. Aligns the face and extracts 3DMM coefficients using the `net_recon` model
6. Saves the coefficients, cropped image, and crop information
7. Returns the paths and information needed for subsequent stages

This preprocessing establishes the foundation for the rest of the SadTalker pipeline, providing the necessary face parameters that will be animated based on the input audio in later stages.

Sources: [src/utils/preprocess.py:63-170]()

---

# Page: Audio Processing

# Audio Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/audio2exp_models/audio2exp.py
- src/audio2pose_models/audio2pose.py
- src/test_audio2coeff.py
- src/utils/text2speech.py

</details>



This page documents the audio processing pipeline in SadTalker, which is responsible for converting audio input into the facial motion coefficients that drive the talking head animation. The audio processing system transforms speech patterns in the audio into realistic facial expressions and head movements, creating the illusion that the still image is speaking naturally.

For information about how these coefficients are used to generate the final animation, see [Animation Generation](#4.3).

## Audio Processing Pipeline Overview

The audio processing system consists of three primary components:

1. **Audio2Coeff**: The main coordinator that manages the entire audio processing pipeline
2. **Audio2Exp**: Converts audio features to facial expression coefficients (64-dimensional)
3. **Audio2Pose**: Converts audio features to head pose coefficients (6-dimensional)

```mermaid
graph TD
    subgraph "Audio Processing Pipeline"
        Audio["Audio Input"] --> MelSpec["Mel-Spectrogram Features"]
        MelSpec --> A2C["Audio2Coeff"]
        
        A2C --> A2E["Audio2Exp Model"]
        A2C --> A2P["Audio2Pose Model"]
        
        A2E --> ExpCoeff["Expression Coefficients (64-dim)"]
        A2P --> PoseCoeff["Pose Coefficients (6-dim)"]
        
        ExpCoeff --> Concat["Concatenate"]
        PoseCoeff --> Concat
        
        Concat --> CoeffFile["3DMM Coefficients (.mat file)"]
    end
    
    CoeffFile --> AnimGen["Animation Generator"]
```

Sources: [src/test_audio2coeff.py:25-123]()

## Audio2Coeff: The Main Controller

The `Audio2Coeff` class serves as the central coordinator for the audio processing pipeline. It initializes and manages both the Audio2Exp and Audio2Pose models, orchestrating the entire conversion process from audio to motion coefficients.

### Implementation Details

The class is initialized with paths to the required model checkpoints and configuration files:

```mermaid
classDiagram
    class Audio2Coeff {
        +audio2pose_model
        +audio2exp_model
        +device
        +__init__(sadtalker_path, device)
        +generate(batch, coeff_save_dir, pose_style, ref_pose_coeff_path)
        +using_refpose(coeffs_pred_numpy, ref_pose_coeff_path)
    }
```

### Key Methods

- **generate()**: The main processing method that:
  1. Processes audio through both Audio2Exp and Audio2Pose models
  2. Applies smoothing to pose predictions using Savitzky-Golay filter
  3. Concatenates expression and pose coefficients
  4. Optionally incorporates reference poses
  5. Saves the final coefficients as a MAT file

- **using_refpose()**: Allows using head movements from a reference video by replacing generated pose with relative movements from the reference, while preserving the speaker's base pose.

Sources: [src/test_audio2coeff.py:25-123]()

## Audio2Exp: Expression Coefficient Generation

The `Audio2Exp` component transforms audio features into facial expression coefficients that control lip movements, eye blinks, eyebrow raises, and other facial expressions that occur during speech.

### Implementation Details

```mermaid
classDiagram
    class Audio2Exp {
        +netG
        +cfg
        +device
        +__init__(netG, cfg, device, prepare_training_loss)
        +test(batch)
    }
```

### Processing Pipeline

The `test` method processes audio in 10-frame chunks to generate expression coefficients:

```mermaid
graph TD
    MelSpec["indiv_mels (mel-spectrogram)"] --> Chunks["Process in 10-frame chunks"]
    Chunks --> NetG["Neural Network (netG)"]
    
    Ref["Reference coefficients"] --> NetG
    Ratio["Ratio parameter"] --> NetG
    
    NetG --> ExpChunks["Expression coefficient chunks"]
    ExpChunks --> Concat["Concatenate all chunks"]
    Concat --> FinalCoeff["Final expression coefficients"]
```

Sources: [src/audio2exp_models/audio2exp.py:1-41]()

## Audio2Pose: Head Pose Generation

The `Audio2Pose` component generates natural head movements that correspond to speech patterns, creating more realistic talking head animations. It uses a Conditional Variational Autoencoder (CVAE) architecture to produce varied and natural-looking head motions.

### Implementation Details

```mermaid
classDiagram
    class Audio2Pose {
        +cfg
        +seq_len
        +latent_dim
        +device
        +audio_encoder
        +netG
        +netD_motion
        +__init__(cfg, wav2lip_checkpoint, device)
        +forward(x)
        +test(x)
    }
```

### Processing Pipeline

```mermaid
graph TD
    MelSpec["indiv_mels (mel-spectrogram)"] --> AudioEnc["Audio Encoder"]
    AudioEnc --> AudioEmb["Audio Embeddings"]
    
    AudioEmb --> CVAE["CVAE (netG)"]
    ClassStyle["Pose Style Class"] --> CVAE
    RefPose["Reference Pose"] --> CVAE
    LatentZ["Random Latent Vector (z)"] --> CVAE
    
    CVAE --> PoseMotion["Pose Motion Predictions"]
    RefPose --> Add["Addition (+)"]
    PoseMotion --> Add
    
    Add --> FinalPose["Final Pose Coefficients"]
```

The `test` method:
1. Processes audio in chunks determined by `seq_len` parameter
2. Generates a random latent vector for each chunk to introduce natural variation
3. Processes each chunk through the audio encoder and CVAE
4. Combines the pose motion predictions with the reference pose
5. Returns the final pose coefficients

Sources: [src/audio2pose_models/audio2pose.py:1-94]()

## Optional Text-to-Speech Integration

SadTalker includes an optional Text-to-Speech (TTS) component that can generate audio from text input, enabling animation directly from text.

```mermaid
graph LR
    Text["Text Input"] --> TTS["TTSTalker"]
    TTS --> AudioFile["Generated Audio File"]
    AudioFile --> A2C["Audio2Coeff Pipeline"]
```

The `TTSTalker` class:
- Initializes a TTS model from the TTS library
- Provides a `test` method that converts text to speech and saves it as a temporary WAV file
- Returns the path to the generated audio file, which can then be fed into the Audio2Coeff pipeline

Sources: [src/utils/text2speech.py:1-21]()

## Data Flow Through Audio Processing

The following sequence diagram illustrates the complete flow of data through the audio processing pipeline:

```mermaid
sequenceDiagram
    participant User as "User"
    participant TTS as "TTSTalker (Optional)"
    participant A2C as "Audio2Coeff"
    participant A2E as "Audio2Exp"
    participant A2P as "Audio2Pose"
    participant Anim as "Animation Generator"
    
    alt Text Input
        User->>TTS: Text
        TTS->>A2C: Generated Audio
    else Audio Input
        User->>A2C: Audio File
    end
    
    A2C->>A2E: Mel-Spectrogram Features
    A2E->>A2C: Expression Coefficients (64-dim)
    
    A2C->>A2P: Mel-Spectrogram Features
    Note over A2P: Style Selection (batch['class'])
    A2P->>A2C: Pose Coefficients (6-dim)
    
    A2C->>A2C: Apply Smoothing Filter
    A2C->>A2C: Concatenate Coefficients
    A2C->>A2C: Save as .mat File
    
    A2C->>Anim: Path to Coefficient File
```

Sources: [src/test_audio2coeff.py:25-123](), [src/audio2pose_models/audio2pose.py:1-94](), [src/audio2exp_models/audio2exp.py:1-41](), [src/utils/text2speech.py:1-21]()

## Technical Implementation Details

### Audio Features

SadTalker uses mel-spectrograms as the audio feature representation, which captures the frequency content of speech over time. These features are stored in the `indiv_mels` tensor with shape `[batch_size, sequence_length, 1, 80, 16]`, where:
- 80 represents the number of mel bands
- 16 represents the number of frames in each audio segment

### Coefficient Format

The final output combines two types of coefficients:
- Expression coefficients (64-dimensional) - controlling facial expressions
- Pose coefficients (6-dimensional) - controlling head rotation and position

These are concatenated to form a 70-dimensional vector for each frame, which is then saved as a MAT file using the naming convention `{image_name}##{audio_name}.mat`.

### Style Control

The pose generation can be controlled through a style parameter (`batch['class']`), allowing for different head movement styles during speech animation. This enables generating animations with varying degrees of expressiveness in head movement.

Sources: [src/test_audio2coeff.py:25-123](), [src/audio2pose_models/audio2pose.py:1-94]()

---

# Page: Animation Generation

# Animation Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- examples/source_image/full_body_1.png
- examples/source_image/full_body_2.png
- src/facerender/animate.py
- src/facerender/modules/dense_motion.py
- src/facerender/modules/make_animation.py
- src/generate_batch.py
- src/generate_facerender_batch.py
- src/utils/face_enhancer.py

</details>



This document describes the animation generation process in SadTalker, which transforms the 3D facial coefficients derived from audio into realistic talking face videos. This is the core rendering stage of the pipeline, positioned between audio-to-coefficient conversion ([Audio Processing](#4.2)) and the final video enhancement ([Post-processing](#4.4)).

## Animation Generation Overview

The animation generation module creates a video by rendering successive frames where the source image's face appears to be speaking according to the motion coefficients derived from audio. This process uses several deep learning models working in concert to transform a still image into an animated talking face video.

```mermaid
flowchart LR
    subgraph "Inputs"
        src["Source Image"] 
        src_coef["Source Coefficients"]
        tgt_coef["Target Coefficients\n(from audio)"]
        pose["Optional: Pose Control"]
    end
    
    subgraph "Animation Generation"
        afc["AnimateFromCoeff"]
        kp["Keypoint Detector"]
        he["Head Estimator"]
        map["Mapping Network"]
        gen["SPADE Generator"]
        make["make_animation"]
    end
    
    subgraph "Output"
        vid["Animated Video Frames"]
    end
    
    src --> afc
    src_coef --> afc
    tgt_coef --> afc
    pose --> afc
    
    afc --> kp
    afc --> he
    afc --> map
    afc --> gen
    
    kp --> make
    he --> make
    map --> make
    gen --> make
    
    make --> vid
```

Sources: [src/facerender/animate.py:33-257](), [src/facerender/modules/make_animation.py:102-139]()

## Animation System Architecture

The animation generation component uses a model-based approach where facial keypoints are extracted, transformed according to target motion, and then used to generate realistic video frames.

```mermaid
flowchart TD
    subgraph "AnimateFromCoeff Class"
        direction LR
        
        init["Initialize Models"]
        load["Load Checkpoints"]
        gen_func["generate() Method"]
        
        init --> load
        load --> gen_func
    end
    
    subgraph "Core Animation Process"
        direction LR
        
        src_prep["Process Source Image"]
        extract_kp["Extract Keypoints"]
        map_semantics["Map Semantics"]
        transform_kp["Transform Keypoints"]
        render["Render Video Frames"]
        
        src_prep --> extract_kp
        extract_kp --> map_semantics
        map_semantics --> transform_kp
        transform_kp --> render
    end
    
    subgraph "Neural Network Models"
        direction TB
        
        kp_det["KP Detector\nExtracts facial keypoints"]
        he_est["HE Estimator\nEstimates head pose"]
        mapping["MappingNet\nMaps semantics to expressions"]
        generator["SPADE Generator\nRenders realistic frames"]
    end
    
    AnimateFromCoeff --> |"Controls"| Core
    kp_det --> extract_kp
    he_est --> transform_kp
    mapping --> map_semantics
    generator --> render
```

Sources: [src/facerender/animate.py:33-156](), [src/facerender/modules/make_animation.py:29-101]()

## AnimateFromCoeff Class

The `AnimateFromCoeff` class is the central controller of the animation generation process. It initializes and manages all the required models, loads their weights from checkpoints, and coordinates the animation creation.

### Initialization and Model Setup

Upon initialization, the class:

1. Loads the configuration from a YAML file
2. Creates instances of required neural network models:
   - SPADE Generator for image rendering
   - Keypoint Detector for facial landmark extraction
   - Head Estimator for pose estimation
   - Mapping Network for coefficient transformation
3. Loads pre-trained weights for each model

```python
# Key models initialized in AnimateFromCoeff
generator = OcclusionAwareSPADEGenerator(**config_params)
kp_extractor = KPDetector(**config_params)
he_estimator = HEEstimator(**config_params)
mapping = MappingNet(**config_params)
```

Sources: [src/facerender/animate.py:35-82]()

### Generation Process

The `generate` method of `AnimateFromCoeff` handles the complete animation creation process:

1. Processes the source image and semantics
2. Applies the target semantics from audio coefficients
3. Applies optional head pose control if specified
4. Calls the `make_animation` function to create animation frames
5. Formats the output as video frames
6. Returns the path to the generated video

Sources: [src/facerender/animate.py:157-256]()

## make_animation Function

The `make_animation` function is the core algorithm for generating the animation frames. It processes each frame sequentially:

```mermaid
sequenceDiagram
    participant SI as Source Image
    participant KP as KP Detector
    participant MP as Mapping Network
    participant GN as Generator
    
    SI->>KP: Extract canonical keypoints
    
    loop For each frame
        MP->>MP: Map source semantics to pose
        MP->>MP: Map target semantics to pose
        MP->>MP: Apply optional pose control
        KP->>KP: Transform keypoints
        KP->>GN: Supply source & driving keypoints
        SI->>GN: Supply source image
        GN->>GN: Generate frame
    end
```

Sources: [src/facerender/modules/make_animation.py:102-139]()

### Key Steps in make_animation

1. **Extract Canonical Keypoints**: The keypoint detector extracts facial landmarks from the source image
2. **Process Source Semantics**: Map source semantics to head pose and expression
3. **For Each Frame**:
   - Map target semantics for the current frame
   - Apply any custom pose control (yaw, pitch, roll)
   - Transform keypoints based on target semantics
   - Generate the frame using the SPADE generator
4. **Return Animated Frames**: Combine the generated frames into a video sequence

Sources: [src/facerender/modules/make_animation.py:102-139]()

## Key Neural Network Models

### SPADE Generator (OcclusionAwareSPADEGenerator)

A specialized generator network that creates realistic face renders. It:
- Takes source image and transformed keypoints as input
- Applies spatial adaptive denormalization
- Handles occlusions during head movement
- Produces photorealistic output frames

### Keypoint Detector (KPDetector)

This model extracts facial keypoints from images:
- Detects key facial landmarks
- Provides a canonical representation of the face
- Enables consistent tracking of facial features across frames

### Head Estimator (HEEstimator)

Responsible for estimating head pose parameters:
- Extracts yaw, pitch, and roll information
- Determines head translation
- Works with the keypoint detector to enable realistic head movement

### Mapping Network (MappingNet)

Maps 3DMM coefficients to the animation space:
- Processes source and target semantics
- Maps audio-derived coefficients to expressions
- Enables the translation from audio features to visible facial movements

Sources: [src/facerender/animate.py:35-47](), [src/facerender/modules/make_animation.py:65-98]()

## Data Flow and Processing

### Input Data Preparation

Before animation generation, the input data needs to be prepared with the correct format:

```mermaid
flowchart LR
    subgraph "Data Preparation"
        coef["3DMM Coefficients"]
        pic["Source Image"]
        first_coef["First Frame Coefficients"]
        audio_path["Audio Path"]
        
        proc["get_facerender_data()"]
        
        coef --> proc
        pic --> proc
        first_coef --> proc
        audio_path --> proc
        
        proc --> data["Formatted Data Dictionary"]
    end
    
    subgraph "Data Contents"
        source_img["source_image\nTensor"]
        source_sem["source_semantics\nTensor"]
        target_sem["target_semantics_list\nTensor"]
        pose["Optional: yaw/pitch/roll\nControl"]
        
        data --> source_img
        data --> source_sem
        data --> target_sem
        data --> pose
    end
```

Sources: [src/generate_facerender_batch.py:8-135]()

### Semantic Transformation

A critical part of the animation process is transforming the semantics from the source to target positions:

1. **Source Semantics**: Represent the neutral face from the source image
2. **Target Semantics**: Derived from audio, represent how the face should move while speaking
3. **Transformation Process**:
   - Extract canonical keypoints from source image
   - Apply target semantics to modify keypoints
   - Transform keypoints to create natural facial movements
   - Generate frames based on transformed keypoints

The transformation includes handling for expression scale (controlling the intensity of facial movements) and optional head pose control.

Sources: [src/generate_facerender_batch.py:38-98](), [src/facerender/modules/make_animation.py:65-98]()

### Keypoint Transformation

Keypoint transformation is the process of moving facial landmarks from source positions to target positions:

```mermaid
flowchart TD
    subgraph "Keypoint Transformation"
        kp_canonical["Canonical Keypoints"]
        
        subgraph "Head Pose Parameters"
            yaw["Yaw Angle"]
            pitch["Pitch Angle"]
            roll["Roll Angle"]
            t["Translation"]
            exp["Expression"]
        end
        
        kp_canonical --> |"Apply rotation"| kp_rotated["Rotated Keypoints"]
        kp_rotated --> |"Apply translation"| kp_t["Translated Keypoints"]
        kp_t --> |"Add expression"| kp_transformed["Transformed Keypoints"]
        
        yaw --> |"Create rotation matrix"| rot_mat["Rotation Matrix"]
        pitch --> rot_mat
        roll --> rot_mat
        
        rot_mat --> kp_rotated
        t --> kp_t
        exp --> kp_transformed
    end
```

Sources: [src/facerender/modules/make_animation.py:65-98]()

## Frame Generation Process

The frame generation process combines the transformed keypoints with the source image to create each frame of the animation:

1. The SPADE generator takes:
   - Source image
   - Source keypoints (from source image)
   - Driving keypoints (transformed for the current frame)

2. The generator applies spatial-adaptive normalization to create a realistic output frame that:
   - Preserves the identity from the source image
   - Applies the facial movement from the driving keypoints
   - Maintains photorealism throughout the animation

3. Each generated frame is collected and combined to form the animation sequence

Sources: [src/facerender/modules/make_animation.py:102-139](), [src/facerender/animate.py:187-195]()

## Video Creation and Output

The final steps of the animation generation process:

1. The animated frames are converted from tensor format to NumPy arrays
2. Frames are processed as a sequence of images
3. The image sequence is saved to a temporary video file
4. The original audio is added to the video
5. The video is saved to the specified output path
6. If requested, enhancement can be applied (handled by the post-processing stage)

Sources: [src/facerender/animate.py:195-256]()

## Summary

Animation generation is a complex process that transforms audio-derived coefficients into realistic talking face videos. It combines several specialized neural networks:

1. **Keypoint Detector** extracts facial landmarks
2. **Mapping Network** translates 3DMM coefficients to expression parameters
3. **Head Estimator** handles head pose
4. **SPADE Generator** renders photorealistic frames

The process handles each frame sequentially, applying the appropriate transformations derived from audio to create a synchronized talking face animation. The output can be further enhanced in the post-processing stage to improve video quality.

---

# Page: Advanced Configuration

# Advanced Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/best_practice.md
- docs/example_crop.gif
- docs/example_crop_still.gif
- inference.py
- src/utils/paste_pic.py
- src/utils/videoio.py

</details>



This page covers advanced configuration options for fine-tuning SadTalker's output quality, animation behavior, and visualization capabilities. These settings allow you to customize the generated talking head videos beyond the default behavior to achieve specific effects or improve results for challenging inputs.

For basic usage instructions, see [Usage](#3). For information about the underlying system architecture, see [System Architecture](#4).

## Configuration Overview

SadTalker offers numerous configuration options that affect different stages of the processing pipeline. These options can be set through command-line arguments in the `inference.py` script or through the equivalent UI controls in the graphical interfaces.

```mermaid
flowchart TD
    subgraph "Configuration Categories"
        direction LR
        A["Preprocessing Options"] --> |affects| F1["Input Handling"]
        B["Animation Control"] --> |affects| F2["Motion Generation"]
        C["Visual Enhancement"] --> |affects| F3["Output Quality"]
        D["Visualization Modes"] --> |affects| F4["Output Type"]
        E["Output Settings"] --> |affects| F5["File Handling"]
    end

    subgraph "Pipeline Stages"
        direction TB
        F1 --> F2 --> F3 --> F4 --> F5
    end
```

Sources: [inference.py:97-120](), [docs/best_practice.md:5-19]()

## Preprocessing Options

The `--preprocess` parameter controls how SadTalker handles the input image before processing, significantly affecting the final result.

| Mode | Description | Best Use Case |
|------|-------------|--------------|
| `crop` (default) | Crops the face region using facial keypoints | Standard talking head generation |
| `resize` | Resizes the entire image | ID photo-style images without backgrounds |
| `full` | Processes cropped region and pastes back to original | Full body images, use with `--still` |
| `extcrop` | Extended cropping for more context | When you need more face context |
| `extfull` | Extended full mode | Full body with more face context |

```mermaid
flowchart LR
    subgraph "Input Image"
        I["Source Image"]
    end

    subgraph "Preprocessing Options"
        P1["crop"] 
        P2["resize"]
        P3["full"]
        P4["extcrop"]
        P5["extfull"]
    end

    subgraph "CropAndExtract Function"
        CP["preprocess_model.generate()"]
    end

    subgraph "Output"
        O1["Cropped Face"]
        O2["Resized Full Image"]
        O3["Processed & Pasted Back"]
    end

    I --> P1 & P2 & P3 & P4 & P5
    P1 & P4 --> CP
    P2 --> O2
    P3 & P5 --> CP --> O1 --> O3
```

The `extcrop` and `extfull` modes provide extended cropping, which is implemented in the `paste_pic` function with the `extended_crop` parameter.

Sources: [inference.py:118](), [docs/best_practice.md:21-49](), [src/utils/paste_pic.py:8-54]()

## Animation Control

SadTalker provides several options to control the animation behavior of the generated talking head.

### Expression Control

The `--expression_scale` parameter (default: 1.0) controls the intensity of facial expressions. Higher values produce more pronounced expressions.

```bash
# Example: Generate video with more exaggerated expressions
python inference.py --source_image input.jpg --driven_audio input.wav --expression_scale 1.5
```

### Pose Control

#### Still Mode

The `--still` flag maintains the original head pose from the input image, resulting in minimal head movement.

```bash
# Example: Generate video with minimal head movement
python inference.py --source_image input.jpg --driven_audio input.wav --still
```

#### Reference Video Modes

Reference videos can be used to borrow realistic eye blink patterns or head pose movements.

| Parameter | Description |
|-----------|-------------|
| `--ref_eyeblink` | Path to a reference video for eye blink patterns |
| `--ref_pose` | Path to a reference video for head pose movements |

```mermaid
flowchart TD
    subgraph "Animation Control Parameters"
        direction LR
        E["--expression_scale"] 
        S["--still"]
        RE["--ref_eyeblink"]
        RP["--ref_pose"]
    end

    subgraph "Code Implementation"
        A2C["Audio2Coeff"]
        AFC["AnimateFromCoeff"]
        GD["get_data()"]
        GFD["get_facerender_data()"]
    end

    E --> |"affects expression_scale parameter"| GFD
    S --> |"sets still=True"| GD
    RE --> |"provides ref_eyeblink_coeff_path"| GD
    RP --> |"provides ref_pose_coeff_path"| A2C

    GD --> A2C
    A2C --> |"generates coefficients"| GFD
    GFD --> AFC
```

Sources: [inference.py:74-85](), [docs/best_practice.md:12-17]()

### Free-view Control

The `--input_yaw`, `--input_pitch`, and `--input_roll` parameters allow for generating novel view or free-view talking heads by controlling the head rotation.

```bash
# Example: Generate video with changing head yaw from -20 to 30 to 10 degrees
python inference.py --source_image input.jpg --driven_audio input.wav --input_yaw -20 30 10
```

Each parameter can take multiple values to specify a sequence of head rotations throughout the video.

Sources: [inference.py:110-112](), [docs/best_practice.md:82-95]()

## Visual Enhancement

SadTalker integrates with external enhancement models to improve the visual quality of the generated videos.

### Face Enhancement

The `--enhancer` parameter enables face enhancement using one of the following models:

| Enhancer | Description |
|----------|-------------|
| `gfpgan` | General face restoration model |
| `RestoreFormer` | Alternative face restoration model |

```bash
# Example: Generate video with GFPGAN face enhancement
python inference.py --source_image input.jpg --driven_audio input.wav --enhancer gfpgan
```

### Background Enhancement

The `--background_enhancer` parameter enables enhancement of the entire video (including background) using:

| Enhancer | Description |
|----------|-------------|
| `realesrgan` | Super-resolution model for the entire frame |

```mermaid
flowchart TD
    subgraph "Enhancement Options"
        FE["--enhancer (Face)"]
        BE["--background_enhancer (Background)"]
    end

    subgraph "Animation Pipeline"
        AFC["AnimateFromCoeff.generate()"]
    end

    subgraph "Post-processing"
        PP["save_video_with_watermark()"]
    end

    FE --> |"passed as enhancer parameter"| AFC
    BE --> |"passed as background_enhancer parameter"| AFC
    AFC --> |"processes enhancements"| PP
```

Sources: [inference.py:87-88](), [inference.py:113-114](), [docs/best_practice.md:51-59]()

## Advanced Visualization Modes

### 3D Face Visualization

The `--face3dvis` flag enables generating 3D face renderings and 3D facial landmarks alongside the talking head video.

```bash
# Example: Generate video with 3D face visualization
python inference.py --source_image input.jpg --driven_audio input.wav --face3dvis
```

When enabled, this generates a `3dface.mp4` file that shows the 3D face model being animated.

```mermaid
flowchart LR
    subgraph "3D Visualization"
        F3D["--face3dvis"]
    end

    subgraph "Implementation"
        GCV["gen_composed_video()"]
    end

    F3D --> |"enables"| GCV
    GCV --> |"generates"| OUT["3dface.mp4"]
```

Sources: [inference.py:78-80](), [docs/best_practice.md:61-70]()

## Output Configuration

### Result Directory

The `--result_dir` parameter (default: `./results`) specifies where the output files will be saved.

### Verbose Mode

The `--verbose` flag prevents temporary files from being deleted, which can be useful for debugging or examining intermediate results.

```bash
# Example: Keep all intermediate files
python inference.py --source_image input.jpg --driven_audio input.wav --verbose
```

Sources: [inference.py:20-21](), [inference.py:93-94](), [inference.py:104](), [inference.py:119]()

## Configuration Parameter Reference

Below is a comprehensive table of all advanced configuration parameters available in SadTalker:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--preprocess` | String | `crop` | Image preprocessing method (`crop`, `resize`, `full`, `extcrop`, `extfull`) |
| `--still` | Flag | False | Minimize head motion by using original pose |
| `--expression_scale` | Float | 1.0 | Control expression intensity (higher = stronger) |
| `--ref_eyeblink` | String | None | Path to reference video for eye blink patterns |
| `--ref_pose` | String | None | Path to reference video for head pose |
| `--input_yaw` | List of Int | None | Sequence of yaw rotation angles in degrees |
| `--input_pitch` | List of Int | None | Sequence of pitch rotation angles in degrees |
| `--input_roll` | List of Int | None | Sequence of roll rotation angles in degrees |
| `--enhancer` | String | None | Face enhancement model (`gfpgan`, `RestoreFormer`) |
| `--background_enhancer` | String | None | Background enhancement model (`realesrgan`) |
| `--face3dvis` | Flag | False | Generate 3D face visualization |
| `--result_dir` | String | `./results` | Output directory for saving results |
| `--verbose` | Flag | False | Keep intermediate files |
| `--size` | Int | 256 | Image size for face rendering (256 or 512) |
| `--pose_style` | Int | 0 | Pose style index (0-45) |
| `--batch_size` | Int | 2 | Batch size for face rendering |

Sources: [inference.py:97-120](), [docs/best_practice.md:5-19]()

## Configuration Effects on Processing Pipeline

The following diagram illustrates how different configuration options affect various stages of the SadTalker processing pipeline:

```mermaid
flowchart TD
    subgraph "Input"
        IMG["Source Image"]
        AUD["Audio File"]
    end

    subgraph "Preprocessing Stage"
        PE["CropAndExtract"]
        PR["--preprocess"] --> PE
    end

    subgraph "Audio Processing Stage"
        A2C["Audio2Coeff"]
        PS["--pose_style"] --> A2C
        REF_E["--ref_eyeblink"] --> A2C
        REF_P["--ref_pose"] --> A2C
        STILL["--still"] --> A2C
    end

    subgraph "Animation Stage"
        AFC["AnimateFromCoeff"]
        EXP["--expression_scale"] --> AFC
        YAW["--input_yaw"] --> AFC
        PITCH["--input_pitch"] --> AFC
        ROLL["--input_roll"] --> AFC
        SZ["--size"] --> AFC
    end

    subgraph "Post-Processing Stage"
        PP["paste_pic"]
        ENH["--enhancer"] --> PP
        BENH["--background_enhancer"] --> PP
        F3D["--face3dvis"] -.-> VIS["gen_composed_video"]
    end

    subgraph "Output Stage"
        OUT["save_video_with_watermark"]
        RES["--result_dir"] --> OUT
        VRB["--verbose"] --> OUT
    end

    IMG --> PE
    AUD --> A2C
    PE --> A2C
    PE --> AFC
    A2C --> AFC
    AFC --> PP
    PP --> OUT
    F3D --> VIS --> OUT
```

Sources: [inference.py:15-94]()

## Best Practices

### For Full-Body Images

1. Use `--preprocess full` to preserve the entire original image
2. Use `--still` to maintain the original head pose 
3. Consider using `--enhancer gfpgan` for better face quality
4. If needed, use `--background_enhancer realesrgan` for overall video quality

### For Portrait Images

1. Use default `--preprocess crop` for focused facial animation
2. Adjust `--expression_scale` based on desired expression intensity
3. Consider reference videos with `--ref_eyeblink` for natural eye movements

### For Artistic Images

1. Use `--enhancer gfpgan` to improve face quality
2. Reduce `--expression_scale` to avoid exaggerated expressions
3. Use `--still` to minimize potentially unnatural head movements

Sources: [docs/best_practice.md:21-70]()

---

# Page: Expression Control

# Expression Control

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/best_practice.md
- docs/example_crop.gif
- docs/example_crop_still.gif
- src/audio2exp_models/audio2exp.py
- src/audio2pose_models/audio2pose.py
- src/test_audio2coeff.py

</details>



Expression control in SadTalker allows users to adjust how strongly the facial expressions are animated in response to the input audio. This page explains how expression control works in the SadTalker system and how to use it to achieve desired results. For information about controlling head pose and movement, see [Pose Control](#5.2).

## Overview of Expression Control in SadTalker

In SadTalker, facial expressions are automatically generated from audio input through a neural network model that translates audio features into facial movements. These expressions primarily control:

- Mouth movements (lips, jaw)
- Eye movements (blinking, narrowing)
- Eyebrow movements
- Other subtle facial muscle movements

The intensity of these expressions can be adjusted using the `--expression_scale` parameter, allowing for more subtle or more exaggerated facial animations.

Sources: [docs/best_practice.md:12-13]()

## How Expression Control Works

SadTalker processes audio into facial expressions through a two-step process:

```mermaid
flowchart LR
    subgraph "Audio Processing Pipeline"
        audio["Audio Input"] --> mel["Mel Spectrogram"]
        mel --> a2e["Audio2Exp Model"]
        a2e --> exp["Expression Coefficients (64D)"]
        exp --> scale["Expression Scaling"]
        scale --> final["Final Animation"]
    end
```

Sources: [src/audio2exp_models/audio2exp.py:6-39]()

1. **Audio feature extraction**: The input audio is converted into mel-spectrograms, which capture the frequency content of speech over time.

2. **Expression coefficient prediction**: The `Audio2Exp` model analyzes these audio features and predicts a 64-dimensional vector of expression coefficients for each frame.

3. **Expression scaling**: The predicted expression coefficients can be scaled by a factor to control their intensity.

4. **Animation rendering**: The scaled expression coefficients are combined with pose coefficients to create the final facial animation.

## Relationship Between Code Components

```mermaid
classDiagram
    class Audio2Coeff {
        +audio2exp_model
        +audio2pose_model
        +generate()
        +using_refpose()
    }
    
    class Audio2Exp {
        +netG
        +test()
    }
    
    class Audio2Pose {
        +audio_encoder
        +netG
        +netD_motion
        +test()
    }
    
    Audio2Coeff --> Audio2Exp : uses
    Audio2Coeff --> Audio2Pose : uses
    
    note for Audio2Exp "Handles expression\nprediction (64D)"
    note for Audio2Pose "Handles pose\nprediction (6D)"
```

Sources: [src/test_audio2coeff.py:25-67](), [src/audio2exp_models/audio2exp.py:6-39](), [src/audio2pose_models/audio2pose.py:7-94]()

## Using the Expression Scale Parameter

The `--expression_scale` parameter controls the intensity of facial expressions in the generated video. 

```
python inference.py --driven_audio <audio.wav> \
                   --source_image <image.jpg> \
                   --expression_scale <value>
```

Where:
- `<value>` is a floating-point number (default: 1.0)
- Values greater than 1.0 create stronger expressions
- Values less than 1.0 create more subtle expressions

### Expression Scale Reference Table

| Value | Effect | Recommended Use Case |
|-------|--------|---------------------|
| 0.0 | No facial expressions | When you only want head motion without facial expressions |
| 0.5 | Subtle expressions | For a more reserved, understated performance |
| 1.0 | Default expressions | Balanced, natural expressions for most use cases |
| 1.5 | Enhanced expressions | For more animated or dramatic content |
| 2.0+ | Exaggerated expressions | For highly emotional or cartoon-like performances |

Sources: [docs/best_practice.md:12-13]()

## How Expression Control Is Implemented

When generating animations, the expression coefficients are predicted by the `Audio2Exp` model and then processed in the `Audio2Coeff` class:

1. The audio features are processed in chunks of 10 frames at a time:

```mermaid
flowchart TB
    subgraph "Expression Coefficient Generation"
        audio["Audio Input"] --> split["Split Into 10-frame Chunks"]
        split --> process["Process Each Chunk"]
        process --> concat["Concatenate Results"]
        concat --> final["Final Expression Coefficients"]
    end
```

2. For each frame, a 64-dimensional vector is produced that controls various aspects of facial expression.

3. These expression coefficients are later combined with pose coefficients (6-dimensional vectors) to create the complete facial animation parameters.

Sources: [src/audio2exp_models/audio2exp.py:13-39](), [src/test_audio2coeff.py:76-96]()

## Expression vs. Pose Control

In SadTalker, facial animation is divided into two components:

| Component | Dimensions | Controls | Scaling Parameter |
|-----------|------------|----------|-------------------|
| Expression | 64 | Facial movements (lips, eyes, eyebrows) | `--expression_scale` |
| Pose | 6 | Head position and rotation | N/A (controlled separately) |

The final animation coefficients combine both expression and pose components:

```
coeffs_pred = torch.cat((exp_pred, pose_pred), dim=-1)  # Concatenated 70-dimensional vector
```

Sources: [src/test_audio2coeff.py:95-96]()

## Best Practices for Expression Control

### When to Use Higher Expression Scale

- **For emotional or dramatic content**: Speeches, performances, or dramatic readings may benefit from stronger expressions.
- **When the audio has a wide dynamic range**: Content with varying loudness and emphasis may look more natural with enhanced expressions.
- **For cartoon-like or stylized animations**: Non-photorealistic characters often use exaggerated expressions.

### When to Use Lower Expression Scale

- **For formal presentations**: Business or educational content typically uses more restrained expressions.
- **For subtle or serious content**: News reporting, documentary narration, or somber content may benefit from reduced expression intensity.
- **When combined with other motion effects**: If using reference pose videos or other animation techniques, lower expression scale may prevent overanimation.

### Combining with Other Parameters

For optimal results, consider how expression scale interacts with other SadTalker parameters:

- Use `--still` mode with appropriate expression scale to create a talking head with facial expressions but minimal head movement.
- When using `--ref_eyeblink` to borrow eye blink patterns from a reference video, adjust expression scale to ensure coherent animation.

Sources: [docs/best_practice.md:27-32]()

## Troubleshooting Expression Control

If facial expressions in your generated video appear unnatural:

1. **Too exaggerated**: Reduce the expression scale value.
2. **Too subtle**: Increase the expression scale value.
3. **Inconsistent movement**: Try using the `--still` mode to reduce head movement and focus on facial expressions.
4. **Poor lip sync**: Ensure your audio is clear and has minimal background noise.

Note that expression quality may also depend on the source image quality and facial features visibility.

---

# Page: Pose Control

# Pose Control

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/best_practice.md
- docs/changlelog.md
- docs/example_crop.gif
- docs/example_crop_still.gif
- src/audio2exp_models/audio2exp.py
- src/audio2pose_models/audio2pose.py
- src/audio2pose_models/audio_encoder.py
- src/test_audio2coeff.py

</details>



## Purpose and Scope

This document details how to control head pose and movement in videos generated by SadTalker. Pose control is a crucial aspect of creating realistic and expressive talking head videos, allowing users to manipulate the head orientation and movement patterns in the final output. For information about controlling facial expressions, see [Expression Control](#5.1).

## Overview of Pose Control in SadTalker

SadTalker represents head pose using a 6-dimensional vector that captures rotation and translation parameters. These parameters are predicted from the input audio and can be modified through various control mechanisms to achieve different stylistic effects.

```mermaid
flowchart TD
    subgraph "Pose Control Methods"
        A["Still Mode"] --> |"--still flag"| PM["Pose Movement"]
        B["Reference Pose"] --> |"--ref_pose flag"| PM
        C["Pose Style"] --> |"pose_style parameter"| PM
        D["Free-View Mode"] --> |"--input_yaw/pitch/roll"| PM
    end
    
    Audio["Audio Input"] --> AP["Audio2Pose Model"]
    AP --> Coeffs["Pose Coefficients"]
    PM --> Coeffs
    Coeffs --> |"indices 64:70"| Final["Final Animation"]
```

Sources: [src/test_audio2coeff.py:74-86](), [docs/best_practice.md:11-18]()

## Pose Representation

In SadTalker, head pose is represented as a 6-dimensional vector stored in the coefficients at indices 64:70. These parameters define:

1. Rotation (3 values): yaw, pitch, and roll
2. Translation (3 values): x, y, and z position

The pose parameters are initially predicted from the audio input by the Audio2Pose module and can be further modified through various control methods.

```mermaid
flowchart LR
    subgraph "3DMM Coefficients Structure"
        EXP["Expression\n(indices 0:64)"]
        POSE["Pose\n(indices 64:70)"]
    end
    
    subgraph "Pose Components"
        POSE --> YAW["Yaw\n(left-right)"]
        POSE --> PITCH["Pitch\n(up-down)"]
        POSE --> ROLL["Roll\n(tilt)"]
        POSE --> TX["Translation X"]
        POSE --> TY["Translation Y"] 
        POSE --> TZ["Translation Z"]
    end
```

Sources: [src/test_audio2coeff.py:110](), [src/audio2pose_models/audio2pose.py:28-29]()

## Available Pose Control Methods

### 1. Still Mode

Still mode minimizes head movement by maintaining the same pose parameters as the original input image. This is useful when you want facial expressions to change but want to keep the head mostly static.

**Usage:**
```bash
python inference.py --driven_audio <audio.wav> --source_image <image.jpg> --still
```

Sources: [docs/best_practice.md:12]()

### 2. Reference Pose Mode

This mode allows borrowing head movements from a reference video. The system extracts pose parameters from the reference video and applies them to the generated talking head.

**Usage:**
```bash
python inference.py --driven_audio <audio.wav> --source_image <image.jpg> --ref_pose <reference_video.mp4>
```

**Implementation:** The `using_refpose` method in `Audio2Coeff` class applies the reference pose by:
1. Loading pose coefficients from the reference video
2. Adjusting the sequence length if needed
3. Applying a relative transformation to preserve consistency with the source image

Sources: [src/test_audio2coeff.py:107-121](), [docs/best_practice.md:16]()

### 3. Pose Style Control

SadTalker can generate different pose styles through the `pose_style` parameter. This controls the characteristics of head movement generated by the Audio2Pose model.

The `pose_style` parameter is passed to the CVAE model which then conditions the head pose generation on this style class. The model is trained on different speaker styles, allowing it to mimic various speaking patterns.

Sources: [src/test_audio2coeff.py:84](), [src/audio2pose_models/audio2pose.py:30]()

### 4. Free-View Mode

Free-view mode enables generating novel viewpoints by manually specifying yaw, pitch, and roll angles. This allows creating 4D free-view talking heads from a single source image.

**Usage:**
```bash
python inference.py --driven_audio <audio.wav> --source_image <image.jpg> --input_yaw -20 30 10 --input_pitch 0 20 0 --input_roll 0 0 0
```

Each parameter takes a sequence of values that define the trajectory of head movement over time. For example, `--input_yaw -20 30 10` means the head yaw angle will change from -20 to 30 degrees and then to 10 degrees.

Sources: [docs/best_practice.md:17-18]()

## Technical Implementation

### Audio2Pose Pipeline

```mermaid
sequenceDiagram
    participant A as "Audio Input"
    participant AE as "AudioEncoder"
    participant G as "CVAE Generator"
    participant P as "Pose Predictor"
    
    A->>AE: "Input Mel Spectrogram"
    AE->>G: "Audio Embeddings"
    Note over G: "Conditional Variational Autoencoder"
    G->>P: "Generate Pose Motion"
    P->>P: "Apply Smoothing Filter\n(Savgol Filter)"
    Note over P: "Final Pose Coefficients"
```

The Audio2Pose component processes audio to generate head pose motion using the following steps:

1. **Audio Encoding**: The input audio is converted to mel spectrograms and encoded by the `AudioEncoder` 
2. **Motion Generation**: The CVAE model (`netG`) generates pose motion from audio embeddings
3. **Style Application**: The generated motion is conditioned on the specified `pose_style`
4. **Smoothing**: A Savgol filter is applied to the generated pose to ensure smooth motion

Sources: [src/audio2pose_models/audio2pose.py:47-94](), [src/test_audio2coeff.py:85-93]()

### Reference Pose Implementation

When using reference pose mode, SadTalker applies the following transformation to the predicted coefficients:

```
coeffs_pred_numpy[:, 64:70] = coeffs_pred_numpy[:, 64:70] + (refpose_coeff[:num_frames, :] - refpose_coeff[0:1, :])
```

This preserves the relative motion from the reference video while maintaining consistency with the source image's initial pose. If the reference video is shorter than the generated sequence, it is either repeated or extended as needed.

Sources: [src/test_audio2coeff.py:107-121]()

## Usage Examples and Best Practices

### Example 1: Still Mode with Comparison

| Mode | Command | Effect |
|------|---------|--------|
| Normal | `python inference.py --driven_audio audio.wav --source_image image.jpg` | Natural head movement based on audio |
| Still | `python inference.py --driven_audio audio.wav --source_image image.jpg --still` | Minimal head movement, focus on facial expressions |

### Example 2: Free-View Animation

For creative applications, try combining different angle trajectories:

| Parameter | Example Values | Effect |
|-----------|---------------|--------|
| `--input_yaw` | `-30 0 30` | Head turns from left to center to right |
| `--input_pitch` | `0 20 0` | Head tilts up and then back down |
| `--input_roll` | `0 0 15` | Head gradually tilts to the side |

### Recommended Settings for Different Scenarios

| Scenario | Recommended Settings |
|----------|---------------------|
| Interview-style | `--pose_style 0` for subtle movements |
| Energetic presentation | Higher `pose_style` values for more animated movements |
| Precise control | Use `--ref_pose` with a video showing desired head movement |
| Portrait mode | `--still` combined with `--preprocess crop` |
| Full body animation | `--still` combined with `--preprocess full` |

Sources: [docs/best_practice.md:25-49]()

## Advanced Configuration

### Combining with Other Features

Pose control can be effectively combined with other SadTalker features:

1. **With Expression Control**: Use `--expression_scale` together with pose control to manage both aspects of animation
2. **With Enhancers**: Add `--enhancer gfpgan` or `--background_enhancer realesrgan` for higher quality results
3. **With Reference Eye Blink**: Add `--ref_eyeblink` to borrow eye blinks from another video

### Limitations and Considerations

- Extreme pose angles might result in artifacts or unrealistic rendering
- The quality of pose control is dependent on the quality of the original face extraction
- For full-body images, use `--preprocess full` with `--still` for better results
- Neural rendering quality decreases as the head deviates significantly from the original pose

Sources: [docs/best_practice.md:11-18](), [docs/best_practice.md:43-49]()

## Implementation Details

The pose control system uses a Conditional Variational Autoencoder (CVAE) architecture to generate pose movements from audio features. The prediction happens in batches to handle long sequences efficiently:

1. The audio is processed in chunks of predefined sequence length
2. For each chunk, the model generates corresponding pose motion
3. The results are concatenated to form the full motion sequence
4. A smoothing filter is applied to ensure natural transitions

The implementation is divided between:
- `Audio2Pose` class: Main interface for translating audio to pose motion
- `CVAE` model: Generates diverse but realistic head movements
- `Audio2Coeff` class: Coordinates both expression and pose generation

Sources: [src/audio2pose_models/audio2pose.py:7-94](), [src/test_audio2coeff.py:25-123]()

---

# Page: Examples and Demos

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

# Page: Troubleshooting

# Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- scripts/download_models.sh
- scripts/test.sh

</details>



This guide addresses common issues you may encounter when using SadTalker. It provides solutions to installation problems, runtime errors, and quality issues with generated videos. For information about best practices and configuration tips, see [Advanced Configuration](#5).

## Common Issues Overview

The following diagram illustrates the most common issues categorized by the stage in which they occur:

```mermaid
flowchart TD
    subgraph "Common SadTalker Issues"
        A["Installation Issues"] --> A1["Dependency Errors"]
        A --> A2["CUDA Compatibility"]
        A --> A3["Model Download Failures"]
        
        B["Runtime Issues"] --> B1["Face Detection Failures"]
        B --> B2["Out of Memory Errors"]
        B --> B3["Audio Processing Errors"]
        B --> B4["Video Generation Failures"]
        
        C["Output Quality Issues"] --> C1["Poor Lip Sync"]
        C --> C2["Visual Artifacts"]
        C --> C3["Low Resolution"]
        C --> C4["Face Distortion"]
    end
```

Sources: [README.md:1-296]()

## 1. Installation Issues

### 1.1 Dependency Installation Errors

| Issue | Possible Cause | Solution |
|-------|---------------|----------|
| `ModuleNotFoundError: No module named 'X'` | Missing Python package | Run `pip install -r requirements.txt` again |
| CUDA-related errors | Incompatible CUDA version | Use the specific torch version mentioned in installation instructions |
| FFmpeg missing | System doesn't have FFmpeg installed | Install FFmpeg using OS-specific commands as mentioned in README |

**For PyTorch CUDA errors**, make sure to install the correct version:

```bash
pip install torch==1.12.1+cu113 torchvision==0.13.1+cu113 torchaudio==0.12.1 --extra-index-url https://download.pytorch.org/whl/cu113
```

**Common Windows installation issues:**
- Python not in PATH: Make sure to check "Add Python to PATH" during installation
- FFmpeg not installed: Follow the instructions in the README to install FFmpeg

Sources: [README.md:85-126]()

### 1.2 Model Download Issues

If you encounter issues downloading the models:

```mermaid
flowchart TD
    A["Model Download Issue"] --> B{"Error Type?"}
    B -->|"Network Error"| C["Try Alternative Download Sources"]
    B -->|"Disk Space Error"| D["Free up at least 2GB space"]
    B -->|"Incomplete Download"| E["Delete partial files and retry"]
    
    C --> C1["GitHub Releases"]
    C --> C2["Google Drive"]
    C --> C3["Baidu Cloud"]
    
    E --> E1["Manually download & place in checkpoints/"]
```

SadTalker provides multiple download sources:
1. GitHub Releases
2. Google Drive
3. Baidu Cloud (with password: `sadt`)

If the script fails, try downloading the models manually and place them in the correct directories:
- Main models go in `./checkpoints/`
- GFPGAN models go in `./gfpgan/weights/`

Sources: [README.md:132-156](), [scripts/download_models.sh:1-33]()

## 2. Runtime Errors

### 2.1 Face Detection Failures

If SadTalker cannot detect a face in your image:

| Issue | Solution |
|-------|----------|
| No face detected | Use an image with a clearer, frontal view of the face |
| Multiple faces detected | Crop your image to include only the target face |
| Face too small | Use the `--preprocess resize` or `--preprocess full` option |

Try different preprocessing modes:
```bash
python inference.py --driven_audio audio.wav --source_image image.jpg --preprocess full
```

For full body images, use the appropriate settings:
```bash
python inference.py --driven_audio audio.wav --source_image image.jpg --preprocess full --still
```

Sources: [README.md:229-241](), [scripts/test.sh:1-22]()

### 2.2 Memory-Related Errors

```mermaid
flowchart TD
    A["Out of Memory Error"] --> B{"Error Location?"}
    B -->|"During Face Processing"| C["Lower Image Resolution"]
    B -->|"During Video Generation"| D["Reduce Batch Size"]
    B -->|"With Enhancer"| E["Disable Enhancer"]
    
    C --> F["Use --size 256 instead of 512"]
    D --> G["Use Shorter Audio Clips"]
    E --> H["Remove --enhancer flag"]
```

Memory errors commonly occur with:
- High-resolution images
- Long audio clips
- Using enhancement options

Solutions:
1. Use `--size 256` instead of `512`
2. Process shorter audio clips
3. Disable enhancers with large images
4. Close other GPU-intensive applications

Sources: [README.md:229-241](), [scripts/test.sh:17-18]()

### 2.3 Audio Processing Errors

If you encounter issues with audio processing:

| Issue | Solution |
|-------|----------|
| Unsupported audio format | Convert your audio to WAV format using tools like FFmpeg |
| Audio too long | Split long audio files into shorter segments |
| Audio file not found | Check file path and ensure audio file exists |

Ensure your audio file:
- Is in a common format (WAV recommended)
- Has a reasonable length (under 1 minute for best results)
- Has clear speech content

Sources: [README.md:221-225]()

## 3. Output Quality Issues

### 3.1 Improving Video Quality

```mermaid
flowchart TD
    A["Poor Output Quality"] --> B{"Quality Issue Type"}
    B -->|"Face Artifacts"| C["Use GFPGAN Enhancer"]
    B -->|"Low Resolution"| D["Use Higher Resolution Models"]
    B -->|"Poor Lip Sync"| E["Check Audio Clarity"]
    B -->|"Unnatural Movement"| F["Try Different Mode"]
    
    C --> C1["Add --enhancer gfpgan"]
    D --> D1["Use --size 512"]
    E --> E1["Use Clear Audio with Distinct Speech"]
    F --> F1["Add --still for Less Movement"]
```

For enhancing output video quality:

1. Add face enhancement:
```bash
python inference.py --driven_audio audio.wav --source_image image.jpg --enhancer gfpgan
```

2. Use higher resolution:
```bash
python inference.py --driven_audio audio.wav --source_image image.jpg --size 512
```

3. For more natural full-body videos, use the `--still` flag:
```bash
python inference.py --driven_audio audio.wav --source_image image.jpg --preprocess full --still
```

Sources: [README.md:229-241](), [scripts/test.sh:20-21]()

### 3.2 Lip Synchronization Issues

If the generated video has poor lip synchronization:

1. Check that your audio has clear, well-articulated speech
2. Try using the `--ref_eyeblink` option to use reference video for eye blinks
3. Use shorter audio clips for better synchronization
4. Ensure the face in the source image is clearly visible and frontal

Sources: [README.md:229-241]()

## 4. Platform-Specific Issues

### 4.1 Windows-Specific Issues

| Issue | Solution |
|-------|----------|
| CUDA initialization failed | Update GPU drivers to the latest version |
| DLL load failed | Install Visual C++ Redistributable |
| FFmpeg errors | Ensure FFmpeg is correctly added to PATH |

On Windows, you can run `start.bat` instead of manually invoking Python scripts to automatically handle environment setup.

Sources: [README.md:115-122]()

### 4.2 macOS-Specific Issues

For Apple Silicon Macs:
- Follow the specific installation guide for macOS in the documentation
- Be aware that performance may be limited without CUDA support
- Consider using smaller models and lower resolutions

Sources: [README.md:124-126]()

### 4.3 Docker/WSL Issues

If you're using Docker or WSL:
- Ensure GPU passthrough is properly configured
- Mount volumes correctly to access input/output files
- Refer to the additional installation tutorials in the documentation

Sources: [README.md:128-130]()

## 5. Advanced Debugging

```mermaid
flowchart TD
    A["Persistent Issue"] --> B["Identify Failing Component"]
    B --> C{"Component Type"}
    
    C -->|"Face Detection"| D["Check Face Detection Models"]
    C -->|"Audio Processing"| E["Check Audio2Coeff Models"]
    C -->|"Video Generation"| F["Check Animation Models"]
    C -->|"Enhancement"| G["Check GFPGAN Models"]
    
    D --> D1["Check gfpgan/weights/detection_Resnet50_Final.pth"]
    D --> D2["Check gfpgan/weights/alignment_WFLW_4HG.pth"]
    
    E --> E1["Check mapping_00109-model.pth.tar"]
    E --> E2["Check mapping_00229-model.pth.tar"]
    
    F --> F1["Check SadTalker_V0.0.2_256.safetensors or 512"]
    
    G --> G1["Check gfpgan/weights/GFPGANv1.4.pth"]
    
    D1 --> H["Reinstall Models"]
    D2 --> H
    E1 --> H
    E2 --> H
    F1 --> H
    G1 --> H
```

For advanced troubleshooting:

1. Check if all model files are present in correct locations
2. Verify model checksums if download issues are suspected
3. Check GPU CUDA compatibility with `nvidia-smi` and `torch.cuda.is_available()`
4. Review logs to identify which component is failing

Sources: [scripts/download_models.sh:16-31]()

## 6. Getting Help

If you've tried the solutions in this guide and still encounter issues:

1. Check existing GitHub issues at [OpenTalker/SadTalker](https://github.com/OpenTalker/SadTalker/issues)
2. Join the Discord server linked in the README for community support
3. When reporting issues, include:
   - Complete error message
   - Your environment details (OS, GPU, CUDA version)
   - Steps to reproduce the problem

Sources: [README.md:78-81]()

## 7. Common Error Messages and Solutions

| Error Message | Likely Cause | Solution |
|---------------|-------------|----------|
| `No module named 'facexlib'` | Incomplete installation | `pip install -r requirements.txt` |
| `CUDA out of memory` | Insufficient GPU memory | Use smaller image size or disable enhancer |
| `No face detected` | Face detection failure | Try different image or preprocessing mode |
| `Error: ffmpeg not found` | FFmpeg missing | Install FFmpeg following README instructions |
| `FileNotFoundError: [Errno 2] No such file or directory` | Missing model files | Ensure all models are downloaded |
| `RuntimeError: CUDA error: device-side assert triggered` | CUDA version mismatch | Install correct PyTorch version for your CUDA |

Remember to check if all required models are properly downloaded before running SadTalker. Most runtime errors stem from missing or corrupted model files.

Sources: [README.md:78-81](), [scripts/download_models.sh:16-31]()

---

# Page: Development and Extension

# Development and Extension

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- cog.yaml
- docs/sadtalker_logo.png
- predict.py

</details>



This document provides comprehensive information for developers who want to modify or extend the SadTalker codebase. It covers the system architecture from a development perspective, details the key extension points, and provides guidelines for implementing new features or customizing existing ones.

For information on using SadTalker's various interfaces, see [Usage](#3). For understanding the system architecture from a user's perspective, see [System Architecture](#4).

## Development Environment Setup

Before extending SadTalker, you need to set up a proper development environment. SadTalker requires specific dependencies and pre-trained models to function correctly.

### Dependencies

SadTalker relies on several key Python packages:

| Category | Key Dependencies |
|----------|-----------------|
| Core ML | PyTorch, torchvision, torchaudio |
| Image Processing | scikit-image, basicsr, kornia |
| Face Processing | face_alignment, facexlib, gfpgan |
| Audio Processing | librosa, resampy, pydub |
| Video Processing | imageio, imageio-ffmpeg, av |
| Utilities | tqdm, yacs, joblib, scipy |

You can examine the specific versions required in the dependency files:

Sources: [cog.yaml:9-30](), [predict.py:1-11]()

### Development Installation

To set up a development environment:

1. Clone the repository
2. Install the dependencies using `pip install -r requirements.txt`
3. Download the pre-trained models using `bash scripts/download_models.sh`
4. Set up any IDE-specific configurations (e.g., VSCode settings)

## System Architecture for Developers

The SadTalker system consists of four main processing components that work together to generate talking face animations. Each component is implemented as separate Python classes with well-defined interfaces.

### Core Components and Code Architecture

The following diagram maps the conceptual components to their code implementations:

```mermaid
graph TB
    subgraph "Code Architecture"
        direction TB
        
        subgraph "Preprocessing"
            CropAndExtract["CropAndExtract Class<br>(src/utils/preprocess.py)"]
        end
        
        subgraph "Audio Processing"
            Audio2Coeff["Audio2Coeff Class<br>(src/test_audio2coeff.py)"]
            A2P["Audio2Pose Networks"]
            A2E["Audio2Expression Networks"]
        end
        
        subgraph "Animation"
            AnimateFromCoeff["AnimateFromCoeff Class<br>(src/facerender/animate.py)"]
            Generator["SPADE Generator"]
        end
        
        subgraph "Post-processing"
            paste_pic["paste_pic function<br>(src/facerender/animate.py)"]
            FaceEnhancer["Face Enhancer<br>(GFPGAN/RestoreFormer)"]
        end
        
        Interface --> CropAndExtract
        CropAndExtract --> Audio2Coeff
        CropAndExtract --> AnimateFromCoeff
        Audio2Coeff --> A2P
        Audio2Coeff --> A2E
        A2P --> AnimateFromCoeff
        A2E --> AnimateFromCoeff
        AnimateFromCoeff --> Generator
        Generator --> paste_pic
        paste_pic --> FaceEnhancer
        
        subgraph "Interface Layer"
            Interface["inference.py / app_sadtalker.py / predict.py"]
        end
    end
```

Sources: [predict.py:16-42](), [src/utils/preprocess.py](), [src/test_audio2coeff.py](), [src/facerender/animate.py]()

### Data Flow Implementation

The following diagram shows how data flows through the system with specific code objects:

```mermaid
flowchart LR
    subgraph "Input Processing"
        pic_path["pic_path (image path)"]
        audio_path["audio_path (audio path)"]
        preprocess["preprocess (crop/full/resize)"]
    end
    
    subgraph "Face Processing Pipeline"
        first_coeff_path["first_coeff_path (3DMM coeffs)"]
        crop_pic_path["crop_pic_path (cropped image)"]
        crop_info["crop_info (position data)"]
        CropAndExtract["preprocess_model.generate()"]
    end
    
    subgraph "Audio Processing"
        batch["get_data() batch"]
        still["still parameter"]
        pose_style["pose_style parameter"]
        coeff_path["coeff_path (motion coeffs)"]
        Audio2Coeff["audio_to_coeff.generate()"]
    end
    
    subgraph "Animation Generation"
        facerender_data["get_facerender_data()"]
        AnimateFromCoeff["animate_from_coeff.generate()"]
    end
    
    subgraph "Enhancement"
        enhancer["enhancer (GFPGAN/RestoreFormer)"]
        background_enhancer["background_enhancer"]
    end
    
    pic_path --> CropAndExtract
    audio_path --> batch
    preprocess --> CropAndExtract
    
    CropAndExtract --> first_coeff_path
    CropAndExtract --> crop_pic_path
    CropAndExtract --> crop_info
    
    first_coeff_path --> batch
    audio_path --> batch
    batch --> Audio2Coeff
    pose_style --> Audio2Coeff
    still --> batch
    
    Audio2Coeff --> coeff_path
    
    coeff_path --> facerender_data
    crop_pic_path --> facerender_data
    first_coeff_path --> facerender_data
    
    facerender_data --> AnimateFromCoeff
    crop_info --> AnimateFromCoeff
    enhancer --> AnimateFromCoeff
    background_enhancer --> AnimateFromCoeff
    
    AnimateFromCoeff --> results["output video"]
```

Sources: [predict.py:44-169]()

## Extension Points

SadTalker is designed with several extension points for developers to customize or enhance functionality.

### User Interface Extensions

SadTalker provides multiple interfaces (CLI, Gradio WebUI, Stable Diffusion WebUI Extension, and Colab Notebook). You can create new interfaces by following the pattern in the existing ones:

```mermaid
graph TB
    subgraph "Interface Extension Points"
        direction TB
        
        SadTalkerCore["SadTalker Core Pipeline"]
        
        CLI["inference.py<br>(Command Line Interface)"]
        WebUI["app_sadtalker.py<br>(Gradio Web Interface)"]
        SDExtension["scripts/extension.py<br>(SD WebUI Extension)"]
        Colab["quick_demo.ipynb<br>(Colab Interface)"]
        CustomUI["Your Custom Interface"]
        
        CLI --> |"uses"| SadTalkerCore
        WebUI --> |"uses"| SadTalkerCore
        SDExtension --> |"uses"| SadTalkerCore
        Colab --> |"uses"| SadTalkerCore
        CustomUI --> |"uses"| SadTalkerCore
        
        GenericAPI["predict.py<br>(Cog API Interface)"]
        GenericAPI --> |"uses"| SadTalkerCore
    end
```

Sources: [predict.py:16-169]()

### Component Extension Points

The main extension points in the SadTalker pipeline:

```mermaid
flowchart TD
    subgraph "Extension Points"
        direction TB
        
        subgraph "1. Preprocessing Extensions"
            EP1["Face Detection Methods<br>(CropAndExtract class)"]
            EP2["3DMM Coefficient Extraction<br>(Deep3DFaceReconstruction)"]
        end
        
        subgraph "2. Audio Processing Extensions"
            EP3["Audio Feature Extraction<br>(Audio2Coeff class)"]
            EP4["Pose Generation<br>(Audio2Pose Networks)"]
            EP5["Expression Generation<br>(Audio2Expression Networks)"]
        end
        
        subgraph "3. Animation Extensions"
            EP6["Animation Generator<br>(AnimateFromCoeff class)"]
            EP7["Video Generation<br>(SPADE Generator)"]
        end
        
        subgraph "4. Post-processing Extensions"
            EP8["Face Enhancement<br>(GFPGAN/RestoreFormer)"]
            EP9["Background Processing<br>(paste_pic function)"]
        end
    end
```

Sources: [predict.py:16-42](), [predict.py:44-169]()

## Customizing Preprocessing

The preprocessing step handles face detection, cropping, and 3DMM coefficient extraction. You can extend it by:

1. Modifying face detection algorithms
2. Adding new landmark detection methods
3. Customizing 3DMM coefficient extraction

The main class for preprocessing is `CropAndExtract` in [src/utils/preprocess.py]().

### Key Customization Points:

- Face detection model replacement
- Landmark detection algorithm customization
- 3DMM parameter extraction tuning

## Extending Audio Processing

Audio processing converts audio input into facial movement coefficients. Key extension points:

1. Audio feature extraction methods
2. Pose generation networks (Audio2Pose)
3. Expression generation networks (Audio2Expression)

The main class for audio processing is `Audio2Coeff` in [src/test_audio2coeff.py]().

### Example: Adding Custom Audio Features

To add custom audio features:

1. Extend the audio feature extraction in `Audio2Coeff`
2. Modify the pose and expression generation networks
3. Update the coefficient generation process

## Customizing Animation Generation

The animation step generates video frames from motion coefficients and the source image. Key extension points:

1. Animation generator algorithms
2. Video frame generation techniques
3. Motion rendering enhancements

The main class for animation is `AnimateFromCoeff` in [src/facerender/animate.py]().

## Enhancing Post-processing

Post-processing improves the quality of generated videos. Key extension points:

1. Face enhancement models (GFPGAN/RestoreFormer)
2. Background processing
3. Video compilation techniques

The main function for post-processing is `paste_pic` in [src/facerender/animate.py]().

## API Integration

SadTalker can be integrated with other systems through its API. The `predict.py` file provides a Cog-compatible API that can be adapted for other integration needs.

### Example API Integration Architecture

```mermaid
graph LR
    subgraph "API Integration"
        Client["External Client"]
        API["Predictor Class<br>(predict.py)"]
        
        subgraph "SadTalker Core"
            Preprocess["preprocess_model<br>(CropAndExtract)"]
            AudioProc["audio_to_coeff<br>(Audio2Coeff)"]
            Animate["animate_from_coeff<br>(AnimateFromCoeff)"]
        end
        
        Client --> |"Request"| API
        API --> |"setup()"| SadTalker
        API --> |"predict()"| Preprocess
        Preprocess --> AudioProc
        AudioProc --> Animate
        Animate --> |"Response"| API
        API --> |"Video"| Client
    end
```

Sources: [predict.py:16-169]()

## Development Guidelines

When extending SadTalker, follow these guidelines:

1. **Dependency Management**: Maintain compatibility with the specific versions listed in `cog.yaml` or `requirements.txt`
2. **Model Weights**: Ensure custom models have compatible weight formats
3. **Processing Pipeline**: Preserve the overall pipeline structure while extending specific components
4. **Performance Optimization**: Consider GPU memory usage and processing time in your extensions
5. **Interface Consistency**: Maintain consistent parameter naming and functionality across interfaces

### Development Workflow

A typical development workflow for extending SadTalker:

1. Set up the development environment
2. Identify the component to extend
3. Create a subclass or modified version of the component
4. Test the modified component with the existing pipeline
5. Integrate the modified component into the full system
6. Test the full system with various inputs

## Troubleshooting Development Issues

Common issues during development and their solutions:

| Issue | Possible Solution |
|-------|------------------|
| CUDA out of memory | Reduce batch size or model complexity |
| Missing model files | Run download_models.sh or check paths in config files |
| Dependency conflicts | Use virtual environments with specific versions |
| Image preprocessing errors | Check image format and face detection parameters |
| Audio processing errors | Verify audio format and sampling rate |

## Conclusion

SadTalker offers a flexible architecture with well-defined extension points for customization. By understanding the component interactions and data flow, developers can effectively extend or modify the system to meet specific requirements.

For further questions or issues, refer to the system architecture documentation ([System Architecture](#4)) or troubleshooting guide ([Troubleshooting](#7)).