<!-- source: DeepWiki mcp.deepwiki.com · repo OpenTalker/SadTalker · page 1 Overview · fetched 2026-11-12 -->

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

