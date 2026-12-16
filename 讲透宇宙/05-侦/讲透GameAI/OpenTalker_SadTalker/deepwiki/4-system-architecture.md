<!-- source: DeepWiki mcp.deepwiki.com · repo OpenTalker/SadTalker · page 4 System Architecture · fetched 2026-11-12 -->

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

