# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



SAM2 (Segment Anything Model 2) is a foundation model for promptable visual segmentation designed to work with both images and videos. This document provides a high-level introduction to the SAM2 system architecture, its core components, and its capabilities.

For detailed installation instructions, see [Installation](#2). For usage guides, see [Using SAM2 for Image Segmentation](#5) and [Using SAM2 for Video Segmentation](#6).

## Purpose and Scope

SAM2 extends the original Segment Anything Model with video segmentation capabilities while maintaining all the original image segmentation functionality. The system uses a transformer architecture with streaming memory for real-time video processing. Key innovations include:

- Treating images as single-frame videos for architectural consistency
- Memory-augmented design for tracking objects in videos
- Multiple prompt types (points, boxes, masks) for flexible segmentation
- Various model sizes to accommodate different performance needs
- Real-time video processing with optimization options

Sources: [README.md:10-11]()

## System Architecture Overview

SAM2's architecture consists of several key components arranged in a hierarchical structure:

```mermaid
graph TD
    subgraph "Core Components"
        SAM2Base["SAM2Base"] --> SAM2ImagePredictor["SAM2ImagePredictor"]
        SAM2Base --> SAM2VideoPredictor["SAM2VideoPredictor"]
        SAM2VideoPredictor --> SAM2VideoPredictorVOS["SAM2VideoPredictorVOS"]
        SAM2ImagePredictor --> SAM2AutomaticMaskGenerator["SAM2AutomaticMaskGenerator"]
    end
    
    subgraph "Model Building"
        build_sam2["build_sam2()"] --> SAM2Base
        build_sam2_video_predictor["build_sam2_video_predictor()"] --> SAM2VideoPredictor
        build_sam2_video_predictor --> SAM2VideoPredictorVOS
    end
    
    subgraph "Loading Methods"
        local_ckpt["Local Checkpoint"] --> build_sam2
        local_ckpt --> build_sam2_video_predictor
        hf_models["Hugging Face Models"] --> from_pretrained["from_pretrained()"]
        from_pretrained --> SAM2ImagePredictor
        from_pretrained --> SAM2VideoPredictor
    end
```

Sources: [README.md:32-39](), [README.md:124-158]()

## Core Components and Functionality

The system is built around these main components:

| Component | Purpose | Typical Usage |
|-----------|---------|---------------|
| **SAM2Base** | The foundational model containing image encoder, memory systems, and decoders | Not used directly by end users |
| **SAM2ImagePredictor** | Interface for image segmentation tasks | Static image segmentation with various prompts |
| **SAM2VideoPredictor** | Interface for video segmentation and tracking | Multi-object tracking with memory-based propagation |
| **SAM2VideoPredictorVOS** | Optimized video predictor with `torch.compile` support | Performance-critical video applications |
| **SAM2AutomaticMaskGenerator** | Unsupervised segmentation generator | Automatic segmentation without user prompts |

Sources: [README.md:76-93](), [README.md:101-122]()

## Data Flow in SAM2

```mermaid
flowchart LR
    subgraph "Image Segmentation Flow"
        direction LR
        img["Input Image"] --> img_transform["Transform Image"]
        img_transform --> img_embed["Compute Image Embedding"]
        img_embed --> add_prompts["Add Prompts (Points/Box/Mask)"]
        add_prompts --> generate_masks["Generate Masks"]
        generate_masks --> output_masks["Output Segmentation Masks"]
    end
    
    subgraph "Video Segmentation Flow"
        direction LR
        vid["Input Video"] --> init_state["Initialize State"]
        init_state --> add_vid_prompts["Add Prompts on Key Frame"]
        add_vid_prompts --> mem_encode["Memory Encoding"]
        mem_encode --> propagate["Propagate Through Video"]
        propagate --> tracked_masks["Output Tracked Masks"]
    end
```

Sources: [README.md:76-93](), [README.md:101-122]()

## Model Variants

SAM2 comes in multiple model sizes to accommodate different performance and resource constraints:

| Model | Parameters | Speed (FPS) | Use Case |
|-------|------------|-------------|----------|
| **Tiny** | 38.9M | ~91 | Resource-constrained environments, mobile applications |
| **Small** | 46M | ~85 | Balanced performance for standard applications |
| **Base-Plus** | 80.8M | ~64 | Higher accuracy with reasonable speed |
| **Large** | 224.4M | ~40 | Maximum accuracy for demanding applications |

Sources: [README.md:162-171]()

## Implementation and Code Structure

The SAM2 codebase is organized around several key classes that implement the architecture described above:

```mermaid
classDiagram
    class SAM2Base {
        +image_encoder
        +memory_attention
        +memory_encoder
        +sam_prompt_encoder
        +sam_mask_decoder
        +forward_image()
        +track_step()
    }
    
    class SAM2ImagePredictor {
        +SAM2Base model
        +set_image()
        +predict()
    }
    
    class SAM2VideoPredictor {
        +SAM2Base model
        +init_state()
        +add_new_points_or_box()
        +add_new_mask()
        +propagate_in_video()
    }
    
    class SAM2VideoPredictorVOS {
        +_compile_all_components()
    }
    
    class SAM2AutomaticMaskGenerator {
        +SAM2Base model
        +generate()
    }
    
    SAM2Base <|-- SAM2ImagePredictor : uses
    SAM2Base <|-- SAM2VideoPredictor : uses
    SAM2VideoPredictor <|-- SAM2VideoPredictorVOS : extends
    SAM2ImagePredictor <|-- SAM2AutomaticMaskGenerator : extends
```

Sources: [README.md:76-93](), [README.md:101-122]()

## Usage Patterns

### Image Segmentation

```python
# Basic image segmentation workflow
import torch
from sam2.build_sam import build_sam2
from sam2.sam2_image_predictor import SAM2ImagePredictor

checkpoint = "./checkpoints/sam2.1_hiera_large.pt"
model_cfg = "configs/sam2.1/sam2.1_hiera_l.yaml"
predictor = SAM2ImagePredictor(build_sam2(model_cfg, checkpoint))

with torch.inference_mode(), torch.autocast("cuda", dtype=torch.bfloat16):
    predictor.set_image(your_image)
    masks, _, _ = predictor.predict(input_prompts)
```

Sources: [README.md:76-93]()

### Video Segmentation

```python
# Basic video segmentation workflow
import torch
from sam2.build_sam import build_sam2_video_predictor

checkpoint = "./checkpoints/sam2.1_hiera_large.pt"
model_cfg = "configs/sam2.1/sam2.1_hiera_l.yaml"
predictor = build_sam2_video_predictor(model_cfg, checkpoint)

with torch.inference_mode(), torch.autocast("cuda", dtype=torch.bfloat16):
    state = predictor.init_state(your_video)
    
    # Add prompts (points or box)
    frame_idx, object_ids, masks = predictor.add_new_points_or_box(state, your_prompts)
    
    # Propagate through video
    for frame_idx, object_ids, masks in predictor.propagate_in_video(state):
        # Process masks for each frame
        pass
```

Sources: [README.md:101-122]()

## Key Features

1. **Unified Architecture**: Single framework handling both images and videos
2. **Flexible Prompting**: Supports point, box, and mask prompts for guided segmentation
3. **Multi-object Tracking**: Tracks multiple objects simultaneously through video frames
4. **Performance Optimization**: Supports `torch.compile` for accelerated video processing
5. **Model Sizes**: Multiple checkpoints to accommodate different computational requirements
6. **Hugging Face Integration**: Native support for loading models from Hugging Face Hub

Sources: [README.md:10-11](), [README.md:76-93](), [README.md:101-122](), [README.md:124-158]()

## Recent Updates

The latest version (SAM 2.1) includes:
- Improved model checkpoints with better performance
- Full model compilation for significant VOS (Video Object Segmentation) speedup
- Updated `SAM2VideoPredictor` with independent per-object inference
- Support for multi-object tracking and adding new objects after tracking starts

Sources: [README.md:15-28]()

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [INSTALL.md](INSTALL.md)
- [sam2/modeling/sam/transformer.py](sam2/modeling/sam/transformer.py)
- [setup.py](setup.py)

</details>



This document provides comprehensive instructions for installing and setting up the SAM2 (Segment Anything Model 2) system for image and video segmentation. For information about the general system architecture and components, see [Core Architecture](#3).

## System Requirements

Before installing SAM2, ensure your system meets these requirements:

- **Operating System**: Linux (recommended)
  - If using Windows, it's strongly recommended to use Windows Subsystem for Linux (WSL) with Ubuntu
- **Python**: Version ≥ 3.10
- **PyTorch**: Version ≥ 2.5.1 with matching torchvision
  - Install them together from https://pytorch.org to ensure compatibility
- **CUDA Toolkit**: Version matching your PyTorch CUDA version (typically CUDA 12.1)

Note that older versions of Python or PyTorch may work, but the versions above are strongly recommended to provide all features such as `torch.compile`.

Sources: [INSTALL.md:4-8]()

## Installation Process

```mermaid
flowchart TD
    subgraph "Preparation"
        requirements["System Requirements Check"]
        git["Clone Repository"]
    end
    
    subgraph "Installation Options"
        basicInstall["Basic Installation<br>pip install -e ."]
        notebookInstall["With Notebooks<br>pip install -e .[notebooks]"]
        demoInstall["With Interactive Demo<br>pip install -e .[interactive-demo]"]
        devInstall["With Development Tools<br>pip install -e .[dev]"]
    end
    
    subgraph "CUDA Extension"
        cudaYes["Build CUDA Extension<br>(Default)"]
        cudaNo["Skip CUDA Extension<br>SAM2_BUILD_CUDA=0"]
        buildError["Allow Build Errors<br>(Default)"]
        buildStrict["Raise Build Errors<br>SAM2_BUILD_ALLOW_ERRORS=0"]
    end
    
    subgraph "Verification"
        importTest["Import Test<br>import sam2"]
        modelLoad["Load Model Test"]
    end
    
    requirements --> git
    git --> basicInstall
    git --> notebookInstall
    git --> demoInstall
    git --> devInstall
    
    basicInstall --> cudaYes
    notebookInstall --> cudaYes
    demoInstall --> cudaYes
    devInstall --> cudaYes
    
    basicInstall --> cudaNo
    notebookInstall --> cudaNo
    demoInstall --> cudaNo
    devInstall --> cudaNo
    
    cudaYes --> buildError
    cudaYes --> buildStrict
    
    buildError --> importTest
    buildStrict --> importTest
    cudaNo --> importTest
    
    importTest --> modelLoad
```

Sources: [INSTALL.md:10-20](), [setup.py:24-65]()

## Basic Installation

To install SAM2:

1. Clone the repository:
   ```bash
   git clone https://github.com/facebookresearch/sam2.git
   cd sam2
   ```

2. Install the package with notebook dependencies:
   ```bash
   pip install -e ".[notebooks]"
   ```

The `-e` flag installs the package in development mode, allowing you to modify the code without reinstalling.

Sources: [INSTALL.md:10-13]()

## Installation Options

SAM2 provides several installation options for different use cases:

| Option | Command | Purpose |
|--------|---------|---------|
| Basic | `pip install -e .` | Core functionality only |
| Notebooks | `pip install -e ".[notebooks]"` | Includes dependencies for example notebooks |
| Interactive Demo | `pip install -e ".[interactive-demo]"` | Includes dependencies for the web demo |
| Development | `pip install -e ".[dev]"` | Includes development tools and testing dependencies |

Sources: [setup.py:34-65]()

## CUDA Extension

SAM2 includes a CUDA extension for post-processing operations (removing small holes and sprinkles in output masks). Understanding how this extension works and how to control its installation is important for optimal performance.

```mermaid
flowchart TD
    subgraph "CUDA Extension Building"
        install["Installation Process"]
        envCheck["Check Environment Variables<br>SAM2_BUILD_CUDA<br>SAM2_BUILD_ALLOW_ERRORS"]
        buildAttempt["Attempt to Build Extension<br>sam2/_C.so"]
        
        buildSuccess["Success:<br>Full Functionality"]
        buildFail["Failure:<br>Skip Post-processing"]
        
        rebuildOption["Rebuild Option<br>SAM2_BUILD_ALLOW_ERRORS=0"]
    end
    
    install --> envCheck
    envCheck -->|"SAM2_BUILD_CUDA=1 (default)"| buildAttempt
    envCheck -->|"SAM2_BUILD_CUDA=0"| buildFail
    
    buildAttempt -->|"Success"| buildSuccess
    buildAttempt -->|"Failure + SAM2_BUILD_ALLOW_ERRORS=1 (default)"| buildFail
    buildAttempt -->|"Failure + SAM2_BUILD_ALLOW_ERRORS=0"| errorStop["Stop Installation<br>with Error"]
    
    buildFail -->|"Need Post-processing"| rebuildOption
    rebuildOption --> install
```

Sources: [setup.py:67-153](), [INSTALL.md:15-37]()

### Controlling CUDA Extension Building

You can control the CUDA extension building behavior with environment variables:

- **Skip building the CUDA extension**:
  ```bash
  SAM2_BUILD_CUDA=0 pip install -e ".[notebooks]"
  ```

- **Force building the CUDA extension** (will raise errors if building fails):
  ```bash
  SAM2_BUILD_ALLOW_ERRORS=0 pip install -e ".[notebooks]"
  ```

Note: If the CUDA extension fails to build, you can still use SAM2 for both image and video applications. The post-processing step (removing small holes and sprinkles in the output masks) will be skipped, but this shouldn't affect the results in most cases.

Sources: [INSTALL.md:15-27]()

### Rebuilding the CUDA Extension

If you need to rebuild the CUDA extension after a failed build:

```bash
pip uninstall -y SAM-2 && \
rm -f ./sam2/*.so && \
SAM2_BUILD_ALLOW_ERRORS=0 pip install -v -e ".[notebooks]"
```

Sources: [INSTALL.md:28-33]()

## Dependencies Structure

The following diagram shows the key dependencies required for SAM2 installation:

```mermaid
flowchart TD
    subgraph "Core Dependencies"
        torch["torch>=2.5.1"]
        torchvision["torchvision>=0.20.1"]
        numpy["numpy>=1.24.4"]
        tqdm["tqdm>=4.66.1"]
        hydra["hydra-core>=1.3.2"]
        iopath["iopath>=0.1.10"]
        pillow["pillow>=9.4.0"]
    end
    
    subgraph "Optional Dependencies"
        subgraph "Notebooks [notebooks]"
            matplotlib["matplotlib>=3.9.1"]
            jupyter["jupyter>=1.0.0"]
            opencv1["opencv-python>=4.7.0"]
            decord1["eva-decord>=0.6.1"]
        end
        
        subgraph "Interactive Demo [interactive-demo]"
            flask["Flask>=3.0.3"]
            flaskCors["Flask-Cors>=5.0.0"]
            av["av>=13.0.0"]
            dataclassesJson["dataclasses-json>=0.6.7"]
            decord2["eva-decord>=0.6.1"]
            gunicorn["gunicorn>=23.0.0"]
            imagesize["imagesize>=1.4.1"]
            pycocotools1["pycocotools>=2.0.8"]
            strawberry["strawberry-graphql>=0.243.0"]
        end
        
        subgraph "Development [dev]"
            black["black==24.2.0"]
            usort["usort==1.0.2"]
            ufmt["ufmt==2.0.0b2"]
            fvcore["fvcore>=0.1.5.post20221221"]
            pandas["pandas>=2.2.2"]
            scikitImage["scikit-image>=0.24.0"]
            tensorboard["tensorboard>=2.17.0"]
            pycocotools2["pycocotools>=2.0.8"]
            tensordict["tensordict>=0.6.0"]
            opencv2["opencv-python>=4.7.0"]
            submitit["submitit>=1.5.1"]
        end
    end
    
    sam2["SAM2 Package"] --> Core["Core Dependencies"]
    Core --> torch
    Core --> torchvision
    Core --> numpy
    Core --> tqdm
    Core --> hydra
    Core --> iopath
    Core --> pillow
    
    sam2 -.-> Notebooks["Notebooks [notebooks]"]
    Notebooks --> matplotlib
    Notebooks --> jupyter
    Notebooks --> opencv1
    Notebooks --> decord1
    
    sam2 -.-> Demo["Interactive Demo [interactive-demo]"]
    Demo --> flask
    Demo --> flaskCors
    Demo --> av
    Demo --> dataclassesJson
    Demo --> decord2
    Demo --> gunicorn
    Demo --> imagesize
    Demo --> pycocotools1
    Demo --> strawberry
    
    sam2 -.-> Dev["Development [dev]"]
    Dev --> black
    Dev --> usort
    Dev --> ufmt
    Dev --> fvcore
    Dev --> pandas
    Dev --> scikitImage
    Dev --> tensorboard
    Dev --> pycocotools2
    Dev --> tensordict
    Dev --> opencv2
    Dev --> submitit
```

Sources: [setup.py:24-65]()

## Common Installation Issues

Here are solutions to common installation problems:

### Import Errors

If you encounter `ImportError: cannot import name '_C' from 'sam2'`:
- Run `pip install -e ".[notebooks]"` to install SAM2
- Try `python setup.py build_ext --inplace` to build the extension manually

Sources: [INSTALL.md:43-52]()

### Configuration Errors

For `MissingConfigException: Cannot find primary config 'configs/sam2.1/sam2.1_hiera_l.yaml'`:
- Ensure SAM2 is properly installed
- Add the repository root to your Python path:
  ```bash
  export SAM2_REPO_ROOT=/path/to/sam2
  export PYTHONPATH="${SAM2_REPO_ROOT}:${PYTHONPATH}"
  ```

Sources: [INSTALL.md:53-67]()

### Model Loading Errors

For `RuntimeError: Error(s) in loading state_dict for SAM2Base`:
1. Pull the latest code from the main branch
2. Uninstall any previous SAM2 installations: `pip uninstall -y SAM-2`
3. Reinstall: `pip install -e ".[notebooks]"`

Sources: [INSTALL.md:68-89]()

### CUDA-Related Issues

#### CUDA_HOME Not Set

If installation fails with `CUDA_HOME environment variable is not set`:
1. Install CUDA toolkits matching your PyTorch's CUDA version
2. Set the CUDA_HOME environment variable:
   ```bash
   export CUDA_HOME=/usr/local/cuda  # Change to your CUDA toolkit path
   ```
3. Try adding the `--no-build-isolation` flag to pip:
   ```bash
   pip install --no-build-isolation -e .
   ```

Sources: [INSTALL.md:90-114]()

#### Symbol Errors

For errors like `undefined symbol: _ZN3c1015SmallVectorBaseIjE8grow_podEPKvmm`:
- This usually happens due to mismatched PyTorch or CUDA versions
- Try using a single version of PyTorch and CUDA
- Some users report success with downgrading to PyTorch 2.1.0

Sources: [INSTALL.md:115-127]()

#### CUDA Capability Errors

For `CUDA error: no kernel image is available for execution on the device`:
```bash
export TORCH_CUDA_ARCH_LIST="9.0 8.0 8.6 8.9 7.0 7.2 7.5 6.0"
```
before installation to specify CUDA capabilities matching your GPU.

Sources: [INSTALL.md:128-142]()

#### Kernel Availability Errors

For `RuntimeError: No available kernel. Aborting execution.`:
- Modify `sam2/modeling/sam/transformer.py` to relax the attention kernel setting:
  ```python
  OLD_GPU, USE_FLASH_ATTN, MATH_KERNEL_ON = True, True, True
  ```

Sources: [INSTALL.md:143-159](), [sam2/modeling/sam/transformer.py:152]()

#### Visual Studio Compatibility Errors

On Windows, if you encounter `unsupported Microsoft Visual Studio version!`:
- Add `-allow-unsupported-compiler` to the NVCC arguments in `setup.py`

Sources: [INSTALL.md:160-189]()

## Installation Verification

To verify your SAM2 installation is working properly:

1. Run a simple import test:
   ```python
   import sam2
   print("SAM2 imported successfully")
   ```

2. Try loading a model:
   ```python
   from sam2.build_sam2 import build_sam2
   model = build_sam2(checkpoint="default")
   print("Model loaded successfully")
   ```

If these steps complete without errors, your SAM2 installation is working correctly.

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [sam2/modeling/sam2_base.py](sam2/modeling/sam2_base.py)

</details>



This document describes the core architecture of SAM2 (Segment Anything Model 2), focusing on the fundamental components and their relationships. It explains how these components interact to perform image and video segmentation tasks. For specific information about using SAM2 for image segmentation, see [Using SAM2 for Image Segmentation](#5), and for video segmentation, see [Using SAM2 for Video Segmentation](#6).

## Overview

SAM2 represents a significant advancement in visual segmentation by unifying image and video segmentation into a single architecture. The system treats images as single-frame videos, allowing for a cohesive design that handles both media types efficiently. The core architecture consists of a base model (`SAM2Base`) that supports both modalities, with predictor interfaces tailored for images (`SAM2ImagePredictor`) and videos (`SAM2VideoPredictor`).

### High-Level Architecture Diagram

```mermaid
flowchart TD
    subgraph "Core Model"
        SAM2Base["SAM2Base"]
        ImageEncoder["Image Encoder"]
        MemoryAttention["Memory Attention"]
        MemoryEncoder["Memory Encoder"]
        SAMPromptEncoder["SAM Prompt Encoder"]
        SAMMaskDecoder["SAM Mask Decoder"]
        
        SAM2Base --> ImageEncoder
        SAM2Base --> MemoryAttention
        SAM2Base --> MemoryEncoder
        SAM2Base --> SAMPromptEncoder
        SAM2Base --> SAMMaskDecoder
    end
    
    subgraph "Predictor Interfaces"
        ImagePredictor["SAM2ImagePredictor"]
        VideoPredictor["SAM2VideoPredictor"]
        VideoOptimized["SAM2VideoPredictorVOS"]
        
        SAM2Base <--> ImagePredictor
        SAM2Base <--> VideoPredictor
        VideoPredictor --> VideoOptimized
    end
    
    subgraph "User Interfaces"
        UserPrompts["User Prompts\n(Points/Boxes/Masks)"]
        InputMedia["Input Images/Videos"]
        OutputMasks["Output Segmentation Masks"]
        
        UserPrompts --> ImagePredictor
        UserPrompts --> VideoPredictor
        InputMedia --> ImagePredictor
        InputMedia --> VideoPredictor
        ImagePredictor --> OutputMasks
        VideoPredictor --> OutputMasks
    end
```

Sources: [README.md:1-225]()

## SAM2Base Model

The `SAM2Base` class is the foundational component of the SAM2 system. It implements the core model architecture that supports both image and video segmentation tasks.

### Model Components

```mermaid
classDiagram
    class SAM2Base {
        +image_encoder: Image backbone
        +memory_attention: Cross-attention mechanism
        +memory_encoder: Encodes masks to memory
        +sam_prompt_encoder: Processes user prompts
        +sam_mask_decoder: Generates segmentation masks
        +forward_image() : Process image batch
        +track_step() : Process video frame
        -_prepare_memory_conditioned_features()
        -_forward_sam_heads()
        -_encode_new_memory()
    }
    
    SAM2Base *-- "1" ImageEncoder : processes images
    SAM2Base *-- "1" MemoryAttention : conditions features
    SAM2Base *-- "1" MemoryEncoder : creates memory
    SAM2Base *-- "1" PromptEncoder : handles prompts
    SAM2Base *-- "1" MaskDecoder : generates masks
```

Sources: [sam2/modeling/sam2_base.py:22-196]()

The model consists of five primary components:

1. **Image Encoder**: Processes input images to extract visual features. For videos, this processes each frame.

2. **Memory Attention**: Conditions the current frame's visual features with memories from previous frames using a cross-attention mechanism. This critical component enables object tracking in videos.

3. **Memory Encoder**: Encodes predictions from previous frames into memory features for future use. This creates a memory bank that helps maintain temporal consistency.

4. **SAM Prompt Encoder**: Processes user prompts (points, boxes, or masks) for guided segmentation. These prompts provide the user interface for interactive segmentation.

5. **SAM Mask Decoder**: Generates the final mask outputs based on the conditioned features and prompt embeddings.

Sources: [sam2/modeling/sam2_base.py:97-196]()

## Data Flow

The data flow through SAM2 differs between image and video segmentation, though they share common components.

### Image Segmentation Data Flow

```mermaid
flowchart LR
    I_Image["Input Image"] --> I_ImageEncoder["Image Encoder"]
    I_Prompts["User Prompts"] --> I_PromptEncoder["SAM Prompt Encoder"]
    I_ImageEncoder --> I_Features["Image Features"]
    I_PromptEncoder --> I_PromptEmbeddings["Prompt Embeddings"]
    I_Features --> I_MaskDecoder["SAM Mask Decoder"]
    I_PromptEmbeddings --> I_MaskDecoder
    I_MaskDecoder --> I_Masks["Output Masks"]
```

For image segmentation:

1. The input image is processed by the Image Encoder to extract visual features
2. User prompts (points, boxes, or masks) are processed by the SAM Prompt Encoder
3. The SAM Mask Decoder combines the image features and prompt embeddings to generate masks
4. The system outputs the predicted masks (low-resolution and high-resolution)

Sources: [sam2/modeling/sam2_base.py:467-479](), [sam2/modeling/sam2_base.py:257-413]()

### Video Segmentation Data Flow

```mermaid
flowchart TB
    V_CondFrame["Conditioning Frame"] --> V_ImageEncoder1["Image Encoder"]
    V_Prompts["User Prompts"] --> V_PromptEncoder["SAM Prompt Encoder"]
    V_ImageEncoder1 --> V_Features1["Image Features"]
    V_PromptEncoder --> V_PromptEmbeddings["Prompt Embeddings"]
    V_Features1 --> V_MaskDecoder1["SAM Mask Decoder"]
    V_PromptEmbeddings --> V_MaskDecoder1
    V_MaskDecoder1 --> V_Masks1["First Frame Masks"]
    V_Masks1 --> V_MemoryEncoder["Memory Encoder"]
    V_Features1 --> V_MemoryEncoder
    V_MemoryEncoder --> V_Memory["Memory Store"]
    
    V_NextFrame["Subsequent Frame"] --> V_ImageEncoder2["Image Encoder"]
    V_ImageEncoder2 --> V_Features2["Image Features"]
    V_Memory --> V_MemAttention["Memory Attention"]
    V_Features2 --> V_MemAttention
    V_MemAttention --> V_CondFeatures["Conditioned Features"]
    V_CondFeatures --> V_MaskDecoder2["SAM Mask Decoder"]
    V_MaskDecoder2 --> V_Masks2["Next Frame Masks"]
    V_Masks2 --> V_MemoryEncoder2["Memory Encoder"]
    V_Features2 --> V_MemoryEncoder2
    V_MemoryEncoder2 --> V_Memory
```

For video segmentation:

1. For the first frame (conditioning frame):
   - The system processes it similarly to image segmentation
   - The predicted masks are encoded by the Memory Encoder into memory features

2. For subsequent frames:
   - The current frame's features are conditioned with memory from previous frames using Memory Attention
   - The conditioned features are processed by the SAM Mask Decoder to generate masks
   - The new predictions are encoded into memory for future frames

Sources: [sam2/modeling/sam2_base.py:814-879](), [sam2/modeling/sam2_base.py:497-676](), [sam2/modeling/sam2_base.py:678-726]()

## Memory and Attention Mechanisms

A key innovation in SAM2 is its memory-based approach for video segmentation. This allows it to track objects across frames by conditioning the current frame's features with memories from previous frames.

### Memory Encoding

The memory encoding process takes the current frame's features and predictions and encodes them into memory for future use:

```mermaid
flowchart LR
    ME_Features["Image Features"] --> ME_MemEncoder["Memory Encoder"]
    ME_Masks["Predicted Masks"] --> ME_MemEncoder
    ME_ObjScore["Object Score Logits"] --> ME_MemEncoder
    ME_MemEncoder --> ME_MemFeatures["Memory Features"]
    ME_MemEncoder --> ME_MemPosEnc["Memory Positional Encoding"]
    ME_MemFeatures --> ME_Store["Memory Store"]
    ME_MemPosEnc --> ME_Store
```

This process is implemented in the `_encode_new_memory` method [sam2/modeling/sam2_base.py:678-726]().

Key aspects of the memory encoding include:
- Applying sigmoid to mask logits to normalize them to the range (0, 1)
- Optionally binarizing masks from points for clearer memory representation
- Encoding object presence information to handle occlusions 
- Storing both spatial memory features and positional encodings

### Memory Attention

When processing a new frame, SAM2 uses Memory Attention to condition the current frame's features with memory from previous frames:

```mermaid
flowchart TD
    subgraph "Memory Bank"
        MB_CondFrames["Conditioning Frames"]
        MB_RecentFrames["Recent Frames"]
        MB_ObjPointers["Object Pointers"]
    end
    
    MA_CurrFeatures["Current Frame Features"] --> MA_MemAttention["Memory Attention"]
    MB_CondFrames --> MA_MemAttention
    MB_RecentFrames --> MA_MemAttention
    MB_ObjPointers --> MA_MemAttention
    MA_MemAttention --> MA_CondFeatures["Conditioned Features"]
    MA_CondFeatures --> MA_MaskDecoder["SAM Mask Decoder"]
```

This process is implemented in the `_prepare_memory_conditioned_features` method [sam2/modeling/sam2_base.py:497-676]().

Key aspects of the memory attention include:
- Retrieving memories from conditioning frames and recent frames
- Incorporating object pointers to maintain object identity
- Applying temporal positional encoding to represent frame relationships
- Supporting both forward and backward tracking

Sources: [sam2/modeling/sam2_base.py:132-142](), [sam2/modeling/sam2_base.py:145-152]()

## Key Processing Methods

The SAM2Base class implements several key methods for processing images and videos:

### forward_image

The `forward_image` method processes an input image batch and extracts features:

```python
def forward_image(self, img_batch: torch.Tensor):
    backbone_out = self.image_encoder(img_batch)
    if self.use_high_res_features_in_sam:
        # precompute projected level 0 and level 1 features
        backbone_out["backbone_fpn"][0] = self.sam_mask_decoder.conv_s0(
            backbone_out["backbone_fpn"][0]
        )
        backbone_out["backbone_fpn"][1] = self.sam_mask_decoder.conv_s1(
            backbone_out["backbone_fpn"][1]
        )
    return backbone_out
```

Source: [sam2/modeling/sam2_base.py:467-479]()

### track_step

The `track_step` method is the core processing function for video frames:

1. It conditions the current frame's features with memory from previous frames
2. Applies the SAM prompt encoder and mask decoder to generate masks
3. Encodes the predictions into memory for future frames

Source: [sam2/modeling/sam2_base.py:814-879]()

### _forward_sam_heads

The `_forward_sam_heads` method handles the actual segmentation prediction:

1. It processes point prompts, box prompts, and mask prompts
2. Combines them with image features through the SAM prompt encoder
3. Uses the SAM mask decoder to generate mask predictions
4. Extracts object pointers for cross-frame reference

Source: [sam2/modeling/sam2_base.py:257-413]()

## Interaction Sequence

The following sequence diagram illustrates how components interact during a tracking step:

```mermaid
sequenceDiagram
    participant User
    participant SAM2VideoPredictor
    participant SAM2Base
    participant ImageEncoder
    participant MemoryAttention
    participant SAMPromptEncoder
    participant SAMMaskDecoder
    participant MemoryEncoder
    
    User->>SAM2VideoPredictor: add_new_points_or_box(state, prompts)
    SAM2VideoPredictor->>SAM2Base: track_step(frame_idx, ...)
    SAM2Base->>ImageEncoder: forward_image(frame)
    ImageEncoder-->>SAM2Base: backbone_out
    
    SAM2Base->>MemoryAttention: _prepare_memory_conditioned_features()
    MemoryAttention-->>SAM2Base: conditioned_features
    
    SAM2Base->>SAMPromptEncoder: Process prompts
    SAMPromptEncoder-->>SAM2Base: prompt_embeddings
    
    SAM2Base->>SAMMaskDecoder: _forward_sam_heads()
    SAMMaskDecoder-->>SAM2Base: masks, ious, obj_ptr
    
    SAM2Base->>MemoryEncoder: _encode_new_memory()
    MemoryEncoder-->>SAM2Base: memory_features
    
    SAM2Base-->>SAM2VideoPredictor: current_out
    SAM2VideoPredictor-->>User: frame_idx, object_ids, masks
```

Source: [sam2/modeling/sam2_base.py:814-879]()

## Configuration Options

The SAM2Base model includes numerous configuration options to control its behavior:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `num_maskmem` | Number of memory frames to use | 7 (1 conditioning + 6 previous) |
| `sigmoid_scale_for_mem_enc` | Scale factor for mask sigmoid probability | 1.0 |
| `sigmoid_bias_for_mem_enc` | Bias factor for mask sigmoid probability | 0.0 |
| `max_cond_frames_in_attn` | Maximum number of conditioning frames in attention | -1 (no limit) |
| `use_high_res_features_in_sam` | Whether to use high-resolution feature maps | False |
| `multimask_output_in_sam` | Whether to output multiple masks for first click | False |
| `memory_temporal_stride_for_eval` | Memory bank's temporal stride during evaluation | 1 |
| `use_obj_ptrs_in_encoder` | Whether to use object pointers from other frames | False |

Source: [sam2/modeling/sam2_base.py:22-196]()

## Summary

The SAM2 core architecture provides a unified framework for both image and video segmentation with several key characteristics:

1. **Unified Design**: The SAM2Base model serves as the foundation for both image and video processing, with video functionality extending image capabilities.

2. **Memory Mechanism**: For video segmentation, a sophisticated memory system enables tracking objects across frames by:
   - Encoding predicted masks into memory features
   - Conditioning current frames with past information through attention
   - Using object pointers to maintain object identity

3. **Flexible Prompting**: Support for different types of user prompts (points, boxes, or masks) enables interactive segmentation.

4. **Adaptable Output**: Options for single or multiple mask outputs with IoU predictions provide flexibility for different use cases.

The architecture is highly configurable with numerous parameters to control aspects like memory usage, multi-mask output, and optimization techniques.

For more detailed information about the SAM2Base model and its specific components, see [SAM2Base Model](#3.1) and [Memory and Attention Mechanisms](#3.2).

Sources: [sam2/modeling/sam2_base.py:22-910](), [README.md:1-225]()

---

# Page: SAM2Base Model

# SAM2Base Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sam2/configs/sam2.1/sam2.1_hiera_l.yaml](sam2/configs/sam2.1/sam2.1_hiera_l.yaml)
- [sam2/modeling/sam2_base.py](sam2/modeling/sam2_base.py)

</details>



## Purpose and Scope

This document details the SAM2Base model, which forms the core neural network architecture for the SAM2 system. SAM2Base serves as the foundation for both image segmentation capabilities (through SAM2ImagePredictor) and video object segmentation with tracking (through SAM2VideoPredictor). For memory and attention mechanisms specifically, see [Memory and Attention Mechanisms](#3.2).

## Overview

SAM2Base is a unified architecture that handles both image segmentation and video object tracking through a memory-enhanced design. It extends the original SAM model by incorporating temporal memory mechanisms to track objects consistently across video frames.

```mermaid
classDiagram
    class SAM2Base {
        +image_encoder
        +memory_attention
        +memory_encoder
        +sam_prompt_encoder
        +sam_mask_decoder
        +forward_image()
        +track_step()
        -_prepare_memory_conditioned_features()
        -_forward_sam_heads()
        -_encode_new_memory()
    }
```

Sources: [sam2/modeling/sam2_base.py:22-195]()

## Architecture

SAM2Base consists of four main components that work together to provide both image segmentation and video tracking capabilities:

```mermaid
flowchart TD
    subgraph SAM2Base["SAM2Base Model"]
        IE["image_encoder"]
        MA["memory_attention"]
        ME["memory_encoder"] 
        SAMHeads["SAM Heads\n(prompt_encoder + mask_decoder)"]
        
        IE --> |"Image Features"| MA
        MA --> |"Memory-Conditioned\nFeatures"| SAMHeads
        SAMHeads --> |"Mask Predictions"| ME
        ME --> |"Encoded Memory"| MA
    end
    
    Image["Input Image/Frame"] --> IE
    Prompts["Prompts\n(points/boxes/masks)"] --> SAMHeads
    SAMHeads --> Masks["Output Masks"]
    ME --> Memory["Memory Bank"]
```

Sources: [sam2/modeling/sam2_base.py:97-196](), [sam2/modeling/sam2_base.py:257-301]()

## Core Components

### 1. Image Encoder

The image encoder processes input images or video frames to extract visual features. It consists of a backbone network (typically Hiera for SAM2) and a feature pyramid network (FPN) neck that produces multi-scale feature maps.

Key features:
- Extracts multi-level feature maps from images
- Can be optionally compiled for better performance
- Produces positional encodings alongside features

Sources: [sam2/modeling/sam2_base.py:99-100](), [sam2/modeling/sam2_base.py:467-479](), [sam2/configs/sam2.1/sam2.1_hiera_l.yaml:4-28]()

### 2. Memory Attention

The memory attention module conditions the current frame's visual features with memories from previous frames, enabling temporal coherence across video frames.

Key features:
- Transforms image features by attending to memory
- Uses a transformer architecture with self and cross-attention
- Supports temporal positional encoding for frame ordering
- Can incorporate object pointers from previous frames

```mermaid
flowchart LR
    subgraph "Memory Attention Mechanism"
        direction TB
        CurrentFeatures["Current Frame\nFeatures"]
        MemoryBank["Memory Bank\n(Previous Frames)"]
        ObjPtrs["Object Pointers\n(optional)"]
        TPosEnc["Temporal Position\nEncoding"]
        
        MemoryBank --> |"Add"| TPosEnc
        TPosEnc --> CrossAttn
        ObjPtrs --> CrossAttn
        CurrentFeatures --> SelfAttn
        SelfAttn --> CrossAttn
        CrossAttn --> ConditionedFeatures["Memory-Conditioned\nFeatures"]
    end
```

Sources: [sam2/modeling/sam2_base.py:120-121](), [sam2/modeling/sam2_base.py:507-676](), [sam2/configs/sam2.1/sam2.1_hiera_l.yaml:30-61]()

### 3. Memory Encoder

The memory encoder processes the predicted masks and image features to create memory representations that can be used for tracking objects in future frames.

Key features:
- Encodes mask predictions into memory features
- Applies sigmoid scaling to normalize mask logits
- Can handle non-overlapping constraints for multiple objects
- Incorporates object appearance/disappearance information

Sources: [sam2/modeling/sam2_base.py:123-132](), [sam2/modeling/sam2_base.py:678-726](), [sam2/configs/sam2.1/sam2.1_hiera_l.yaml:63-86]()

### 4. SAM Prompt Encoder and Mask Decoder

These components handle user prompts (points, boxes, or masks) and generate segmentation masks. They are based on the original SAM architecture but enhanced with additional capabilities.

Key features:
- Processes point, box, and mask prompts
- Generates single or multiple mask candidates
- Predicts IoU scores for masks
- Can predict object presence/absence
- Produces object pointers for tracking

```mermaid
flowchart TD
    subgraph "SAM Heads Processing"
        BackboneFeatures["Backbone Features"]
        PointPrompts["Point Prompts"]
        MaskPrompts["Mask Prompts"]
        
        PointPrompts --> PromptEncoder["sam_prompt_encoder"]
        MaskPrompts --> PromptEncoder
        
        PromptEncoder --> |"Sparse Embeddings"| MaskDecoder["sam_mask_decoder"]
        PromptEncoder --> |"Dense Embeddings"| MaskDecoder
        BackboneFeatures --> MaskDecoder
        
        MaskDecoder --> LowResMasks["Low-Res Masks"]
        MaskDecoder --> IoUs["IoU Predictions"]
        MaskDecoder --> ObjScore["Object Score Logits"]
        MaskDecoder --> OutputToken["SAM Output Token"]
        
        LowResMasks --> Upsampling["Upsampling"]
        Upsampling --> HighResMasks["High-Res Masks"]
        
        OutputToken --> ObjPtr["Object Pointer"]
    end
```

Sources: [sam2/modeling/sam2_base.py:207-256](), [sam2/modeling/sam2_base.py:257-413]()

## Processing Pipeline

### Image Processing

For single-image processing, SAM2Base:
1. Extracts image features using the image encoder
2. Processes user prompts (points, boxes, masks)
3. Generates mask predictions using the SAM heads

### Video Processing and Tracking

For video object tracking, SAM2Base follows this process:

```mermaid
sequenceDiagram
    participant Frame as Current Frame
    participant SAM2 as SAM2Base Model
    participant Memory as Memory Bank
    
    Note over Frame, Memory: Initial Frame Processing
    Frame->>SAM2: Process First Frame
    SAM2->>SAM2: Extract Image Features
    SAM2->>SAM2: Process User Prompts
    SAM2->>SAM2: Generate Initial Masks
    SAM2->>Memory: Encode Memory
    
    Note over Frame, Memory: Subsequent Frame Processing
    Frame->>SAM2: Process Next Frame
    SAM2->>SAM2: Extract Image Features
    Memory->>SAM2: Retrieve Previous Memories
    SAM2->>SAM2: Condition Features with Memory
    SAM2->>SAM2: Generate Tracked Masks
    SAM2->>Memory: Update Memory Bank
```

The `track_step` method is the core function for processing frames in a video:

Sources: [sam2/modeling/sam2_base.py:814-879]()

## Key Implementation Details

### Memory Management

SAM2Base maintains a memory bank of previous frames to enable tracking:

- `num_maskmem` parameter determines how many previous frames are accessible (default: 7)
- Temporal position encoding helps differentiate frames in memory
- Memory can be accessed with configurable stride during evaluation
- Supports conditioning on specific frames (like user-annotated frames)

### Object Tracking

Object tracking is achieved through:

1. **Object Pointers**: Vector representations extracted from SAM output tokens
2. **Memory Attention**: Cross-attention to past frames' object representations
3. **Temporal Position Encoding**: Encoding of relative frame positions
4. **Object Scoring**: Prediction of whether an object is present in a frame

### Multimask Output

SAM2Base can output multiple mask candidates:

- `multimask_output_in_sam`: Controls whether multiple masks are generated
- `multimask_output_for_tracking`: Controls whether multimask output is used in tracking
- The system can automatically select the best mask based on IoU predictions

Sources: [sam2/modeling/sam2_base.py:877-888](), [sam2/configs/sam2.1/sam2.1_hiera_l.yaml:98-118]()

## Configuration Options

SAM2Base has numerous configuration parameters to control its behavior:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `num_maskmem` | Number of memory frames accessible | 7 |
| `image_size` | Input image size | 1024 |
| `backbone_stride` | Stride of the image backbone output | 16 |
| `use_high_res_features_in_sam` | Whether to use high-resolution features in mask decoder | True |
| `multimask_output_in_sam` | Whether to output multiple masks for first click | True |
| `use_obj_ptrs_in_encoder` | Whether to cross-attend to object pointers | True |
| `pred_obj_scores` | Whether to predict if there is an object in the frame | True |
| `memory_temporal_stride_for_eval` | Memory bank's temporal stride during evaluation | 1 |

Sources: [sam2/modeling/sam2_base.py:22-95](), [sam2/configs/sam2.1/sam2.1_hiera_l.yaml:88-120]()

## Integration with SAM2 System

The SAM2Base model serves as the foundation for:

1. **SAM2ImagePredictor**: For static image segmentation
2. **SAM2VideoPredictor**: For video object segmentation and tracking
3. **SAM2AutomaticMaskGenerator**: For automatic segmentation without prompts

The model itself doesn't implement a `forward` method, requiring users to use the corresponding predictor classes for inference:

```python
def forward(self, *args, **kwargs):
    raise NotImplementedError(
        "Please use the corresponding methods in SAM2VideoPredictor for inference or SAM2Train for training/fine-tuning"
        "See notebooks/video_predictor_example.ipynb for an inference example."
    )
```

Sources: [sam2/modeling/sam2_base.py:201-205]()

---

# Page: Memory and Attention Mechanisms

# Memory and Attention Mechanisms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [INSTALL.md](INSTALL.md)
- [sam2/modeling/position_encoding.py](sam2/modeling/position_encoding.py)
- [sam2/modeling/sam/transformer.py](sam2/modeling/sam/transformer.py)
- [sam2/modeling/sam2_base.py](sam2/modeling/sam2_base.py)

</details>



This page details the memory-based attention mechanisms used in SAM2 to enable object tracking in videos. Memory mechanisms allow the model to maintain a representation of previously segmented objects across frames, which is essential for consistent tracking. This page covers both the memory architecture and the attention mechanisms that interact with this memory to produce coherent video segmentations.

For information on the base model architecture, see [SAM2Base Model](#3.1).

## 1. Memory Architecture Overview

The SAM2 memory system maintains a representation of previously processed frames to enable tracking of objects through a video sequence. This memory bank stores features from both user-annotated (conditioning) frames and automatically tracked frames.

```mermaid
flowchart TD
    subgraph "Memory Architecture"
        CurrentFrame["Current Frame Features"] --> MemAttention["Memory Attention\n_prepare_memory_conditioned_features()"]
        MemBank["Memory Bank"] --> MemAttention
        MemAttention --> ConditionedFeatures["Memory-Conditioned Features"]
        ConditionedFeatures --> SAMHeads["SAM Prompt Encoder\nand Mask Decoder"]
        SAMHeads --> OutputMasks["Output Masks"]
        OutputMasks --> MemEncoder["Memory Encoder\n_encode_new_memory()"]
        MemEncoder --> NewMemory["New Memory Features"]
        NewMemory --> MemBank
    end
```

Sources: [sam2/modeling/sam2_base.py:118-125](), [sam2/modeling/sam2_base.py:497-676](), [sam2/modeling/sam2_base.py:678-726]()

### 1.1 Memory Bank Structure

The memory bank in SAM2 consists of several components:

1. **Memory Features**: Encoded representation of previous frames and their masks
2. **Temporal Position Encodings**: Embeddings that indicate when a memory was created relative to the current frame
3. **Object Pointers**: Compact representations of tracked objects that can be attended to across frames

The number of memories accessible is controlled by `num_maskmem` (default: 7), which includes 1 input frame and 6 previous frames.

```mermaid
flowchart LR
    subgraph "Memory Bank Structure"
        direction TB
        CondFrameMem["Conditioning Frame\nMemories"] --> MemBank["Memory Bank"]
        RecentFrameMem["Recent Frame\nMemories"] --> MemBank
        ObjPointers["Object Pointers\nfrom Previous Frames"] --> MemBank
        MemBank --> TemporalPosEnc["Apply Temporal\nPosition Encoding"]
        TemporalPosEnc --> MemAttention["Memory Attention"]
    end
```

Sources: [sam2/modeling/sam2_base.py:127-135](), [sam2/modeling/sam2_base.py:524-568]()

#### Key Memory Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `num_maskmem` | 7 | Number of frames in memory (1 input + 6 previous) |
| `memory_temporal_stride_for_eval` | 1 | Temporal stride for memories during evaluation |
| `max_cond_frames_in_attn` | -1 | Maximum number of conditioning frames in attention |
| `max_obj_ptrs_in_encoder` | 16 | Maximum number of object pointers in encoder |

Sources: [sam2/modeling/sam2_base.py:28-90]()

## 2. Attention Mechanisms

The attention mechanisms in SAM2 are responsible for conditioning current frame features using memories from previous frames. These consist of several specialized components:

### 2.1 Memory Attention

The `memory_attention` module integrates information from previous frame memories with the current frame features. It creates a memory-conditioned representation that is then processed by the segmentation heads.

```mermaid
classDiagram
    class SAM2Base {
        +memory_attention
        +memory_encoder
        +maskmem_tpos_enc
        +no_mem_embed
        +_prepare_memory_conditioned_features()
        +_encode_new_memory()
    }
    
    class MemoryAttention {
        +forward(curr, curr_pos, memory, memory_pos, num_obj_ptr_tokens)
    }
    
    class MemoryEncoder {
        +forward(pixel_features, mask_inputs, skip_mask_sigmoid)
    }
    
    SAM2Base --> MemoryAttention : uses
    SAM2Base --> MemoryEncoder : uses
```

Sources: [sam2/modeling/sam2_base.py:667-676]()

### 2.2 Two-Way Transformer

The attention architecture uses a two-way transformer design that enables bidirectional information flow between query and memory tokens:

```mermaid
flowchart TD
    subgraph "Two-Way Transformer Block"
        direction TB
        SelfAttn["Self Attention\non Queries"] --> CrossAttn1["Cross Attention\nQueries → Keys"]
        CrossAttn1 --> MLP["MLP Block"]
        MLP --> CrossAttn2["Cross Attention\nKeys → Queries"]
    end
```

This architecture allows information to flow both from prompts to image embeddings and vice versa, enabling effective memory-based conditioning.

Sources: [sam2/modeling/sam/transformer.py:19-109](), [sam2/modeling/sam/transformer.py:112-187]()

### 2.3 Position Encoding Methods

SAM2 uses several position encoding techniques to represent both spatial and temporal information:

1. **Sine Position Embedding**: Standard approach for encoding spatial positions
2. **Random Position Embedding**: Uses random spatial frequencies for positional encoding
3. **Rotary Position Encoding (RoPE)**: Advanced method that preserves relative position information

#### Temporal Position Encoding

For memory entries, a temporal positional encoding is added to indicate how far in the past each memory frame was recorded. This helps the model understand the temporal distance between frames.

```mermaid
flowchart TD
    subgraph "Position Encoding System"
        direction TB
        SpatialPosEnc["Spatial Position Encoding\nfor Image Features"]
        TempPosEnc["Temporal Position Encoding\nfor Memory Frames"]
        ObjPtrPosEnc["Temporal Position Encoding\nfor Object Pointers"]
        
        SpatialPosEnc --> FeatureEmbedding["Feature Embedding + Position"]
        TempPosEnc --> MemoryEmbedding["Memory Embedding + Position"]
        ObjPtrPosEnc --> PointerEmbedding["Object Pointer + Position"]
        
        FeatureEmbedding --> Attention["Attention Mechanism"]
        MemoryEmbedding --> Attention
        PointerEmbedding --> Attention
    end
```

Sources: [sam2/modeling/position_encoding.py:16-131](), [sam2/modeling/position_encoding.py:133-177](), [sam2/modeling/position_encoding.py:185-239]()

## 3. Memory Flow in Video Tracking

### 3.1 Memory Processing Pipeline

```mermaid
sequenceDiagram
    participant CurrentFrame as "Current Frame"
    participant SAM2Base as "SAM2Base"
    participant MemBank as "Memory Bank"
    participant Output as "Output Masks"
    
    CurrentFrame->>SAM2Base: Extract features
    SAM2Base->>MemBank: Retrieve past memories
    MemBank->>SAM2Base: Return memory features + position encodings
    SAM2Base->>SAM2Base: Fuse with current features
    SAM2Base->>Output: Generate masks
    Output->>SAM2Base: Encode new memory
    SAM2Base->>MemBank: Store new memory
```

Sources: [sam2/modeling/sam2_base.py:814-879]()

### 3.2 Conditioning Frame Processing

For the first frame (conditioning frame), no previous memories exist. SAM2 handles this by either:

1. Directly adding a learned no-memory embedding (`directly_add_no_mem_embed=True`)
2. Using a dummy token to avoid empty memory input to the transformer

```python
if is_init_cond_frame:
    if self.directly_add_no_mem_embed:
        # Directly add no-mem embedding instead of using transformer encoder
        pix_feat_with_mem = current_vision_feats[-1] + self.no_mem_embed
    else:
        # Use a dummy token on the first frame
        to_cat_memory = [self.no_mem_embed.expand(1, B, self.mem_dim)]
        to_cat_memory_pos_embed = [self.no_mem_pos_enc.expand(1, B, self.mem_dim)]
```

Sources: [sam2/modeling/sam2_base.py:652-662]()

### 3.3 Memory Selection and Retrieval

For non-conditioning frames, SAM2 selects memories from two sources:

1. **Conditioning frames**: Frames with user-provided prompts
2. **Recent frames**: Up to `self.num_maskmem - 1` recent frames

The number of conditioning frames used can be limited by `max_cond_frames_in_attn` to focus on temporally closer frames. For recent frames, the memory system can select frames with a stride (`memory_temporal_stride_for_eval`) during evaluation.

```mermaid
flowchart TD
    subgraph "Memory Selection"
        direction TB
        AllMem["All Available Memories"]
        AllMem --> CondMem["Select Conditioning\nFrame Memories"]
        AllMem --> RecentMem["Select Recent Frame\nMemories"]
        CondMem --> ClosestCond["Select Closest\nConditioning Frames"]
        RecentMem --> EveryStride["Select Every\nStride-th Frame"]
        ClosestCond --> CombinedMem["Combined Memory Set"]
        EveryStride --> CombinedMem
        CombinedMem --> AddTempPos["Add Temporal\nPosition Encoding"]
    end
```

Sources: [sam2/modeling/sam2_base.py:522-584]()

### 3.4 Object Pointers

Object pointers are compact representations of tracked objects that can be attended to across frames, providing a way to maintain consistent tracking.

The system constructs object pointers from:
1. SAM output tokens processed through a projection layer
2. Temporal position encoding to encode the relative frame distance

```python
# Extract object pointer from the SAM output token
obj_ptr = self.obj_ptr_proj(sam_output_token)
```

Object pointers enable the model to track objects even when they change appearance or are temporarily occluded, by providing a persistent representation across frames.

Sources: [sam2/modeling/sam2_base.py:393-404](), [sam2/modeling/sam2_base.py:599-650]()

## 4. Implementation Details

### 4.1 Memory Encoding

The `_encode_new_memory` method is responsible for encoding the current frame's prediction into a memory feature:

1. It takes the current frame's features and predicted masks
2. Applies optional sigmoid and scaling to the mask
3. Processes through the memory encoder to create memory features
4. Optionally adds a no-object embedding for occluded frames

```python
# Scale the raw mask logits with temperature before applying sigmoid
if binarize and not self.training:
    mask_for_mem = (pred_masks_high_res > 0).float()
else:
    # Apply sigmoid on the raw mask logits to turn them into range (0, 1)
    mask_for_mem = torch.sigmoid(pred_masks_high_res)
# Apply scale and bias terms to the sigmoid probabilities
if self.sigmoid_scale_for_mem_enc != 1.0:
    mask_for_mem = mask_for_mem * self.sigmoid_scale_for_mem_enc
if self.sigmoid_bias_for_mem_enc != 0.0:
    mask_for_mem = mask_for_mem + self.sigmoid_bias_for_mem_enc
```

Sources: [sam2/modeling/sam2_base.py:678-726]()

### 4.2 Memory Conditioning

The `_prepare_memory_conditioned_features` method fuses current frame features with memories from previous frames:

1. Retrieves memories from conditioning frames and recent frames
2. Adds temporal positional encodings based on relative frame positions
3. Optionally includes object pointers from previous frames
4. Concatenates all memories and applies attention to condition current features

Sources: [sam2/modeling/sam2_base.py:497-676]()

### 4.3 Key Configuration Options

Several parameters control the behavior of the memory and attention mechanisms:

| Parameter | Description |
|-----------|-------------|
| `sigmoid_scale_for_mem_enc` | Scale factor for mask sigmoid probability |
| `sigmoid_bias_for_mem_enc` | Bias factor for mask sigmoid probability |
| `binarize_mask_from_pts_for_mem_enc` | Whether to binarize mask logits during evaluation |
| `use_mask_input_as_output_without_sam` | Whether to directly use mask input as output |
| `non_overlap_masks_for_mem_enc` | Whether to apply non-overlapping constraints to masks |
| `use_obj_ptrs_in_encoder` | Whether to use object pointers from other frames |
| `add_tpos_enc_to_obj_ptrs` | Whether to add temporal positional encoding to object pointers |

Sources: [sam2/modeling/sam2_base.py:29-92]()

## 5. Attention Classes

SAM2 implements several attention classes to handle different aspects of the memory mechanism:

```mermaid
classDiagram
    class Attention {
        +embedding_dim
        +internal_dim
        +num_heads
        +q_proj
        +k_proj
        +v_proj
        +out_proj
        +forward(q, k, v)
    }
    
    class RoPEAttention {
        +compute_cis
        +freqs_cis
        +rope_k_repeat
        +forward(q, k, v, num_k_exclude_rope)
    }
    
    class TwoWayAttentionBlock {
        +self_attn
        +cross_attn_token_to_image
        +mlp
        +cross_attn_image_to_token
        +forward(queries, keys, query_pe, key_pe)
    }
    
    class TwoWayTransformer {
        +layers
        +final_attn_token_to_image
        +forward(image_embedding, image_pe, point_embedding)
    }
    
    Attention <|-- RoPEAttention
    TwoWayTransformer --> TwoWayAttentionBlock
    TwoWayAttentionBlock --> Attention
```

Sources: [sam2/modeling/sam/transformer.py:19-109](), [sam2/modeling/sam/transformer.py:112-187](), [sam2/modeling/sam/transformer.py:190-248](), [sam2/modeling/sam/transformer.py:251-311]()

### 5.1 Standard Attention

The base `Attention` class implements multi-head attention with the following features:
- Allows for downscaling embedding size after projection to Q/K/V
- Uses PyTorch's native `F.scaled_dot_product_attention` for efficient attention computation
- Supports dropout during training

Sources: [sam2/modeling/sam/transformer.py:190-248]()

### 5.2 Rotary Position Encoding Attention

The `RoPEAttention` class extends the standard attention with rotary position encoding:
- Encodes relative position information directly in attention computation
- Handles 2D positions with axial encoding for both x and y dimensions
- Can handle variable feature sizes by recomputing position encodings

Sources: [sam2/modeling/sam/transformer.py:251-311](), [sam2/modeling/position_encoding.py:185-239]()

## Summary

The memory and attention mechanisms in SAM2 enable consistent object tracking through video sequences by:

1. Maintaining a memory bank of previous frame features and masks
2. Using temporal position encoding to represent frame relationships
3. Employing object pointers for persistent object identification
4. Applying sophisticated attention mechanisms to condition current frame features
5. Handling both user-annotated conditioning frames and automatically tracked frames

These mechanisms work together to create a robust video segmentation system that can maintain consistent object tracking even through occlusions, appearance changes, and complex motions.

---

# Page: Building and Loading Models

# Building and Loading Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [sam2/build_sam.py](sam2/build_sam.py)

</details>



This document provides detailed instructions for constructing and loading SAM2 models for both image and video segmentation tasks. It covers various model configurations, methods for loading models from local files or Hugging Face, and specialized build functions for different use cases.

For information about the core architecture of SAM2 models, see [Core Architecture](#3). For details on using the models for specific segmentation tasks, see [Using SAM2 for Image Segmentation](#5) and [Using SAM2 for Video Segmentation](#6).

## Model Variants

SAM2 is available in several sizes and versions, providing a trade-off between performance, speed, and resource requirements.

### Available Model Configurations

The latest SAM 2.1 models include:

| Model | Size (M) | Speed (FPS) | SA-V test (J&F) | MOSE val (J&F) | LVOS v2 (J&F) |
|:-----:|:--------:|:------------:|:---------------:|:--------------:|:-------------:|
| sam2.1_hiera_tiny | 38.9 | 91.2 | 76.5 | 71.8 | 77.3 |
| sam2.1_hiera_small | 46 | 84.8 | 76.6 | 73.5 | 78.3 |
| sam2.1_hiera_base_plus | 80.8 | 64.1 | 78.2 | 73.7 | 78.2 |
| sam2.1_hiera_large | 224.4 | 39.5 | 79.5 | 74.6 | 80.6 |

Previous SAM 2.0 models are also available in the same size configurations with slightly different performance metrics.

Sources: [README.md:162-182]()

## Model Building Process

SAM2 provides several functions for building models, with a flexible configuration system based on Hydra.

### Model Building Flow

```mermaid
flowchart TD
    subgraph "User Interface"
        A["User Code"] --> B{"Loading Method"}
        B -->|"Local Files"| C["Local File Loading"]
        B -->|"Hugging Face"| D["Hugging Face Loading"]
    end
    
    subgraph "Builder Functions"
        C -->|"Image Segmentation"| E["build_sam2()"]
        C -->|"Video Segmentation"| F["build_sam2_video_predictor()"]
        
        D -->|"Image Segmentation"| G["build_sam2_hf()"]
        D -->|"Video Segmentation"| H["build_sam2_video_predictor_hf()"]
        
        G --> E
        H --> F
    end
    
    subgraph "Configuration & Instantiation"
        E --> I["Parse Config (Hydra)"]
        F --> J["Parse Config with Overrides"]
        
        I --> K["Instantiate Model"]
        J --> L["Instantiate Video Predictor"]
        
        M["Config File (.yaml)"] --> I
        M --> J
        N["Checkpoint File (.pt)"] --> O["Load State Dict"]
        
        K --> O
        L --> O
    end
    
    subgraph "Model Types"
        O --> P["SAM2Base Model"]
        O --> Q["SAM2VideoPredictor"]
        O --> R["SAM2VideoPredictorVOS"]
    end
```

Sources: [build_sam.py:71-141](), [README.md:57-123]()

## Loading Models from Local Files

To load a model from local files, you need both a configuration file and a checkpoint file. 

### Image Segmentation Models

```python
import torch
from sam2.build_sam import build_sam2
from sam2.sam2_image_predictor import SAM2ImagePredictor

checkpoint = "./checkpoints/sam2.1_hiera_large.pt"
model_cfg = "configs/sam2.1/sam2.1_hiera_l.yaml"
predictor = SAM2ImagePredictor(build_sam2(model_cfg, checkpoint))

with torch.inference_mode(), torch.autocast("cuda", dtype=torch.bfloat16):
    predictor.set_image(<your_image>)
    masks, _, _ = predictor.predict(<input_prompts>)
```

### Video Segmentation Models

```python
import torch
from sam2.build_sam import build_sam2_video_predictor

checkpoint = "./checkpoints/sam2.1_hiera_large.pt"
model_cfg = "configs/sam2.1/sam2.1_hiera_l.yaml"
predictor = build_sam2_video_predictor(model_cfg, checkpoint)

with torch.inference_mode(), torch.autocast("cuda", dtype=torch.bfloat16):
    state = predictor.init_state(<your_video>)
    
    # Add prompts and get immediate output on the same frame
    frame_idx, object_ids, masks = predictor.add_new_points_or_box(state, <your_prompts>)
    
    # Propagate to track objects throughout the video
    for frame_idx, object_ids, masks in predictor.propagate_in_video(state):
        # Process frames
        pass
```

Sources: [README.md:86-123](), [build_sam.py:71-97](), [build_sam.py:100-141]()

## Loading Models from Hugging Face

SAM2 supports loading models directly from Hugging Face Hub, which simplifies the process by automatically downloading the correct configuration and checkpoint files.

### Available Hugging Face Models

```mermaid
flowchart TD
    subgraph "Hugging Face Model IDs"
        HF["Hugging Face Hub"] --> SAM2["SAM 2.0 Models"]
        HF --> SAM21["SAM 2.1 Models"]
        
        SAM2 --> T2["facebook/sam2-hiera-tiny"]
        SAM2 --> S2["facebook/sam2-hiera-small"]
        SAM2 --> BP2["facebook/sam2-hiera-base-plus"]
        SAM2 --> L2["facebook/sam2-hiera-large"]
        
        SAM21 --> T21["facebook/sam2.1-hiera-tiny"]
        SAM21 --> S21["facebook/sam2.1-hiera-small"]
        SAM21 --> BP21["facebook/sam2.1-hiera-base-plus"]
        SAM21 --> L21["facebook/sam2.1-hiera-large"]
    end
    
    subgraph "Model Files"
        T2 --> CFT2["sam2_hiera_t.yaml"]
        T2 --> CKT2["sam2_hiera_tiny.pt"]
        
        S2 --> CFS2["sam2_hiera_s.yaml"]
        S2 --> CKS2["sam2_hiera_small.pt"]
        
        BP2 --> CFBP2["sam2_hiera_b+.yaml"]
        BP2 --> CKBP2["sam2_hiera_base_plus.pt"]
        
        L2 --> CFL2["sam2_hiera_l.yaml"]
        L2 --> CKL2["sam2_hiera_large.pt"]
        
        T21 --> CFT21["sam2.1_hiera_t.yaml"]
        T21 --> CKT21["sam2.1_hiera_tiny.pt"]
        
        S21 --> CFS21["sam2.1_hiera_s.yaml"]
        S21 --> CKS21["sam2.1_hiera_small.pt"]
        
        BP21 --> CFBP21["sam2.1_hiera_b+.yaml"]
        BP21 --> CKBP21["sam2.1_hiera_base_plus.pt"]
        
        L21 --> CFL21["sam2.1_hiera_l.yaml"]
        L21 --> CKL21["sam2.1_hiera_large.pt"]
    end
```

Sources: [build_sam.py:35-68]()

### Image Segmentation Example

```python
import torch
from sam2.sam2_image_predictor import SAM2ImagePredictor

predictor = SAM2ImagePredictor.from_pretrained("facebook/sam2.1-hiera-large")

with torch.inference_mode(), torch.autocast("cuda", dtype=torch.bfloat16):
    predictor.set_image(<your_image>)
    masks, _, _ = predictor.predict(<input_prompts>)
```

### Video Segmentation Example

```python
import torch
from sam2.sam2_video_predictor import SAM2VideoPredictor

predictor = SAM2VideoPredictor.from_pretrained("facebook/sam2.1-hiera-large")

with torch.inference_mode(), torch.autocast("cuda", dtype=torch.bfloat16):
    state = predictor.init_state(<your_video>)
    
    # Add prompts and get immediate output
    frame_idx, object_ids, masks = predictor.add_new_points_or_box(state, <your_prompts>)
    
    # Propagate through video
    for frame_idx, object_ids, masks in predictor.propagate_in_video(state):
        # Process frames
        pass
```

Sources: [README.md:124-158](), [build_sam.py:144-161]()

## Model Builder Configuration

The build functions accept various parameters to customize model behavior and performance characteristics.

### Core Builder Functions and Parameters

```mermaid
classDiagram
    class build_sam2 {
        +config_file: str
        +ckpt_path: str = None
        +device: str = "cuda"
        +mode: str = "eval"
        +hydra_overrides_extra: list = []
        +apply_postprocessing: bool = True
        +kwargs: dict
    }
    
    class build_sam2_video_predictor {
        +config_file: str
        +ckpt_path: str = None
        +device: str = "cuda"
        +mode: str = "eval"
        +hydra_overrides_extra: list = []
        +apply_postprocessing: bool = True
        +vos_optimized: bool = False
        +kwargs: dict
    }
    
    class build_sam2_hf {
        +model_id: str
        +device: str = "cuda"
        +mode: str = "eval"
        +hydra_overrides_extra: list = []
        +apply_postprocessing: bool = True
        +kwargs: dict
    }
    
    class build_sam2_video_predictor_hf {
        +model_id: str
        +device: str = "cuda"
        +mode: str = "eval"
        +hydra_overrides_extra: list = []
        +apply_postprocessing: bool = True
        +vos_optimized: bool = False
        +kwargs: dict
    }
    
    build_sam2_hf ..> build_sam2: calls
    build_sam2_video_predictor_hf ..> build_sam2_video_predictor: calls
```

Sources: [build_sam.py:71-161]()

### Important Parameters

- **config_file**: Path to the model configuration file
- **ckpt_path**: Path to the model checkpoint file
- **device**: Device to load the model on ("cuda" or "cpu")
- **mode**: Model mode ("eval" or "train")
- **hydra_overrides_extra**: Additional configuration overrides for Hydra
- **apply_postprocessing**: Whether to apply postprocessing to improve mask quality
- **vos_optimized**: (Only for video) Whether to use the optimized video object segmentation variant

### Postprocessing Configuration

When `apply_postprocessing=True`, the following optimizations are applied:

For all models:
- Dynamic multimask via stability
- Stability delta of 0.05
- Stability threshold of 0.98

For video models, additional optimizations:
- Binarization of masks from points for memory encoding
- Small hole filling up to area of 8

Sources: [build_sam.py:81-88](), [build_sam.py:119-130]()

## Optimized Video Segmentation

For video tasks requiring higher performance, SAM2 provides a specialized optimized video predictor.

### Using the Optimized Video Predictor

```python
predictor = build_sam2_video_predictor(
    config_file="configs/sam2.1/sam2.1_hiera_l.yaml",
    ckpt_path="checkpoints/sam2.1_hiera_large.pt",
    vos_optimized=True  # Enable optimized video processing
)
```

This optimization uses `torch.compile` to accelerate the entire model, which can significantly improve processing speed for video object segmentation (VOS).

Sources: [README.md:17-21](), [build_sam.py:113-117]()

## Internal Model Loading Process

The diagram below illustrates the internal process for loading a SAM2 model:

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Builder as "Builder Function"
    participant Hydra as "Hydra Config System"
    participant Model as "Model Class"
    participant Checkpoint as "Checkpoint Loader"
    
    User->>Builder: Call build_sam2() or build_sam2_video_predictor()
    Builder->>Hydra: compose(config_name=config_file)
    Hydra->>Hydra: Parse config
    Hydra->>Hydra: Apply overrides
    Hydra->>Hydra: OmegaConf.resolve()
    Hydra->>Model: instantiate(cfg.model)
    Builder->>Checkpoint: _load_checkpoint(model, ckpt_path)
    Checkpoint->>Checkpoint: torch.load(ckpt_path)
    Checkpoint->>Model: model.load_state_dict(sd)
    Model->>Builder: Return loaded model
    Builder->>Builder: model.to(device)
    Builder->>Builder: model.eval() if mode=="eval"
    Builder->>User: Return ready-to-use model
```

Sources: [build_sam.py:71-97](), [build_sam.py:164-174]()

## Summary

This document has covered:

1. The available SAM2 model variants, their sizes, and performance characteristics
2. Different methods for building and loading models (local files and Hugging Face)
3. Configuration options and parameters for customizing model behavior
4. Optimized model variants for video segmentation tasks
5. The internal process of model loading and initialization

For information on how to use the loaded models for image segmentation tasks, see [Using SAM2 for Image Segmentation](#5). For video segmentation tasks, see [Using SAM2 for Video Segmentation](#6).

---

# Page: Using SAM2 for Image Segmentation

# Using SAM2 for Image Segmentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [notebooks/image_predictor_example.ipynb](notebooks/image_predictor_example.ipynb)
- [sam2/sam2_image_predictor.py](sam2/sam2_image_predictor.py)

</details>



## Introduction and Purpose

This document provides a comprehensive guide to using SAM2 for image segmentation tasks. SAM2 (Segment Anything Model 2) is capable of segmenting objects in both images and videos, but this page focuses specifically on still image segmentation workflows. For video segmentation, see [Using SAM2 for Video Segmentation](#6).

The `SAM2ImagePredictor` class serves as the primary interface for all image segmentation tasks, providing methods to load images, apply different types of prompts, and generate segmentation masks.

Sources: [README.md:76-97]()

## Image Segmentation Workflow

The typical workflow for using SAM2 for image segmentation follows these steps:

```mermaid
flowchart LR
    A["Load SAM2 Model"] --> B["Set Image"]
    B --> C["Provide Prompts"]
    C --> D["Generate Masks"]
    
    subgraph "Prompt Types"
        E["Point Prompts"]
        F["Box Prompts"]
        G["Mask Prompts"]
    end
    
    C --- E
    C --- F
    C --- G
    
    D --> H["Post-process Results"]
```

Sources: [README.md:77-95](), [sam2/sam2_image_predictor.py:237-303]()

## Setting Up the SAM2ImagePredictor

### Loading a Model

There are two primary methods for loading a SAM2 model for image segmentation:

#### 1. Local Checkpoint Loading

```python
from sam2.build_sam import build_sam2
from sam2.sam2_image_predictor import SAM2ImagePredictor

checkpoint = "./checkpoints/sam2.1_hiera_large.pt"
model_cfg = "configs/sam2.1/sam2.1_hiera_l.yaml"
predictor = SAM2ImagePredictor(build_sam2(model_cfg, checkpoint))
```

#### 2. Hugging Face Loading

```python
from sam2.sam2_image_predictor import SAM2ImagePredictor

predictor = SAM2ImagePredictor.from_pretrained("facebook/sam2-hiera-large")
```

Sources: [README.md:84-93](), [README.md:132-138](), [sam2/sam2_image_predictor.py:68-83]()

### SAM2ImagePredictor Architecture

```mermaid
classDiagram
    class SAM2ImagePredictor {
        +SAM2Base model
        +SAM2Transforms _transforms
        +set_image(image)
        +set_image_batch(image_list)
        +predict(point_coords, point_labels, box, mask_input)
        +predict_batch(point_coords_batch, point_labels_batch, box_batch, mask_input_batch)
        -_prep_prompts(point_coords, point_labels, box, mask_logits, normalize_coords)
        -_predict(point_coords, point_labels, boxes, mask_input, multimask_output)
        +reset_predictor()
    }
    
    class SAM2Base {
        +image_encoder
        +sam_prompt_encoder
        +sam_mask_decoder
        +forward_image()
    }
    
    class SAM2Transforms {
        +transform_coords()
        +transform_boxes()
        +postprocess_masks()
    }
    
    SAM2ImagePredictor --> SAM2Base : contains
    SAM2ImagePredictor --> SAM2Transforms : uses
```

Sources: [sam2/sam2_image_predictor.py:20-43]()

## Basic Usage

### Setting an Image

Before making any predictions, you need to set an image to generate embeddings:

```python
# Using a numpy array (HxWxC format, RGB)
predictor.set_image(np_image)

# Using a PIL Image
predictor.set_image(pil_image)
```

The `set_image` method:
1. Transforms the image to the format expected by the model
2. Computes image embeddings using the model's backbone
3. Prepares feature maps for mask prediction

Sources: [sam2/sam2_image_predictor.py:85-130]()

### Making Predictions

After setting an image, you can make predictions using various prompts:

```python
# Make prediction with prompts
masks, iou_predictions, low_res_masks = predictor.predict(
    point_coords=points,      # Nx2 array of (x,y) point coordinates
    point_labels=labels,      # N array of labels (1=foreground, 0=background)
    box=box,                  # 4-element array [x1, y1, x2, y2] of box coordinates
    mask_input=prev_mask,     # Optional mask from previous prediction
    multimask_output=True,    # Whether to return multiple mask options
    return_logits=False       # Whether to return logits or binary masks
)
```

The output from `predict` includes:
- `masks`: Segmentation masks in CxHxW format (binary or logits based on `return_logits`)
- `iou_predictions`: Quality scores for each mask (useful when `multimask_output=True`)
- `low_res_masks`: Low-resolution mask logits that can be used in subsequent predictions

Sources: [sam2/sam2_image_predictor.py:237-303]()

## Prompt Types and Examples

SAM2 supports three types of prompts that can be used individually or in combination:

### 1. Point Prompts

Points indicate foreground or background locations:

```python
points = np.array([[500, 375], [250, 200]])  # Coordinates in (x,y) format
labels = np.array([1, 0])                    # 1=foreground, 0=background
masks, scores, _ = predictor.predict(point_coords=points, point_labels=labels)
```

### 2. Box Prompts

Bounding boxes indicate the region containing the object:

```python
box = np.array([100, 100, 400, 400])  # [x1, y1, x2, y2] format
masks, scores, _ = predictor.predict(box=box)
```

### 3. Mask Prompts

Previous masks can refine segmentation:

```python
# Use low_res_masks from a previous prediction
masks, scores, low_res_masks = predictor.predict(point_coords=points, point_labels=labels)
refined_masks, refined_scores, _ = predictor.predict(mask_input=low_res_masks)
```

Sources: [sam2/sam2_image_predictor.py:237-303](), [sam2/sam2_image_predictor.py:305-334](), [sam2/sam2_image_predictor.py:337-438]()

## Data Flow in Image Segmentation

```mermaid
sequenceDiagram
    participant User
    participant SAM2ImagePredictor
    participant SAM2Base
    participant SAM2Transforms
    
    User->>SAM2ImagePredictor: set_image(image)
    SAM2ImagePredictor->>SAM2Transforms: Transform image
    SAM2ImagePredictor->>SAM2Base: forward_image()
    SAM2Base-->>SAM2ImagePredictor: Return image embeddings
    SAM2ImagePredictor->>SAM2ImagePredictor: Store embeddings
    
    User->>SAM2ImagePredictor: predict(prompts)
    SAM2ImagePredictor->>SAM2ImagePredictor: _prep_prompts()
    SAM2ImagePredictor->>SAM2Base: sam_prompt_encoder(prompts)
    SAM2Base-->>SAM2ImagePredictor: Return prompt embeddings
    SAM2ImagePredictor->>SAM2Base: sam_mask_decoder(embeddings)
    SAM2Base-->>SAM2ImagePredictor: Return masks and scores
    SAM2ImagePredictor->>SAM2Transforms: postprocess_masks()
    SAM2ImagePredictor-->>User: Return processed masks
```

Sources: [sam2/sam2_image_predictor.py:337-438]()

## Working with Batches

SAM2 supports processing batches of images for improved efficiency:

### Setting a Batch of Images

```python
# List of numpy arrays (HxWxC format, RGB)
predictor.set_image_batch([image1, image2, image3])
```

### Predicting on Batches

```python
# Lists of prompts for each image in the batch
masks, scores, low_res_masks = predictor.predict_batch(
    point_coords_batch=[points1, points2, points3],
    point_labels_batch=[labels1, labels2, labels3],
    box_batch=[box1, box2, box3],
    mask_input_batch=[mask1, mask2, mask3]
)
```

The output is a list of masks, scores, and low-resolution masks for each image in the batch.

Sources: [sam2/sam2_image_predictor.py:132-173](), [sam2/sam2_image_predictor.py:175-235]()

## Performance Optimization

For optimal performance:

1. Use inference mode and autocast:
```python
with torch.inference_mode(), torch.autocast("cuda", dtype=torch.bfloat16):
    predictor.set_image(image)
    masks, _, _ = predictor.predict(prompts)
```

2. Consider batch processing for multiple images

3. Reuse the predictor instance across multiple images by calling `reset_predictor()` between images instead of creating new instances

Sources: [README.md:90-92](), [sam2/sam2_image_predictor.py:459-466]()

## Advanced Features

### Controlling Mask Thresholding

You can control how mask logits are converted to binary masks:

```python
# Set threshold during initialization (default is 0.0)
predictor = SAM2ImagePredictor(model, mask_threshold=0.3)

# Get logits and threshold manually
masks, _, _ = predictor.predict(prompts, return_logits=True)
custom_masks = masks > custom_threshold
```

### Post-processing Options

The predictor includes options for cleaning up masks:

```python
# Fill small holes in masks
predictor = SAM2ImagePredictor(model, max_hole_area=100)

# Remove small disconnected regions
predictor = SAM2ImagePredictor(model, max_sprinkle_area=100)
```

Sources: [sam2/sam2_image_predictor.py:20-49]()

## Automatic Mask Generation

For automatic segmentation without user prompts, see [Automatic Mask Generation](#5.1).

Sources: [README.md:97-98]()

---

# Page: Automatic Mask Generation

# Automatic Mask Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [notebooks/automatic_mask_generator_example.ipynb](notebooks/automatic_mask_generator_example.ipynb)
- [sam2/automatic_mask_generator.py](sam2/automatic_mask_generator.py)

</details>



## Overview

The Automatic Mask Generation (AMG) system in SAM2 provides a way to generate segmentation masks for all objects in an image without requiring user interaction or explicit prompts. Unlike the point, box, or mask-prompted segmentation capabilities in SAM2's core functionality, the automatic mask generator samples a grid of points across the image, generates candidate masks at each point, and then filters and refines these masks to produce a comprehensive set of high-quality segmentations.

This document covers the technical details of SAM2's automatic mask generation system, its architecture, configuration options, and usage patterns. For information about interactive segmentation using prompts, see [Using SAM2 for Image Segmentation](#5).

Sources: [sam2/automatic_mask_generator.py:36-57]()

## System Architecture

The automatic mask generator is implemented as the `SAM2AutomaticMaskGenerator` class that wraps around a `SAM2Base` model and uses the `SAM2ImagePredictor` for mask generation. The following diagram illustrates the relationship between these components:

```mermaid
classDiagram
    class SAM2AutomaticMaskGenerator {
        +SAM2ImagePredictor predictor
        +point_grids
        +points_per_batch
        +pred_iou_thresh
        +stability_score_thresh
        +mask_threshold
        +box_nms_thresh
        +crop_n_layers
        +output_mode
        +use_m2m
        +generate(image)
        -_generate_masks(image)
        -_process_crop(image, crop_box, layer_idx, orig_size)
        -_process_batch(points, im_size, crop_box, orig_size)
        +refine_with_m2m(points, point_labels, low_res_masks)
        +postprocess_small_regions(mask_data, min_area, nms_thresh)
    }
    
    class SAM2ImagePredictor {
        +SAM2Base model
        +set_image(image)
        +predict(points, labels)
    }
    
    class SAM2Base {
        +image_encoder
        +sam_prompt_encoder
        +sam_mask_decoder
    }
    
    class MaskData {
        +masks
        +iou_preds
        +points
        +boxes
        +rles
        +stability_score
        +crop_boxes
        +filter(keep_mask)
        +cat(other_mask_data)
    }
    
    SAM2AutomaticMaskGenerator --> SAM2ImagePredictor : uses
    SAM2ImagePredictor --> SAM2Base : contains
    SAM2AutomaticMaskGenerator ..> MaskData : creates and manipulates
```

Sources: [sam2/automatic_mask_generator.py:36-56](), [sam2/automatic_mask_generator.py:132-150]()

## Workflow

The automatic mask generation process follows this overall workflow:

```mermaid
flowchart TD
    subgraph "Initialization"
        A["Create SAM2AutomaticMaskGenerator 
        with configured parameters"] --> B["Build point grid based 
        on points_per_side"]
    end
    
    subgraph "Mask Generation Process"
        C["Call generate() with input image"] --> D["Generate crop boxes 
        (if crop_n_layers > 0)"]
        D --> E["For each crop, process points 
        in batches"]
        E --> F["Filter by predicted IoU
        and stability score"]
        F --> G["Apply NMS to remove 
        duplicate masks"]
        G --> H["Merge results from all crops"]
        H --> I["Convert masks to specified
        output format"]
    end
    
    B --> C
```

Sources: [sam2/automatic_mask_generator.py:170-222](), [sam2/automatic_mask_generator.py:224-249]()

## Usage

The automatic mask generator can be initialized with a pre-trained SAM2 model and then used to generate masks for images. Here's a typical usage pattern:

```python
# Initialize with a SAM2 model
amg = SAM2AutomaticMaskGenerator(
    model,
    points_per_side=32,           # Grid density
    pred_iou_thresh=0.8,          # Quality threshold
    stability_score_thresh=0.95,  # Stability threshold
    crop_n_layers=0,              # Image cropping layers (0 = no crops)
    output_mode="binary_mask"     # Output format
)

# Generate masks for an image
masks = amg.generate(image)

# Process the resulting masks
for mask in masks:
    segmentation = mask["segmentation"]  # The actual mask
    bbox = mask["bbox"]                  # Bounding box [x, y, w, h]
    area = mask["area"]                  # Area in pixels
    score = mask["predicted_iou"]        # Model's confidence
    stability = mask["stability_score"]  # Mask stability score
```

Alternatively, you can load a pre-trained model directly from the Hugging Face Hub:

```python
# Load directly from Hugging Face
amg = SAM2AutomaticMaskGenerator.from_pretrained("facebook/sam2-base-plus")

# Generate masks
masks = amg.generate(image)
```

Sources: [sam2/automatic_mask_generator.py:152-167](), [sam2/automatic_mask_generator.py:170-222]()

## Technical Details

### Point Grid Generation

The automatic mask generator works by sampling a grid of points across the image and using each point as a prompt for mask generation. The grid density is controlled by the `points_per_side` parameter, which determines how many points are sampled along each dimension.

```mermaid
flowchart LR
    subgraph "Point Grid Generation"
        A["Input: points_per_side"] --> B["Generate evenly spaced
        points over [0,1] interval"]
        B --> C["Create grid by taking 
        cartesian product"]
        C --> D["Scale grid to match
        image dimensions"]
    end
```

When processing large images, the system can divide the image into crops and generate separate point grids for each crop, with reduced density in deeper crop layers.

Sources: [sam2/automatic_mask_generator.py:106-118]()

### Mask Generation Process

The mask generation process happens in several stages:

1. **Grid Sampling**: Generate a grid of points across the image
2. **Batch Processing**: Process points in batches for efficiency
3. **Mask Prediction**: Generate masks for each point prompt
4. **Filtering**: Filter masks based on quality and stability
5. **Deduplication**: Remove duplicate masks using Non-Maximum Suppression (NMS)
6. **Post-processing**: Clean up small regions and artifacts

```mermaid
flowchart TD
    A["Input Image"] --> B["Generate Point Grid"]
    B --> C["Process Points in Batches"]
    C --> D["For each point: 
    Generate candidate masks"]
    D --> E["Filter by predicted IoU
    threshold (pred_iou_thresh)"]
    E --> F["Calculate and filter by
    stability score (stability_score_thresh)"]
    F --> G["Threshold masks and
    calculate bounding boxes"]
    G --> H["Filter boxes near crop edges"]
    H --> I["Convert masks to RLE format"]
    I --> J["Apply NMS to remove duplicates"]
    J --> K["Output final masks"]
    
    subgraph "Optional M2M Refinement (if use_m2m=True)"
        L["Take initial mask predictions"] --> M["Use as input for
        one-step refinement"]
        M --> N["Replace original masks
        with refined versions"]
    end
    
    D -->|if use_m2m=True| L
    N --> E
```

Sources: [sam2/automatic_mask_generator.py:224-249](), [sam2/automatic_mask_generator.py:294-384](), [sam2/automatic_mask_generator.py:437-454]()

### Image Cropping Strategy

For large images, processing the entire image at once may not be efficient or may exceed memory constraints. The automatic mask generator can divide the image into multiple overlapping crops, process each crop independently, and then merge the results.

```mermaid
flowchart LR
    subgraph "Image Cropping (if crop_n_layers > 0)"
        A["Original Image"] --> B["Generate crop boxes with
        overlap_ratio between crops"]
        B --> C["Process each crop independently"]
        C --> D["Merge results and remove
        duplicates between crops"]
    end
```

The `crop_n_layers` parameter controls the number of cropping layers to use:
- `crop_n_layers=0`: No cropping, process the entire image
- `crop_n_layers=1`: Divide the image into 4 overlapping crops
- `crop_n_layers=2`: Divide the image into 9 overlapping crops
- And so on, with each layer having 2²ⁿ crops

Sources: [sam2/automatic_mask_generator.py:226-248](), [sam2/automatic_mask_generator.py:251-292]()

### Filtering and Mask Selection

The system generates multiple candidate masks and applies several filtering steps to select high-quality masks:

1. **Prediction IoU Threshold**: Filters masks based on the model's confidence score
2. **Stability Score**: Measures how stable the mask is to changes in the binarization threshold
3. **Box NMS**: Removes duplicate masks based on box IoU
4. **Crop Edge Filtering**: Removes masks that touch crop boundaries

```mermaid
flowchart LR
    A["Candidate Masks"] --> B["Filter: 
    pred_iou > pred_iou_thresh"]
    B --> C["Filter: 
    stability_score > stability_score_thresh"]
    C --> D["Filter: 
    Remove boxes near crop edges"]
    D --> E["Filter: 
    Remove duplicates using NMS"]
    E --> F["Final Masks"]
```

Sources: [sam2/automatic_mask_generator.py:330-377]()

## Configuration Parameters

The `SAM2AutomaticMaskGenerator` provides numerous parameters to tune its behavior:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `points_per_side` | `int` | 32 | Number of points to sample along each side of the image |
| `points_per_batch` | `int` | 64 | Number of points to process in a single batch |
| `pred_iou_thresh` | `float` | 0.8 | Threshold for the model's predicted IoU score |
| `stability_score_thresh` | `float` | 0.95 | Threshold for the mask stability score |
| `stability_score_offset` | `float` | 1.0 | Offset for stability score calculation |
| `mask_threshold` | `float` | 0.0 | Threshold for binarizing mask predictions |
| `box_nms_thresh` | `float` | 0.7 | IoU threshold for NMS to filter duplicate masks |
| `crop_n_layers` | `int` | 0 | Number of crop layers (0 = no crops) |
| `crop_nms_thresh` | `float` | 0.7 | IoU threshold for NMS between crops |
| `crop_overlap_ratio` | `float` | 512/1500 | Overlap ratio between adjacent crops |
| `min_mask_region_area` | `int` | 0 | Minimum area for mask regions (0 = no filtering) |
| `output_mode` | `str` | "binary_mask" | Output format ("binary_mask", "uncompressed_rle", or "coco_rle") |
| `use_m2m` | `bool` | False | Whether to use mask-to-mask refinement |
| `multimask_output` | `bool` | True | Whether to output multiple masks per point |

Sources: [sam2/automatic_mask_generator.py:37-56](), [sam2/automatic_mask_generator.py:58-104]()

## Advanced Features

### Mask-to-Mask Refinement

When `use_m2m` is set to `True`, the system applies a one-step refinement process to improve mask quality:

1. Generate initial masks using point prompts
2. Use these initial masks as input to generate refined masks
3. Apply filtering on the refined masks

This can improve mask quality at the cost of additional computation.

Sources: [sam2/automatic_mask_generator.py:331-366](), [sam2/automatic_mask_generator.py:437-454]()

### Small Region Post-processing

The `postprocess_small_regions` method provides a way to clean up masks by removing small disconnected regions and holes:

```python
# After generating masks
mask_data = amg.generate(image)

# Apply post-processing to clean up small regions
cleaned_mask_data = SAM2AutomaticMaskGenerator.postprocess_small_regions(
    mask_data, 
    min_area=100,  # Minimum region area in pixels
    nms_thresh=0.7  # NMS threshold for filtering duplicates
)
```

This requires OpenCV to be installed and is useful for removing small artifacts in the generated masks.

Sources: [sam2/automatic_mask_generator.py:387-435]()

## Output Format

The `generate` method returns a list of dictionaries, where each dictionary contains information about a single mask:

```python
[
    {
        "segmentation": mask_data,  # Format depends on output_mode
        "area": int,                # Area in pixels
        "bbox": [x, y, w, h],       # Bounding box in XYWH format
        "predicted_iou": float,     # Model's predicted IoU score
        "point_coords": [[x, y]],   # Point prompt that generated this mask
        "stability_score": float,   # Mask stability score
        "crop_box": [x, y, w, h]    # Crop box used (if cropping was applied)
    },
    # ...more masks
]
```

The `segmentation` field format depends on the `output_mode` parameter:
- `"binary_mask"`: A binary numpy array with shape (H, W)
- `"uncompressed_rle"`: An uncompressed Run-Length Encoding dictionary
- `"coco_rle"`: A COCO-formatted RLE dictionary (requires pycocotools)

Sources: [sam2/automatic_mask_generator.py:198-220]()

---

# Page: Using SAM2 for Video Segmentation

# Using SAM2 for Video Segmentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [notebooks/video_predictor_example.ipynb](notebooks/video_predictor_example.ipynb)
- [sam2/sam2_video_predictor.py](sam2/sam2_video_predictor.py)

</details>



This document provides a comprehensive guide on using SAM2 for video segmentation tasks. It covers how to set up the video predictor, perform interactive segmentation, track objects through videos, and utilize advanced features such as multi-object tracking and performance optimization. For information about image segmentation with SAM2, see [Using SAM2 for Image Segmentation](#5).

## 1. Introduction to SAM2 Video Segmentation

SAM2 extends the Segment Anything Model capabilities to video by treating videos as sequences of frames with temporal consistency. The model uses an efficient memory-based architecture to track objects through frames, allowing for interactive segmentation that propagates through time.

```mermaid
flowchart TD
    subgraph "SAM2 Video Segmentation Process"
        A["Initial Frame Selection"] --> B["Prompt Addition\n(points/box/mask)"]
        B --> C["Generate Initial Segmentation"]
        C --> D["Propagate Through Video"]
        D --> E["Refine with Additional Prompts\n(Optional)"]
        E --> D
    end
```

Sources: [README.md:97-123]()

## 2. Video Predictor Architecture

SAM2 provides two main classes for video segmentation:

1. `SAM2VideoPredictor`: The base predictor for handling user interactions and managing the inference state for video segmentation
2. `SAM2VideoPredictorVOS`: An optimized version that uses PyTorch's compilation feature for accelerated video object segmentation (VOS)

```mermaid
classDiagram
    class SAM2Base {
        +image_encoder
        +memory_attention
        +memory_encoder
        +sam_prompt_encoder
        +sam_mask_decoder
        +forward_image()
        +track_step()
    }
    class SAM2VideoPredictor {
        -fill_hole_area
        -non_overlap_masks
        -clear_non_cond_mem_around_input
        -add_all_frames_to_correct_as_cond
        +init_state()
        +add_new_points_or_box()
        +add_new_mask()
        +propagate_in_video()
        +clear_all_prompts_in_frame()
        +reset_state()
        +remove_object()
    }
    class SAM2VideoPredictorVOS {
        +_compile_all_components()
        +forward_image()
        +_forward_sam_heads()
        +_encode_new_memory()
    }
    SAM2Base <|-- SAM2VideoPredictor
    SAM2VideoPredictor <|-- SAM2VideoPredictorVOS
```

Sources: [sam2/sam2_video_predictor.py:19-40](), [sam2/sam2_video_predictor.py:976-1223]()

## 3. Setting Up the Video Predictor

To use SAM2 for video segmentation, you need to first set up a video predictor with a model configuration and checkpoint.

### 3.1 Loading a Video Predictor

You can load a SAM2 video predictor in two ways:

#### Method 1: From local files
```python
from sam2.build_sam import build_sam2_video_predictor

checkpoint = "./checkpoints/sam2.1_hiera_large.pt"
model_cfg = "configs/sam2.1/sam2.1_hiera_l.yaml"
predictor = build_sam2_video_predictor(model_cfg, checkpoint)
```

#### Method 2: From Hugging Face
```python
from sam2.sam2_video_predictor import SAM2VideoPredictor

predictor = SAM2VideoPredictor.from_pretrained("facebook/sam2-hiera-large")
```

For optimal performance in video segmentation, use the optimized VOS predictor:

```python
from sam2.build_sam import build_sam2_video_predictor

predictor = build_sam2_video_predictor(model_cfg, checkpoint, vos_optimized=True)
```

Sources: [README.md:101-110](), [sam2/sam2_video_predictor.py:101-116]()

### 3.2 Predictor Options

The `SAM2VideoPredictor` accepts several initialization options that affect its behavior:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `fill_hole_area` | Maximum area of holes to fill in mask outputs | 0 |
| `non_overlap_masks` | Apply non-overlapping constraints to output object masks | False |
| `clear_non_cond_mem_around_input` | Whether to clear non-conditioning memory of surrounding frames after adding correction clicks | False |
| `add_all_frames_to_correct_as_cond` | Whether to add frames that receive correction clicks to the conditioning frame list | False |

Sources: [sam2/sam2_video_predictor.py:22-39]()

## 4. Video Segmentation Workflow

### 4.1 Initializing the Video State

The first step is to initialize a state for the video you want to segment. This loads the video and prepares the internal state structure for interactive segmentation.

```python
with torch.inference_mode(), torch.autocast("cuda", dtype=torch.bfloat16):
    state = predictor.init_state("path_to_your_video.mp4")
```

The `init_state` method accepts additional parameters to manage memory usage:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `offload_video_to_cpu` | Whether to offload video frames to CPU memory to save GPU memory | False |
| `offload_state_to_cpu` | Whether to offload inference state to CPU memory (trades speed for memory) | False |
| `async_loading_frames` | Enable asynchronous frame loading | False |

Sources: [sam2/sam2_video_predictor.py:41-99](), [README.md:112-116]()

### 4.2 State Management System

When working with video segmentation in SAM2, an inference state is maintained to track objects across frames. This state structure contains:

```mermaid
flowchart TD
    subgraph "Inference State"
        Video["Video Frames"] --> Features["Cached Features"]
        Features --> Objects["Object Tracking"]
        
        subgraph "Objects"
            ObjMap["Object ID Mappings"]
            InputsPerObj["Inputs Per Object"]
            OutputDict["Output Dictionaries"]
            FramesTracked["Tracked Frames"]
        end
        
        subgraph "Memory Management"
            Device["Device Settings"]
            Constants["Shared Constants"]
        end
    end
    
    Objects --> SegmentedVideo["Segmentation Results"]
```

Sources: [sam2/sam2_video_predictor.py:48-98]()

### 4.3 Adding Prompts

Once the state is initialized, you can add prompts to specify the objects you want to track. The prompts can be points, boxes, or masks.

#### Adding Points or Box Prompts

```python
# Add points with labels (1 for foreground, 0 for background)
frame_idx, object_ids, masks = predictor.add_new_points_or_box(
    state,
    frame_idx=0,         # Frame to add points to
    obj_id=1,            # Unique ID for the object
    points=[[500, 300]], # Coordinates in original video resolution
    labels=[1]           # 1 for foreground, 0 for background
)

# Or add a bounding box
frame_idx, object_ids, masks = predictor.add_new_points_or_box(
    state,
    frame_idx=0,
    obj_id=1,
    box=[300, 200, 500, 400]  # [x1, y1, x2, y2] format
)
```

#### Adding Mask Prompts

```python
# Add a mask (boolean array with shape matching the video resolution)
frame_idx, object_ids, masks = predictor.add_new_mask(
    state,
    frame_idx=0,
    obj_id=1,
    mask=your_mask_array  # Boolean array [H, W]
)
```

Sources: [sam2/sam2_video_predictor.py:160-293](), [sam2/sam2_video_predictor.py:299-381](), [README.md:114-116]()

### 4.4 Propagating Through Video

After adding prompts, you can propagate the segmentation through the video to track the objects. This is done using the `propagate_in_video` method, which returns an iterator yielding segmentation results for each frame.

```python
# Propagate the segmentation through the video
for frame_idx, object_ids, masks in predictor.propagate_in_video(state):
    # Process the segmentation results
    # frame_idx: current frame index
    # object_ids: list of tracked object IDs
    # masks: segmentation masks with shape [num_objects, 1, H, W]
    process_frame(frame_idx, object_ids, masks)
```

The `propagate_in_video` method accepts parameters to control the propagation:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `start_frame_idx` | Starting frame index for propagation | Earliest prompted frame |
| `max_frame_num_to_track` | Maximum number of frames to track | All frames |
| `reverse` | Whether to track in reverse direction | False |

Sources: [sam2/sam2_video_predictor.py:546-630](), [README.md:118-120]()

## 5. Advanced Features

### 5.1 Multi-object Tracking

SAM2 supports tracking multiple objects simultaneously. Each object is assigned a unique `obj_id` when prompts are added.

```mermaid
sequenceDiagram
    participant User
    participant SAM2VideoPredictor
    participant InferenceState
    
    User->>SAM2VideoPredictor: init_state(video_path)
    SAM2VideoPredictor->>InferenceState: Create state
    
    User->>SAM2VideoPredictor: add_new_points_or_box(state, frame_idx, obj_id=1, ...)
    SAM2VideoPredictor->>InferenceState: Add object 1
    
    User->>SAM2VideoPredictor: add_new_points_or_box(state, frame_idx, obj_id=2, ...)
    SAM2VideoPredictor->>InferenceState: Add object 2
    
    User->>SAM2VideoPredictor: propagate_in_video(state)
    SAM2VideoPredictor->>InferenceState: Propagate both objects
    SAM2VideoPredictor-->>User: Return masks for all objects
```

During propagation with multiple objects, the predictor handles all objects independently but applies non-overlapping constraints if the `non_overlap_masks` option is enabled.

Sources: [sam2/sam2_video_predictor.py:118-159](), [sam2/sam2_video_predictor.py:583-630]()

### 5.2 Object Removal

You can remove an object from tracking using the `remove_object` method:

```python
updated_obj_ids, updated_frames = predictor.remove_object(state, obj_id=1)
```

This method returns the updated list of object IDs and a list of frames that were affected by the removal. You can use this information to update your visualization.

Sources: [sam2/sam2_video_predictor.py:866-954]()

### 5.3 Clearing Prompts and Resetting State

You can clear all prompts on a specific frame for an object:

```python
frame_idx, object_ids, masks = predictor.clear_all_prompts_in_frame(state, frame_idx=0, obj_id=1)
```

To completely reset the tracking state for all objects:

```python
predictor.reset_state(state)
```

Sources: [sam2/sam2_video_predictor.py:632-702]()

## 6. Performance Optimization

### 6.1 Using SAM2VideoPredictorVOS for Acceleration

For maximum performance, SAM2 provides `SAM2VideoPredictorVOS`, an optimized version that uses PyTorch's `torch.compile` feature to accelerate video object segmentation.

```python
# When building the predictor, set vos_optimized=True
predictor = build_sam2_video_predictor(model_cfg, checkpoint, vos_optimized=True)
```

This creates a `SAM2VideoPredictorVOS` instance that compiles key components of the model for faster inference. Note that the first compilation may take some time, but subsequent runs will be significantly faster.

```mermaid
flowchart TD
    subgraph "SAM2VideoPredictorVOS Compilation"
        E["image_encoder"]
        ME["memory_encoder"] --> |"torch.compile"| ME_C["Compiled memory_encoder"]
        MA["memory_attention"] --> |"torch.compile"| MA_C["Compiled memory_attention"]
        PE["sam_prompt_encoder"] --> |"torch.compile"| PE_C["Compiled sam_prompt_encoder"]
        MD["sam_mask_decoder"] --> |"torch.compile"| MD_C["Compiled sam_mask_decoder"]
    end
    
    ME_C & MA_C & PE_C & MD_C --> Speedup["Faster Inference"]
```

Sources: [sam2/sam2_video_predictor.py:976-1012](), [README.md:17-19]()

### 6.2 Memory Optimization

SAM2 provides several options to optimize memory usage during video segmentation:

1. **Offloading video frames to CPU**: Set `offload_video_to_cpu=True` when calling `init_state` to keep only the current frame in GPU memory.

2. **Offloading state to CPU**: Set `offload_state_to_cpu=True` to store the inference state on CPU, which trades some speed for lower GPU memory usage.

3. **Mixed precision**: Use `torch.autocast("cuda", dtype=torch.bfloat16)` to run inference in lower precision for faster processing and lower memory usage.

When working with very long videos or limited GPU memory, these options can be combined for optimal performance.

Sources: [sam2/sam2_video_predictor.py:61-76](), [README.md:112-116]()

## 7. Example Workflow

Here's a complete example of using SAM2 for video segmentation:

```python
import torch
from sam2.build_sam import build_sam2_video_predictor
import cv2

# 1. Load the model
checkpoint = "./checkpoints/sam2.1_hiera_large.pt"
model_cfg = "configs/sam2.1/sam2.1_hiera_l.yaml"
predictor = build_sam2_video_predictor(model_cfg, checkpoint, vos_optimized=True)

# 2. Initialize the video state
video_path = "path/to/your/video.mp4"
with torch.inference_mode(), torch.autocast("cuda", dtype=torch.bfloat16):
    state = predictor.init_state(video_path, offload_video_to_cpu=True)
    
    # 3. Add prompts for multiple objects
    # Object 1: Add a bounding box
    predictor.add_new_points_or_box(state, frame_idx=0, obj_id=1, box=[100, 100, 200, 200])
    
    # Object 2: Add points
    predictor.add_new_points_or_box(
        state, frame_idx=0, obj_id=2, 
        points=[[300, 150], [350, 160]], 
        labels=[1, 1]
    )
    
    # 4. Propagate through the video
    for frame_idx, object_ids, masks in predictor.propagate_in_video(state):
        # Process each frame's results
        process_segmentation_results(frame_idx, object_ids, masks)
        
    # 5. Add refinement for object 1 at frame 10
    predictor.add_new_points_or_box(
        state, frame_idx=10, obj_id=1,
        points=[[150, 150]], labels=[1],
        clear_old_points=False  # Keep previous points
    )
    
    # 6. Re-propagate from frame 10
    for frame_idx, object_ids, masks in predictor.propagate_in_video(
        state, start_frame_idx=10
    ):
        # Process updated results
        process_updated_results(frame_idx, object_ids, masks)
```

Sources: [README.md:101-123]()

## 8. Summary

SAM2 provides a powerful framework for interactive video segmentation with the following key capabilities:

1. **Interactive prompting**: Add points, boxes, or masks to specify objects
2. **Temporal propagation**: Track objects through video frames
3. **Multi-object tracking**: Segment and track multiple objects simultaneously
4. **Refinement**: Add correction prompts to improve tracking accuracy
5. **Performance optimization**: Options for speed and memory efficiency

For specific details on performance optimization for video segmentation, see [Performance Optimization](#6.1).

Sources: [README.md:11-21](), [sam2/sam2_video_predictor.py:19-40]()

---

# Page: Performance Optimization

# Performance Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RELEASE_NOTES.md](RELEASE_NOTES.md)
- [sam2/benchmark.py](sam2/benchmark.py)
- [sam2/sam2_video_predictor.py](sam2/sam2_video_predictor.py)

</details>



This page documents the performance optimization techniques implemented in the SAM2 library for video segmentation tasks. It focuses on methods to improve inference speed and memory efficiency when using the SAM2 models with video data. For information about the general usage of SAM2 for video segmentation, see [Using SAM2 for Video Segmentation](#6).

## Overview of Performance Challenges

Video segmentation poses unique performance challenges compared to image segmentation due to:

1. Sequential processing of multiple frames
2. Need to maintain temporal coherence through memory mechanisms
3. Real-time or interactive requirements for many applications
4. Higher memory demands when tracking multiple objects

```mermaid
flowchart TD
    subgraph "Video Segmentation Pipeline"
        VideoLoading["Video Frame Loading"]
        FeatureExtraction["Feature Extraction"]
        MemoryEncoding["Memory Encoding"]
        ObjectTracking["Object Tracking"]
        MaskGeneration["Mask Generation"]
    end
    
    subgraph "Performance Bottlenecks"
        B1["Memory Consumption"]
        B2["Feature Extraction Time"]
        B3["Memory Attention Processing"]
        B4["Mask Decoder Computation"]
    end
    
    VideoLoading --> FeatureExtraction
    FeatureExtraction --> MemoryEncoding
    MemoryEncoding --> ObjectTracking
    ObjectTracking --> MaskGeneration
    
    B1 -.-> VideoLoading
    B2 -.-> FeatureExtraction
    B3 -.-> MemoryEncoding
    B3 -.-> ObjectTracking
    B4 -.-> MaskGeneration
```

Sources: [sam2/sam2_video_predictor.py:1-1224]()

## SAM2VideoPredictorVOS: Optimized Video Processing

The SAM2 library includes a specialized class `SAM2VideoPredictorVOS` that extends `SAM2VideoPredictor` with optimizations specifically for video object segmentation (VOS). This class is designed to maximize inference speed without compromising segmentation quality.

### PyTorch Compilation

The most significant performance optimization is the use of `torch.compile` to compile key model components. This feature, introduced in PyTorch 2.0 and improved in subsequent versions, can significantly accelerate model execution by optimizing the computational graph.

```mermaid
classDiagram
    class SAM2VideoPredictor {
        +init_state()
        +add_new_points_or_box()
        +add_new_mask()
        +propagate_in_video()
        #_get_image_feature()
        #_run_single_frame_inference()
        #_run_memory_encoder()
    }
    
    class SAM2VideoPredictorVOS {
        +_compile_all_components()
        +forward_image()
        +_forward_sam_heads()
        +_encode_new_memory()
    }
    
    SAM2VideoPredictor <|-- SAM2VideoPredictorVOS
```

Sources: [sam2/sam2_video_predictor.py:976-1223]()

The compilation process targets four key components of the model:

1. **Memory Encoder**: Responsible for encoding object appearance into memory
2. **Memory Attention**: Attends to stored memory to track objects across frames
3. **Prompt Encoder**: Processes user prompts (points, boxes, masks)
4. **Mask Decoder**: Generates segmentation masks

```python
def _compile_all_components(self):
    print("Compiling all components for VOS setting. First time may be very slow.")
    self.memory_encoder.forward = torch.compile(
        self.memory_encoder.forward,
        mode="max-autotune",
        fullgraph=True,
        dynamic=False,
    )

    self.memory_attention.forward = torch.compile(
        self.memory_attention.forward,
        mode="max-autotune",
        fullgraph=True,
        dynamic=True,  # Num. of memories varies
    )

    self.sam_prompt_encoder.forward = torch.compile(
        self.sam_prompt_encoder.forward,
        mode="max-autotune",
        fullgraph=True,
        dynamic=False,  # Accuracy regression on True
    )

    self.sam_mask_decoder.forward = torch.compile(
        self.sam_mask_decoder.forward,
        mode="max-autotune",
        fullgraph=True,
        dynamic=False,  # Accuracy regression on True
    )
```

Sources: [sam2/sam2_video_predictor.py:983-1011]()

### Compilation Adaptations

To make the model components more compilation-friendly, the `SAM2VideoPredictorVOS` class includes modified versions of several methods that explicitly clone tensors:

- `forward_image`: Clones backbone features and position encodings
- `_forward_sam_heads`: Clones sparse embeddings, dense embeddings, and image positional encoding
- `_encode_new_memory`: Clones memory features and positional encodings

This cloning helps `torch.compile` optimize the computational graph by ensuring tensor ownership and preventing aliasing issues.

Sources: [sam2/sam2_video_predictor.py:1013-1223]()

## Memory Optimization Strategies

SAM2 implements several strategies to optimize memory usage during video processing:

### 1. Selective CPU Offloading

The `init_state` method allows optional offloading of video frames and inference state to CPU memory:

```mermaid
flowchart LR
    subgraph "Memory Management Options"
        direction TB
        VideoFrames["Video Frames"]
        InferenceState["Inference State"]
        
        VideoFrames -->|"offload_video_to_cpu=True"| CPUVideoStorage["CPU Storage"]
        VideoFrames -->|"offload_video_to_cpu=False"| GPUVideoStorage["GPU Storage"]
        
        InferenceState -->|"offload_state_to_cpu=True"| CPUStateStorage["CPU Storage"]
        InferenceState -->|"offload_state_to_cpu=False"| GPUStateStorage["GPU Storage"]
    end
    
    CPUVideoStorage -.->|"Load when needed"| GPU["GPU Processing"]
    GPUVideoStorage -->|"Always available"| GPU
    
    CPUStateStorage -.->|"Load when needed"| GPU
    GPUStateStorage -->|"Always available"| GPU
```

Sources: [sam2/sam2_video_predictor.py:42-76]()

The option `offload_video_to_cpu=True` saves GPU memory with minimal performance impact, while `offload_state_to_cpu=True` provides additional memory savings but may reduce tracking FPS.

### 2. Feature Caching

The system caches the image features of recently processed frames to avoid redundant computation when interacting with the same frame multiple times:

```python
# Cache the most recent frame's feature (for repeated interactions with
# a frame; we can use an LRU cache for more frames in the future).
inference_state["cached_features"] = {frame_idx: (image, backbone_out)}
```

Sources: [sam2/sam2_video_predictor.py:713-717]()

### 3. Memory Clearing for Correction Clicks

When users provide correction clicks, the system can clear stored memory around those frames to prevent outdated information from affecting tracking:

```python
def _clear_non_cond_mem_around_input(self, inference_state, frame_idx):
    """
    Remove the non-conditioning memory around the input frame. When users provide
    correction clicks, the surrounding frames' non-conditioning memories can still
    contain outdated object appearance information and could confuse the model.
    """
    r = self.memory_temporal_stride_for_eval
    frame_idx_begin = frame_idx - r * self.num_maskmem
    frame_idx_end = frame_idx + r * self.num_maskmem
    # ... (implementation)
```

Sources: [sam2/sam2_video_predictor.py:956-974]()

## Activation and Measurement of Performance Optimizations

### Enabling Optimizations

To enable the full performance optimizations, use the `vos_optimized=True` parameter when building the video predictor:

```python
from sam2.build_sam import build_sam2_video_predictor

predictor = build_sam2_video_predictor(
    model_cfg, 
    sam2_checkpoint, 
    device=device, 
    vos_optimized=True  # Enable optimizations
)
```

Sources: [sam2/benchmark.py:30-33]()

### Benchmarking Performance

The SAM2 repository includes a benchmarking script that measures inference speed in frames per second (FPS):

```mermaid
sequenceDiagram
    participant U as "User"
    participant B as "Benchmark"
    participant P as "Predictor"
    
    U->>B: Run benchmark
    B->>P: Initialize with video
    B->>P: Add initial point prompts
    
    Note over B: Start warmup runs
    
    loop Warmup Runs
        B->>P: propagate_in_video()
        P-->>B: Return processed frames
        B->>B: Measure time
    end
    
    Note over B: Start benchmark runs
    
    loop Benchmark Runs
        B->>P: propagate_in_video()
        P-->>B: Return processed frames
        B->>B: Measure time
    end
    
    B->>U: Report average FPS
```

Sources: [sam2/benchmark.py:51-92]()

The benchmarking process includes:
1. Warm-up runs to allow JIT compilation to complete
2. Repeated tracking through the entire video sequence
3. Calculation of average frames per second

## Performance Considerations and Requirements

### Hardware Recommendations

The optimized video predictor performs best on:
- NVIDIA GPUs with Ampere architecture (RTX 30xx series) or newer
- GPUs with at least 16GB of VRAM for comfortable multi-object tracking
- Systems with sufficient CPU RAM for offloading when needed

### Software Requirements

For maximum performance:
- **PyTorch 2.5.1 or newer** is required for full support of the compilation features
- Enable TF32 precision on Ampere or newer NVIDIA GPUs
- Use bfloat16 precision when available

```python
torch.autocast(device_type="cuda", dtype=torch.bfloat16).__enter__()
if torch.cuda.get_device_properties(0).major >= 8:
    # turn on tfloat32 for Ampere GPUs
    torch.backends.cuda.matmul.allow_tf32 = True
    torch.backends.cudnn.allow_tf32 = True
```

Sources: [sam2/benchmark.py:20-24](), [RELEASE_NOTES.md:1-14]()

### Performance Impact of Key Settings

| Setting | Impact on Speed | Impact on Memory | Notes |
|---------|----------------|-----------------|-------|
| `vos_optimized=True` | ⬆️ Major increase | — Neutral | Enables compiled model components |
| `offload_video_to_cpu=True` | ⬇️ Minor decrease | ⬆️ Major decrease | Recommended for most cases |
| `offload_state_to_cpu=True` | ⬇️ Moderate decrease | ⬆️ Major decrease | Use when tracking many objects |
| TF32 precision | ⬆️ Moderate increase | — Neutral | For Ampere+ GPUs |
| bfloat16 precision | ⬆️ Moderate increase | ⬆️ Moderate decrease | Recommended when available |

Sources: [sam2/sam2_video_predictor.py:42-76](), [sam2/benchmark.py:20-24]()

## Best Practices for Maximum Performance

1. **Use the optimized predictor** by setting `vos_optimized=True` in `build_sam2_video_predictor`
2. **Enable video offloading** with `offload_video_to_cpu=True` to save GPU memory with minimal impact on speed
3. **Consider model size tradeoffs** - smaller model variants (tiny, small) offer faster performance at the cost of some accuracy
4. **Be aware of first-run compilation time** - the first run after enabling optimization will be significantly slower as PyTorch compiles the model components
5. **Use batch processing** where possible rather than processing objects sequentially
6. **Clear unused objects** when no longer needed for tracking to free resources

Sources: [sam2/sam2_video_predictor.py:976-1011](), [RELEASE_NOTES.md:1-14]()

## Comparison with Previous Implementations

The optimized implementation in SAM2VideoPredictorVOS significantly improves upon earlier versions:

1. **Full model compilation** vs. partial compilation (previous versions only compiled the image encoder)
2. **Independent per-object inference** allows for more flexible object tracking
3. **Relaxed assumptions about prompting** for multi-object tracking
4. **Support for adding new objects after tracking starts**

Sources: [RELEASE_NOTES.md:3-13]()

---

# Page: Utility Functions

# Utility Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sam2/utils/misc.py](sam2/utils/misc.py)
- [sam2/utils/transforms.py](sam2/utils/transforms.py)

</details>



This page documents the utility functions provided in the SAM2 codebase that support various image and video processing operations, coordinate transformations, mask manipulations, and hardware optimizations. These utilities serve as the foundation for higher-level components like the image and video predictors.

For information about the core model architecture, see [Core Architecture](#3). For using the models for image and video segmentation, see [Using SAM2 for Image Segmentation](#5) and [Using SAM2 for Video Segmentation](#6).

## Overview of Utility Functions

SAM2 provides a comprehensive set of utility functions organized by their functionality:

```mermaid
flowchart TD
    subgraph "SAM2 Utility Functions"
        A["Hardware & GPU Utilities"]
        B["Mask Processing Utilities"]
        C["Image & Video Loading"]
        D["Coordinate Transformations"]
        E["SAM2 Transforms Pipeline"]
    end

    A -->|"get_sdpa_settings()"| A1["Flash Attention & GPU Capability Detection"]
    
    B -->|"get_connected_components()"| B1["Connected Component Analysis"]
    B -->|"mask_to_box()"| B2["Convert Masks to Bounding Boxes"]
    B -->|"fill_holes_in_mask_scores()"| B3["Post-process Masks"]
    
    C -->|"load_video_frames()"| C1["Video Frame Loading"]
    C -->|"AsyncVideoFrameLoader"| C2["Asynchronous Frame Loading"]
    
    D -->|"transform_coords()"| D1["Normalize/Unnormalize Coordinates"]
    D -->|"transform_boxes()"| D2["Transform Bounding Box Coordinates"]
    
    E -->|"SAM2Transforms"| E1["Image Preprocessing & Normalization"]
    E -->|"postprocess_masks()"| E2["Resize & Clean Predicted Masks"]
```

Sources: [sam2/utils/misc.py:1-350](). [sam2/utils/transforms.py:1-119]()

## Hardware and GPU Utilities

SAM2 includes utilities to detect hardware capabilities and optimize model performance accordingly.

### GPU Capability Detection

The function `get_sdpa_settings()` determines the optimal settings for scaled dot-product attention based on:

1. GPU architecture (for Flash Attention compatibility)
2. PyTorch version (for Flash Attention v2 support)
3. Available hardware

```mermaid
flowchart TD
    Start["get_sdpa_settings()"] --> A{CUDA Available?}
    A -->|Yes| B{GPU Major Version ≥ 8?}
    A -->|No| E["use_flash_attn = False\nmath_kernel_on = True"]
    
    B -->|Yes| C["use_flash_attn = True"]
    B -->|No| D["use_flash_attn = False\nWarning: Flash Attention disabled"]
    
    C --> F{PyTorch ≥ 2.2?}
    D --> G["math_kernel_on = True"]
    
    F -->|Yes| H["math_kernel_on = False\nUse Flash Attention v2"]
    F -->|No| I["math_kernel_on = True\nWarning: Consider upgrading PyTorch"]
    
    E --> End["Return settings"]
    G --> End
    H --> End
    I --> End
```

Sources: [sam2/utils/misc.py:17-44]()

## Mask Processing Utilities

SAM2 provides several utilities for processing and manipulating segmentation masks.

### Connected Component Analysis

The `get_connected_components()` function identifies connected regions in binary masks using 8-connectivity:

```python
# Input: binary mask tensor of shape (N, 1, H, W)
# Output: labels and counts of connected components
labels, counts = get_connected_components(mask)
```

Sources: [sam2/utils/misc.py:47-63]()

### Mask to Bounding Box Conversion

The `mask_to_box()` function computes bounding box coordinates from binary masks:

```mermaid
flowchart LR
    A["Input Mask\n(B, 1, H, W)"] --> B["mask_to_box()"]
    B --> C["Create Coordinate Grid"]
    C --> D["Find Min/Max X,Y\nWhere Mask is True"]
    D --> E["Return Box Coordinates\n(B, 1, 4)"]
```

Sources: [sam2/utils/misc.py:66-89]()

### Mask Post-Processing

Two functions handle mask post-processing:

1. `fill_holes_in_mask_scores()` - Fills small holes in mask scores based on area threshold
2. `SAM2Transforms.postprocess_masks()` - Performs both hole filling and small region removal

```mermaid
flowchart TD
    subgraph "Mask Post-Processing"
        A["Input Mask"] --> B["Find Connected\nComponents in Background"]
        B --> C{"Is Area ≤ Threshold?"}
        C -->|Yes| D["Fill Hole with\nPositive Mask Score"]
        C -->|No| E["Keep Original Score"]
        D --> F["Final Processed Mask"]
        E --> F
    end
```

Sources: [sam2/utils/misc.py:312-338]() [sam2/utils/transforms.py:76-118]()

## Image and Video Loading Utilities

SAM2 provides utilities for loading and preprocessing images and videos for inference.

### Video Frame Loading

The system supports loading video frames from:
- MP4 video files (using Decord library)
- Directories of JPEG images

```mermaid
flowchart TD
    A["load_video_frames()"] --> B{"Input Type?"}
    
    B -->|MP4 File| C["load_video_frames_from_video_file()"]
    B -->|JPEG Directory| D["load_video_frames_from_jpg_images()"]
    
    C --> E["Decord Video Reader"]
    D --> F{"async_loading_frames?"}
    
    F -->|Yes| G["AsyncVideoFrameLoader"]
    F -->|No| H["Load All Frames"]
    
    E --> I["Normalize Images"]
    G --> I
    H --> I
    
    I --> J["Return Frames, Height, Width"]
```

Sources: [sam2/utils/misc.py:172-309]()

### Asynchronous Video Loading

For better user experience, SAM2 provides `AsyncVideoFrameLoader` to load video frames in a background thread:

```mermaid
classDiagram
    class AsyncVideoFrameLoader {
        -img_paths
        -image_size
        -offload_video_to_cpu
        -img_mean
        -img_std
        -images
        -thread
        +__init__()
        +__getitem__(index)
        +__len__()
    }
```

Key features:
- First frame loaded immediately (to get video dimensions)
- Remaining frames loaded asynchronously in background
- Thread-based loading with progress bar
- Exception handling for thread safety

Sources: [sam2/utils/misc.py:104-169]()

## SAM2 Transforms Pipeline

SAM2 provides a dedicated transforms class for preprocessing images and handling coordinate transformations.

### SAM2Transforms

The `SAM2Transforms` class handles:
1. Image resizing and normalization
2. Coordinate transformation between different spaces
3. Mask post-processing

```mermaid
classDiagram
    class SAM2Transforms {
        +resolution
        +mask_threshold
        +max_hole_area
        +max_sprinkle_area
        +mean
        +std
        +__call__(x)
        +forward_batch(img_list)
        +transform_coords(coords, normalize, orig_hw)
        +transform_boxes(boxes, normalize, orig_hw)
        +postprocess_masks(masks, orig_hw)
    }
```

Sources: [sam2/utils/transforms.py:15-118]()

### Coordinate Transformations

The transforms pipeline includes functions to handle coordinate conversions between:
- Absolute image coordinates
- Normalized coordinates (0-1)
- Model input resolution coordinates

This is critical for correctly processing point prompts and bounding boxes:

```mermaid
flowchart LR
    A["Input Coordinates\n(Image Space)"] --> B["transform_coords()"]
    B --> C{"normalize?"}
    C -->|Yes| D["Divide by Image\nDimensions"]
    C -->|No| E["Use Normalized\nCoordinates"]
    D --> F["Multiply by\nModel Resolution"]
    E --> F
    F --> G["Output Coordinates\n(Model Space)"]
```

Sources: [sam2/utils/transforms.py:46-74]()

## Helper Functions

Several helper functions support the main utilities:

1. `_load_img_as_tensor()` - Low-level image loading utility
2. `concat_points()` - Function to concatenate new and existing point prompts

```python
# Example: Adding new points to existing prompts
new_prompt = concat_points(
    old_point_inputs,  # Existing points and labels (or None)
    new_points,        # New point coordinates
    new_labels         # New point labels
)
```

Sources: [sam2/utils/misc.py:92-101]() [sam2/utils/misc.py:341-349]()

## Usage Examples

### Loading Video Frames

```python
# Load frames from a video file
frames, height, width = load_video_frames(
    video_path="path/to/video.mp4",
    image_size=1024,              # Target resolution
    offload_video_to_cpu=False,   # Keep frames on GPU
    compute_device=torch.device("cuda")
)

# Load frames from a directory of JPEGs (with async loading)
frames, height, width = load_video_frames(
    video_path="path/to/frames/", 
    image_size=1024,
    offload_video_to_cpu=True,    # Store frames on CPU to save GPU memory
    async_loading_frames=True     # Load in background
)
```

### Image Transformation

```python
# Create transforms pipeline
transforms = SAM2Transforms(
    resolution=1024,         # Model resolution
    mask_threshold=0.0,      # Threshold for binary mask
    max_hole_area=100.0      # Max area for hole filling
)

# Process a single image
transformed_img = transforms(pil_image)

# Process a batch of images
transformed_batch = transforms.forward_batch([pil_image1, pil_image2])
```

### Coordinate Transformation

```python
# Transform click coordinates from image space to model space
model_coords = transforms.transform_coords(
    coords=click_coords,        # Shape: (..., 2)
    normalize=True,             # Coordinates need normalization
    orig_hw=(image_h, image_w)  # Original image dimensions
)

# Transform bounding box from image space to model space
model_boxes = transforms.transform_boxes(
    boxes=box_coords,           # Shape: (B, 4) [x1, y1, x2, y2]
    normalize=True,
    orig_hw=(image_h, image_w)
)
```

---

# Page: Web Demo

# Web Demo

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend.Dockerfile](backend.Dockerfile)
- [demo/README.md](demo/README.md)
- [demo/frontend/src/demo/DemoConfig.tsx](demo/frontend/src/demo/DemoConfig.tsx)

</details>



The SAM2 Web Demo provides an interactive interface to explore and demonstrate the capabilities of the Segment Anything 2 (SAM2) model for both image and video segmentation tasks. This page covers setup instructions, configuration options, and usage guidance for running the web-based demonstration. For information about the core SAM2 architecture, see [Core Architecture](#3).

## Architecture Overview

The SAM2 Web Demo follows a client-server architecture with a frontend built using React TypeScript and a backend using Flask with GraphQL.

### System Architecture

```mermaid
graph TD
    subgraph "Frontend (React TypeScript)"
        UI["User Interface"]
        ImageUploader["Image/Video Uploader"]
        PromptHandler["Point/Box/Mask Prompts"]
        Visualizer["Result Visualizer"]
        EffectLayers["Effect Layers"]
    end
    
    subgraph "Backend (Flask + GraphQL)"
        API["GraphQL API"]
        ModelLoader["SAM2 Model Loader"]
        Inference["Inference Engine"]
        VideoProcessor["Video Processor (ffmpeg)"]
    end
    
    subgraph "SAM2 Integration"
        ImagePredictor["SAM2ImagePredictor"]
        VideoPredictor["SAM2VideoPredictor"]
        ModelVariants["Model Variants (tiny/small/base_plus/large)"]
    end
    
    UI --> ImageUploader
    UI --> PromptHandler
    UI --> Visualizer
    Visualizer --> EffectLayers
    
    ImageUploader --> API
    PromptHandler --> API
    API --> Visualizer
    
    API --> ModelLoader
    API --> Inference
    API --> VideoProcessor
    
    ModelLoader --> ModelVariants
    Inference --> ImagePredictor
    Inference --> VideoPredictor
    VideoProcessor --> VideoPredictor
```

Sources: [demo/README.md:1-24](), [demo/frontend/src/demo/DemoConfig.tsx:22-32]()

## Deployment Options

The SAM2 Web Demo can be deployed using Docker (simpler but CPU-only) or run locally with hardware acceleration support.

### Deployment Architecture

```mermaid
flowchart TD
    subgraph "Deployment Methods"
        Docker["Docker Deployment"]
        Local["Local Deployment"]
    end
    
    subgraph "Docker Environment"
        DockerCompose["docker compose up --build"]
        Dockerfile["backend.Dockerfile"]
        FrontendContainer["Frontend Container (Port 7262)"]
        BackendContainer["Backend Container (Port 7263)"]
        CPUOnly["CPU Inference Only"]
    end
    
    subgraph "Local Environment"
        CondaEnv["sam2-demo Conda Environment"]
        FrontendDev["Yarn Dev Server"]
        BackendServer["Gunicorn Server"]
        HardwareAccel["Hardware Acceleration"]
        MPS["MPS (macOS)"]
        CUDA["CUDA (NVIDIA)"]
        CPULocal["CPU Fallback"]
    end
    
    Docker --> DockerCompose
    DockerCompose --> Dockerfile
    Dockerfile --> FrontendContainer
    Dockerfile --> BackendContainer
    BackendContainer --> CPUOnly
    
    Local --> CondaEnv
    CondaEnv --> FrontendDev
    CondaEnv --> BackendServer
    BackendServer --> HardwareAccel
    HardwareAccel --> MPS
    HardwareAccel --> CUDA
    HardwareAccel --> CPULocal
```

Sources: [demo/README.md:39-62](), [backend.Dockerfile:1-16]()

## Setup Instructions

### Docker Deployment

The simplest way to run the demo is using Docker Compose:

```bash
docker compose up --build
```

This builds and starts both services, accessible at:
- Frontend: http://localhost:7262
- Backend: http://localhost:7263/graphql

Sources: [demo/README.md:39-54](), [backend.Dockerfile:1-64]()

### Local Deployment

For better performance, especially for video segmentation, running locally with hardware acceleration is recommended.

#### Backend Setup

1. Create and activate a Conda environment:
```bash
conda create --name sam2-demo python=3.10 --yes
conda activate sam2-demo
```

2. Install ffmpeg:
```bash
conda install -c conda-forge ffmpeg
```

3. Install SAM2 demo dependencies:
```bash
pip install -e '.[interactive-demo]'
```

4. Download the SAM2 checkpoints:
```bash
(cd ./checkpoints && ./download_ckpts.sh)
```

5. Start the backend service:
```bash
cd demo/backend/server/
PYTORCH_ENABLE_MPS_FALLBACK=1 \
APP_ROOT="$(pwd)/../../../" \
API_URL=http://localhost:7263 \
MODEL_SIZE=base_plus \
DATA_PATH="$(pwd)/../../data" \
DEFAULT_VIDEO_PATH=gallery/05_default_juggle.mp4 \
gunicorn \
    --worker-class gthread app:app \
    --workers 1 \
    --threads 2 \
    --bind 0.0.0.0:7263 \
    --timeout 60
```

Sources: [demo/README.md:55-118]()

#### Frontend Setup

1. Navigate to the frontend directory:
```bash
cd demo/frontend
```

2. Install dependencies:
```bash
yarn install
```

3. Start the development server:
```bash
yarn dev --port 7262
```

Sources: [demo/README.md:125-147]()

## Configuration Options

### Model Size

The SAM2 Web Demo supports different model sizes through the `MODEL_SIZE` environment variable:

| Model Size | Description | Performance |
|------------|-------------|-------------|
| tiny | Smallest model | Fastest, lower accuracy |
| small | Balanced model | Good speed/accuracy tradeoff |
| base_plus | Default model | Recommended for most uses |
| large | Largest model | Highest accuracy, slowest |

Sources: [backend.Dockerfile:2-2](), [demo/README.md:120-120]()

### Hardware Acceleration

The demo supports different hardware acceleration options:
- MPS (Metal Performance Shaders) for macOS (local setup only)
- CUDA for NVIDIA GPUs (with appropriate base image)
- CPU (fallback option)

Sources: [backend.Dockerfile:1-1](), [demo/README.md:46-48]()

### Key Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| MODEL_SIZE | SAM2 model size | base_plus |
| PYTORCH_ENABLE_MPS_FALLBACK | Enables MPS fallback | 1 |
| SAM2_DEMO_FORCE_CPU_DEVICE | Forces CPU execution | 0 |
| GUNICORN_WORKERS | Number of Gunicorn workers | 1 |
| GUNICORN_THREADS | Threads per worker | 2 |
| APP_ROOT | Application root directory | /opt/sam2 |

Sources: [backend.Dockerfile:6-15](), [demo/README.md:106-118]()

### Frontend Configuration

The frontend configuration includes:
- Demo name: "Segment Anything 2 Demo"
- Object limit: 3 objects maximum
- Default effect layers: Original background, Overlay highlight
- Maximum upload file size: 70MB

Sources: [demo/frontend/src/demo/DemoConfig.tsx:23-44]()

## User Workflow

### Typical Usage Flow

```mermaid
sequenceDiagram
    participant User
    participant Frontend as "Web UI"
    participant Backend as "GraphQL API"
    participant SAM2 as "SAM2 Models"
    
    User->>Frontend: Access demo at localhost:7262
    User->>Frontend: Upload image/video or use gallery
    Frontend->>Backend: Send media
    Backend->>SAM2: Initialize appropriate predictor
    
    alt Image Segmentation Flow
        User->>Frontend: Add point/box/mask prompts
        Frontend->>Backend: Send prompts
        Backend->>SAM2: Process with SAM2ImagePredictor
        SAM2-->>Backend: Return mask predictions
        Backend-->>Frontend: Send mask results
        Frontend-->>User: Display segmentation with effects
    else Video Segmentation Flow
        User->>Frontend: Navigate to keyframe
        User->>Frontend: Add prompts on keyframe
        Frontend->>Backend: Send frame and prompts
        Backend->>SAM2: Initialize SAM2VideoPredictor
        User->>Frontend: Request tracking
        Frontend->>Backend: Send tracking request
        Backend->>SAM2: Propagate masks through video
        SAM2-->>Backend: Return tracking results
        Backend-->>Frontend: Send tracked masks
        Frontend-->>User: Display tracked objects
    end
    
    User->>Frontend: Adjust visualization effects
    User->>Frontend: Download segmented media
```

Sources: [demo/frontend/src/demo/DemoConfig.tsx:37-42](), [demo/README.md:1-169]()

## Technical Details and Limitations

### Integration with SAM2

The web demo integrates with key SAM2 components:
- Uses `SAM2ImagePredictor` for image segmentation
- Uses `SAM2VideoPredictor` for video segmentation and tracking
- Supports up to 3 objects simultaneously (`demoObjectLimit`)
- Provides various visualization effects

Sources: [demo/frontend/src/demo/DemoConfig.tsx:37-37]()

### Demo Limitations

- **Object Tracking Limit**: Maximum of 3 objects can be tracked simultaneously
- **File Size Limit**: Maximum upload file size is 70MB
- **Performance**: Video processing may be slow on CPU-only systems
- **MPS Memory Issues**: Running on MPS may cause crashes due to memory limitations

Sources: [demo/frontend/src/demo/DemoConfig.tsx:37-44](), [demo/README.md:122-123]()

## Troubleshooting

### Common Issues

1. **MPS Memory Errors**: If experiencing crashes with MPS, try:
   - Setting `SAM2_DEMO_FORCE_CPU_DEVICE=1` to use CPU instead
   - Using a smaller model size (tiny or small)
   - Processing shorter or lower-resolution videos

2. **Docker Performance**: Docker on macOS doesn't support MPS acceleration, resulting in slower performance for video processing. For better performance, run the backend locally with MPS support.

3. **ffmpeg Issues**: Ensure ffmpeg is properly installed, as it's required for video processing.

Sources: [demo/README.md:122-123](), [backend.Dockerfile:18-27]()

---

# Page: Evaluation

# Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sav_dataset/sav_evaluator.py](sav_dataset/sav_evaluator.py)
- [sav_dataset/utils/sav_benchmark.py](sav_dataset/utils/sav_benchmark.py)

</details>



This document describes the evaluation tools and methodologies used to benchmark SAM2's performance on video segmentation tasks. The evaluation system primarily focuses on measuring the quality of video object segmentation through standardized metrics, following conventions established in datasets like DAVIS and SA-V.

## Overview of Evaluation System

The SAM2 evaluation system is designed to assess the model's performance on video object segmentation tasks by comparing predicted masks against ground truth annotations. The system supports multiple evaluation formats and provides comprehensive metrics to quantify segmentation quality.

```mermaid
flowchart TD
    subgraph "Evaluation System"
        Input["Input:\n- GT Masks Path\n- Prediction Masks Path"] --> Validation["Validate Folder Structure"]
        Validation --> ParallelEval["Parallel Evaluation"]
        ParallelEval --> VideoEval["VideoEvaluator\n(Per Video)"]
        VideoEval --> FrameEval["Frame-by-Frame\nEvaluation"]
        FrameEval --> Metrics["Calculate Metrics:\n- IoU (J)\n- Boundary F-score (F)\n- J&F"]
        Metrics --> Report["Generate Report"]
    end
```

Sources: [sav_dataset/sav_evaluator.py](), [sav_dataset/utils/sav_benchmark.py:316-488]()

## Supported Dataset Formats

The evaluation system supports two primary dataset structures:

### 1. SA-V Format

```mermaid
flowchart TD
    subgraph "SA-V Format Structure"
        root["GT_ROOT"] --> videoA["video_id"]
        videoA --> objA["000/"]
        videoA --> objB["001/"]
        objA --> frame1A["frame_id.png\n(Binary mask for object 000)"]
        objA --> frame2A["..."]
        objB --> frame1B["frame_id.png\n(Binary mask for object 001)"]
        objB --> frame2B["..."]
    end
```

### 2. DAVIS-like Format

```mermaid
flowchart TD
    subgraph "DAVIS-like Format Structure"
        root["GT_ROOT"] --> videoA["video_id"]
        videoA --> frame1["frame_id.png\n(May contain multiple objects)"]
        videoA --> frame2["..."]
    end
```

Sources: [sav_dataset/sav_evaluator.py:15-41](), [sav_dataset/utils/sav_benchmark.py:107-130]()

## Key Evaluation Components

The evaluation system consists of several key components working together to provide comprehensive assessment of SAM2's performance.

```mermaid
classDiagram
    class VideoEvaluator {
        +__init__(gt_root, pred_root, skip_first_and_last)
        +__call__(vid_name)
        +get_gt_and_pred(gt_path, pred_path, f_name, is_sav_format)
        +scan_vid_folder(vid_name)
        +consolidate(eval_results)
    }
    
    class Evaluator {
        +__init__(boundary, name, obj_id)
        +feed_frame(mask, gt)
        +conclude()
    }
    
    class benchmark {
        +benchmark(gt_roots, mask_roots, strict, num_processes, verbose, skip_first_and_last)
    }
    
    benchmark --> VideoEvaluator : uses
    VideoEvaluator --> Evaluator : uses
```

Sources: [sav_dataset/utils/sav_benchmark.py:26-145](), [sav_dataset/utils/sav_benchmark.py:225-313](), [sav_dataset/utils/sav_benchmark.py:316-488]()

## Evaluation Process

The evaluation process follows these steps:

1. **Initialization**: Paths to ground truth and prediction masks are provided to the `sav_evaluator.py` script.

2. **Folder Validation**: The system validates that both ground truth and prediction folders have the same structure. In strict mode, all videos in ground truth must have corresponding predictions.

3. **Parallel Processing**: Multiple videos are evaluated in parallel using Python's multiprocessing to improve performance.

4. **Per-Video Evaluation**: For each video:
   - The folder structure is scanned to determine format (SA-V or DAVIS-like)
   - For each object in the video:
     - Each frame is processed (optionally skipping first and last frames)
     - Ground truth and prediction masks are compared
     - Metrics are accumulated

5. **Report Generation**: Results are compiled and saved to a CSV file in the prediction root directory.

```mermaid
sequenceDiagram
    participant User
    participant Evaluator as "sav_evaluator.py"
    participant Benchmark as "benchmark()"
    participant VideoEval as "VideoEvaluator"
    participant FrameEval as "Evaluator"
    
    User->>Evaluator: Run with GT and Pred paths
    Evaluator->>Benchmark: Call benchmark()
    Benchmark->>Benchmark: Validate folders
    loop For each video
        Benchmark->>VideoEval: Process video
        VideoEval->>VideoEval: Scan folder structure
        loop For each object
            loop For each frame
                VideoEval->>FrameEval: Feed frame
                FrameEval->>FrameEval: Compute IoU and F-score
            end
            FrameEval->>VideoEval: Return metrics
        end
        VideoEval->>Benchmark: Return video results
    end
    Benchmark->>Benchmark: Compute global metrics
    Benchmark->>User: Display results
    Benchmark->>User: Save CSV report
```

Sources: [sav_dataset/sav_evaluator.py:80-89](), [sav_dataset/utils/sav_benchmark.py:316-488]()

## Evaluation Metrics

The system uses three primary metrics to evaluate segmentation quality:

### 1. Intersection over Union (IoU or "J" metric)

The IoU measures the overlap between the predicted mask and ground truth mask:

```
IoU = intersection / (union - intersection)
```

where:
- intersection = area of overlap between prediction and ground truth
- union = total area covered by both prediction and ground truth

### 2. Boundary F-score ("F" metric)

The Boundary F-score evaluates the precision and recall of boundary pixels:

```
F = 2 * precision * recall / (precision + recall)
```

where:
- precision = matched predicted boundary pixels / total predicted boundary pixels
- recall = matched ground truth boundary pixels / total ground truth boundary pixels

Boundary pixels are dilated by a small radius (default: 0.8% of image diagonal) to account for small misalignments.

### 3. J&F Score

The J&F score is the average of IoU and Boundary F-score, providing a balanced assessment of segmentation quality:

```
J&F = (J + F) / 2
```

Sources: [sav_dataset/utils/sav_benchmark.py:215-313](), [sav_dataset/utils/sav_benchmark.py:156-213]()

## Running Evaluation

To evaluate SAM2's performance on a dataset, use the `sav_evaluator.py` script with the following parameters:

| Parameter | Description |
|-----------|-------------|
| `--gt_root` | Path to the ground truth annotations folder |
| `--pred_root` | Path to the predicted masks folder (must match GT structure) |
| `--num_processes` | Number of concurrent processes for parallel evaluation (default: 16) |
| `--strict` | Enforce that all videos in GT have corresponding predictions |
| `--quiet` | Run evaluation without printing information to console |
| `--do_not_skip_first_and_last_frame` | Include first and last frames in evaluation (not standard for semi-supervised VOS) |

Example usage:

```bash
python sav_dataset/sav_evaluator.py --gt_root /path/to/gt_masks --pred_root /path/to/pred_masks
```

Sources: [sav_dataset/sav_evaluator.py:44-79](), [sav_dataset/sav_evaluator.py:80-89]()

## Output Format

The evaluation results are presented in two formats:

1. **Console Output**: If verbose mode is enabled, detailed results are printed to the console, showing per-video and global metrics.

2. **CSV Report**: A CSV file named `results.csv` is saved in the prediction root directory with the following format:

```
sequence,obj, J&F,   J,   F
Global score,   , 75.3, 72.1, 78.5
video_name,001, 80.1, 78.5, 81.7
video_name,002, 72.6, 69.8, 75.4
...
```

This format provides:
- Overall global scores across all objects and videos
- Per-object scores for each video
- All three metrics (J&F, J, F) reported for each entry

Sources: [sav_dataset/utils/sav_benchmark.py:457-481]()

## Special Evaluation Considerations

### First and Last Frame Skipping

By default, the evaluation system skips the first and last frames of each video. This is standard practice in semi-supervised video object segmentation evaluation (like DAVIS benchmark) because:

1. The first frame often provides the initial segmentation (annotation)
2. The last frame may have special handling in some methods

This behavior can be changed using the `--do_not_skip_first_and_last_frame` flag.

### Multi-dataset Evaluation

The system supports evaluating on multiple datasets at once, calculating metrics separately for each dataset as well as globally.

Sources: [sav_dataset/utils/sav_benchmark.py:344-351](), [sav_dataset/sav_evaluator.py:70-77]()

---

# Page: Model Versions and Release Notes

# Model Versions and Release Notes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [RELEASE_NOTES.md](RELEASE_NOTES.md)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the Segment Anything Model 2 (SAM2) versions, their release timeline, specific features, and performance characteristics. It serves as a reference for understanding the evolution of the SAM2 model family and guides users in selecting the appropriate model variant for their needs. For information about model architecture, see [Core Architecture](#3).

## Release Timeline

```mermaid
timeline
    title "SAM2 Release Timeline"
    section 2024
        July 29 : "Initial SAM2 Release" : "First public release of SAM2 models"
        September 30 : "SAM2.1 Developer Suite" : "Improved checkpoints, training code, web demo"
        December 11 : "Video Optimization Update" : "Full model compilation for VOS speedup, improved multi-object tracking"
```

Sources: [README.md:15-21](), [RELEASE_NOTES.md:1-28]()

## Model Variants Overview

SAM2 is available in four size variants, each offering different tradeoffs between performance and computational requirements. The model variants follow a progression from smallest to largest:

```mermaid
graph LR
    subgraph "SAM2 Model Variants"
        Tiny["Tiny\n(38.9M parameters)"] --> Small["Small\n(46M parameters)"]
        Small --> BasePlus["Base Plus\n(80.8M parameters)"]
        BasePlus --> Large["Large\n(224.4M parameters)"]
    end
    
    subgraph "Performance Tradeoffs"
        Speed["Speed"] -.-> Tiny
        Accuracy["Accuracy"] -.-> Large
    end
```

Sources: [README.md:164-182]()

### Model Characteristics

All model variants share the same architecture but differ in parameter count and performance:

| Model       | Parameter Count | Description                                               |
|-------------|----------------|-----------------------------------------------------------|
| Tiny        | 38.9M          | Fastest variant, suitable for resource-constrained environments |
| Small       | 46M            | Balanced performance with modest resource requirements     |
| Base Plus   | 80.8M          | Enhanced capabilities with moderate resource requirements  |
| Large       | 224.4M         | Highest accuracy, requires more computational resources    |

Sources: [README.md:164-182]()

## SAM2.1 Release (September 2024)

The SAM2.1 release introduced significant improvements to the model's performance across all variants. Released on September 30, 2024, this update included:

1. Improved model checkpoints with better performance on benchmark datasets
2. Training and fine-tuning code release
3. Web demo code (frontend + backend) release

### SAM2.1 Checkpoint Performance

```mermaid
graph TD
    subgraph "SAM2.1 Models and Checkpoints"
        Tiny["sam2.1_hiera_tiny\nconfig: sam2.1_hiera_t.yaml\n38.9M params"]
        Small["sam2.1_hiera_small\nconfig: sam2.1_hiera_s.yaml\n46M params"]
        BasePlus["sam2.1_hiera_base_plus\nconfig: sam2.1_hiera_b+.yaml\n80.8M params"]
        Large["sam2.1_hiera_large\nconfig: sam2.1_hiera_l.yaml\n224.4M params"]
    end
```

| Model                 | Speed (FPS) | SA-V test (J&F) | MOSE val (J&F) | LVOS v2 (J&F) |
|-----------------------|-------------|-----------------|----------------|---------------|
| sam2.1_hiera_tiny     | 91.2        | 76.5            | 71.8           | 77.3          |
| sam2.1_hiera_small    | 84.8        | 76.6            | 73.5           | 78.3          |
| sam2.1_hiera_base_plus| 64.1        | 78.2            | 73.7           | 78.2          |
| sam2.1_hiera_large    | 39.5        | 79.5            | 74.6           | 80.6          |

Sources: [README.md:164-171]()

## Original SAM2 Release (July 2024)

The initial SAM2 models were released on July 29, 2024. These models represented the first version of the Segment Anything Model 2, extending segmentation capabilities from images to videos.

### SAM2 Original Checkpoint Performance

| Model               | Speed (FPS) | SA-V test (J&F) | MOSE val (J&F) | LVOS v2 (J&F) |
|---------------------|-------------|-----------------|----------------|---------------|
| sam2_hiera_tiny     | 91.5        | 75.0            | 70.9           | 75.3          |
| sam2_hiera_small    | 85.6        | 74.9            | 71.5           | 76.4          |
| sam2_hiera_base_plus| 64.8        | 74.7            | 72.8           | 75.8          |
| sam2_hiera_large    | 39.7        | 76.0            | 74.6           | 79.8          |

Sources: [README.md:176-182]()

## December 2024 Update

Released on December 11, 2024, this update focused on performance optimization for video object segmentation (VOS) and improvements to the multi-object tracking capabilities.

### Video Optimization Features

```mermaid
flowchart TD
    subgraph "December 2024 Update Features"
        ModelCompile["Full Model Compilation\n(torch.compile)"]
        MultiObject["Independent Per-Object Inference"]
        TrackingRelaxation["Relaxed Multi-Object Tracking\nAssumptions"]
        NewObjects["Support for Adding Objects\nAfter Tracking Starts"]
    end
    
    subgraph "Implementation Details"
        VosOptimized["vos_optimized=True option in\nbuild_sam2_video_predictor()"]
        SAM2VideoPredictorVOS["SAM2VideoPredictorVOS class"]
        SAM2VideoPredictor["Updated SAM2VideoPredictor class"]
        PyTorch["Requires PyTorch 2.5.1+"]
    end
    
    ModelCompile --> VosOptimized
    ModelCompile --> SAM2VideoPredictorVOS
    ModelCompile --> PyTorch
    MultiObject --> SAM2VideoPredictor
    TrackingRelaxation --> SAM2VideoPredictor
    NewObjects --> SAM2VideoPredictor
```

Sources: [RELEASE_NOTES.md:3-13]()

Key features of this update include:

1. **Full Model Compilation**:
   - Enabled `torch.compile` for the entire SAM2 model for video processing
   - Activated via `vos_optimized=True` in `build_sam2_video_predictor`
   - Implemented in the new `SAM2VideoPredictorVOS` class
   - Requires PyTorch 2.5.1 or higher for full support

2. **Improved Multi-Object Tracking**:
   - Updated `SAM2VideoPredictor` to handle each object independently
   - Relaxed assumptions about non-prompted objects during tracking
   - Added support for adding new objects after tracking has started
   - Previous implementation preserved in `sam2_video_predictor_legacy.py`

Sources: [RELEASE_NOTES.md:3-13]()

## Performance Benchmarks

The table below shows the performance improvement between SAM2 (July 2024) and SAM2.1 (September 2024) across different benchmarks:

| Model Size | Version | SA-V test (J&F) Improvement | MOSE val (J&F) Improvement | LVOS v2 (J&F) Improvement |
|------------|---------|------------------------------|----------------------------|---------------------------|
| Tiny       | 2.0→2.1 | +1.5                         | +0.9                       | +2.0                      |
| Small      | 2.0→2.1 | +1.7                         | +2.0                       | +1.9                      |
| Base Plus  | 2.0→2.1 | +3.5                         | +0.9                       | +2.4                      |
| Large      | 2.0→2.1 | +3.5                         | 0                          | +0.8                      |

Sources: [README.md:164-182]()

## Using Specific Model Versions

### Loading SAM2.1 Models

```python
# From local files
import torch
from sam2.build_sam import build_sam2
from sam2.sam2_image_predictor import SAM2ImagePredictor

checkpoint = "./checkpoints/sam2.1_hiera_large.pt"
model_cfg = "configs/sam2.1/sam2.1_hiera_l.yaml"
predictor = SAM2ImagePredictor(build_sam2(model_cfg, checkpoint))

# From Hugging Face
from sam2.sam2_image_predictor import SAM2ImagePredictor
predictor = SAM2ImagePredictor.from_pretrained("facebook/sam2-hiera-large")
```

Sources: [README.md:55-140]()

### Enabling Video Optimization

To utilize the video optimization features from the December 2024 update:

```python
import torch
from sam2.build_sam import build_sam2_video_predictor

checkpoint = "./checkpoints/sam2.1_hiera_large.pt"
model_cfg = "configs/sam2.1/sam2.1_hiera_l.yaml"
# Enable the optimized video predictor
predictor = build_sam2_video_predictor(model_cfg, checkpoint, vos_optimized=True)
```

Sources: [RELEASE_NOTES.md:5-9]()

## Migration Notes

When upgrading between versions:

1. **SAM2 to SAM2.1**:
   - Uninstall previous version: `pip uninstall SAM-2`
   - Pull latest code: `git pull`
   - Reinstall following standard installation instructions
   - Update checkpoint paths to use the SAM2.1 checkpoints

2. **Pre-December 2024 to December 2024 Update**:
   - Update to PyTorch 2.5.1 or higher for full support
   - Review multi-object tracking code if using custom implementations
   - Note that the previous multi-object tracking behavior is preserved in `sam2_video_predictor_legacy.py`

Sources: [README.md:25-27](), [RELEASE_NOTES.md:3-13]()