# Page: AnimateDiff Overview

# AnimateDiff Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [__assets__/demos/scribble/scribble_2_readme.png](__assets__/demos/scribble/scribble_2_readme.png)
- [__assets__/docs/animatediff.md](__assets__/docs/animatediff.md)
- [__assets__/docs/gallery.md](__assets__/docs/gallery.md)
- [__assets__/figs/adapter_explain.png](__assets__/figs/adapter_explain.png)
- [animatediff/models/resnet.py](animatediff/models/resnet.py)
- [animatediff/models/sparse_controlnet.py](animatediff/models/sparse_controlnet.py)
- [animatediff/models/unet_blocks.py](animatediff/models/unet_blocks.py)
- [animatediff/pipelines/pipeline_animation.py](animatediff/pipelines/pipeline_animation.py)

</details>



AnimateDiff is a plug-and-play module designed to transform text-to-image diffusion models into animation generators without requiring specific tuning. It extends models like Stable Diffusion by adding motion modules that enable temporal consistency, allowing the generation of coherent animations from text prompts while preserving the visual quality of the underlying image model.

This document provides a high-level overview of AnimateDiff's architecture, core components, workflow, and key features. For more specific usage information, see [Using AnimateDiff](#4), [Command Line Interface](#4.1), or [Web UI](#4.2).

## System Architecture

AnimateDiff uses a modular design that allows integration with various text-to-image models while adding the temporal dimension needed for animation.

```mermaid
graph TD
    User([User]) --- WebUI["Gradio Web UI"]
    User --- CLI["Command Line Interface"]
    
    CLI --- AnimateScript["scripts/animate.py"]
    WebUI --- AppController["AnimateController in app.py"]
    
    subgraph "Core Components"
        AnimateScript --- AP["Animation Pipeline"]
        AppController --- AP
        AP --- UNet["UNet3DConditionModel"]
        AP --- TextEnc["Text Encoder"]
        AP --- VAE["Variational Autoencoder"]
        AP --- SparseCtrl["SparseControlNet"]
        UNet --- MotionModule["Motion Module"]
    end
    
    subgraph "Model Types"
        MotionModule
        LoRA["LoRA Adapters"]
        DreamBooth["DreamBooth Models"]
    end
    
    UNet --- LoRA
    UNet --- DreamBooth
    
    subgraph "Data"
        ConfigFiles["Configuration Files"]
        ModelWeights["Model Weights"]
    end
    
    AnimateScript --- ConfigFiles
    AppController --- ConfigFiles
    AP --- ModelWeights
```

Sources: [README.md:25-99](). [animatediff/pipelines/pipeline_animation.py:37-42]().

## Core Components

### Animation Pipeline

The Animation Pipeline orchestrates the entire generation process, handling the flow of data through all components. It's built on the DiffusionPipeline framework from the diffusers library, with specialized extensions for video generation.

Key responsibilities:
- Text prompt encoding
- Initial latent generation
- Iterative denoising with diffusion scheduling
- Incorporating guidance from SparseControlNet (optional)
- Decoding latents to pixel space for final video output

```mermaid
classDiagram
    class AnimationPipelineOutput {
        +videos: torch.Tensor or np.ndarray
    }
    
    class AnimationPipeline {
        +vae: AutoencoderKL
        +text_encoder: CLIPTextModel
        +tokenizer: CLIPTokenizer
        +unet: UNet3DConditionModel
        +scheduler: DiffusionScheduler
        +controlnet: SparseControlNetModel
        +__call__(prompt, video_length, etc)
        +_encode_prompt(prompt, device, etc)
        +prepare_latents(batch_size, etc)
        +decode_latents(latents)
    }
```

Sources: [animatediff/pipelines/pipeline_animation.py:42-121](), [animatediff/pipelines/pipeline_animation.py:319-541]().

### UNet3DConditionModel with Motion Module

The UNet3DConditionModel extends the standard UNet architecture used in text-to-image models with temporal dimensionality to handle videos. The key innovation is the integration of motion modules at multiple resolution levels, which provide temporal consistency across frames.

```mermaid
graph TD
    subgraph "UNet3DConditionModel"
        Input["Input Latents"] --> Down1["Down Block 1"]
        Down1 --> Down2["Down Block 2"]
        Down2 --> Down3["Down Block 3"]
        Down3 --> Mid["Mid Block"]
        Mid --> Up3["Up Block 3"]
        Up3 --> Up2["Up Block 2"]
        Up2 --> Up1["Up Block 1"]
        Up1 --> Output["Output Latents"]
        
        Down1 --- MM1["Motion Module"]
        Down2 --- MM2["Motion Module"]
        Down3 --- MM3["Motion Module"]
        Mid --- MM4["Motion Module"]
        Up3 --- MM5["Motion Module"]
        Up2 --- MM6["Motion Module"]
        Up1 --- MM7["Motion Module"]
    end
```

The motion modules are integrated at each resolution level of the UNet and contain temporal transformers that process information across frames to ensure smooth and coherent motion.

Sources: [animatediff/models/unet_blocks.py:12-168](), [README.md:106-119]().

### SparseControlNet

SparseControlNet provides spatial control over generated animations using RGB images or sketches. Unlike traditional ControlNet that requires control signals for every frame, SparseControlNet works with sparse inputs (e.g., only a few key frames), making it more practical for animation generation.

```mermaid
graph TD
    CondInput["Conditioning Images"] --> CondEmb["ControlNet Conditioning Embedding"]
    CondEmb --> ResConn["Residual Connections"]
    ResConn --> UNetDown["UNet Down Blocks"]
    ResConn --> UNetMid["UNet Mid Block"]
    
    subgraph "SparseControlNetModel"
        CondEmb
        ResConn
    end
```

SparseControlNet works by:
1. Processing conditioning images (RGB or sketches)
2. Generating residual connections at multiple resolution levels
3. Injecting these residual connections into the UNet during denoising

Sources: [animatediff/models/sparse_controlnet.py:85-581](), [README.md:123-136]().

## Inference Pipeline Flow

The animation generation process involves several coordinated steps:

```mermaid
sequenceDiagram
    participant User
    participant CLI as scripts/animate.py
    participant AP as Animation Pipeline
    participant UNet
    participant SCN as SparseControlNet
    participant VAE
    
    User->>CLI: Run with config file
    CLI->>AP: Initialize pipeline
    CLI->>CLI: Load configuration
    CLI->>CLI: Load model weights
    CLI->>AP: Set parameters (prompt, steps, guidance_scale, etc.)
    
    AP->>AP: Encode text prompt
    AP->>AP: Generate initial noise
    
    loop For each denoising step
        AP->>SCN: Process control images (if using SparseCtrl)
        SCN->>UNet: Provide residual connections
        AP->>UNet: Denoise latents
        UNet->>AP: Return denoised latents
        AP->>AP: Apply guidance scale
        AP->>AP: Update latents with scheduler
    end
    
    AP->>VAE: Decode latents to pixels
    AP->>CLI: Return generated video
    CLI->>User: Save video to disk
```

Sources: [animatediff/pipelines/pipeline_animation.py:319-541](), [README.md:51-71]().

## Key Features and Capabilities

### 1. Motion Module

The primary innovation of AnimateDiff is the motion module that adds temporal consistency to generated animations. These modules are trained on video data and learn motion patterns that can be applied to any text-to-image model.

The motion module architecture includes:
- Temporal transformers that process information across frames
- Temporal attention mechanisms for frame-to-frame consistency
- Integration points at multiple resolution levels in the UNet

Sources: [README.md:103-120](), [animatediff/models/unet_blocks.py:243-249]().

### 2. MotionLoRA Adapters

MotionLoRA adapters provide fine-grained control over specific motion patterns, such as:
- Camera movements (zoom in/out, pan left/right, tilt up/down)
- Rotation effects (rolling clockwise/anticlockwise)

These are lightweight adapters (only ~77 MB each) that can be combined for complex motion patterns.

Sources: [README.md:227-299]().

### 3. SparseControlNet

SparseControlNet enables spatial control over generated animations using:
- RGB images for realistic reference
- Sketches for structural guidance
- Sparse control points (not requiring a full sequence of control frames)

This allows for more precise control over the content and structure of the generated animations.

Sources: [README.md:124-136](), [animatediff/models/sparse_controlnet.py:85-581]().

## Technical Implementation

AnimateDiff follows a three-stage approach:

1. **Domain Adaptation**: Training domain adapters to handle visual artifacts in the training dataset.
2. **Motion Learning**: Training motion modules to learn real-world motion patterns from video data.
3. **Pattern Adaptation**: Creating MotionLoRA adapters for specific motion patterns.

This approach allows AnimateDiff to leverage existing text-to-image models while adding the temporal dimension needed for animation generation.

```mermaid
graph LR
    subgraph "Implementation Stages"
        direction TB
        Stage1["1. Domain Adapter"] --> Stage2["2. Motion Module Training"]
        Stage2 --> Stage3["3. MotionLoRA Adaptation"]
    end
    
    subgraph "Model Components"
        direction TB
        BaseModel["Text-to-Image Model"] --> AnimDiff["AnimateDiff"]
        AnimDiff --> Outputs["Animated Output"]
    end
```

The system supports various model versions:
- AnimateDiff v1: Original implementation
- AnimateDiff v2: Improved motion quality and MotionLoRA
- AnimateDiff v3: SparseControlNet and domain adapters
- AnimateDiff SDXL: Support for high-resolution animations

Sources: [README.md:102-136](), [README.md:140-317]().

## Usage Workflow

AnimateDiff can be used through:

1. **Command Line Interface**:
   ```
   python -m scripts.animate --config configs/prompts/1_animate/1_3_animate_ToonYou.yaml
   ```

2. **Gradio Web UI**:
   ```
   python -u app.py
   ```

Configuration files specify the parameters for generation, including:
- Base model path
- Motion module path
- Optional MotionLoRA adapters
- Optional SparseControlNet settings
- Inference parameters (resolution, length, steps, etc.)
- Text prompt and negative prompt

Sources: [README.md:51-98]().

## Conclusion

AnimateDiff provides a flexible and powerful framework for generating animations from text prompts using existing text-to-image models. Its modular design allows for easy integration with different models and provides multiple ways to control the generated animations, from text prompts to motion patterns to spatial guidance.

For more detailed information on using AnimateDiff, see the [Using AnimateDiff](#4) documentation.

Sources: [README.md:1-20](), [README.md:342-364]().

---

# Page: Key Features and Capabilities

# Key Features and Capabilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [__assets__/demos/scribble/scribble_2_readme.png](__assets__/demos/scribble/scribble_2_readme.png)
- [__assets__/docs/animatediff.md](__assets__/docs/animatediff.md)
- [__assets__/docs/gallery.md](__assets__/docs/gallery.md)
- [__assets__/figs/adapter_explain.png](__assets__/figs/adapter_explain.png)
- [configs/prompts/3_sparsectrl/3_2_sparsectrl_rgb_RealisticVision.yaml](configs/prompts/3_sparsectrl/3_2_sparsectrl_rgb_RealisticVision.yaml)
- [configs/prompts/3_sparsectrl/3_3_sparsectrl_sketch_RealisticVision.yaml](configs/prompts/3_sparsectrl/3_3_sparsectrl_sketch_RealisticVision.yaml)

</details>



This page provides an overview of the primary features and capabilities of AnimateDiff, a plug-and-play module that turns text-to-image models into animation generators without requiring specific fine-tuning. For information about installation and setup, see [Installation and Setup](#2).

## Core Features Overview

AnimateDiff extends traditional image diffusion models to video generation through a modular architecture that preserves the spatial quality of the underlying image model while adding temporal consistency. Its primary goal is to enable coherent video generation from text prompts using pre-trained image models.

The key innovations can be summarized as:

1. **Motion Module**: A specialized temporal transformer module that adds motion consistency without retraining the base image model
2. **MotionLoRA**: Low-rank adaptation technique for controlling specific camera movements
3. **SparseControlNet**: A mechanism for precise spatial control using sparse inputs like reference images or sketches
4. **Model Compatibility**: Works with a wide range of community models without retraining

These components work together in a plug-and-play fashion, allowing users to easily generate animations with various styles and motion patterns.

Sources: [README.md:3-4](), [README.md:106-121]()

## Architecture Components

AnimateDiff is built around several key architectural components that work together to enable text-to-animation generation:

```mermaid
flowchart TB
    subgraph "Core Components"
        AP["Animation Pipeline"]
        UNet["UNet3DConditionModel"]
        MM["Motion Module"]
        TE["Text Encoder"]
        VAE["Variational Autoencoder"]
        SCN["SparseControlNet (optional)"]
    end

    subgraph "Motion Control"
        MM --> TT["Temporal Transformer"]
        MM --> ML["MotionLoRA Adapters"]
        ML --> ZoomIn["Zoom In"]
        ML --> ZoomOut["Zoom Out"]
        ML --> PanLeft["Pan Left"]
        ML --> PanRight["Pan Right"]
        ML --> TiltUp["Tilt Up"]
        ML --> TiltDown["Tilt Down"]
        ML --> RollingCW["Rolling Clockwise"]
        ML --> RollingACW["Rolling Anti-clockwise"]
    end

    subgraph "Spatial Control"
        SCN --> RGBControl["RGB Image Control"]
        SCN --> SketchControl["Sketch Control"]
    end

    AP --> UNet
    AP --> TE
    AP --> VAE
    AP --> SCN
    UNet --> MM
```

**Diagram: AnimateDiff Core Architecture Components**

The Animation Pipeline orchestrates the interaction between these components, handling the flow of data from text prompts to generated animations. Each component serves a specific purpose:

1. **Animation Pipeline**: Coordinates the entire animation generation process
2. **UNet3DConditionModel**: The core diffusion model that integrates temporal information
3. **Motion Module**: Provides temporal consistency through specialized attention blocks
4. **Text Encoder**: Processes text prompts into embeddings
5. **VAE**: Encodes/decodes between pixel space and latent space
6. **SparseControlNet**: Provides additional control over the spatial aspects of generated animations

Sources: [README.md:106-133]()

## Motion Module

The Motion Module is the central innovation of AnimateDiff, enabling temporal consistency in generated animations. It consists of temporal transformers that are inserted at various resolution levels within the UNet to process temporal information.

```mermaid
flowchart TB
    subgraph "UNet3DConditionModel"
        Down["Down Blocks"]
        Mid["Mid Block"]
        Up["Up Blocks"]
    end

    subgraph "Motion Module Integration"
        Down --> MM1["Motion Modules"]
        Mid --> MM2["Motion Modules"]
        Up --> MM3["Motion Modules"]

        MM1 --> TA1["Temporal Attention"]
        MM2 --> TA2["Temporal Attention"]
        MM3 --> TA3["Temporal Attention"]
    end
```

**Diagram: Motion Module Integration in UNet**

The Motion Module is designed as a plug-and-play component that can be added to existing text-to-image models without retraining the original model. This is achieved through:

- **Temporal Transformers**: Process relationships between frames to ensure consistent motion
- **Multi-resolution Integration**: Motion modules are integrated at multiple levels in the UNet for comprehensive motion control
- **Parameter Efficiency**: By adding only the necessary temporal components, the model avoids redundant training

Motion modules are trained on video datasets to learn realistic motion patterns that can then be applied to any image model, preserving the original model's style while adding temporal coherence.

Sources: [README.md:106-121]()

## Motion Control with MotionLoRA

MotionLoRA extends the capabilities of the Motion Module by providing fine-grained control over specific camera movements. It allows users to specify camera motions like zooming, panning, tilting, and rolling.

```mermaid
sequenceDiagram
    participant User
    participant AP as Animation Pipeline
    participant MM as Motion Module
    participant ML as MotionLoRA Adapter
    participant UNet

    User->>AP: Set motion type (e.g., zoom in)
    AP->>ML: Apply MotionLoRA adapter
    ML->>MM: Modify motion parameters
    MM->>UNet: Provide adjusted temporal attention
    UNet->>AP: Generate frames with specified motion
    AP->>User: Return animated video
```

**Diagram: MotionLoRA Control Flow**

Key features of MotionLoRA include:

- **Lightweight Adapters**: Each MotionLoRA checkpoint is only about 77 MB
- **Specific Motion Patterns**: Support for 8 basic camera movements
- **Zero Additional Training**: Works without retraining the base model or motion module
- **Combinable Effects**: Multiple motion patterns can be combined for complex movements

Available MotionLoRA types include:
- Zoom In/Out
- Pan Left/Right
- Tilt Up/Down
- Rolling Clockwise/Anti-clockwise

Sources: [README.md:231-246](), [README.md:252-284]()

## Spatial Control with SparseControlNet

SparseControlNet allows for precise spatial control over generated animations using sparse inputs such as reference RGB images or sketch inputs.

```mermaid
flowchart TB
    subgraph "SparseControlNet Process"
        Input["Input Controls (RGB/Sketch)"]
        Encoder["SparseCtrl Encoder"]
        ControlEmbed["Control Embeddings"]
        Residuals["Residual Connections"]
        UNet["UNet3DConditionModel"]
        Output["Generated Animation"]
    end

    Input --> Encoder
    Encoder --> ControlEmbed
    ControlEmbed --> Residuals
    Residuals --> UNet
    UNet --> Output
```

**Diagram: SparseControlNet Workflow**

SparseControlNet has two main variants:

1. **RGB Image Control**: Uses reference images to guide generation while maintaining temporal consistency
   - Example config: [configs/prompts/3_sparsectrl/3_2_sparsectrl_rgb_RealisticVision.yaml]()

2. **Sketch Control**: Uses sketch inputs to guide the spatial layout of the animation
   - Example config: [configs/prompts/3_sparsectrl/3_3_sparsectrl_sketch_RealisticVision.yaml]()

Key features include:
- **Sparse Inputs**: Only requires a small number of control images
- **Temporal Interpolation**: Automatically interpolates between control images
- **Multiple Control Points**: Can use control images at different timesteps
- **Storyboarding**: Enables animation creation from a sequence of sketches or reference images

Sources: [README.md:122-133](), [README.md:172-193](), [configs/prompts/3_sparsectrl/3_2_sparsectrl_rgb_RealisticVision.yaml](), [configs/prompts/3_sparsectrl/3_3_sparsectrl_sketch_RealisticVision.yaml]()

## Model Evolution and Versions

AnimateDiff has evolved through several versions, each adding new capabilities while maintaining backward compatibility.

```mermaid
flowchart LR
    subgraph "Version Evolution"
        direction TB
        V1["AnimateDiff v1 (2023.07)"]
        V2["AnimateDiff v2 (2023.09)"]
        SDXL["AnimateDiff SDXL-Beta (2023.11)"]
        V3["AnimateDiff v3 (2023.12)"]
    end

    V1 -->|"+ Improved Motion Quality"| V2
    V2 -->|"+ MotionLoRA"| V2
    V2 -->|"+ High Resolution Support"| SDXL
    V2 -->|"+ Domain Adapter + SparseCtrl"| V3
```

**Diagram: AnimateDiff Version Evolution**

### Version Highlights:

1. **AnimateDiff v1 (2023.07)**
   - First version with basic motion module
   - Support for SD 1.4 and SD 1.5

2. **AnimateDiff v2 (2023.09)**
   - Improved motion quality and diversity
   - Introduction of MotionLoRA for camera movement control
   - Trained on larger resolution and batch size

3. **AnimateDiff SDXL-Beta (2023.11)**
   - Support for high-resolution videos (1024×1024×16 frames)
   - Compatibility with SDXL models

4. **AnimateDiff v3 (2023.12)**
   - Domain Adapter LoRA for more flexible image model finetuning
   - SparseControlNet for image and sketch-based control
   - RGB and scribble condition encoders

Each version introduces new components while maintaining the fundamental approach of adding temporal consistency to existing image diffusion models.

Sources: [README.md:144-317]()

## Usage Interfaces

AnimateDiff provides two main interfaces for users to generate animations:

```mermaid
flowchart TB
    subgraph "User Interfaces"
        GUI["Gradio Web UI (app.py)"]
        CLI["Command Line Interface (scripts/animate.py)"]
    end

    subgraph "Configuration"
        YAMLConfig["YAML Configuration Files"]
        Params["Animation Parameters"]
    end

    subgraph "Models"
        MM["Motion Module"]
        MLORA["MotionLoRA (optional)"]
        SCN["SparseControlNet (optional)"]
        DB["DreamBooth/Community Models"]
    end

    GUI --> YAMLConfig
    CLI --> YAMLConfig
    YAMLConfig --> Params
    Params --> MM
    Params --> MLORA
    Params --> SCN
    Params --> DB
```

**Diagram: AnimateDiff User Interfaces**

### Command Line Interface

The CLI provides a script-based approach to generating animations:

```
python -m scripts.animate --config configs/prompts/1_animate/1_1_animate_RealisticVision.yaml
```

Different config files allow for various use cases:
- Basic animation: [configs/prompts/1_animate/*]()
- MotionLoRA control: [configs/prompts/2_motionlora/*]() 
- SparseCtrl (image/sketch): [configs/prompts/3_sparsectrl/*]()

### Web UI (Gradio)

The Gradio-based web interface provides an interactive way to generate animations:

```
python -u app.py
```

The web UI allows for:
- Model selection
- Text prompt input
- Animation parameters adjustment
- Real-time preview
- Setting motion control options
- Configuring SparseControlNet inputs

Both interfaces ultimately use the same underlying Animation Pipeline but offer different ways to interact with the system.

Sources: [README.md:67-98]()

## Compatible Models and Integration

AnimateDiff is designed to work with a wide range of community text-to-image models without requiring specific tuning. The following table shows examples of compatible models:

| Model Type | Examples | Features |
|------------|----------|----------|
| General SD 1.5 | Realistic Vision V2.0, MajicMix | Full feature support |
| Stylized | ToonYou, RCNZ Cartoon | Preserves style while adding motion |
| Specialized | FilmVelvia, Lyriel | Works with various specialized models |
| SDXL | SDXL Base, SDXL-based community models | High-resolution support (SDXL branch) |

The system is also integrated with various community tools and platforms:

- Stable Diffusion WebUI extension
- ComfyUI integration
- Google Colab notebooks
- HuggingFace Diffusers library

This wide compatibility makes AnimateDiff extremely versatile, as users can leverage their favorite image models and integrate with their preferred workflows.

Sources: [README.md:26-48](), [README.md:325-329]()

## Advanced Technical Details

For developers and technical users, AnimateDiff includes several advanced features:

1. **Domain Adapter**: Alleviates negative effects from training data (such as watermarks) and helps disentangle motion and spatial appearance.

2. **Training Pipeline**: A three-stage process:
   - **Stage 1**: Train domain adapter to fit defective visual artifacts
   - **Stage 2**: Train motion module to learn real-world motion patterns
   - **Stage 3**: (Optional) Train MotionLoRA to adapt to new motion patterns

3. **Custom Training**: The repository includes training scripts for:
   - Fine-tuning the UNet's image layers
   - Training custom motion modules
   - Creating custom MotionLoRA adapters

4. **WebVid10M Dataset**: The training uses the WebVid10M dataset, which contains 10 million video clips with captions.

These advanced features enable researchers and developers to extend AnimateDiff with custom capabilities or adapt it to specific use cases.

Sources: [README.md:106-136](), [__assets__/docs/animatediff.md:1-26]()

## Limitations and Considerations

While AnimateDiff provides powerful animation capabilities, it has some limitations to be aware of:

1. **Small Flickering**: Some flickering may be noticeable in generated animations

2. **General T2V Quality**: Since the focus is on compatibility with community models rather than optimizing for general text-to-video, quality may be limited for general T2V use cases

3. **Style Alignment**: For image animation/interpolation, it's recommended to use images generated by the same community model to ensure style consistency

4. **VRAM Requirements**: High-resolution animations (especially with SDXL) may require substantial VRAM (13GB+)

5. **Parameter Tuning**: Different community models may require different hyperparameters for optimal results

Understanding these limitations helps users set appropriate expectations and work around potential issues when using AnimateDiff.

Sources: [README.md:160-163]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [__assets__/demos/scribble/scribble_2_readme.png](__assets__/demos/scribble/scribble_2_readme.png)
- [__assets__/docs/animatediff.md](__assets__/docs/animatediff.md)
- [__assets__/docs/gallery.md](__assets__/docs/gallery.md)
- [__assets__/figs/adapter_explain.png](__assets__/figs/adapter_explain.png)
- [models/DreamBooth_LoRA/Put personalized T2I checkpoints here.txt](models/DreamBooth_LoRA/Put personalized T2I checkpoints here.txt)
- [models/Motion_Module/Put motion module checkpoints here.txt](models/Motion_Module/Put motion module checkpoints here.txt)
- [requirements.txt](requirements.txt)

</details>



This page provides a comprehensive guide on how to install and set up AnimateDiff, a plug-and-play module that turns text-to-image diffusion models into animation generators. This guide covers environment setup, dependency installation, model checkpoint management, and initial configuration.

## 1. System Requirements

AnimateDiff requires a system with CUDA-capable GPU. The minimum recommended specifications are:

- NVIDIA GPU with at least 12GB VRAM for inference
- CUDA Toolkit 11.8 or higher
- Python 3.8 or higher
- Approximately 20GB of disk space for models and dependencies

```mermaid
graph LR
    subgraph "Hardware Requirements"
        GPU["NVIDIA GPU (12GB+ VRAM)"]
        DISK["Disk Space (20GB+)"]
        RAM["System RAM (16GB+)"]
    end
    
    subgraph "Software Requirements"
        PYTHON["Python 3.8+"]
        CUDA["CUDA Toolkit 11.8+"]
        REQUIREMENTS["Python Dependencies"]
    end
    
    GPU --> CUDA
    PYTHON --> REQUIREMENTS
```

Sources: [README.md:51-65]()

## 2. Repository Setup

### 2.1 Cloning the Repository

First, clone the AnimateDiff repository from GitHub:

```
git clone https://github.com/guoyww/AnimateDiff.git
cd AnimateDiff
```

### 2.2 Installing Dependencies

Install the required dependencies using pip:

```
pip install -r requirements.txt
```

The main dependencies include:

| Dependency | Version | Purpose |
|------------|---------|---------|
| torch | 2.3.1 | PyTorch deep learning framework |
| diffusers | 0.11.1 | Diffusion models implementation |
| transformers | 4.25.1 | Transformer models and utilities |
| xformers | 0.0.27 | Memory-efficient attention mechanisms |
| gradio | 3.36.1 | Web UI interface |
| imageio | 2.27.0 | Image I/O operations |
| imageio-ffmpeg | 0.4.9 | Video encoding/decoding |
| omegaconf | 2.3.0 | Configuration system |

```mermaid
flowchart TB
    subgraph "Installation Process"
        CLONE["Clone Repository"]
        INSTALL["Install Requirements"]
        SETUP["Setup Complete"]
    end
    
    subgraph "Core Dependencies"
        TORCH["torch 2.3.1"]
        DIFFUSERS["diffusers 0.11.1"]
        TRANSFORMERS["transformers 4.25.1"]
        XFORMERS["xformers 0.0.27"]
        GRADIO["gradio 3.36.1"]
        IMAGEIO["imageio 2.27.0"]
        FFMPEG["imageio-ffmpeg 0.4.9"]
        OMEGACONF["omegaconf 2.3.0"]
    end
    
    CLONE --> INSTALL
    INSTALL --> TORCH & DIFFUSERS & TRANSFORMERS & XFORMERS & GRADIO & IMAGEIO & FFMPEG & OMEGACONF
    TORCH & DIFFUSERS & TRANSFORMERS & XFORMERS & GRADIO & IMAGEIO & FFMPEG & OMEGACONF --> SETUP
```

Sources: [README.md:61-65](), [requirements.txt:1-14]()

## 3. Model Checkpoints

AnimateDiff utilizes several checkpoint files that will be automatically downloaded when running the system for the first time. The main checkpoints include:

### 3.1 Motion Modules

Motion modules are the core components that add temporal coherence to static image diffusion models. They should be placed in the `models/Motion_Module/` directory.

Available motion modules:
- v3_sd15_mm.ckpt - Latest motion module for SD 1.5
- v2_lora_ZoomIn.ckpt - MotionLoRA for zoom-in effect
- v2_lora_ZoomOut.ckpt - MotionLoRA for zoom-out effect
- v2_lora_PanLeft.ckpt - MotionLoRA for pan-left effect
- v2_lora_PanRight.ckpt - MotionLoRA for pan-right effect
- v2_lora_TiltUp.ckpt - MotionLoRA for tilt-up effect
- v2_lora_TiltDown.ckpt - MotionLoRA for tilt-down effect
- v2_lora_RollingClockwise.ckpt - MotionLoRA for clockwise rolling
- v2_lora_RollingAnticlockwise.ckpt - MotionLoRA for anti-clockwise rolling

### 3.2 DreamBooth and LoRA Models

Personalized models (DreamBooth, LoRA) should be placed in the `models/DreamBooth_LoRA/` directory.

```mermaid
graph TD
    subgraph "Model Directory Structure"
        ROOT["AnimateDiff/"]
        MODELS["models/"]
        MM["Motion_Module/"]
        PERSONAL["DreamBooth_LoRA/"]
        
        V3["v3_sd15_mm.ckpt"]
        LORA1["v2_lora_ZoomIn.ckpt"]
        LORA2["v2_lora_ZoomOut.ckpt"]
        LORA3["v2_lora_PanLeft.ckpt"]
        LORA4["...other MotionLoRA models"]
        
        DB1["community_model1.safetensors"]
        DB2["lora_model1.safetensors"]
        DB3["...other personalized models"]
    end
    
    ROOT --> MODELS
    MODELS --> MM
    MODELS --> PERSONAL
    
    MM --> V3
    MM --> LORA1
    MM --> LORA2
    MM --> LORA3
    MM --> LORA4
    
    PERSONAL --> DB1
    PERSONAL --> DB2
    PERSONAL --> DB3
```

Sources: [README.md:67-79](), [models/Motion_Module/Put motion module checkpoints here.txt](), [models/DreamBooth_LoRA/Put personalized T2I checkpoints here.txt]()

## 4. Automatic Checkpoint Downloading

The AnimateDiff system will automatically handle checkpoint downloading. When running the scripts for the first time, it will download the necessary model files, which may take some time depending on your internet connection.

```mermaid
sequenceDiagram
    participant User
    participant Script as AnimateDiff Script
    participant Internet
    participant Local as Local Storage
    
    User->>Script: Run for first time
    Script->>Local: Check for required models
    Local-->>Script: Models not found
    Script->>Internet: Request models
    Internet-->>Script: Download models
    Script->>Local: Save models
    Script-->>User: Proceed with execution
    
    User->>Script: Run again later
    Script->>Local: Check for required models
    Local-->>Script: Models found
    Script-->>User: Proceed with execution
```

Sources: [README.md:56-57]()

## 5. Running AnimateDiff

There are two main ways to use AnimateDiff:

### 5.1 Command Line Interface

You can generate animations using the command line interface with pre-configured prompts:

```
python -m scripts.animate --config configs/prompts/1_animate/1_1_animate_RealisticVision.yaml
```

Available configuration files include:
- configs/prompts/1_animate/ - For basic animation generation
- configs/prompts/2_motionlora/ - For animations with MotionLoRA control
- configs/prompts/3_sparsectrl/ - For more control with SparseCtrl RGB and sketch

### 5.2 Web UI (Gradio App)

For a more user-friendly interface, you can use the Gradio web app:

```
python -u app.py
```

This will start a web server at `localhost:7860` with an interactive interface for generating animations.

```mermaid
graph TD
    subgraph "AnimateDiff Usage Methods"
        CLI["Command Line Interface"]
        UI["Web UI (Gradio App)"]
        
        CLI_CONFIG["scripts/animate.py"]
        CONFIG_FILES["Configuration Files"]
        GRADIO["app.py"]
        
        ANIMATION["Generated Animation"]
    end
    
    CLI --> CLI_CONFIG
    CLI_CONFIG --> CONFIG_FILES
    CONFIG_FILES --> ANIMATION
    
    UI --> GRADIO
    GRADIO --> ANIMATION
```

Sources: [README.md:67-99]()

## 6. Configuration System

AnimateDiff uses YAML configuration files to define generation parameters. These files are located in the `configs/` directory and are organized by different use cases.

### 6.1 Configuration Structure

A typical configuration file includes:

```yaml
path_params:
  model_path: "models/Stable_Diffusion/..."  # Path to base model
  motion_module_path: "models/Motion_Module/v3_sd15_mm.ckpt"  # Path to motion module
  
inference_params:
  prompt: "a beautiful woman, smiling, ..."  # Text prompt
  n_prompt: "bad quality, worse quality, ..."  # Negative prompt
  guidance_scale: 7.5  # Classifier-free guidance scale
  steps: 25  # Number of denoising steps
  width: 512  # Output width
  height: 512  # Output height
  num_frames: 16  # Number of frames to generate
```

### 6.2 Customizing Configurations

To create a custom configuration, you can copy an existing file from `configs/prompts/` and modify the parameters to suit your needs.

```mermaid
graph LR
    subgraph "Configuration System"
        CONFIG["configs/"]
        PROMPTS["prompts/"]
        ANIMATE["1_animate/"]
        MOTIONLORA["2_motionlora/"]
        SPARSECTRL["3_sparsectrl/"]
        
        CONFIG_FILE1["1_1_animate_RealisticVision.yaml"]
        CONFIG_FILE2["1_2_animate_FilmVelvia.yaml"]
        CONFIG_FILE3["2_motionlora_RealisticVision.yaml"]
        CONFIG_FILE4["3_1_sparsectrl_i2v.yaml"]
        CONFIG_FILE5["3_2_sparsectrl_rgb_RealisticVision.yaml"]
    end
    
    CONFIG --> PROMPTS
    PROMPTS --> ANIMATE
    PROMPTS --> MOTIONLORA
    PROMPTS --> SPARSECTRL
    
    ANIMATE --> CONFIG_FILE1
    ANIMATE --> CONFIG_FILE2
    MOTIONLORA --> CONFIG_FILE3
    SPARSECTRL --> CONFIG_FILE4
    SPARSECTRL --> CONFIG_FILE5
    
    CONFIG_FILE1 -.-> |"Used by"| SCRIPT["scripts/animate.py"]
    SCRIPT -.-> |"Generates"| OUTPUT["Generated Animation"]
```

Sources: [README.md:71-90]()

## 7. System Architecture During Execution

When AnimateDiff runs, it orchestrates several components to generate animations. The core execution flow is illustrated below:

```mermaid
graph TD
    subgraph "AnimateDiff Execution Flow"
        SCRIPT["scripts/animate.py"]
        CONFIG["Configuration File"]
        
        PIPELINE["Animation Pipeline"]
        UNET["UNet3DConditionModel"]
        MOTION_MODULE["Motion Module"]
        TEXT_ENC["Text Encoder"]
        VAE["VAE"]
        CONTROLNET["SparseControlNet (optional)"]
        
        OUTPUT["Generated Animation (samples/)"]
    end
    
    SCRIPT --> CONFIG
    CONFIG --> PIPELINE
    
    PIPELINE --> TEXT_ENC
    PIPELINE --> UNET
    PIPELINE --> VAE
    PIPELINE --> CONTROLNET
    
    UNET --> MOTION_MODULE
    
    TEXT_ENC & UNET & VAE & CONTROLNET --> OUTPUT
```

Sources: [README.md:102-137]()

## 8. Training Setup (Optional)

If you want to train your own motion modules, you'll need to set up the training environment.

### 8.1 Dataset Preparation

1. Download the WebVid10M dataset.
2. Update the data paths in the configuration files located in `configs/training/`.

### 8.2 Training Configuration

Edit the configuration file for training:

```yaml
train_data:
  csv_path: "/path/to/webvid/annotation.csv"  # Path to annotation file
  video_folder: "/path/to/webvid/videos/"  # Path to video folder
  sample_size: 256  # Sample size for training
```

### 8.3 Running Training

To finetune the UNet's image layers:

```
torchrun --nnodes=1 --nproc_per_node=1 train.py --config configs/training/v1/image_finetune.yaml
```

To train motion modules:

```
torchrun --nnodes=1 --nproc_per_node=1 train.py --config configs/training/v1/training.yaml
```

```mermaid
flowchart TB
    subgraph "Training Process"
        DATA["WebVid10M Dataset"]
        CONFIG["Training Configuration"]
        TRAIN["train.py"]
        CHECKPOINT["Generated Checkpoint"]
    end
    
    DATA --> CONFIG
    CONFIG --> TRAIN
    TRAIN --> CHECKPOINT
    
    subgraph "Training Options"
        FINETUNE["Image Layer Finetuning"]
        MOTION["Motion Module Training"]
    end
    
    TRAIN --> FINETUNE
    TRAIN --> MOTION
```

Sources: [__assets__/docs/animatediff.md:1-26]()

## 9. Troubleshooting Common Issues

Here are some common issues you might encounter during setup and their solutions:

1. **CUDA Out of Memory (OOM) errors**: Reduce the resolution (width/height) or number of frames in your configuration file.

2. **Missing model files**: If automatic downloading fails, manually download the required checkpoints from the official repository and place them in the appropriate directories.

3. **Dependencies conflicts**: Create a fresh virtual environment before installing the requirements.

4. **Slow generation**: Enable xformers memory-efficient attention if supported by your GPU.

5. **Unsupported diffusers version**: The repository is designed to work with specific versions. Stick to the versions in the requirements.txt file.

## 10. Next Steps

After completing the installation and setup, you can proceed to:

- For basic usage instructions, see [Using AnimateDiff](#4)
- For advanced features and customization, see [Advanced Usage](#5)
- To understand the core components in more detail, see [Core Components](#3)

Sources: [README.md:51-99]()

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [__assets__/demos/scribble/scribble_2_readme.png](__assets__/demos/scribble/scribble_2_readme.png)
- [__assets__/docs/animatediff.md](__assets__/docs/animatediff.md)
- [__assets__/docs/gallery.md](__assets__/docs/gallery.md)
- [__assets__/figs/adapter_explain.png](__assets__/figs/adapter_explain.png)
- [animatediff/models/resnet.py](animatediff/models/resnet.py)
- [animatediff/models/sparse_controlnet.py](animatediff/models/sparse_controlnet.py)
- [animatediff/models/unet_blocks.py](animatediff/models/unet_blocks.py)
- [animatediff/pipelines/pipeline_animation.py](animatediff/pipelines/pipeline_animation.py)

</details>



This document provides a comprehensive overview of the core components that make up the AnimateDiff system. These components work together to transform text-to-image diffusion models into animation generators. For information about using AnimateDiff, see [Using AnimateDiff](#4), and for information about training, see [Training AnimateDiff](#6).

## System Architecture Overview

AnimateDiff consists of several key components that interact to generate animations from text prompts. The following diagram illustrates the high-level architecture:

```mermaid
graph TD
    User(["User"]) --> CLI["Command Line Interface"]
    User --> WebUI["Gradio Web UI"]
    
    CLI --> AnimateScript["scripts/animate.py"]
    WebUI --> AppController["AnimateController in app.py"]
    
    AnimateScript --> AP["Animation Pipeline"]
    AppController --> AP
    
    AP --> UNet["UNet3DConditionModel"]
    AP --> TextEnc["Text Encoder"]
    AP --> VAE["VAE"]
    AP --> SCN["SparseControlNet"]
    
    UNet --> MM["Motion Module"]
    
    subgraph "Core Components"
        AP
        UNet
        MM
        TextEnc
        VAE
        SCN
    end
```

Sources: [README.md](), [animatediff/pipelines/pipeline_animation.py:42-60]()

## Animation Pipeline

The Animation Pipeline is the central orchestrator for generating animations. It coordinates the interaction between all other components during the generation process.

### Structure and Functionality

The `AnimationPipeline` class inherits from DiffusionPipeline and integrates the following components:

```mermaid
graph TD
    AP["AnimationPipeline"] --> Components

    subgraph "Components"
        VAE["AutoencoderKL (VAE)"]
        TE["CLIPTextModel (Text Encoder)"]
        TK["CLIPTokenizer"]
        UNet["UNet3DConditionModel"]
        SCH["Scheduler"]
        SCN["SparseControlNetModel"]
    end

    AP --> Methods

    subgraph "Methods"
        Encode["_encode_prompt()"]
        PrepareLatents["prepare_latents()"]
        DecodeLatents["decode_latents()"]
        Call["__call__() - Main Pipeline"]
    end
    
    Call --> Generation

    subgraph "Generation Process"
        PromptEncode["Encode Text Prompt"]
        NoisePrepare["Prepare Latent Noise"]
        Denoise["Iterative Denoising"]
        Decode["Decode to Pixels"]
    end
```

### Generation Process Flow

The animation generation follows this sequence:

```mermaid
sequenceDiagram
    participant User as "User"
    participant AP as "Animation Pipeline"
    participant TE as "Text Encoder"
    participant SCH as "Scheduler"
    participant UN as "UNet3DConditionModel"
    participant SCN as "SparseControlNet"
    participant VAE as "VAE"
    
    User->>AP: Call with prompt, settings
    AP->>TE: Encode text prompt
    TE->>AP: Return text embeddings
    AP->>AP: Prepare latents (initial noise)
    AP->>SCH: Set timesteps
    
    loop For each timestep
        alt Using SparseControlNet
            AP->>SCN: Process control images
            SCN->>UN: Provide residual connections
        end
        AP->>UN: Predict noise with text conditioning
        UN->>AP: Return noise prediction
        AP->>AP: Apply classifier-free guidance
        AP->>SCH: Update latents with scheduler step
        SCH->>AP: Return updated latents
    end
    
    AP->>VAE: Decode latents to pixels
    VAE->>AP: Return decoded video frames
    AP->>User: Return generated video
```

The pipeline handles three main stages:
1. **Preparation**: Encoding text prompts, initializing noise
2. **Denoising**: Iterative denoising steps with the UNet, guided by text conditioning
3. **Decoding**: Converting the denoised latents to pixel space

Sources: [animatediff/pipelines/pipeline_animation.py:42-318](), [animatediff/pipelines/pipeline_animation.py:318-575]()

## UNet3DConditionModel

The UNet3DConditionModel is a modified version of the standard 2D UNet used in diffusion models, extended to handle temporal (3D) data for video generation.

### Architecture

```mermaid
graph TD
    UNet["UNet3DConditionModel"] --> DownBlocks["Down Blocks"]
    UNet --> MidBlock["Mid Block"]
    UNet --> UpBlocks["Up Blocks"]
    
    subgraph "Down Blocks"
        DownBlock3D["DownBlock3D"]
        CrossAttnDownBlock3D["CrossAttnDownBlock3D"]
    end
    
    subgraph "Mid Block"
        UNetMidBlock3DCrossAttn["UNetMidBlock3DCrossAttn"]
    end
    
    subgraph "Up Blocks"
        UpBlock3D["UpBlock3D"]
        CrossAttnUpBlock3D["CrossAttnUpBlock3D"]
    end
    
    DownBlock3D --> RBD1["ResnetBlock3D"]
    CrossAttnDownBlock3D --> RBD2["ResnetBlock3D"]
    CrossAttnDownBlock3D --> T3D1["Transformer3DModel"]
    CrossAttnDownBlock3D --> MM1["Motion Module"]
    
    UNetMidBlock3DCrossAttn --> RBM["ResnetBlock3D"]
    UNetMidBlock3DCrossAttn --> T3D2["Transformer3DModel"]
    UNetMidBlock3DCrossAttn --> MM2["Motion Module"]
    
    UpBlock3D --> RBU1["ResnetBlock3D"]
    CrossAttnUpBlock3D --> RBU2["ResnetBlock3D"]
    CrossAttnUpBlock3D --> T3D3["Transformer3DModel"]
    CrossAttnUpBlock3D --> MM3["Motion Module"]
```

The UNet architecture follows a U-shaped pattern with:
1. **Down Blocks**: Progressively reduce spatial dimensions
2. **Mid Block**: Process features at the bottleneck
3. **Up Blocks**: Progressively increase spatial dimensions back to the original size

Each block integrates:
- **ResnetBlock3D**: For feature transformation
- **Transformer3DModel**: For attention mechanisms (in Cross-Attention blocks)
- **Motion Module**: For temporal consistency across frames

### Key Components

The UNet architecture relies on several specialized 3D components:

| Component | Purpose |
|-----------|---------|
| InflatedConv3d | 3D version of 2D convolution, handles video frames by rearranging dimensions |
| InflatedGroupNorm | 3D version of GroupNorm for video data |
| ResnetBlock3D | 3D residual block for feature processing |
| Transformer3DModel | Attention mechanism for spatial and temporal features |
| Motion Module | Adds temporal consistency via specialized attention |

Sources: [animatediff/models/unet_blocks.py:12-168](), [animatediff/models/unet_blocks.py:171-278](), [animatediff/models/unet_blocks.py:281-445](), [animatediff/models/resnet.py:10-217]()

## Motion Module

The Motion Module is the key innovation of AnimateDiff, responsible for adding temporal consistency to the generated animations.

### Integration in UNet

Motion modules are integrated at strategic points within the UNet architecture:

```mermaid
graph TD
    UNet["UNet3DConditionModel"] --> DownBlocks["Down Blocks"]
    UNet --> MidBlock["Mid Block"]
    UNet --> UpBlocks["Up Blocks"]
    
    DownBlocks --> MM1["Motion Module"]
    MidBlock --> MM2["Motion Module"]
    UpBlocks --> MM3["Motion Module"]
    
    MM1 --> TempAtt1["Temporal Transformer"]
    MM2 --> TempAtt2["Temporal Transformer"]
    MM3 --> TempAtt3["Temporal Transformer"]
    
    TempAtt1 --> TA1["Temporal Attention"]
    TempAtt2 --> TA2["Temporal Attention"]
    TempAtt3 --> TA3["Temporal Attention"]
```

### Functionality

Motion modules are instantiated and integrated across different resolutions in the UNet. They focus specifically on temporal relationships between frames while preserving the spatial capabilities of the base diffusion model.

The motion module is created through the `get_motion_module` function and can be of different types (most commonly "Vanilla"). They operate on the hidden states at different levels of the UNet, applying temporal transformers to ensure consistency across frames.

Sources: [animatediff/models/unet_blocks.py:272-276](), [animatediff/models/unet_blocks.py:357-363](), [README.md:106-115]()

## SparseControlNet

SparseControlNet allows for additional spatial control over the generated animations using sparse inputs (like RGB images or sketches).

### Structure

```mermaid
graph TD
    SCN["SparseControlNetModel"] --> ConvIn["conv_in (InflatedConv3d)"]
    SCN --> CondEmbed["controlnet_cond_embedding"]
    SCN --> TimeEmbed["time_embedding"]
    SCN --> DownBlocks["controlnet_down_blocks"]
    SCN --> MidBlock["controlnet_mid_block"]
    
    CondEmbed --> SCNCE["SparseControlNetConditioningEmbedding"]
    
    SCN --> DownInput["Down Block Residual Inputs"]
    SCN --> MidInput["Mid Block Residual Input"]
    
    DownInput --> UNetDown["UNet Down Blocks"]
    MidInput --> UNetMid["UNet Mid Block"]
```

### Integration with Animation Pipeline

SparseControlNet works by:

1. Processing conditioning inputs (RGB images or sketches)
2. Generating residual connections at various levels
3. Injecting these residuals into the UNet blocks during the denoising process

The SparseControlNet model handles both the embedding of condition images and the generation of residual connections. Its outputs are combined with the UNet processing in the animation pipeline.

Sources: [animatediff/models/sparse_controlnet.py:85-582](), [README.md:122-136]()

## Component Interactions During Generation

The following diagram shows how the core components interact during the animation generation process:

```mermaid
graph TD
    Input["Text Prompt + Settings"] --> AP["AnimationPipeline"]
    
    subgraph "Animation Generation Process"
        AP --> TextEnc["Text Encoder"]
        AP --> InitNoise["Initial Noise Generation"]
        
        TextEnc --> TextEmb["Text Embeddings"]
        InitNoise --> Latents["Latent Space"]
        
        TextEmb --> Denoising["Denoising Process"]
        Latents --> Denoising
        
        Denoising --> UNet["UNet3DConditionModel"]
        
        subgraph "UNet Processing"
            UNet --> MotionModules["Motion Modules"]
            MotionModules --> TempConsistency["Temporal Consistency"]
            TempConsistency --> UNet
        end
        
        ControlImages["Control Images (optional)"] --> SCN["SparseControlNet"]
        SCN --> Residuals["Residual Connections"]
        Residuals --> UNet
        
        Denoising --> FinalLatents["Final Denoised Latents"]
        FinalLatents --> VAE["VAE Decoder"]
        VAE --> Pixels["Pixel Space Video"]
    end
    
    Pixels --> Output["Generated Animation"]
```

During generation:

1. The text prompt is encoded into embeddings
2. Initial random noise is generated in latent space
3. The UNet denoises the latents guided by text embeddings
4. Motion modules enforce temporal consistency across frames
5. SparseControlNet (if used) adds spatial control through residual connections
6. The VAE decodes the final latents into pixel space

Sources: [animatediff/pipelines/pipeline_animation.py:318-575](), [README.md:102-115]()

## Summary Table of Core Components

| Component | Class Name | File Location | Purpose |
|-----------|------------|--------------|---------|
| Animation Pipeline | `AnimationPipeline` | pipeline_animation.py | Orchestrates the entire generation process |
| UNet 3D | `UNet3DConditionModel` | unet.py | Performs the diffusion denoising process |
| Motion Module | Various types | motion_module.py | Ensures temporal consistency across frames |
| SparseControlNet | `SparseControlNetModel` | sparse_controlnet.py | Provides spatial control through residual connections |
| Text Encoder | `CLIPTextModel` | (from Transformers) | Encodes text prompts to embeddings |
| VAE | `AutoencoderKL` | (from Diffusers) | Encodes/decodes between pixel and latent space |
| Scheduler | Various types | (from Diffusers) | Controls the diffusion denoising schedule |

Sources: [animatediff/pipelines/pipeline_animation.py:42-60](), [README.md:106-136]()

---

# Page: Animation Pipeline

# Animation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [animatediff/models/resnet.py](animatediff/models/resnet.py)
- [animatediff/models/sparse_controlnet.py](animatediff/models/sparse_controlnet.py)
- [animatediff/models/unet_blocks.py](animatediff/models/unet_blocks.py)
- [animatediff/pipelines/pipeline_animation.py](animatediff/pipelines/pipeline_animation.py)
- [animatediff/utils/convert_lora_safetensor_to_diffusers.py](animatediff/utils/convert_lora_safetensor_to_diffusers.py)
- [animatediff/utils/util.py](animatediff/utils/util.py)
- [scripts/animate.py](scripts/animate.py)

</details>



The Animation Pipeline is the core component of AnimateDiff that orchestrates the text-to-animation generation process. This pipeline extends the traditional text-to-image diffusion models to generate temporally coherent video animations from text prompts. It coordinates multiple deep learning components to transform random noise into high-quality animations through an iterative denoising process.

For information about motion modules that specifically enable temporal coherence, see [Motion Module](#3.3). For details on spatial control mechanisms, see [SparseControlNet](#3.4).

## 1. Pipeline Architecture

The Animation Pipeline integrates several specialized components to transform text prompts into animations.

```mermaid
flowchart TD
    subgraph "AnimationPipeline"
        TextEnc["CLIPTextModel\nText Encoder"]
        UNet["UNet3DConditionModel"]
        VAE["AutoencoderKL\nVAE"]
        Sched["DDIMScheduler"]
        SparseCtrl["SparseControlNetModel\n(optional)"]
        
        UNet --> MM["Motion Modules"]
    end
    
    Prompt["Text Prompt"] --> TextEnc
    TextEnc --> TextEmb["Text Embeddings"]
    TextEmb --> UNet
    
    Noise["Initial Noise"] --> UNet
    
    SparseCtrl -.-> |"Additional\nconditioning"| UNet
    
    UNet --> DenoiseLatents["Denoised Latents"]
    DenoiseLatents --> VAE
    VAE --> Video["Generated Video"]
    
    Sched --> |"Controls\ndenoising"| UNet
    
    class UNet,MM highlight
```

Sources: [animatediff/pipelines/pipeline_animation.py:42-119](), [scripts/animate.py:121-125]()

The pipeline is implemented as the `AnimationPipeline` class which inherits from Diffusers' `DiffusionPipeline`. It brings together:

1. **Text Encoder**: Converts text prompts into embeddings using CLIP
2. **UNet3DConditionModel**: The core denoising network with motion modules for temporal coherence
3. **VAE (Variational Autoencoder)**: Encodes/decodes between pixel and latent space
4. **Scheduler**: Controls the denoising process (default: DDIM)
5. **SparseControlNet** (optional): Provides additional spatial control

Each component plays a crucial role in the generation pipeline, with the UNet3DConditionModel being the central element that incorporates motion modules for handling the temporal dimension.

## 2. Pipeline Workflow

The animation generation process follows a specific sequence:

```mermaid
sequenceDiagram
    participant User
    participant AP as AnimationPipeline
    participant TE as TextEncoder
    participant UN as UNet
    participant SC as SparseControlNet
    participant VAE

    User->>AP: Call with prompt, params
    
    AP->>TE: Encode prompt
    TE->>AP: Return text embeddings
    
    AP->>AP: Prepare random latents
    AP->>AP: Setup scheduler timesteps
    
    loop For each denoising step
        opt If SparseControlNet enabled
            AP->>SC: Process control images
            SC->>UN: Provide residual connections
        end
        
        AP->>UN: Predict noise
        UN->>AP: Return noise prediction
        
        opt If classifier-free guidance
            AP->>AP: Apply guidance scale
        end
        
        AP->>AP: Update latents with scheduler
    end
    
    AP->>VAE: Decode latents
    VAE->>AP: Return pixel frames
    AP->>User: Return animation
```

Sources: [animatediff/pipelines/pipeline_animation.py:318-465](), [scripts/animate.py:158-169]()

## 3. Key Components in Detail

### 3.1 Initialization

The pipeline is initialized with the necessary models and automatically registered:

```python
def __init__(
    self,
    vae: AutoencoderKL,
    text_encoder: CLIPTextModel,
    tokenizer: CLIPTokenizer,
    unet: UNet3DConditionModel,
    scheduler: Union[DDIMScheduler, PNDMScheduler, ...],
    controlnet: Union[SparseControlNetModel, None] = None,
):
    # Register all modules
    self.register_modules(
        vae=vae,
        text_encoder=text_encoder,
        tokenizer=tokenizer,
        unet=unet,
        scheduler=scheduler,
        controlnet=controlnet,
    )
```

Sources: [animatediff/pipelines/pipeline_animation.py:45-118]()

### 3.2 Text Encoding

The `_encode_prompt` method converts text prompts into embeddings:

```mermaid
flowchart TD
    Prompt["Text Prompt"] --> Tokenizer["CLIP Tokenizer"]
    Tokenizer --> Tokens["Token IDs"]
    Tokens --> TextEncoder["Text Encoder"]
    TextEncoder --> TextEmb["Text Embeddings"]
    
    NegPrompt["Negative Prompt\n(optional)"] --> NegTokenizer["CLIP Tokenizer"]
    NegTokenizer --> NegTokens["Negative Token IDs"]
    NegTokens --> TextEncoder
    TextEncoder --> NegTextEmb["Negative Text Embeddings"]
    
    TextEmb --> Cat["Concatenate\n(for classifier-free guidance)"]
    NegTextEmb --> Cat
    Cat --> FinalEmb["Final Text Embeddings"]
```

Sources: [animatediff/pipelines/pipeline_animation.py:153-240]()

The function:
1. Tokenizes the prompt
2. Processes the tokens through the text encoder
3. Replicates embeddings for each video to be generated
4. Processes negative prompts similarly (if using classifier-free guidance)
5. Concatenates unconditional and conditional embeddings

### 3.3 Denoising Process

The main denoising loop follows a standard diffusion model approach with specialized handling for the temporal dimension:

```mermaid
flowchart TD
    Start["Start Denoising"] --> PrepLatents["Prepare Latents\n(B, C, F, H, W)"]
    PrepLatents --> SetupScheduler["Setup Scheduler\nTimesteps"]
    
    SetupScheduler --> Loop["Loop through\nTimesteps"]
    
    subgraph "For each Timestep t"
        PrepInput["Scale Model Input\nfor timestep t"]
        
        PrepInput --> CtrlNet{"Using\nControlNet?"}
        
        CtrlNet -->|"Yes"| ProcessCtrl["Process Control Images\nGenerate Residuals"]
        ProcessCtrl --> UNetPredict["UNet Forward Pass\nwith Residuals"]
        
        CtrlNet -->|"No"| DirectUNet["UNet Forward Pass"]
        DirectUNet --> Guidance
        UNetPredict --> Guidance
        
        Guidance{"Classifier Free\nGuidance?"}
        Guidance -->|"Yes"| ApplyGuidance["Apply Guidance Scale\nto Noise Prediction"]
        Guidance -->|"No"| SkipGuidance["Use Noise Prediction\nDirectly"]
        
        ApplyGuidance --> UpdateLatents["Update Latents\nwith Scheduler"]
        SkipGuidance --> UpdateLatents
    end
    
    Loop --> Decode["Decode Latents\nto Pixel Space"]
    Decode --> End["Return Video"]
```

Sources: [animatediff/pipelines/pipeline_animation.py:396-453]()

The denoising process:
1. Prepares latents with shape `(batch_size, channels, frames, height, width)`
2. Sets up timesteps from the scheduler
3. For each timestep:
   - Prepares the model input
   - Processes control images if using SparseControlNet
   - Runs the UNet3DConditionModel to predict noise
   - Applies classifier-free guidance if enabled
   - Updates the latents using the scheduler
4. Decodes the final latents to pixel space

### 3.4 Latent Decoding

The `decode_latents` method converts the denoised latents back to pixel space:

```python
def decode_latents(self, latents):
    video_length = latents.shape[2]
    latents = 1 / 0.18215 * latents
    latents = rearrange(latents, "b c f h w -> (b f) c h w")
    
    # Process each frame individually
    video = []
    for frame_idx in tqdm(range(latents.shape[0])):
        video.append(self.vae.decode(latents[frame_idx:frame_idx+1]).sample)
    
    video = torch.cat(video)
    video = rearrange(video, "(b f) c h w -> b c f h w", f=video_length)
    video = (video / 2 + 0.5).clamp(0, 1)
    video = video.cpu().float().numpy()
    return video
```

Sources: [animatediff/pipelines/pipeline_animation.py:242-255]()

This method:
1. Rescales the latents (inverse of the VAE encoding scale)
2. Rearranges the tensor to process each frame separately
3. Decodes each frame using the VAE
4. Rearranges back to video format
5. Normalizes to [0,1] range and converts to CPU numpy array

## 4. Integration with SparseControlNet

When SparseControlNet is used, the pipeline handles additional control images that guide the generation process:

```mermaid
flowchart TD
    ControlImages["Control Images\n(RGB or Sketch)"] --> CondEmbed["Conditioning\nEmbedding"]
    
    subgraph "Denoising Step"
        NoisyLatents["Noisy Latents"] --> SparseCtrl["SparseControlNet"]
        TextEmb["Text Embeddings"] --> SparseCtrl
        CondEmbed --> SparseCtrl
        
        SparseCtrl --> |"Down Block\nResiduals"| UNet["UNet3DConditionModel"]
        SparseCtrl --> |"Mid Block\nResidual"| UNet
        
        NoisyLatents --> UNet
        TextEmb --> UNet
        
        UNet --> DenoiseLatents["Denoised Latents"]
    end
```

Sources: [animatediff/pipelines/pipeline_animation.py:404-431](), [animatediff/models/sparse_controlnet.py:85-581]()

The SparseControlNet integration:
1. Takes control images (e.g., sketches, RGB images) as input
2. Processes them to match the video length
3. Generates residual features for the UNet's down blocks and mid block
4. These residuals are injected into the UNet to guide the generation process

## 5. Pipeline Usage Example

Here's how the Animation Pipeline is typically used in the codebase:

```python
# Initialize components
tokenizer = CLIPTokenizer.from_pretrained(pretrained_model_path, subfolder="tokenizer")
text_encoder = CLIPTextModel.from_pretrained(pretrained_model_path, subfolder="text_encoder")
vae = AutoencoderKL.from_pretrained(pretrained_model_path, subfolder="vae")
unet = UNet3DConditionModel.from_pretrained_2d(pretrained_model_path, subfolder="unet")
scheduler = DDIMScheduler(**scheduler_config)

# Create pipeline
pipeline = AnimationPipeline(
    vae=vae, 
    text_encoder=text_encoder, 
    tokenizer=tokenizer, 
    unet=unet,
    scheduler=scheduler
)

# Load motion modules and other weights
pipeline = load_weights(pipeline, motion_module_path=motion_module_path, ...)

# Generate animation
video = pipeline(
    prompt="A beautiful sunset over the ocean",
    negative_prompt="blurry, low quality",
    num_inference_steps=50,
    guidance_scale=7.5,
    width=512,
    height=512,
    video_length=16
).videos
```

Sources: [scripts/animate.py:121-169]()

## 6. Technical Details

| Component | Input | Output | Key Function |
|-----------|-------|--------|--------------|
| Text Encoder | Text prompt | Embeddings | Semantic understanding |
| UNet3DConditionModel | Noisy latents, text embeddings | Noise prediction | Denoising with temporal consistency |
| Motion Modules | Frame features | Temporally coherent features | Temporal modeling |
| VAE | Latent representations | Pixel-space video | Latent space conversion |
| SparseControlNet | Control images | Residual features | Spatial guidance |
| Scheduler | Current step, noise prediction | Updated latents | Controls denoising schedule |

The Animation Pipeline functions as the central coordination system that orchestrates all these components to produce coherent animations from text descriptions.

---

# Page: UNet3DConditionModel

# UNet3DConditionModel

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [animatediff/models/resnet.py](animatediff/models/resnet.py)
- [animatediff/models/sparse_controlnet.py](animatediff/models/sparse_controlnet.py)
- [animatediff/models/unet.py](animatediff/models/unet.py)
- [animatediff/models/unet_blocks.py](animatediff/models/unet_blocks.py)
- [animatediff/pipelines/pipeline_animation.py](animatediff/pipelines/pipeline_animation.py)

</details>



The UNet3DConditionModel is a core component of the AnimateDiff system, responsible for extending standard 2D diffusion models to handle temporal information for video generation. It adapts the architecture of standard UNet models by incorporating 3D operations and motion modules to create coherent animations across frames. For information about the Motion Module specifically, see [Motion Module](#3.3).

## 1. Purpose and Role

The UNet3DConditionModel serves as the backbone of AnimateDiff's diffusion process, handling both spatial and temporal aspects of video generation. Its primary functions include:

- Processing 3D feature maps (batch, channels, frames, height, width)
- Incorporating motion consistency across video frames
- Conditioning generation on text prompts via cross-attention
- Supporting integration with ControlNet for spatial guidance

Sources: [animatediff/models/unet.py:38-475]()

## 2. Architecture Overview

The UNet3DConditionModel follows the standard U-shaped architecture but extends it to handle temporal dimensions. It consists of three main sections:

```mermaid
flowchart TD
    Input["Input Latents\n(b, c, f, h, w)"] --> ConvIn["conv_in\nInflatedConv3d"]
    
    subgraph Down["Downsampling Path"]
        DownBlock1["CrossAttnDownBlock3D\n(with Motion Module)"]
        DownBlock2["CrossAttnDownBlock3D\n(with Motion Module)"]
        DownBlock3["CrossAttnDownBlock3D\n(with Motion Module)"]
        DownBlock4["DownBlock3D\n(with Motion Module)"]
    end
    
    subgraph Mid["Middle Block"]
        MidBlock["UNetMidBlock3DCrossAttn\n(with Motion Module)"]
    end
    
    subgraph Up["Upsampling Path"]
        UpBlock1["UpBlock3D\n(with Motion Module)"]
        UpBlock2["CrossAttnUpBlock3D\n(with Motion Module)"]
        UpBlock3["CrossAttnUpBlock3D\n(with Motion Module)"]
        UpBlock4["CrossAttnUpBlock3D\n(with Motion Module)"]
    end
    
    ConvIn --> DownBlock1
    DownBlock1 --> DownBlock2
    DownBlock2 --> DownBlock3
    DownBlock3 --> DownBlock4
    DownBlock4 --> MidBlock
    MidBlock --> UpBlock1
    UpBlock1 --> UpBlock2
    UpBlock2 --> UpBlock3
    UpBlock3 --> UpBlock4
    
    TimeEmbed["Time Embedding"] --> Down
    TimeEmbed --> Mid
    TimeEmb --> Up
    
    TextEmbed["Text Embeddings"] --> Down
    TextEmbed --> Mid
    TextEmbed --> Up
    
    UpBlock4 --> ConvOut["conv_out\nInflatedConv3d"]
    ConvOut --> Output["Output Latents\n(b, c, f, h, w)"]
    
    %% Skip connections (residual paths)
    DownBlock1 -.-> UpBlock4
    DownBlock2 -.-> UpBlock3
    DownBlock3 -.-> UpBlock2
    DownBlock4 -.-> UpBlock1
```

The architecture processes an input tensor through a downsampling path that progressively reduces spatial dimensions while increasing channel depth, followed by a middle block, and then an upsampling path that restores spatial dimensions. Skip connections (residual paths) connect corresponding layers in the downsampling and upsampling paths to preserve spatial details.

Sources: [animatediff/models/unet.py:38-475](), [animatediff/models/unet_blocks.py:12-761]()

## 3. Key Components

### 3.1 Initialization and Configuration

The UNet3DConditionModel is configured through numerous parameters:

```mermaid
classDiagram
    class UNet3DConditionModel {
        +sample_size: int
        +in_channels: int
        +out_channels: int
        +down_block_types: Tuple[str]
        +mid_block_type: str
        +up_block_types: Tuple[str]
        +block_out_channels: Tuple[int]
        +layers_per_block: int
        +cross_attention_dim: int
        +use_motion_module: bool
        +motion_module_resolutions: Tuple[int]
        +motion_module_type: str
        +motion_module_kwargs: dict
        +__init__()
        +forward()
        +from_pretrained_2d()
    }
```

Key configuration parameters include:
- **down_block_types/up_block_types**: Types of blocks used in the downsampling and upsampling paths
- **block_out_channels**: Number of channels at each resolution level
- **cross_attention_dim**: Dimension of the cross-attention mechanism for text conditioning
- **use_motion_module**: Whether to use motion modules for temporal consistency
- **motion_module_resolutions**: At which resolutions to apply motion modules

Sources: [animatediff/models/unet.py:41-91]()

### 3.2 Inflated Operations

To handle 3D data, the UNet employs "inflated" versions of standard 2D operations:

| Component | Standard 2D | Inflated 3D | Purpose |
|-----------|------------|------------|---------|
| Convolution | Conv2d | InflatedConv3d | Processes both spatial and temporal dimensions |
| Normalization | GroupNorm | InflatedGroupNorm | Normalizes features across temporal dimension |
| Upsampling | Upsample2D | Upsample3D | Increases spatial resolution while preserving temporal dimension |
| Downsampling | Downsample2D | Downsample3D | Decreases spatial resolution while preserving temporal dimension |

The inflated operations work by reshaping the input to separate the batch and frame dimensions, applying the standard 2D operation, and then reshaping back to 3D.

Sources: [animatediff/models/resnet.py:10-109]()

### 3.3 Block Structure

The UNet consists of several types of blocks:

```mermaid
flowchart TD
    subgraph "Block Types"
        direction LR
        CADB["CrossAttnDownBlock3D"]
        DB["DownBlock3D"]
        MidB["UNetMidBlock3DCrossAttn"]
        CAUB["CrossAttnUpBlock3D"]
        UB["UpBlock3D"]
    end

    subgraph "Block Components"
        direction TB
        ResBlock["ResnetBlock3D"]
        Attn["Transformer3DModel\n(Attention)"]
        Motion["Motion Module"]
        Down["Downsample3D"]
        Up["Upsample3D"]
    end

    CADB --> ResBlock
    CADB --> Attn
    CADB --> Motion
    CADB --> Down

    DB --> ResBlock
    DB --> Motion
    DB --> Down

    MidB --> ResBlock
    MidB --> Attn
    MidB --> Motion

    CAUB --> ResBlock
    CAUB --> Attn
    CAUB --> Motion
    CAUB --> Up

    UB --> ResBlock
    UB --> Motion
    UB --> Up
```

Each block type incorporates different components:
- **ResnetBlock3D**: Residual blocks with batch normalization and activation
- **Transformer3DModel**: Attention mechanisms for spatial and cross-attention
- **Motion Module**: Custom module for temporal consistency (optional)
- **Downsample3D/Upsample3D**: Operations to change spatial resolution

Sources: [animatediff/models/unet_blocks.py:12-170](), [animatediff/models/unet_blocks.py:171-279](), [animatediff/models/unet_blocks.py:280-422]()

## 4. Forward Pass Flow

The forward pass of the UNet3DConditionModel processes inputs through a sequence of operations:

```mermaid
sequenceDiagram
    participant Input as Input Latents (b,c,f,h,w)
    participant ConvIn as conv_in
    participant TimeEmb as Time Embedding
    participant Down as Down Blocks
    participant Mid as Mid Block
    participant Up as Up Blocks
    participant ConvOut as Output Processing
    participant Output as Output Latents
    
    Input->>ConvIn: Process input latents
    TimeEmb->>Down: Provide time embeddings
    
    ConvIn->>Down: Forward through down blocks
    Note over Down: Feature extraction & downsampling
    
    Down->>Mid: Process at lowest resolution
    Note over Mid: Cross-attention with text embeddings
    
    Down-->>Up: Skip connections (residuals)
    Mid->>Up: Forward through up blocks
    Note over Up: Feature reconstruction & upsampling
    
    Up->>ConvOut: Process through final convolutions
    ConvOut->>Output: Generate output latents
```

The data flow includes:

1. **Input Processing**:
   - Encode timesteps into embeddings
   - Apply optional class embeddings
   - Process input through initial convolution

2. **Downsampling Path**:
   - Process through down blocks
   - Apply cross-attention if the block supports it
   - Store residual connections for the upsampling path
   - Apply motion modules for temporal consistency

3. **Middle Block**:
   - Process features at lowest resolution
   - Apply cross-attention with text embeddings
   - Apply motion module (if configured)

4. **Upsampling Path**:
   - Process through up blocks
   - Combine with corresponding residual connections
   - Apply cross-attention if the block supports it
   - Apply motion modules for temporal consistency

5. **Output Generation**:
   - Apply normalization and activation
   - Process through final convolution

Sources: [animatediff/models/unet.py:320-475]()

## 5. Integration with AnimateDiff Pipeline

The UNet3DConditionModel is a key component in the AnimateDiff pipeline, interacting with other components to generate animations:

```mermaid
flowchart TD
    AnimationPipeline["AnimationPipeline"] --> UNet3D["UNet3DConditionModel"]
    AnimationPipeline --> TextEnc["Text Encoder"]
    AnimationPipeline --> VAE["VAE"]
    AnimationPipeline --> Scheduler["Diffusion Scheduler"]
    AnimationPipeline --> SparseCtrl["SparseControlNet\n(optional)"]
    
    TextEnc -- "text_embeddings" --> UNet3D
    SparseCtrl -- "down_block_residuals\nmid_block_residual" --> UNet3D
    
    subgraph "Denoising Loop"
        InitNoise["Generate Initial Noise"] --> ScaleInput["Scale Model Input"]
        ScaleInput --> UNetPredict["UNet Prediction"]
        UNetPredict --> ApplyGuidance["Apply Guidance Scale"]
        ApplyGuidance --> UpdateLatents["Update Latents"]
        UpdateLatents --> NextStep["Next Denoising Step"]
        NextStep -.-> ScaleInput
    end
    
    UNet3D -.-> UNetPredict
    
    UpdateLatents --> FinalLatents["Final Latents"]
    FinalLatents --> VAE
    VAE --> GeneratedVideo["Generated Video"]
```

The integration process works as follows:

1. The AnimationPipeline prepares inputs for the UNet:
   - Text embeddings from the text encoder
   - Timestep embeddings
   - Latent noise (initial or from previous step)
   - Optional ControlNet residuals

2. During the denoising loop:
   - The UNet predicts noise for the current timestep
   - The pipeline applies classifier-free guidance
   - The scheduler updates the latents based on the prediction
   - The process repeats for each denoising step

3. After denoising, the final latents are decoded by the VAE to produce the video frames

Sources: [animatediff/pipelines/pipeline_animation.py:42-466]()

## 6. Special Features and Capabilities

### 6.1 Loading from Pretrained 2D Models

The UNet3DConditionModel can be initialized from pretrained 2D UNet models using the `from_pretrained_2d` method. This allows AnimateDiff to leverage existing text-to-image diffusion models and extend them to video generation.

The method:
1. Loads the configuration and weights from a pretrained 2D UNet
2. Modifies the configuration to use 3D blocks
3. Initializes the 3D model with the 2D weights where applicable
4. Adds the motion modules for temporal consistency

Sources: [animatediff/models/unet.py:477-572]()

### 6.2 Support for ControlNet

The UNet3DConditionModel can accept additional residual connections from a SparseControlNet to provide spatial guidance for the animation:

```mermaid
flowchart TD
    Latents["Noisy Latents"] --> UNet["UNet3DConditionModel"]
    ControlImages["Control Images"] --> SparseCtrl["SparseControlNet"]
    CondMask["Conditioning Mask"] --> SparseCtrl
    
    SparseCtrl -- "down_block_additional_residuals" --> UNet
    SparseCtrl -- "mid_block_additional_residual" --> UNet
    
    Timestep["Timestep t"] --> UNet
    Timestep --> SparseCtrl
    
    TextEmbed["Text Embeddings"] --> UNet
    TextEmbed --> SparseCtrl
    
    UNet --> NoisePred["Noise Prediction"]
```

The UNet accepts two types of residuals from the ControlNet:
- **down_block_additional_residuals**: Added to feature maps in the downsampling path
- **mid_block_additional_residual**: Added to the feature map in the middle block

This allows for precise control over spatial details in the generated animation.

Sources: [animatediff/models/unet.py:320-475](), [animatediff/pipelines/pipeline_animation.py:403-439]()

## 7. Performance Considerations

The UNet3DConditionModel includes several features to manage memory and computational efficiency:

1. **Gradient Checkpointing**: Reduces memory usage during training by recomputing intermediate activations instead of storing them
2. **Attention Slicing**: Allows the attention computation to be split into slices, trading a small amount of speed for reduced memory usage
3. **Inflated Operations**: Efficiently reuse 2D operations for 3D data, avoiding the need for full 3D convolutions

These optimizations make it possible to generate high-quality animations even with limited GPU resources.

Sources: [animatediff/models/unet.py:251-314](), [animatediff/models/unet.py:316-319]()

## 8. Summary

The UNet3DConditionModel is a sophisticated adaptation of the 2D UNet architecture for video generation. By incorporating temporal processing through inflated operations and motion modules, it enables the generation of temporally coherent animations from text prompts.

Key strengths include:
- Compatibility with pretrained text-to-image diffusion models
- Modularity allowing for different types of blocks and attention mechanisms
- Support for spatial control through SparseControlNet integration
- Memory efficiency through various optimization techniques

The UNet3DConditionModel represents the core of AnimateDiff's approach to extending diffusion models from image to video domains.

Sources: [animatediff/models/unet.py:38-475]()

---

# Page: Motion Module

# Motion Module

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [__assets__/demos/scribble/scribble_2_readme.png](__assets__/demos/scribble/scribble_2_readme.png)
- [__assets__/docs/animatediff.md](__assets__/docs/animatediff.md)
- [__assets__/docs/gallery.md](__assets__/docs/gallery.md)
- [__assets__/figs/adapter_explain.png](__assets__/figs/adapter_explain.png)
- [animatediff/models/attention.py](animatediff/models/attention.py)
- [animatediff/models/motion_module.py](animatediff/models/motion_module.py)
- [animatediff/utils/convert_from_ckpt.py](animatediff/utils/convert_from_ckpt.py)
- [configs/inference/inference-v1.yaml](configs/inference/inference-v1.yaml)
- [configs/inference/inference-v2.yaml](configs/inference/inference-v2.yaml)

</details>



The Motion Module is a core component of AnimateDiff that enables temporal consistency in generated animations. It serves as a plugin that allows text-to-image diffusion models to generate coherent video sequences without requiring model-specific training. This page covers the technical details of the Motion Module's architecture, implementation, and integration with other components of the AnimateDiff system.

For information about the overall AnimateDiff pipeline, see [Animation Pipeline](#3.1). For information about the UNet3DConditionModel that incorporates the Motion Module, see [UNet3DConditionModel](#3.2).

## Architecture Overview

The Motion Module is designed to process temporal information across frames in a video sequence. It's integrated into multiple levels of the UNet's processing pipeline (down blocks, mid block, and up blocks) to ensure temporal consistency at different resolutions.

```mermaid
flowchart TD
    subgraph "UNet3DConditionModel Integration"
        UNet["UNet3DConditionModel"]
        Down["Down Blocks"]
        Mid["Mid Block"]
        Up["Up Blocks"]
        
        UNet --> Down
        UNet --> Mid
        UNet --> Up
        
        Down --> MM1["Motion Modules"]
        Mid --> MM2["Motion Module"]
        Up --> MM3["Motion Modules"]
    end
    
    subgraph "Motion Module Architecture"
        MM["VanillaTemporalModule"]
        TT["TemporalTransformer3DModel"]
        TTB["TemporalTransformerBlock"]
        VA["VersatileAttention"]
        
        MM --> TT
        TT --> TTB
        TTB --> VA
    end
    
    MM1 -.-> MM
    MM2 -.-> MM
    MM3 -.-> MM
```

Sources: [animatediff/models/motion_module.py:1-85](). [README.md:106-121]().

## VanillaTemporalModule

The `VanillaTemporalModule` is the main entry point for the Motion Module. It wraps a `TemporalTransformer3DModel` that processes the temporal information in the latent space.

```mermaid
classDiagram
    class VanillaTemporalModule {
        +TemporalTransformer3DModel temporal_transformer
        +forward(input_tensor, temb, encoder_hidden_states, attention_mask, anchor_frame_idx)
    }
    
    class TemporalTransformer3DModel {
        +GroupNorm norm
        +Linear proj_in
        +ModuleList transformer_blocks
        +Linear proj_out
        +forward(hidden_states, encoder_hidden_states, attention_mask)
    }
    
    VanillaTemporalModule --> TemporalTransformer3DModel : contains
```

The `VanillaTemporalModule` is initialized with the following parameters:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `in_channels` | Number of input channels | Required |
| `num_attention_heads` | Number of attention heads | 8 |
| `num_transformer_block` | Number of transformer blocks | 2 |
| `attention_block_types` | Types of attention blocks | ("Temporal_Self", "Temporal_Self") |
| `temporal_position_encoding` | Whether to use temporal position encoding | False |
| `temporal_position_encoding_max_len` | Maximum length for position encoding | 24 |
| `temporal_attention_dim_div` | Divider for attention dimension | 1 |
| `zero_initialize` | Whether to initialize output projection with zeros | True |

Sources: [animatediff/models/motion_module.py:50-84](). [configs/inference/inference-v1.yaml:1-15](). [configs/inference/inference-v2.yaml:1-15]().

## TemporalTransformer3DModel

The `TemporalTransformer3DModel` processes 3D input tensors (batch, channels, frames, height, width) by:

1. Reshaping the input tensor to treat each frame as a separate batch item
2. Applying normalization 
3. Projecting the input to an inner dimension
4. Processing it through transformer blocks
5. Projecting back to the original dimension
6. Reshaping to the original 3D format

```mermaid
flowchart TD
    Input["Input Tensor (b,c,f,h,w)"]
    Reshape1["Reshape to (b*f,c,h,w)"]
    Norm["Group Normalization"]
    ProjIn["Project to Inner Dimension"]
    TB["Transformer Blocks"]
    ProjOut["Project Back to Original Dimension"]
    Reshape2["Reshape to (b,c,f,h,w)"]
    Output["Output Tensor"]
    
    Input --> Reshape1
    Reshape1 --> Norm
    Norm --> ProjIn
    ProjIn --> TB
    TB --> ProjOut
    ProjOut --> Reshape2
    Reshape2 --> Output
```

The core of this model is the `transformer_blocks` which consists of one or more `TemporalTransformerBlock` instances.

Sources: [animatediff/models/motion_module.py:87-160]().

## TemporalTransformerBlock

Each `TemporalTransformerBlock` contains a sequence of attention blocks and feed-forward networks to process the temporal information:

```mermaid
flowchart LR
    Input["Input"]
    Norm1["LayerNorm"]
    Attn["Attention Block"]
    Add1["Add"]
    Norm2["LayerNorm"]
    FF["FeedForward"]
    Add2["Add"]
    Output["Output"]
    
    Input --> Norm1
    Norm1 --> Attn
    Input --> Add1
    Attn --> Add1
    Add1 --> Norm2
    Norm2 --> FF
    Add1 --> Add2
    FF --> Add2
    Add2 --> Output
```

The attention blocks can be of different types, typically "Temporal_Self" for self-attention within the temporal dimension.

Sources: [animatediff/models/motion_module.py:163-224]().

## Temporal Processing with VersatileAttention

The `VersatileAttention` class is a specialized version of CrossAttention that handles temporal information. It's responsible for the actual temporal attention mechanism that maintains consistency across frames.

```mermaid
flowchart TD
    subgraph "VersatileAttention Data Flow"
        Input["Input (b*f, d, c)"]
        Reshape["Reshape to (b*d, f, c)"]
        PosEnc["Optional Positional Encoding"]
        Attention["Self-Attention"]
        Project["Project Output"]
        ReshapeBack["Reshape to (b*f, d, c)"]
        Output["Output"]
        
        Input --> Reshape
        Reshape --> PosEnc
        PosEnc --> Attention
        Attention --> Project
        Project --> ReshapeBack
        ReshapeBack --> Output
    end
```

Key features of `VersatileAttention`:

1. **Reshape to temporal dimension**: Rearranges the batch×frames data to apply attention across frames
2. **Positional encoding**: Optional sinusoidal position encoding to provide sequence information
3. **Self-attention**: Applies attention mechanism within the temporal dimension
4. **Reshape back**: Returns data to original format

Sources: [animatediff/models/motion_module.py:248-331]().

## Motion Module Configuration

The Motion Module can be configured through the inference configuration files. There are two main versions of configurations:

### Version 1 (v1)
```yaml
unet_additional_kwargs:
  use_inflated_groupnorm:     false
  use_motion_module:          true
  motion_module_resolutions:  [1,2,4,8]
  motion_module_mid_block:    false
  motion_module_type:         "Vanilla"
  
  motion_module_kwargs:
    num_attention_heads:        8
    num_transformer_block:      1
    attention_block_types:      [ "Temporal_Self", "Temporal_Self" ]
    temporal_position_encoding: true
    temporal_attention_dim_div: 1
    zero_initialize:            true
```

### Version 2 (v2)
```yaml
unet_additional_kwargs:
  use_inflated_groupnorm:     true
  use_motion_module:          true
  motion_module_resolutions:  [1,2,4,8]
  motion_module_mid_block:    true
  motion_module_type:         "Vanilla"
  
  motion_module_kwargs:
    num_attention_heads:        8
    num_transformer_block:      1
    attention_block_types:      [ "Temporal_Self", "Temporal_Self" ]
    temporal_position_encoding: true
    temporal_attention_dim_div: 1
    zero_initialize:            true
```

The key differences between v1 and v2 are:
1. v2 uses inflated group normalization
2. v2 includes a motion module in the mid block

Sources: [configs/inference/inference-v1.yaml:1-15](). [configs/inference/inference-v2.yaml:1-15]().

## Motion Module in the Training Process

The Motion Module is trained on video data to learn temporal motion patterns. During training, AnimateDiff follows a three-stage process:

```mermaid
flowchart LR
    subgraph "Motion Module Training Process"
        direction TB
        Stage1["1. Alleviate Negative Effects
        Train domain adapter to fit
        visual artifacts in dataset"]
        
        Stage2["2. Learn Motion Priors
        Train motion module to learn
        real-world motion patterns"]
        
        Stage3["3. Adapt to New Patterns
        (Optional) Train MotionLoRA for
        specific motion patterns"]
        
        Stage1 --> Stage2 --> Stage3
    end
```

This training process enables the Motion Module to learn generalizable motion patterns that can be applied to different text-to-image diffusion models, making it a plug-and-play module for animation generation.

Sources: [README.md:106-121](). [__assets__/figs/adapter_explain.png:1-]().

## Position Encoding

The `PositionalEncoding` class provides temporal position information to the attention mechanism, which is crucial for maintaining the sequence order:

```mermaid
flowchart LR
    subgraph "Positional Encoding"
        Input["Input Sequence"]
        PE["Generate Sinusoidal
        Position Embeddings"]
        Add["Add to Input"]
        Dropout["Apply Dropout"]
        Output["Position-Encoded Output"]
        
        Input --> Add
        PE --> Add
        Add --> Dropout
        Dropout --> Output
    end
```

The positional encoding uses a standard sinusoidal encoding as defined in the Transformer paper, with alternating sine and cosine functions of different frequencies.

Sources: [animatediff/models/motion_module.py:227-245]().

## Motion Module Integration Process

When integrating the Motion Module into a text-to-image model to enable animation capabilities, the process flows as follows:

```mermaid
flowchart TD
    T2I["Text-to-Image Model
    (e.g., Stable Diffusion)"]
    
    MM["Motion Module
    (Pretrained on Video Data)"]
    
    Integration["Integration Step:
    Plugin Motion Modules at
    multiple resolution levels"]
    
    AnimModel["Animation-Capable Model"]
    
    T2I --> Integration
    MM --> Integration
    Integration --> AnimModel
    
    subgraph "Inference Process"
        Text["Text Prompt"]
        InitNoise["Initial Noise"]
        Denoising["Denoising Steps with
        Temporal Consistency"]
        Video["Generated Video"]
        
        Text --> Denoising
        InitNoise --> Denoising
        AnimModel --> Denoising
        Denoising --> Video
    end
```

This modular design allows AnimateDiff to turn various text-to-image models into animation generators without requiring model-specific training.

Sources: [README.md:1-22](). [README.md:106-121]().

---

# Page: SparseControlNet

# SparseControlNet

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [animatediff/models/resnet.py](animatediff/models/resnet.py)
- [animatediff/models/sparse_controlnet.py](animatediff/models/sparse_controlnet.py)
- [animatediff/models/unet_blocks.py](animatediff/models/unet_blocks.py)
- [animatediff/pipelines/pipeline_animation.py](animatediff/pipelines/pipeline_animation.py)
- [configs/prompts/3_sparsectrl/3_2_sparsectrl_rgb_RealisticVision.yaml](configs/prompts/3_sparsectrl/3_2_sparsectrl_rgb_RealisticVision.yaml)
- [configs/prompts/3_sparsectrl/3_3_sparsectrl_sketch_RealisticVision.yaml](configs/prompts/3_sparsectrl/3_3_sparsectrl_sketch_RealisticVision.yaml)

</details>



SparseControlNet is a specialized component in AnimateDiff that enables fine-grained spatial control over generated animations. Unlike traditional ControlNet implementations which apply control signals to every frame, SparseControlNet allows for selective control of specific keyframes while maintaining temporal coherence throughout the animation. This document covers the architecture, implementation, and usage of SparseControlNet within the AnimateDiff framework.

For information about the overall animation pipeline, see [Animation Pipeline](#3.1). For details about motion modules, see [Motion Module](#3.3).

## Architecture Overview

SparseControlNet extends the ControlNet concept to video generation by enabling sparse control over the temporal dimension. It processes control images (such as RGB photos or sketches) and produces residual connections that guide the denoising process at specific frames during animation generation.

```mermaid
flowchart TD
    subgraph "SparseControlNet System"
        CtrlImages["Control Images\n(RGB or Sketch)"] --> CM["Conditioning Mask"]
        CtrlImages --> CCE["ControlNet Conditioning Embedding"]
        CM --> CCE
        
        CCE --> SparseCtrlNet["SparseControlNetModel"]
        
        Timesteps --> SparseCtrlNet
        TextEmbed["Text Embeddings"] --> SparseCtrlNet
        NoisySample["Noisy Sample"] --> SparseCtrlNet
        
        SparseCtrlNet --> DownResiduals["Down Block Residuals"]
        SparseCtrlNet --> MidResidual["Mid Block Residual"]
        
        DownResiduals --> UNet["UNet3DConditionModel"]
        MidResidual --> UNet
    end
    
    subgraph "Animation Pipeline"
        UNet --> AnimationOutput["Generated Animation"]
    end

    style SparseCtrlNet stroke-width:3px
```

Sources: [animatediff/models/sparse_controlnet.py:85-581](), [animatediff/pipelines/pipeline_animation.py:59-60]()

## Core Components

SparseControlNet consists of several key components that work together to provide spatial control over the generated animations:

### 1. SparseControlNetModel

The main model class that processes control images and generates residual connections for the UNet. It has a structure similar to the down-sampling part of the UNet with additional components for processing control signals.

```mermaid
classDiagram
    class SparseControlNetModel {
        +conv_in: InflatedConv3d
        +controlnet_cond_embedding: Module
        +time_embedding: TimestepEmbedding
        +down_blocks: ModuleList
        +controlnet_down_blocks: ModuleList
        +mid_block: UNetMidBlock3DCrossAttn
        +controlnet_mid_block: InflatedConv3d
        +forward(sample, timestep, encoder_hidden_states, controlnet_cond, conditioning_mask, ...)
    }
    
    class SparseControlNetConditioningEmbedding {
        +conv_in: InflatedConv3d
        +blocks: ModuleList
        +conv_out: InflatedConv3d
        +forward(conditioning)
    }
    
    class SparseControlNetOutput {
        +down_block_res_samples: Tuple[Tensor]
        +mid_block_res_sample: Tensor
    }
    
    SparseControlNetModel --> SparseControlNetConditioningEmbedding
    SparseControlNetModel --> SparseControlNetOutput
```

Sources: [animatediff/models/sparse_controlnet.py:85-581]()

### 2. SparseControlNetConditioningEmbedding

A module that processes the control images (RGB images or sketches) and converts them into feature maps that can be used by the SparseControlNetModel.

Sources: [animatediff/models/sparse_controlnet.py:49-82]()

### 3. InflatedConv3d

A specialized 3D convolution layer that processes video data by treating the temporal dimension separately. It reshapes the input, applies 2D convolution to each frame, and then reshapes back to the original dimensions.

Sources: [animatediff/models/resnet.py:10-18]()

## Integration with Animation Pipeline

SparseControlNet integrates with the AnimationPipeline to guide the denoising process at specific frames during animation generation.

```mermaid
sequenceDiagram
    participant AP as AnimationPipeline
    participant SCN as SparseControlNetModel
    participant UNet as UNet3DConditionModel
    
    Note over AP: For each denoising timestep
    AP->>SCN: Process control images and noise
    SCN->>AP: Return residual connections
    AP->>UNet: Pass residuals and noisy sample
    UNet->>AP: Return denoised sample
    Note over AP: Apply guidance and update latents
```

Sources: [animatediff/pipelines/pipeline_animation.py:404-431]()

## Technical Implementation

### Conditioning Process

1. **Control Image Processing**: The control images (RGB or sketches) are processed by the `controlnet_cond_embedding` module to extract features.

2. **Conditioning Mask**: A binary mask indicates which frames should be influenced by the control images. This allows for sparse control over specific keyframes.

3. **Residual Generation**: The model generates residual connections for each down block and the mid block of the UNet. These residuals guide the denoising process at the specified frames.

Here's a detailed look at how the conditioning works in the forward pass:

```mermaid
flowchart TB
    subgraph "SparseControlNet Forward Pass"
        NoisySample["Noisy Sample"]-->ConvIn["conv_in"]
        
        ControlCond["controlnet_cond"]-->CondEmbed["controlnet_cond_embedding"]
        CondMask["conditioning_mask"]-->ConcatCond{"Concatenate?"}
        ControlCond-->ConcatCond
        
        ConcatCond-->CondEmbed
        ConvIn-->AddCond{"+"}
        CondEmbed-->AddCond
        
        AddCond-->DownBlocks["Down Blocks Processing"]
        TimeEmb["Time Embedding"]-->DownBlocks
        TextEmb["Text Embeddings"]-->DownBlocks
        
        DownBlocks-->MidBlock["Mid Block Processing"]
        
        DownBlocks-->CtrlDownBlocks["controlnet_down_blocks"]
        MidBlock-->CtrlMidBlock["controlnet_mid_block"]
        
        CtrlDownBlocks-->ScaleDown["Scale by conditioning_scale"]
        CtrlMidBlock-->ScaleMid["Scale by conditioning_scale"]
        
        ScaleDown-->DownResiduals["down_block_res_samples"]
        ScaleMid-->MidResidual["mid_block_res_sample"]
    end
```

Sources: [animatediff/models/sparse_controlnet.py:450-581]()

### Key Implementation Features

1. **Inflated Operations**: SparseControlNet uses inflated operations (e.g., `InflatedConv3d`, `InflatedGroupNorm`) that extend 2D operations to 3D by handling the temporal dimension separately.

2. **Sparse Temporal Control**: The conditioning mask allows for control at specific frames while maintaining temporal coherence throughout the animation.

3. **Zero-Initialized Modules**: Control blocks are initialized with zero weights (`zero_module`) to ensure that the control signal is gradually introduced during training.

Sources: [animatediff/models/sparse_controlnet.py:584-587](), [animatediff/models/resnet.py:10-30]()

### Pipeline Integration

The Animation Pipeline integrates SparseControlNet as follows:

1. Control images are prepared with the specified indices (which frames to control).
2. A conditioning mask is created based on these indices.
3. During each denoising step, the controlnet processes the noisy latents and produces residual connections.
4. These residuals are added to the UNet's down and mid blocks to guide the denoising process.

Here's the key code that handles SparseControlNet in the pipeline:

```python
# First, prepare control images and masks
controlnet_cond = torch.zeros(controlnet_cond_shape).to(latents.device)
controlnet_conditioning_mask = torch.zeros(controlnet_conditioning_mask_shape).to(latents.device)

# Set the control images at specified indices
controlnet_cond[:,:,controlnet_image_index] = controlnet_images[:,:,:len(controlnet_image_index)]
controlnet_conditioning_mask[:,:,controlnet_image_index] = 1

# Get residual connections from controlnet
down_block_additional_residuals, mid_block_additional_residual = self.controlnet(
    controlnet_noisy_latents, t,
    encoder_hidden_states=controlnet_prompt_embeds,
    controlnet_cond=controlnet_cond,
    conditioning_mask=controlnet_conditioning_mask,
    conditioning_scale=controlnet_conditioning_scale,
    guess_mode=False, return_dict=False,
)

# Pass residuals to UNet
noise_pred = self.unet(
    latent_model_input, t, 
    encoder_hidden_states=text_embeddings,
    down_block_additional_residuals=down_block_additional_residuals,
    mid_block_additional_residual=mid_block_additional_residual,
).sample
```

Sources: [animatediff/pipelines/pipeline_animation.py:404-431]()

## Usage Examples

SparseControlNet supports two main types of control:

### 1. RGB Image Control

RGB images can be used to provide detailed spatial control, preserving specific elements, layouts, or styles from the reference images.

Example configuration:
```yaml
controlnet_config: "configs/inference/sparsectrl/latent_condition.yaml"
controlnet_path: "models/SparseCtrl/v3_sd15_sparsectrl_rgb.ckpt"

controlnet_image_indexs: [0]
controlnet_images:
  - "__assets__/demos/image/RealisticVision_firework.png"
```

Sources: [configs/prompts/3_sparsectrl/3_2_sparsectrl_rgb_RealisticVision.yaml:9-18]()

### 2. Sketch Control

Sketches or scribbles can be used to provide basic structural guidance while allowing the model more freedom in generating details.

Example configuration:
```yaml
controlnet_config: "configs/inference/sparsectrl/image_condition.yaml"
controlnet_path: "models/SparseCtrl/v3_sd15_sparsectrl_scribble.ckpt"

controlnet_image_indexs: [0,8,15]
controlnet_images:
  - "__assets__/demos/scribble/scribble_2_1.png"
  - "__assets__/demos/scribble/scribble_2_2.png"
  - "__assets__/demos/scribble/scribble_2_3.png"
```

This example shows controlling multiple frames (0, 8, and 15) with different sketches, allowing for scene transitions.

Sources: [configs/prompts/3_sparsectrl/3_3_sparsectrl_sketch_RealisticVision.yaml:9-46]()

## Key Parameters

| Parameter | Description |
|-----------|-------------|
| `controlnet_images` | The control images (RGB or sketches) to guide generation |
| `controlnet_image_index` | Indices of frames to be controlled (sparse control) |
| `controlnet_conditioning_scale` | Strength of the control signal (0.0 to 1.0) |
| `controlnet_config` | Configuration file for the SparseControlNet |
| `controlnet_path` | Path to the pre-trained SparseControlNet weights |

Sources: [animatediff/pipelines/pipeline_animation.py:337-340]()

## Technical Benefits

1. **Sparse Control**: Unlike traditional ControlNet which applies to every frame, SparseControlNet allows selective control of specific keyframes.

2. **Temporal Coherence**: By integrating with the motion modules, SparseControlNet maintains temporal coherence even when control is applied sparsely.

3. **Flexibility**: Supports both RGB image control for detailed guidance and sketch control for structural guidance.

4. **Scene Transitions**: Multiple control points can guide complex scene transitions throughout the animation.

## Conclusion

SparseControlNet extends the capabilities of AnimateDiff by providing fine-grained spatial control over generated animations. By allowing control at specific keyframes while maintaining temporal coherence, it enables a wide range of creative applications such as guided animation generation, storyboarding, and scene transitions. The integration with AnimateDiff's motion modules ensures that controlled animations maintain both spatial accuracy and temporal smoothness.

---

# Page: Using AnimateDiff

# Using AnimateDiff

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [__assets__/demos/scribble/scribble_2_readme.png](__assets__/demos/scribble/scribble_2_readme.png)
- [__assets__/docs/animatediff.md](__assets__/docs/animatediff.md)
- [__assets__/docs/gallery.md](__assets__/docs/gallery.md)
- [__assets__/figs/adapter_explain.png](__assets__/figs/adapter_explain.png)
- [__assets__/figs/gradio.jpg](__assets__/figs/gradio.jpg)
- [animatediff/utils/convert_lora_safetensor_to_diffusers.py](animatediff/utils/convert_lora_safetensor_to_diffusers.py)
- [animatediff/utils/util.py](animatediff/utils/util.py)
- [app.py](app.py)
- [scripts/animate.py](scripts/animate.py)

</details>



This document provides a comprehensive guide on how to use AnimateDiff to generate animations from text prompts. AnimateDiff is a plug-and-play module that turns community text-to-image models into animation generators without specific tuning. For information about how the AnimateDiff system works internally, see [Core Components](#3). For training your own models, see [Training AnimateDiff](#6).

## 1. Usage Options

There are two main ways to use AnimateDiff:

1. **Command Line Interface** - For advanced users comfortable with YAML configuration and command-line tools
2. **Web UI (Gradio App)** - For users preferring a graphical interface

Let's examine the overall usage workflow:

```mermaid
flowchart TD
    subgraph "User Interface"
        CLI["Command Line\nscripts/animate.py"]
        WebUI["Web UI\napp.py"]
    end
    
    subgraph "Configuration"
        Config["YAML Configuration Files\n- Model parameters\n- Prompts\n- Motion settings"]
        UIParams["UI Parameters\n- Prompt\n- Model selection\n- Sampling settings"]
    end
    
    subgraph "Models & Components"
        MotionModule["Motion Module"]
        BaseModel["Base Model\n(DreamBooth)"]
        LoRA["LoRA Adapters"]
        SparseCtrl["SparseControlNet\n(optional)"]
    end
    
    subgraph "Output"
        AnimOut["Generated Animation"]
    end
    
    CLI --> Config
    WebUI --> UIParams
    Config --> MotionModule
    Config --> BaseModel
    Config --> LoRA
    Config --> SparseCtrl
    UIParams --> MotionModule
    UIParams --> BaseModel
    UIParams --> LoRA
    MotionModule --> AnimOut
    BaseModel --> AnimOut
    LoRA --> AnimOut
    SparseCtrl --> AnimOut
```

Sources:
- [scripts/animate.py]()
- [app.py]()
- [README.md]()

## 2. Command Line Interface

The command line interface is implemented in `scripts/animate.py` and offers the most direct control over the animation generation process through YAML configuration files.

### 2.1 Basic Usage

To generate animations using the CLI:

```bash
python -m scripts.animate --config configs/prompts/1_animate/1_1_animate_RealisticVision.yaml
```

The script accepts the following arguments:

| Argument | Description | Default Value |
|----------|-------------|---------------|
| `--config` | Path to YAML configuration file | Required |
| `--pretrained-model-path` | Base model path | runwayml/stable-diffusion-v1-5 |
| `--inference-config` | Inference configuration file | configs/inference/inference-v1.yaml |
| `--L` | Video length (number of frames) | 16 |
| `--W` | Frame width | 512 |
| `--H` | Frame height | 512 |
| `--without-xformers` | Disable xformers optimization | False |

Sources:
- [scripts/animate.py:184-196]()
- [README.md:67-79]()

### 2.2 CLI Animation Process Flow

The command line interface follows this process when generating animations:

```mermaid
sequenceDiagram
    participant User
    participant CLI as "scripts/animate.py"
    participant Config as "YAML Config"
    participant AP as "AnimationPipeline"
    participant Models as "Model Components"
    participant Output as "Generated Animation"
    
    User->>CLI: Run with config file
    CLI->>Config: Load configuration
    CLI->>CLI: Initialize components
    
    CLI->>Models: Load text encoder
    CLI->>Models: Load VAE
    CLI->>Models: Load UNet
    CLI->>Models: Load motion module
    CLI->>Models: Load DreamBooth (optional)
    CLI->>Models: Load LoRA (optional)
    CLI->>Models: Load SparseControlNet (optional)
    
    CLI->>AP: Initialize AnimationPipeline
    
    loop For each prompt in config
        CLI->>AP: Set prompt and parameters
        AP->>AP: Generate animation
        AP->>Output: Save animation
    end
    
    CLI->>Output: Save combined output
```

Sources:
- [scripts/animate.py:31-181]()
- [animatediff/utils/util.py:91-184]()

## 3. Web UI (Gradio App)

AnimateDiff provides a user-friendly web interface using Gradio, which makes generating animations more accessible without dealing with YAML files directly.

### 3.1 Starting the Web UI

To start the web interface:

```bash
python -u app.py
```

By default, the web UI is accessible at `http://localhost:7860`.

Sources:
- [app.py:341-344]()
- [README.md:93-99]()

### 3.2 Web UI Structure and Controls

The web UI provides several sections for controlling animation generation:

```mermaid
graph TD
    subgraph "Web UI Components"
        ModelSection["Model Selection Section"]
        PromptSection["Prompt Configuration Section"]
        GenerationSection["Generation Parameters Section"]
        OutputSection["Output Display Section"]
    end
    
    subgraph "Model Selection"
        ModelSection --> SDModel["Pretrained Model\n(stable_diffusion_dropdown)"]
        ModelSection --> MMModel["Motion Module\n(motion_module_dropdown)"]
        ModelSection --> DBModel["DreamBooth Model\n(base_model_dropdown)"]
        ModelSection --> LoRAModel["LoRA Model\n(lora_model_dropdown)"]
        ModelSection --> LoRAAlpha["LoRA Alpha\n(lora_alpha_dropdown)"]
    end
    
    subgraph "Prompt Configuration"
        PromptSection --> PositivePrompt["Positive Prompt\n(prompt_textbox)"]
        PromptSection --> NegativePrompt["Negative Prompt\n(negative_prompt_textbox)"]
    end
    
    subgraph "Generation Parameters"
        GenerationSection --> Sampler["Sampling Method\n(sampler_dropdown)"]
        GenerationSection --> Steps["Sampling Steps\n(sample_step_slider)"]
        GenerationSection --> Width["Width\n(width_slider)"]
        GenerationSection --> Height["Height\n(height_slider)"]
        GenerationSection --> Length["Animation Length\n(length_slider)"]
        GenerationSection --> CFG["CFG Scale\n(cfg_scale_slider)"]
        GenerationSection --> Seed["Seed\n(seed_textbox)"]
        GenerationSection --> Generate["Generate Button"]
    end
    
    subgraph "Output"
        OutputSection --> ResultVideo["Generated Animation\n(result_video)"]
    end
    
    Generate --> AnimateDiffController["AnimateController\n(controller.animate)"]
    AnimateDiffController --> ResultVideo
```

Sources:
- [app.py:224-337]()
- [app.py:54-218]()

### 3.3 Web UI Animation Generation Process

When generating animations through the web UI, the following sequence of operations occurs:

```mermaid
sequenceDiagram
    participant User
    participant UI as "Web UI"
    participant Controller as "AnimateController"
    participant Pipeline as "AnimationPipeline"
    participant Output as "Video Display"
    
    User->>UI: Select models
    UI->>Controller: Update pipeline
    Controller->>Pipeline: Initialize with models
    
    User->>UI: Set prompt and parameters
    User->>UI: Click Generate
    
    UI->>Controller: Call animate() with params
    Controller->>Pipeline: Pass parameters
    Pipeline->>Pipeline: Generate animation
    Pipeline->>Controller: Return video
    Controller->>Output: Display animation
    Controller->>Output: Save to disk
```

Sources:
- [app.py:169-218]()
- [app.py:316-337]()

## 4. Configuration Files

AnimateDiff uses YAML configuration files to specify the generation parameters, models, and prompts.

### 4.1 Configuration File Structure

```mermaid
graph TD
    subgraph "Configuration File Structure"
        ConfigList["List of Model Configurations"]
        ModelConfig["Model Configuration"]
        PromptList["List of Prompts"]
        NPromptList["List of Negative Prompts"]
        
        ConfigList --> ModelConfig
        ModelConfig --> MotionModule["motion_module: Path to motion module"]
        ModelConfig --> DreamBooth["dreambooth_path: Path to DreamBooth model"]
        ModelConfig --> LoRA["lora_model_path: Path to LoRA model"]
        ModelConfig --> LoRAAlpha["lora_alpha: LoRA weight"]
        ModelConfig --> AdapterLoRA["adapter_lora_path: Path to adapter LoRA"]
        ModelConfig --> MotionLoRA["motion_module_lora_configs: List of MotionLoRA configurations"]
        ModelConfig --> PromptList["prompt: List of text prompts"]
        ModelConfig --> NPromptList["n_prompt: List of negative prompts"]
        ModelConfig --> Seed["seed: Random seed"]
        ModelConfig --> Steps["steps: Number of diffusion steps"]
        ModelConfig --> GuidanceScale["guidance_scale: CFG scale"]
        ModelConfig --> Size["W, H: Width and height"]
        ModelConfig --> Length["L: Animation length"]
        ModelConfig --> ControlNet["controlnet_path: Path to controlnet model (optional)"]
        ModelConfig --> ControlNetImages["controlnet_images: Input control images (optional)"]
    end
```

Example configuration file:

```yaml
# Sample configuration structure
- motion_module: models/Motion_Module/v3_sd15_mm.ckpt
  dreambooth_path: models/DreamBooth_LoRA/realisticVisionV60B1_v51VAE.safetensors
  lora_model_path: 
  lora_alpha: 0.8
  adapter_lora_path: models/Motion_Module/v3_sd15_adapter.ckpt
  steps: 25
  guidance_scale: 7.5
  W: 512
  H: 512
  L: 16
  prompt:
    - "a beautiful landscape with mountains and a lake"
  n_prompt:
    - "low quality, blurry, pixelated"
  seed: [42]
```

Sources:
- [README.md:70-78]()
- [scripts/animate.py:40-181]()

### 4.2 Types of Configurations

The repository includes several pre-configured YAML files:

1. **Basic Animation**: `configs/prompts/1_animate/*.yaml`
   - Examples: RealisticVision, FilmVelvia, ToonYou, etc.

2. **MotionLoRA Control**: `configs/prompts/2_motionlora/*.yaml`
   - For controlling specific motion patterns

3. **SparseCtrl**: `configs/prompts/3_sparsectrl/*.yaml`
   - For using RGB images or sketches to control animation

Sources:
- [README.md:70-91]()

## 5. Animation Parameters and Models

This section covers the various parameters and model components that can be used to control the animation generation process.

### 5.1 Core Models

AnimateDiff requires several model components to function:

| Component | Purpose | Default/Example |
|-----------|---------|-----------------|
| Pretrained Model | Base text-to-image model | runwayml/stable-diffusion-v1-5 |
| Motion Module | Provides temporal consistency | v3_sd15_mm.ckpt |
| DreamBooth Model | Custom trained model (optional) | realisticVisionV60B1_v51VAE.safetensors |
| LoRA Model | Fine-tuned adapter (optional) | Various community models |
| Adapter LoRA | Domain adapter (optional) | v3_sd15_adapter.ckpt |
| MotionLoRA | Motion control adapter (optional) | v2_lora_ZoomIn.ckpt |
| SparseControlNet | Spatial control model (optional) | v3_sd15_sparsectrl_scribble.ckpt |

Sources:
- [animatediff/utils/util.py:18-42]()
- [app.py:42-46]()
- [README.md:144-158]()

### 5.2 Generation Parameters

The following parameters control the animation generation process:

| Parameter | Description | Typical Range |
|-----------|-------------|---------------|
| Width/Height | Frame dimensions | 256-1024 (multiple of 64) |
| Length | Number of frames | 8-24 frames |
| Steps | Diffusion sampling steps | 25-50 |
| Guidance Scale | How closely to follow the prompt | 5.0-15.0 |
| Sampler | Diffusion scheduler | DDIM, Euler, PNDM |
| Seed | Random seed for reproducibility | Any integer or -1 for random |

Sources:
- [app.py:297-305]()
- [scripts/animate.py:148-169]()

### 5.3 Using MotionLoRA for Motion Control

MotionLoRA adapters provide control over specific camera movements:

| MotionLoRA | Effect |
|------------|--------|
| ZoomIn | Camera zooms into the scene |
| ZoomOut | Camera zooms out from the scene |
| PanLeft | Camera pans to the left |
| PanRight | Camera pans to the right |
| TiltUp | Camera tilts upward |
| TiltDown | Camera tilts downward |
| RollingClockwise | Camera rolls clockwise |
| RollingAnticlockwise | Camera rolls anti-clockwise |

To use MotionLoRA, add the appropriate configuration in your YAML file:

```yaml
motion_module_lora_configs:
  - path: models/Motion_Module/v2_lora_ZoomIn.ckpt
    alpha: 1.0
```

Sources:
- [README.md:240-247]()
- [animatediff/utils/util.py:30-37]()

### 5.4 Using SparseControlNet

SparseControlNet allows for spatial control of animations using RGB images or sketch inputs:

```yaml
# Example SparseControlNet configuration
controlnet_path: models/Motion_Module/v3_sd15_sparsectrl_scribble.ckpt
controlnet_images: path/to/sketch_image.png
```

The system supports:
1. RGB image control
2. Sketch/scribble control 

Sources:
- [README.md:86-91]()
- [scripts/animate.py:58-115]()

## 6. Practical Examples

Below are some practical examples of using AnimateDiff:

### 6.1 Generate Basic Animation (CLI)

```bash
# Using Realistic Vision model
python -m scripts.animate --config configs/prompts/1_animate/1_1_animate_RealisticVision.yaml

# Using ToonYou model
python -m scripts.animate --config configs/prompts/1_animate/1_3_animate_ToonYou.yaml
```

### 6.2 Generate Animation with Motion Control (CLI)

```bash
# Using MotionLoRA for specific camera movements
python -m scripts.animate --config configs/prompts/2_motionlora/2_motionlora_RealisticVision.yaml
```

### 6.3 Generate Animation with SparseCtrl (CLI)

```bash
# Using sketch control
python -m scripts.animate --config configs/prompts/3_sparsectrl/3_3_sparsectrl_sketch_RealisticVision.yaml

# Using RGB image control
python -m scripts.animate --config configs/prompts/3_sparsectrl/3_2_sparsectrl_rgb_RealisticVision.yaml
```

### 6.4 Web UI Example Workflow

1. Start the web UI: `python -u app.py`
2. Navigate to http://localhost:7860
3. Select models:
   - Motion Module: v3_sd15_mm.ckpt
   - Base DreamBooth model: realisticVisionV60B1_v51VAE.safetensors
4. Enter prompt and negative prompt
5. Adjust generation parameters
6. Click Generate button

Sources:
- [README.md:70-98]()
- [app.py:224-337]()

## 7. Troubleshooting

Here are some common issues and their solutions:

### 7.1 Model Loading Issues

If you encounter errors when loading models:

1. Check that the model files exist in the correct locations
2. The system will automatically attempt to download missing models from Hugging Face

```python
# Auto-download functionality in utils.py
def auto_download(local_path, is_dreambooth_lora=False):
    hf_repo = "guoyww/animatediff_t2i_backups" if is_dreambooth_lora else "guoyww/animatediff"
    folder, filename = os.path.split(local_path)

    if not os.path.exists(local_path):
        print(f"local file {local_path} does not exist. trying to download from {hf_repo}")
        # ... download logic
```

### 7.2 CUDA Out of Memory Errors

If you encounter CUDA out of memory errors:

1. Reduce image dimensions (W and H)
2. Reduce animation length (L)
3. Use the `--without-xformers` flag if xformers is causing issues

### 7.3 Different Versions of AnimateDiff

AnimateDiff has several versions with different capabilities:

| Version | Key Features | Motion Module |
|---------|--------------|--------------|
| v1 | Initial release | mm_sd_v15.ckpt |
| v2 | Improved motion, MotionLoRA | mm_sd_v15_v2.ckpt |
| v3 | Domain Adapter LoRA, SparseCtrl | v3_sd15_mm.ckpt |
| SDXL-Beta | High-resolution support | mm_sdxl_v10_beta.ckpt |

To use a specific version, make sure to use the corresponding motion module and inference configuration.

Sources:
- [README.md:140-223]()
- [animatediff/utils/util.py:76-88]()
- [app.py:96-106]()

## 8. Summary

AnimateDiff provides a flexible system for generating animations from text prompts, with options for both command-line and web-based interfaces. By combining different models and parameters, users can create a wide variety of animated content with control over both the content and motion characteristics.

The key workflow involves:
1. Selecting the base models (Pretrained Model, Motion Module, and optional DreamBooth/LoRA models)
2. Setting your text prompt and parameters
3. Generating the animation via CLI or Web UI
4. Saving and sharing the results

For more advanced usage including training custom models, see [Training AnimateDiff](#6).

Sources:
- [README.md]()
- [scripts/animate.py]()
- [app.py]()
- [animatediff/utils/util.py]()

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [animatediff/utils/convert_lora_safetensor_to_diffusers.py](animatediff/utils/convert_lora_safetensor_to_diffusers.py)
- [animatediff/utils/util.py](animatediff/utils/util.py)
- [configs/prompts/1_animate/1_1_animate_RealisticVision.yaml](configs/prompts/1_animate/1_1_animate_RealisticVision.yaml)
- [configs/prompts/1_animate/1_2_animate_FilmVelvia.yaml](configs/prompts/1_animate/1_2_animate_FilmVelvia.yaml)
- [scripts/animate.py](scripts/animate.py)

</details>



This document describes how to use AnimateDiff's command line interface for generating animations from text prompts. The CLI allows users to generate animations using various models, configurations, and parameters without requiring a graphical interface. For information about the web-based interface, see [Web UI (Gradio App)](#4.2).

## Overview

The AnimateDiff CLI is implemented in the `scripts/animate.py` script and serves as the primary entry point for generating animations through the command line. The script loads configurations, initializes model components, and orchestrates the animation generation pipeline.

```mermaid
flowchart TD
    A["User CLI Command"] --> B["scripts/animate.py"]
    B --> C["Load Configurations"]
    C --> D["Initialize Models"]
    D --> E["Generate Animations"]
    E --> F["Save Output"]
    
    C --> C1["YAML Config Files"]
    D --> D1["Motion Module"]
    D --> D2["Base Model"]
    D --> D3["LoRA/DreamBooth"]
    D --> D4["Adapter/Control Models"]
```

Sources: [scripts/animate.py:31-197]()

## Basic Usage

The most basic command to generate an animation is:

```bash
python scripts/animate.py --config configs/prompts/1_animate/1_1_animate_RealisticVision.yaml
```

This command uses the specified YAML configuration file to generate animations with default settings for model paths, dimensions, and other parameters.

Sources: [scripts/animate.py:184-197]()

## Command Line Arguments

The CLI supports the following arguments:

| Argument | Description | Default Value | Required |
|----------|-------------|---------------|----------|
| `--pretrained-model-path` | Path to the pretrained model | "runwayml/stable-diffusion-v1-5" | No |
| `--inference-config` | Path to the inference configuration file | "configs/inference/inference-v1.yaml" | No |
| `--config` | Path to the animation configuration file | - | Yes |
| `--L` | Video length in frames | 16 | No |
| `--W` | Width of the generated frames | 512 | No |
| `--H` | Height of the generated frames | 512 | No |
| `--without-xformers` | Flag to disable xformers for memory-efficient attention | - | No |

Example usage with multiple arguments:

```bash
python scripts/animate.py \
  --config configs/prompts/1_animate/1_2_animate_FilmVelvia.yaml \
  --pretrained-model-path "models/stable-diffusion-v1-5" \
  --inference-config "configs/inference/inference-v3.yaml" \
  --L 24 --W 768 --H 512
```

Sources: [scripts/animate.py:184-197]()

## Configuration File Structure

The main configuration file (specified by `--config`) is a YAML file that contains settings for one or more animation generation tasks. Each task can specify its own model settings, prompts, and generation parameters.

### Basic Structure

```mermaid
flowchart LR
    A["Config File"] --> B["Task 1"]
    A --> C["Task 2"]
    A --> D["Task n..."]
    
    B --> B1["Model Paths"]
    B --> B2["Inference Config"]
    B --> B3["Seeds"]
    B --> B4["Prompts"]
    B --> B5["Generation Parameters"]
```

### Configuration Parameters

Each task in the configuration file can include the following parameters:

| Parameter | Description | Example Value |
|-----------|-------------|---------------|
| `dreambooth_path` | Path to a DreamBooth model | "models/DreamBooth_LoRA/realisticVisionV60B1_v51VAE.safetensors" |
| `lora_model_path` | Path to a LoRA model | "models/DreamBooth_LoRA/leosamsFilmgirlUltra_velvia20Lora.safetensors" |
| `lora_alpha` | Scale factor for LoRA effects | 0.6 |
| `inference_config` | Path to inference configuration | "configs/inference/inference-v3.yaml" |
| `motion_module` | Path to motion module | "models/Motion_Module/v3_sd15_mm.ckpt" |
| `seed` | Random seeds for generation | [8893659352891878017, 9317678091797131699] |
| `steps` | Number of denoising steps | 25 |
| `guidance_scale` | Classifier-free guidance scale | 8 |
| `prompt` | List of text prompts | ["close up photo of a rabbit, forest, haze"] |
| `n_prompt` | List of negative prompts | ["low quality, blurry, deformed"] |
| `controlnet_path` | Path to a ControlNet model | "models/ControlNet/v3_sd15_sparsectrl_rgb.ckpt" |
| `controlnet_images` | Path(s) to control images | ["control_images/image1.png"] |

Sources: [configs/prompts/1_animate/1_1_animate_RealisticVision.yaml:1-46](), [configs/prompts/1_animate/1_2_animate_FilmVelvia.yaml:1-48]()

### Example Configuration

Here's a simplified example of a configuration file:

```yaml
- dreambooth_path: "models/DreamBooth_LoRA/realisticVisionV60B1_v51VAE.safetensors"
  lora_model_path: ""
  
  inference_config: "configs/inference/inference-v3.yaml"
  motion_module: "models/Motion_Module/v3_sd15_mm.ckpt"
  
  seed: [8893659352891878017, 9317678091797131699]
  steps: 25
  guidance_scale: 8
  
  prompt:
    - "b&w photo of 42 y.o man in black clothes, coastline, overcast weather"
    - "close up photo of a rabbit, forest, dramatic atmosphere"
    
  n_prompt:
    - "low quality, deformed, blurry, bad anatomy"
    - "low quality, deformed, blurry, bad anatomy"
```

Sources: [configs/prompts/1_animate/1_1_animate_RealisticVision.yaml:2-22]()

## Execution Flow

The command line interface follows this execution flow when generating animations:

```mermaid
sequenceDiagram
    participant User as "User"
    participant CLI as "animate.py"
    participant Config as "Config Loader"
    participant ModelLoader as "Model Loader"
    participant Pipeline as "Animation Pipeline"
    participant Save as "Save Utility"
    
    User->>CLI: Run with config path
    CLI->>Config: Load YAML config
    CLI->>ModelLoader: Initialize tokenizer, text_encoder, VAE
    
    loop For each task in config
        CLI->>ModelLoader: Load UNet
        
        alt If controlnet specified
            CLI->>ModelLoader: Load ControlNet
            CLI->>ModelLoader: Load control images
        end
        
        CLI->>ModelLoader: Apply xformers if available
        CLI->>Pipeline: Initialize AnimationPipeline
        CLI->>ModelLoader: Load additional weights
            Note over ModelLoader: Motion module, LoRA, DreamBooth, etc.
        
        loop For each prompt in task
            CLI->>Pipeline: Generate animation
            Pipeline->>CLI: Return video frames
            CLI->>Save: Save animation as GIF
        end
    end
    
    CLI->>Save: Save combined sample grid
    CLI->>Config: Save used configuration
```

Sources: [scripts/animate.py:31-182]()

## Model Component Loading

The CLI manages the loading of various model components with the `load_weights` function:

```mermaid
flowchart TD
    A["load_weights Function"] --> B["Load Motion Module"]
    A --> C["Load DreamBooth Model"]
    A --> D["Load LoRA Model"]
    A --> E["Load Domain Adapter LoRA"]
    A --> F["Load Motion Module LoRA"]
    
    B --> B1["auto_download If Needed"]
    C --> C1["auto_download If Needed"]
    D --> D1["auto_download If Needed"]
    E --> E1["auto_download If Needed"]
    F --> F1["auto_download If Needed"]
    
    B --> Pipeline
    C --> Pipeline
    D --> Pipeline
    E --> Pipeline
    F --> Pipeline
    
    Pipeline["Return Updated Animation Pipeline"]
```

Sources: [animatediff/utils/util.py:91-184]()

## Using SparseControlNet

The CLI supports using SparseControlNet for guided animation generation. When a `controlnet_path` is specified in the configuration, the script will:

1. Load the ControlNet model
2. Load and process the control images
3. Apply the control at specified frames during generation

The control flow for SparseControlNet is as follows:

```mermaid
flowchart TD
    A["Configuration with controlnet_path"] --> B["Load SparseControlNet Model"]
    A --> C["Load Control Images"]
    B --> D["Update AnimationPipeline"]
    C --> D
    D --> E["Generate with Control"]
```

Sources: [scripts/animate.py:57-115]()

## Output and Saving

After generating animations, the CLI saves both individual animations and a combined grid of all generated animations:

1. Individual animations are saved to: `samples/{config_name}-{timestamp}/sample/{index}-{prompt}.gif`
2. A combined grid is saved to: `samples/{config_name}-{timestamp}/sample.gif`
3. The used configuration is saved to: `samples/{config_name}-{timestamp}/config.yaml`

Sources: [scripts/animate.py:171-181](), [animatediff/utils/util.py:61-73]()

## Troubleshooting

### Missing Model Files

If model files are not found locally, the CLI will attempt to download them automatically from the HuggingFace repository. This behavior is handled by the `auto_download` function.

### Memory Issues

If you encounter out-of-memory errors:
- Reduce the dimensions (`--W` and `--H`)
- Reduce the video length (`--L`)
- Use xformers for memory-efficient attention (don't use `--without-xformers`)

Sources: [animatediff/utils/util.py:76-88](), [scripts/animate.py:117-119]()

## Example Commands

Generate a standard animation with default settings:
```bash
python scripts/animate.py --config configs/prompts/1_animate/1_1_animate_RealisticVision.yaml
```

Generate a higher resolution animation:
```bash
python scripts/animate.py --config configs/prompts/1_animate/1_1_animate_RealisticVision.yaml --W 768 --H 768
```

Generate a longer animation:
```bash
python scripts/animate.py --config configs/prompts/1_animate/1_1_animate_RealisticVision.yaml --L 32
```

---

# Page: Web UI (Gradio App)

# Web UI (Gradio App)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [__assets__/demos/scribble/scribble_2_readme.png](__assets__/demos/scribble/scribble_2_readme.png)
- [__assets__/docs/animatediff.md](__assets__/docs/animatediff.md)
- [__assets__/docs/gallery.md](__assets__/docs/gallery.md)
- [__assets__/figs/adapter_explain.png](__assets__/figs/adapter_explain.png)
- [__assets__/figs/gradio.jpg](__assets__/figs/gradio.jpg)
- [app.py](app.py)

</details>



## Purpose and Overview

This document describes the Gradio web interface for AnimateDiff, which provides an intuitive, browser-based way to generate animations using the AnimateDiff pipeline. The web UI allows users to select models, configure generation parameters, and view generated animations without needing to use command-line tools or write code.

For information about using AnimateDiff via command line interface, see [Command Line Interface](#4.1). For details about configuration files used by both interfaces, see [Configuration Files](#4.3).

## Web UI Architecture

The AnimateDiff Web UI is built using Gradio, a Python library for creating customizable UI components for machine learning models. The system architecture follows a controller-based design pattern where a central controller class manages model loading, parameter validation, and animation generation.

```mermaid
flowchart TD
    subgraph "Frontend (Gradio Components)"
        UI["Gradio UI Components"]
        ModelSelection["Model Selection Group"]
        PromptInput["Prompt Input Group"]
        GenerationParams["Generation Parameters"]
        ResultDisplay["Result Video Display"]
    end
    
    subgraph "Controller Layer"
        AC["AnimateController"]
    end
    
    subgraph "Model Components"
        P["Animation Pipeline"]
        UNet["UNet3DConditionModel"]
        VAE["AutoencoderKL"]
        TE["CLIPTextModel"]
        TOK["CLIPTokenizer"]
        SCH["Diffusion Scheduler"]
        MM["Motion Module"]
    end
    
    subgraph "Storage"
        Models["Model Files"]
        OutputDir["Output Directory"]
    end
    
    UI --> |"Events/Callbacks"| AC
    ModelSelection --> |"Model Paths"| AC
    PromptInput --> |"Text Input"| AC
    GenerationParams --> |"Parameters"| AC
    
    AC --> |"Load Models"| Models
    AC --> |"Initialize"| P
    AC --> |"Save Results"| OutputDir
    AC --> |"Return Video"| ResultDisplay
    
    P --> |"Uses"| UNet
    P --> |"Uses"| VAE
    P --> |"Uses"| TE
    P --> |"Uses"| TOK
    P --> |"Uses"| SCH
    UNet --> |"Incorporates"| MM
```

Sources: [app.py:1-344]()

## AnimateController: Core Functionality

The `AnimateController` class serves as the bridge between the UI components and the underlying animation pipeline. It manages model loading and provides the animation generation API for the web interface.

```mermaid
classDiagram
    class AnimateController {
        +basedir: str
        +stable_diffusion_dir: str
        +motion_module_dir: str
        +personalized_model_dir: str
        +savedir: str
        +savedir_sample: str
        +stable_diffusion_list: list
        +motion_module_list: list
        +personalized_model_list: list
        +pipeline: AnimationPipeline
        +__init__()
        +refresh_stable_diffusion()
        +refresh_personalized_model()
        +update_pipeline()
        +update_pipeline_alpha()
        +animate()
    }
    
    class AnimationPipeline {
        +unet: UNet3DConditionModel
        +vae: AutoencoderKL
        +text_encoder: CLIPTextModel
        +tokenizer: CLIPTokenizer
        +scheduler: DiffusionScheduler
        +__init__()
        +__call__()
    }
    
    AnimateController --> AnimationPipeline : creates and manages
```

Sources: [app.py:54-221]()

### Key Controller Functions

1. **Initialization**: The controller sets up directory paths, model lists, and initializes the animation pipeline with default models.

2. **Model Management**:
   - `refresh_stable_diffusion()`: Updates the list of available Stable Diffusion models
   - `refresh_personalized_model()`: Updates the list of available personalized models (DreamBooth/LoRA)
   - `update_pipeline()`: Reconfigures the animation pipeline when model selections change

3. **Animation Generation**:
   - `animate()`: Processes user inputs, runs the animation pipeline, and saves/returns the generated video

Sources: [app.py:54-221]()

## User Interface Components

The Gradio interface is organized into two main sections:

1. **Model Selection Panel**: For selecting the different model components
2. **Animation Configuration Panel**: For setting generation parameters and viewing results

```mermaid
flowchart TD
    subgraph "1. Model Checkpoints Section"
        SD["Stable Diffusion Model Dropdown"]
        MM["Motion Module Dropdown"]
        DB["DreamBooth Model Dropdown"]
        LM["LoRA Model Dropdown (optional)"]
        LA["LoRA Alpha Parameter"]
        RB["Refresh Button"]
    end
    
    subgraph "2. Animation Configs Section"
        P["Prompt Textbox"]
        NP["Negative Prompt Textbox"]
        
        subgraph "Parameter Controls"
            S["Sampler Dropdown"]
            SS["Sampling Steps Slider"]
            W["Width Slider"]
            H["Height Slider"]
            L["Length Slider"]
            CFG["CFG Scale Slider"]
            SEED["Seed Input"]
            SEEDB["Random Seed Button"]
        end
        
        GB["Generate Button"]
        RV["Result Video Display"]
    end
    
    SD --> MM --> DB --> LM --> LA
    RB --> SD
    
    P --> NP
    NP --> S --> SS --> W --> H --> L --> CFG --> SEED --> SEEDB
    SEEDB --> GB
    GB --> RV
```

Sources: [app.py:224-344]()

### Model Selection Components

| Component | Description | Default |
|-----------|-------------|---------|
| Stable Diffusion Model | Base text-to-image model | "runwayml/stable-diffusion-v1-5" |
| Motion Module | Animation module that adds temporal coherence | "v3_sd15_mm.ckpt" |
| DreamBooth Model | Personalized model (required) | "realisticVisionV60B1_v51VAE.safetensors" |
| LoRA Model | Low-Rank Adaptation model (optional) | "none" |
| LoRA Alpha | Parameter controlling LoRA strength | "0.6" |

Sources: [app.py:240-276](), [app.py:42-49]()

### Animation Configuration Components

| Component | Description | Default Value |
|-----------|-------------|---------------|
| Prompt | Text description of desired content | (Example prompt) |
| Negative Prompt | Text description of unwanted content | (Example negative prompt) |
| Sampler | Diffusion sampling algorithm | "DDIM" |
| Sampling Steps | Number of denoising steps | 25 |
| Width | Output width in pixels | 512 |
| Height | Output height in pixels | 512 |
| Length | Number of frames in animation | 16 |
| CFG Scale | Classifier-free guidance scale | 8.0 |
| Seed | Random seed for reproducibility | (Random value) |

Sources: [app.py:293-310]()

## Animation Generation Process

When a user clicks the "Generate" button, the following sequence of events occurs:

```mermaid
sequenceDiagram
    participant User
    participant UI as Gradio UI
    participant AC as AnimateController
    participant Pipeline as Animation Pipeline
    participant Disk as File System
    
    User->>UI: Configure parameters and click "Generate"
    UI->>AC: Call animate() with parameters
    Note over AC: Set random seed if needed
    AC->>Pipeline: Process prompt with parameters
    Pipeline->>AC: Return generated video
    AC->>Disk: Save video to output directory
    AC->>Disk: Log generation parameters
    AC->>UI: Update video display
    UI->>User: Show generated animation
```

Sources: [app.py:169-218]()

## Implementation Details

### Initialization

When the web UI is launched, the `AnimateController` is initialized and sets up the default model paths and configuration. The controller automatically downloads required model checkpoints if they don't exist locally.

```python
# Default settings
default_motion_module = "v3_sd15_mm.ckpt"
default_inference_config = "configs/inference/inference-v3.yaml"
default_dreambooth_model = "realisticVisionV60B1_v51VAE.safetensors"
```

Sources: [app.py:44-47]()

### Model Loading Process

The controller loads models in a specific sequence:

1. Create UNet3DConditionModel from Stable Diffusion checkpoint
2. Create VAE, Text Encoder, and Tokenizer from the same checkpoint
3. Create the appropriate scheduler based on user selection
4. Initialize AnimationPipeline with these components
5. Load motion module weights into the UNet
6. (Optional) Load DreamBooth and LoRA weights if selected

Sources: [app.py:92-141]()

### Diffusion Schedulers

AnimateDiff supports multiple diffusion schedulers:

| Scheduler | Class |
|-----------|-------|
| DDIM | DDIMScheduler |
| Euler | EulerDiscreteScheduler |
| PNDM | PNDMScheduler |

Sources: [app.py:27-31]()

### Animation Generation

The `animate()` method in the controller handles the complete generation process:

1. Set the random seed (user-provided or generated)
2. Call the animation pipeline with user parameters
3. Save the generated video to disk
4. Log generation parameters to a JSON file
5. Return the video path to update the UI

Sources: [app.py:169-218]()

## Launching the Web UI

To launch the AnimateDiff web UI, users can run:

```bash
python -u app.py
```

By default, the Gradio interface will be accessible at `http://localhost:7860`.

Sources: [app.py:341-344](), [README.md:94-99]()

## Common Operations

### Model Switching

When a user changes the model dropdown selections, the UI calls the `update_pipeline()` method which:

1. Determines the appropriate inference configuration based on the selected motion module
2. Reinitializes the UNet3DConditionModel with the selected Stable Diffusion model
3. Loads the appropriate diffusion scheduler
4. Creates a new AnimationPipeline instance with the updated components
5. Loads the selected motion module and optional personalized models

Sources: [app.py:92-141]()

### LoRA Strength Adjustment

When a user adjusts the LoRA alpha parameter:

1. The UI calls `update_pipeline_alpha()` method
2. The method checks if a LoRA model is selected
3. If selected, it updates the pipeline with the new alpha value
4. If no LoRA is selected, it simply returns without changes

Sources: [app.py:145-166]()

### Output Management

Generated animations are saved to a timestamped directory under the `samples` folder:

```
samples/Gradio-YYYY-MM-DDThh-mm-ss/
└── sample/
    └── 0.mp4
```

For each generation, a `logs.json` file is also created which stores all the parameters used for that generation.

Sources: [app.py:61-62](), [app.py:198-216]()

## HTML/CSS Customization

The Gradio interface includes custom CSS styling to improve the appearance of tool buttons:

```css
.toolbutton {
    margin-buttom: 0em 0em 0em 0em;
    max-width: 2.5em;
    min-width: 2.5em !important;
    height: 2.5em;
}
```

Sources: [app.py:33-40]()

## Conclusion

The AnimateDiff Web UI provides a user-friendly interface for generating animations using the AnimateDiff system. Its component-based architecture separates the UI layer from the underlying animation pipeline, making it flexible and easy to extend. The controller-based design ensures clean separation of concerns and simplifies the management of model resources and generation parameters.

Users can quickly experiment with different models, prompts, and generation parameters without needing to modify configuration files or use command-line tools, making AnimateDiff accessible to a wider audience.

---

# Page: Configuration Files

# Configuration Files

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/inference/inference-v1.yaml](configs/inference/inference-v1.yaml)
- [configs/inference/inference-v2.yaml](configs/inference/inference-v2.yaml)
- [configs/inference/inference-v3.yaml](configs/inference/inference-v3.yaml)
- [configs/prompts/1_animate/1_1_animate_RealisticVision.yaml](configs/prompts/1_animate/1_1_animate_RealisticVision.yaml)
- [configs/prompts/1_animate/1_2_animate_FilmVelvia.yaml](configs/prompts/1_animate/1_2_animate_FilmVelvia.yaml)

</details>



This page documents the configuration file system in AnimateDiff, which controls and customizes the animation generation process. Configuration files provide a structured way to specify model parameters, diffusion settings, and text prompts without modifying code.

For information about using these configurations through the command line, see [Command Line Interface](#4.1). For details on using configurations with the web interface, see [Web UI (Gradio App)](#4.2).

## Configuration File Types

AnimateDiff uses two primary types of YAML configuration files:

1. **Inference Configuration Files**: Define model architecture and diffusion process parameters
2. **Prompt Configuration Files**: Define specific animation generation tasks including prompts, models, and seeds

### Configuration System Architecture

```mermaid
graph TD
    User([User]) --> CLI["scripts/animate.py"]
    User --> WebUI["app.py"]
    
    CLI --> ReadConfig["LoadConfig"]
    WebUI --> FormConfig["FormConfig"]
    
    subgraph "ConfigurationSystem"
        InferenceConfigs["InferenceConfigs\n(configs/inference/*.yaml)"]
        PromptConfigs["PromptConfigs\n(configs/prompts/**/*.yaml)"]
    end
    
    ReadConfig --> PromptConfigs
    PromptConfigs --"references"--> InferenceConfigs
    FormConfig --> InferenceConfigs
    
    InferenceConfigs --> AnimPipeline["AnimationPipeline"]
    
    subgraph "ModelComponents"
        AnimPipeline --> UNet["UNet3DConditionModel"]
        AnimPipeline --> MotionModule["Motion Module"]
        AnimPipeline --> NoiseScheduler["Noise Scheduler"]
    end
```

Sources: [configs/inference/inference-v1.yaml](), [configs/inference/inference-v2.yaml](), [configs/inference/inference-v3.yaml](), [configs/prompts/1_animate/1_1_animate_RealisticVision.yaml](), [configs/prompts/1_animate/1_2_animate_FilmVelvia.yaml]()

## Inference Configuration Files

Inference configuration files define technical parameters for the UNet model and noise scheduler. These files reside in the `configs/inference/` directory with different versions (v1, v2, v3) corresponding to different motion module implementations.

### Structure of Inference Configuration Files

```mermaid
classDiagram
    class InferenceConfig {
        unet_additional_kwargs
        noise_scheduler_kwargs
    }
    
    class UNetAdditionalKwargs {
        use_inflated_groupnorm: bool
        use_motion_module: bool
        motion_module_resolutions: list
        motion_module_mid_block: bool
        motion_module_type: string
        motion_module_kwargs: object
    }
    
    class MotionModuleKwargs {
        num_attention_heads: int
        num_transformer_block: int
        attention_block_types: list
        temporal_position_encoding: bool
        temporal_attention_dim_div: int
        zero_initialize: bool
    }
    
    class NoiseSchedulerKwargs {
        beta_start: float
        beta_end: float
        beta_schedule: string
        steps_offset: int
        clip_sample: bool
    }
    
    InferenceConfig -- UNetAdditionalKwargs
    UNetAdditionalKwargs -- MotionModuleKwargs
    InferenceConfig -- NoiseSchedulerKwargs
```

Sources: [configs/inference/inference-v1.yaml](), [configs/inference/inference-v2.yaml](), [configs/inference/inference-v3.yaml]()

### Key Parameters

#### UNet Additional Arguments

| Parameter | Description | Example Value |
|-----------|-------------|---------------|
| `use_inflated_groupnorm` | Controls whether to use inflated group normalization | `true` or `false` |
| `use_motion_module` | Enables the motion module integration | `true` |
| `motion_module_resolutions` | Resolutions at which to apply motion modules | `[1,2,4,8]` |
| `motion_module_mid_block` | Whether to use motion module in the middle block | `true` or `false` |
| `motion_module_type` | Type of motion module | `"Vanilla"` |

#### Motion Module Parameters

| Parameter | Description | Example Value |
|-----------|-------------|---------------|
| `num_attention_heads` | Number of attention heads in the transformer | `8` |
| `num_transformer_block` | Number of transformer blocks | `1` |
| `attention_block_types` | Types of attention blocks used | `["Temporal_Self", "Temporal_Self"]` |
| `temporal_position_encoding` | Whether to use temporal position encoding | `true` |
| `temporal_attention_dim_div` | Division factor for temporal attention dimension | `1` |
| `zero_initialize` | Whether to initialize weights with zeros | `true` |

#### Noise Scheduler Parameters

| Parameter | Description | Example Value |
|-----------|-------------|---------------|
| `beta_start` | Starting beta value for noise scheduler | `0.00085` |
| `beta_end` | Ending beta value for noise scheduler | `0.012` |
| `beta_schedule` | Beta schedule type | `"linear"` |
| `steps_offset` | Steps offset value | `1` |
| `clip_sample` | Whether to clip sample | `false` |

Sources: [configs/inference/inference-v1.yaml:1-22](), [configs/inference/inference-v2.yaml:1-22](), [configs/inference/inference-v3.yaml:1-22]()

### Version Differences

The three inference configuration versions differ mainly in two parameters:

| Parameter | v1 | v2 | v3 |
|-----------|----|----|-----|
| `use_inflated_groupnorm` | `false` | `true` | `true` |
| `motion_module_mid_block` | `false` | `true` | `false` |

These differences accommodate architectural changes between motion module versions.

Sources: [configs/inference/inference-v1.yaml:1-6](), [configs/inference/inference-v2.yaml:1-6](), [configs/inference/inference-v3.yaml:1-6]()

## Prompt Configuration Files

Prompt configuration files define specific animation generation tasks. These files are located in the `configs/prompts/` directory and organized by animation type.

### Structure of Prompt Configuration Files

```mermaid
classDiagram
    class PromptConfig {
        List~AnimationTask~
    }
    
    class AnimationTask {
        dreambooth_path: string
        lora_model_path: string
        lora_alpha: float
        inference_config: string
        motion_module: string
        seed: List~int~
        steps: int
        guidance_scale: float
        prompt: List~string~
        n_prompt: List~string~
    }
    
    PromptConfig "1" -- "*" AnimationTask: contains
```

Sources: [configs/prompts/1_animate/1_1_animate_RealisticVision.yaml](), [configs/prompts/1_animate/1_2_animate_FilmVelvia.yaml]()

### Key Parameters

#### Model Paths

| Parameter | Description | Example Value |
|-----------|-------------|---------------|
| `dreambooth_path` | Path to the base DreamBooth model | `"models/DreamBooth_LoRA/realisticVisionV60B1_v51VAE.safetensors"` |
| `lora_model_path` | Path to the LoRA model (optional) | `"models/DreamBooth_LoRA/leosamsFilmgirlUltra_velvia20Lora.safetensors"` |
| `lora_alpha` | LoRA strength value when using LoRA | `0.6` |

#### Inference Settings

| Parameter | Description | Example Value |
|-----------|-------------|---------------|
| `inference_config` | Path to the inference configuration file | `"configs/inference/inference-v3.yaml"` |
| `motion_module` | Path to the motion module checkpoint | `"models/Motion_Module/v3_sd15_mm.ckpt"` |

#### Generation Parameters

| Parameter | Description | Example Value |
|-----------|-------------|---------------|
| `seed` | Array of random seeds for generation | `[8893659352891878017, 9317678091797131699]` |
| `steps` | Number of diffusion steps | `25` |
| `guidance_scale` | Classifier-free guidance scale | `8` |

#### Prompts

| Parameter | Description | Purpose |
|-----------|-------------|---------|
| `prompt` | Array of text prompts for generation | Describes desired content in the animation |
| `n_prompt` | Array of negative prompts | Describes elements to avoid in the animation |

Sources: [configs/prompts/1_animate/1_1_animate_RealisticVision.yaml:2-46](), [configs/prompts/1_animate/1_2_animate_FilmVelvia.yaml:2-48]()

### Multiple Configurations in a Single File

Prompt configuration files typically contain multiple animation tasks, each represented as a list item (`-`) at the root level:

```yaml
# Configuration for motion module v3
- dreambooth_path: "models/DreamBooth_LoRA/realisticVisionV60B1_v51VAE.safetensors"
  inference_config: "configs/inference/inference-v3.yaml"
  motion_module: "models/Motion_Module/v3_sd15_mm.ckpt"
  # Other parameters...

# Configuration for motion module v2
- dreambooth_path: "models/DreamBooth_LoRA/realisticVisionV60B1_v51VAE.safetensors"
  inference_config: "configs/inference/inference-v2.yaml"
  motion_module: "models/Motion_Module/mm_sd_v15_v2.ckpt"
  # Other parameters...
```

This allows running multiple related animations with different settings in a single execution.

Sources: [configs/prompts/1_animate/1_1_animate_RealisticVision.yaml:2-46](), [configs/prompts/1_animate/1_2_animate_FilmVelvia.yaml:2-48]()

## Configuration Processing Flow

The following diagram illustrates how configuration files are processed during animation generation:

```mermaid
sequenceDiagram
    participant User
    participant CLI as scripts/animate.py
    participant PromptConfig as PromptConfig
    participant InferenceConfig as InferenceConfig
    participant AnimPipeline as AnimationPipeline
    
    User->>CLI: Run with prompt config path
    CLI->>PromptConfig: Load configuration
    PromptConfig->>InferenceConfig: Reference inference config
    CLI->>CLI: Set up models based on config
    CLI->>AnimPipeline: Initialize with inference config
    CLI->>AnimPipeline: Set parameters from prompt config
    AnimPipeline->>AnimPipeline: Generate animation
    AnimPipeline->>CLI: Return animation
    CLI->>User: Save animation to disk
```

Sources: [configs/inference/inference-v1.yaml](), [configs/inference/inference-v2.yaml](), [configs/inference/inference-v3.yaml](), [configs/prompts/1_animate/1_1_animate_RealisticVision.yaml](), [configs/prompts/1_animate/1_2_animate_FilmVelvia.yaml]()

## Creating Custom Configuration Files

You can create custom configuration files by copying existing ones and modifying the parameters to suit your needs.

### Example Customized Configuration

```yaml
- dreambooth_path: "models/DreamBooth_LoRA/realisticVisionV60B1_v51VAE.safetensors"
  lora_model_path: "models/DreamBooth_LoRA/custom_lora.safetensors"
  lora_alpha: 0.8

  inference_config: "configs/inference/inference-v3.yaml"
  motion_module: "models/Motion_Module/v3_sd15_mm.ckpt"

  seed: [12345]
  steps: 30
  guidance_scale: 7.5

  prompt:
    - "A serene mountain landscape with a flowing river, snow-capped peaks, pine trees, and morning mist, golden hour lighting, 8k uhd, professional photography"

  n_prompt:
    - "blurry, bad quality, distorted, low resolution, ugly, unnatural colors"
```

Sources: [configs/prompts/1_animate/1_1_animate_RealisticVision.yaml:2-46](), [configs/prompts/1_animate/1_2_animate_FilmVelvia.yaml:2-48]()

## Best Practices

- Match the inference configuration version with the corresponding motion module version
- Use descriptive prompts that clearly specify desired content and style
- Use negative prompts to avoid common artifacts
- Experiment with different seeds to find optimal results
- Adjust `guidance_scale` to balance between creativity and prompt adherence
- Keep `steps` between 20-30 for good quality/speed balance
- Include comments in configuration files to document specific settings

## Troubleshooting

### Common Issues

- **File Not Found Errors**: Verify that all referenced model paths exist
- **YAML Syntax Errors**: Check indentation and formatting 
- **Model Compatibility Issues**: Ensure inference configuration version matches the motion module version
- **Memory Issues**: Reduce batch size or use motion modules with lower resource requirements
- **Poor Animation Quality**: Try adjusting `guidance_scale`, `steps`, or using more detailed prompts

Sources: [configs/inference/inference-v1.yaml](), [configs/inference/inference-v2.yaml](), [configs/inference/inference-v3.yaml](), [configs/prompts/1_animate/1_1_animate_RealisticVision.yaml](), [configs/prompts/1_animate/1_2_animate_FilmVelvia.yaml]()

---

# Page: Advanced Usage

# Advanced Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [__assets__/demos/scribble/scribble_2_readme.png](__assets__/demos/scribble/scribble_2_readme.png)
- [__assets__/docs/animatediff.md](__assets__/docs/animatediff.md)
- [__assets__/docs/gallery.md](__assets__/docs/gallery.md)
- [__assets__/figs/adapter_explain.png](__assets__/figs/adapter_explain.png)

</details>



This document covers advanced techniques and customizations for AnimateDiff beyond basic animation generation. Here you'll find guidance on specialized motion control, integration with custom models, and advanced configuration options. For basic usage information, see [Using AnimateDiff](#4), and for command-line interface details, see [Command Line Interface](#4.1).

## Motion Control with MotionLoRA

MotionLoRA adapters provide specialized control over animation motion patterns. These lightweight (approximately 74MB) models modify the behavior of the motion module to create specific camera movements.

### Available MotionLoRA Adapters

AnimateDiff v2 comes with eight basic camera movement MotionLoRA adapters:

| Motion Pattern | Model File | Effect |
|----------------|------------|--------|
| Zoom In | v2_lora_ZoomIn.ckpt | Camera gradually zooms in on the subject |
| Zoom Out | v2_lora_ZoomOut.ckpt | Camera gradually pulls away from the subject |
| Pan Left | v2_lora_PanLeft.ckpt | Camera pans horizontally from right to left |
| Pan Right | v2_lora_PanRight.ckpt | Camera pans horizontally from left to right |
| Tilt Up | v2_lora_TiltUp.ckpt | Camera tilts upward |
| Tilt Down | v2_lora_TiltDown.ckpt | Camera tilts downward |
| Rolling Clockwise | v2_lora_RollingClockwise.ckpt | Camera rotates in clockwise direction |
| Rolling Anticlockwise | v2_lora_RollingAnticlockwise.ckpt | Camera rotates in counter-clockwise direction |

Sources: README.md

### MotionLoRA Implementation Architecture

```mermaid
flowchart TD
    subgraph "Motion Control System"
        AP["Animation Pipeline"]
        MM["Motion Module"]
        ML["MotionLoRA Adapter"]
        PP["Prompt Processing"]
        
        AP --> MM
        MM --> ML
        PP --> AP
    end
    
    subgraph "Configuration"
        CF["YAML Config File"]
        MP["Motion Parameters"]
        
        CF --> MP
        MP --> ML
    end
    
    subgraph "Generation Process"
        AP --> DN["Denoising Loop"]
        DN --> RM["Residual Motion"]
        RM --> FN["Final Animation"]
    end
```

Sources: README.md

### Using MotionLoRA

To use a MotionLoRA adapter, specify it in your configuration file under the `motion_lora` section:

```yaml
motion_lora:
  path: "./models/v2_lora_ZoomIn.ckpt"
  scale: 1.0  # Controls the strength of the motion effect
```

You can run the generation with this command:

```bash
python -m scripts.animate --config configs/prompts/2_motionlora/2_motionlora_RealisticVision.yaml
```

The configuration file for MotionLoRA should include:
- Path to the MotionLoRA adapter
- Scale parameter to control motion intensity
- Model path, prompt, and other standard parameters

Sources: README.md

### Advanced MotionLoRA Usage

For more complex motion effects, you can:

1. **Combine multiple MotionLoRA adapters** by applying them sequentially
2. **Adjust the scale parameter** to control motion intensity
3. **Create custom MotionLoRA adapters** by training on specific motion patterns

The MotionLoRA adapters interact with the temporal transformers inside the motion modules to influence how the animation progresses over frames.

Sources: README.md

## Custom Models Integration

AnimateDiff can work with a variety of custom models, including community-created DreamBooth models and LoRA adapters. This allows you to generate animations with specific styles, characters, or visual characteristics.

### Model Integration Architecture

```mermaid
flowchart TD
    subgraph "AnimateDiff Pipeline"
        AP["Animation Pipeline"]
        MM["Motion Module"]
        CLS["Conditioning Layers"]
    end
    
    subgraph "Custom Models"
        DB["DreamBooth Model"]
        LA["LoRA Adapter"]
        CM["Community SD Model"]
    end
    
    subgraph "Integration Points"
        CUI["UNet Integration"]
        CDH["Diffusion Handler"]
        CPE["Prompt Encoder"]
    end
    
    AP --> CLS
    CLS --> CUI
    MM --> CUI
    
    DB --> CUI
    LA --> CUI
    CM --> CUI
    
    CUI --> CDH
    CPE --> CDH
    CDH --> AP
```

Sources: README.md

### Integrating DreamBooth Models

DreamBooth models are fine-tuned Stable Diffusion models that have been trained on specific subjects or styles. To use a DreamBooth model with AnimateDiff:

1. Place your DreamBooth model in the `models/DreamBooth` directory
2. In your configuration file, specify the model path:

```yaml
model:
  path: "models/DreamBooth/my_dreambooth_model.safetensors"
```

For best results with DreamBooth models:
- Use the same trigger words/prompts that the model was trained with
- Consider adjusting the `guidance_scale` parameter
- Test with different motion modules to find the best combination

Sources: README.md

### Using LoRA Adapters

LoRA (Low-Rank Adaptation) adapters are lightweight models that modify the behavior of a base model. AnimateDiff supports LoRA adapters for the image generation component:

1. Place your LoRA adapter in the `models/Lora` directory
2. In your configuration file, specify the LoRA configuration:

```yaml
lora:
  path: "models/Lora/my_lora_adapter.safetensors"
  scale: 0.8  # Controls the intensity of the LoRA effect
```

You can also use multiple LoRA adapters simultaneously:

```yaml
lora:
  - path: "models/Lora/style_lora.safetensors"
    scale: 0.7
  - path: "models/Lora/character_lora.safetensors"
    scale: 0.9
```

Sources: README.md

### Community Model Examples

AnimateDiff is compatible with many popular community models. The repository includes example configurations for several well-known models:

| Model | Example Config |
|-------|---------------|
| ToonYou | configs/prompts/1_animate/1_3_animate_ToonYou.yaml |
| Realistic Vision V2.0 | configs/prompts/1_animate/1_1_animate_RealisticVision.yaml |
| FilmVelvia | configs/prompts/1_animate/1_2_animate_FilmVelvia.yaml |
| MajicMix | configs/prompts/1_animate/1_4_animate_MajicMix.yaml |
| RcnzCartoon | configs/prompts/1_animate/1_5_animate_RcnzCartoon.yaml |
| Lyriel | configs/prompts/1_animate/1_6_animate_Lyriel.yaml |
| Tusun | configs/prompts/1_animate/1_7_animate_Tusun.yaml |

Sources: README.md

## Advanced Control with SparseCtrl

SparseCtrl (Sparse Control) allows for spatial control over generated animations using sparse inputs such as RGB images or sketches. This feature gives you greater control over the content and layout of your animations.

### SparseCtrl Architecture

```mermaid
flowchart TD
    subgraph "SparseCtrl System"
        SPS["SparseControlNet"]
        RGB["RGB Image Control"]
        SKT["Sketch Control"]
        RSC["Residual Connections"]
    end
    
    subgraph "UNet Components"
        DB["Down Blocks"]
        MB["Mid Block"]
    end
    
    subgraph "Control Flow"
        CI["Control Images"]
        CP["Control Points"]
        AP["Animation Pipeline"]
    end
    
    CI --> RGB
    CP --> SKT
    
    RGB --> SPS
    SKT --> SPS
    
    SPS --> RSC
    RSC --> DB
    RSC --> MB
    
    AP --> SPS
```

Sources: README.md

### Using RGB Image Control

RGB image control allows you to use reference images to guide the spatial layout and content of your animation:

1. Prepare your control image(s) in RGB format
2. In your configuration file, specify the SparseCtrl configuration:

```yaml
sparsectrl:
  mode: "rgb"
  control_images:
    - "inputs/control_images/image1.png"
    - "inputs/control_images/image2.png"  # Optional: multiple control images
  scale: 1.0  # Controls the influence of the control images
```

You can run the generation with:

```bash
python -m scripts.animate --config configs/prompts/3_sparsectrl/3_2_sparsectrl_rgb_RealisticVision.yaml
```

Sources: README.md

### Using Sketch Control

Sketch control uses line drawings or sketches to guide the structure of your animation:

1. Prepare your sketch input(s)
2. In your configuration file, specify the SparseCtrl configuration:

```yaml
sparsectrl:
  mode: "sketch"
  control_images:
    - "inputs/control_sketches/sketch1.png"
  scale: 1.0  # Controls the influence of the sketch
```

You can run the generation with:

```bash
python -m scripts.animate --config configs/prompts/3_sparsectrl/3_3_sparsectrl_sketch_RealisticVision.yaml
```

Sources: README.md

### Advanced SparseCtrl Options

SparseCtrl offers additional configuration options for fine-grained control:

| Parameter | Description |
|-----------|-------------|
| `mode` | Control mode: "rgb" or "sketch" |
| `control_images` | List of paths to control images |
| `scale` | Overall strength of control (0.0-1.0) |
| `control_tensor_cpu` | Whether to keep control tensors on CPU (boolean) |
| `base_width` | Base width for resizing control images |
| `base_height` | Base height for resizing control images |

For image-to-video conversion with high fidelity to the input image:

```yaml
sparsectrl:
  mode: "rgb"
  control_images:
    - "inputs/control_images/reference.png"
  scale: 1.0
  cross_frame_attention: true  # Enhances temporal consistency
```

Sources: README.md

## Domain Adapter for Style Control

AnimateDiff v3 introduces Domain Adapter LoRA for more flexible control over the animation style. This component helps alleviate negative effects from training data and improves the quality of animations.

### Using Domain Adapter

To use the Domain Adapter:

```yaml
domain_adapter:
  path: "./models/v3_sd15_adapter.ckpt"
  scale: 1.0  # Controls the strength of the adapter effect
```

The Domain Adapter can be combined with MotionLoRA and SparseCtrl for comprehensive control over your animations:

```yaml
motion_module:
  path: "./models/v3_sd15_mm.ckpt"

domain_adapter:
  path: "./models/v3_sd15_adapter.ckpt"
  scale: 0.8

motion_lora:
  path: "./models/v2_lora_ZoomOut.ckpt"
  scale: 0.6

sparsectrl:
  mode: "rgb"
  control_images:
    - "inputs/control_images/reference.png"
  scale: 0.9
```

Sources: README.md

## Advanced Configuration Options

AnimateDiff provides numerous configuration options for fine-tuning your animation generation.

### Animation Parameters

| Parameter | Description | Common Values |
|-----------|-------------|---------------|
| `seed` | Random seed for generation | Any integer (e.g., 42) |
| `steps` | Number of denoising steps | 25-50 |
| `guidance_scale` | Controls how closely to follow the text prompt | 7.0-15.0 |
| `width` | Width of the generated animation | 512, 768 |
| `height` | Height of the generated animation | 512, 768 |
| `num_frames` | Number of frames to generate | 16-24 |
| `sample_method` | Diffusion sampling method | "ddim", "euler_a", "euler" |

Example of a complete configuration with advanced parameters:

```yaml
model:
  path: "models/DreamBooth/custom_model.safetensors"

motion_module:
  path: "models/v3_sd15_mm.ckpt"

motion_lora:
  path: "models/v2_lora_ZoomIn.ckpt"
  scale: 0.8

inference:
  seed: 42
  steps: 30
  guidance_scale: 8.5
  width: 512
  height: 512
  num_frames: 16
  sample_method: "euler_a"

prompt: "A beautiful sunset over a calm ocean, highly detailed"
n_prompt: "blurry, bad quality, low resolution"
```

Sources: README.md

### Batch Processing

To generate multiple animations in a single run, you can use batch processing:

```yaml
prompts:
  - "A beautiful sunset over a calm ocean, highly detailed"
  - "A snowy mountain landscape with pine trees, 4k"
  - "A futuristic cityscape with flying cars, cinematic lighting"

inference:
  batch_size: 3  # Generate all prompts in one batch
  steps: 30
  guidance_scale: 8.5
```

Sources: README.md

## Compatibility with SDXL

AnimateDiff provides beta support for Stable Diffusion XL models through the `sdxl-beta` branch. SDXL support allows for higher-resolution animations (1024×1024) with improved quality.

To use SDXL models:

1. Switch to the SDXL branch: `git checkout sdxl-beta`
2. Use the SDXL motion module: `mm_sdxl_v10_beta.ckpt`
3. Configure your YAML file for SDXL compatibility

Example SDXL configuration:

```yaml
model:
  path: "path/to/sdxl_model.safetensors"

motion_module:
  path: "models/mm_sdxl_v10_beta.ckpt"

inference:
  width: 1024
  height: 1024
  steps: 30
  guidance_scale: 7.5
```

Sources: README.md

## Performance Optimization

For better performance when generating animations, consider these optimizations:

1. **GPU Memory Usage**: Adjust the `width`, `height`, and `num_frames` parameters to fit your GPU memory
2. **Computation Speed**: Reduce `steps` to speed up generation (at the cost of some quality)
3. **Quality vs. Speed**: Use "euler_a" sampler for a good balance between quality and speed
4. **Batch Processing**: Generate multiple animations in parallel with `batch_size` if you have sufficient GPU memory

Sources: README.md

## Combining Advanced Features

AnimateDiff's advanced features can be combined for greater creative control. Here's a diagram showing how these components interact:

```mermaid
flowchart TD
    subgraph "User Input"
        CYF["Config YAML File"]
        TXT["Text Prompt"]
        CTI["Control Images/Sketches"]
    end
    
    subgraph "Advanced Features"
        subgraph "Motion Control"
            MM["Motion Module"]
            ML["MotionLoRA"]
        end
        
        subgraph "Style Control"
            DA["Domain Adapter"]
            LR["LoRA Adapters"]
            DB["DreamBooth Model"]
        end
        
        subgraph "Spatial Control"
            SC["SparseCtrl"]
        end
    end
    
    subgraph "Animation Pipeline"
        AP["Animation Pipeline"]
        DN["Diffusion Process"]
        VD["VAE Decoder"]
        FV["Final Video"]
    end
    
    CYF --> MM
    CYF --> ML
    CYF --> DA
    CYF --> LR
    CYF --> DB
    CYF --> SC
    
    TXT --> AP
    CTI --> SC
    
    MM --> AP
    ML --> MM
    DA --> AP
    LR --> AP
    DB --> AP
    SC --> AP
    
    AP --> DN
    DN --> VD
    VD --> FV
```

Sources: README.md

By combining these advanced features, you can create highly customized animations that match your creative vision. Experiment with different combinations of models, MotionLoRA adapters, and control inputs to discover unique results.

---

# Page: Using MotionLoRA

# Using MotionLoRA

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [__assets__/demos/scribble/scribble_2_readme.png](__assets__/demos/scribble/scribble_2_readme.png)
- [__assets__/docs/animatediff.md](__assets__/docs/animatediff.md)
- [__assets__/docs/gallery.md](__assets__/docs/gallery.md)
- [__assets__/figs/adapter_explain.png](__assets__/figs/adapter_explain.png)
- [animatediff/utils/convert_lora_safetensor_to_diffusers.py](animatediff/utils/convert_lora_safetensor_to_diffusers.py)
- [animatediff/utils/util.py](animatediff/utils/util.py)
- [scripts/animate.py](scripts/animate.py)

</details>



MotionLoRA is a key component of AnimateDiff that allows for fine-grained control over motion patterns in generated animations. This guide explains how to effectively use MotionLoRA adapters to create specific camera movements like zooming, panning, tilting, and rolling without changing the underlying motion module or requiring additional training.

For information about custom model integration with AnimateDiff, see [Custom Models Integration](#5.2).

## What is MotionLoRA?

MotionLoRA adapters are lightweight parameter-efficient fine-tuning components that modify the behavior of the motion module to achieve specific camera motion effects. These adapters are based on Low-Rank Adaptation (LoRA) technique, which is commonly used in fine-tuning large models with minimal parameter changes.

In the AnimateDiff training pipeline, MotionLoRA represents the optional third stage "Adapt to New Patterns" after the domain adapter and motion module training stages:

```mermaid
flowchart LR
    subgraph "AnimateDiff Training Pipeline"
        Stage1["1. Alleviate Negative Effects<br/>(Domain Adapter)"]
        Stage2["2. Learn Motion Priors<br/>(Motion Module)"]
        Stage3["3. Adapt to New Patterns<br/>(MotionLoRA)"]
    end
    
    Stage1 --> Stage2 --> Stage3
```

Sources: [README.md:106-119]()

## Available MotionLoRA Types

AnimateDiff provides eight basic camera movement MotionLoRAs:

| Motion Type | Checkpoint Name | Description |
|-------------|-----------------|-------------|
| Zoom In | v2_lora_ZoomIn.ckpt | Camera moves closer to subject |
| Zoom Out | v2_lora_ZoomOut.ckpt | Camera moves away from subject |
| Pan Left | v2_lora_PanLeft.ckpt | Camera moves horizontally to the left |
| Pan Right | v2_lora_PanRight.ckpt | Camera moves horizontally to the right |
| Tilt Up | v2_lora_TiltUp.ckpt | Camera rotates upward |
| Tilt Down | v2_lora_TiltDown.ckpt | Camera rotates downward |
| Rolling Clockwise | v2_lora_RollingClockwise.ckpt | Camera rotates clockwise |
| Rolling Anticlockwise | v2_lora_RollingAnticlockwise.ckpt | Camera rotates counterclockwise |

Each MotionLoRA checkpoint is about 74 MB in size, significantly smaller than the full motion module (1.7 GB).

Sources: [README.md:230-247](), [animatediff/utils/util.py:30-38]()

## How MotionLoRA Works

MotionLoRA integrates with the AnimateDiff pipeline by applying specific motion adaptations to the base motion module:

```mermaid
flowchart TD
    subgraph "Animation Pipeline"
        direction LR
        UNet["UNet3DConditionModel"]
        MotionModule["Motion Module"]
        MotionLoRA["MotionLoRA Adapter"]
    end
    
    UNet --> MotionModule
    MotionLoRA -- "Modifies motion patterns" --> MotionModule
    
    subgraph "Motion Control Elements"
        direction TB
        ZoomIn["Zoom In"]
        ZoomOut["Zoom Out"]
        PanLeft["Pan Left"]
        PanRight["Pan Right"]
        TiltUp["Tilt Up"]
        TiltDown["Tilt Down"]
        RollingCW["Rolling Clockwise"]
        RollingACW["Rolling Anticlockwise"]
    end
    
    Motion Control Elements --> MotionLoRA
```

When a MotionLoRA adapter is loaded, it modifies the weights of the motion module by applying low-rank updates to the temporal layers, effectively changing how the model generates motion while preserving the spatial quality of the images.

Sources: [animatediff/utils/convert_lora_safetensor_to_diffusers.py:27-47]()

## Using MotionLoRA in Your Animations

### Command Line Usage

To use MotionLoRA via the command line interface, you need to:

1. Create a configuration file specifying the MotionLoRA adapter(s) you want to use
2. Run the animation script with this configuration

Here's a basic example of how to run an animation with MotionLoRA:

```bash
python -m scripts.animate --config configs/prompts/2_motionlora/2_motionlora_RealisticVision.yaml
```

The generated samples will be available in the `samples/` folder.

Sources: [README.md:82-84](), [scripts/animate.py:172-183]()

### Configuration File Structure

The configuration file for MotionLoRA specifies which MotionLoRA adapter to use and its strength (alpha). Here's an example structure of a MotionLoRA configuration file:

```yaml
# Base model and prompt configuration
- model: "realisticVisionV60B1_v51VAE.safetensors"
  motion_module: "v2_mm_sd_v15_v2.ckpt"
  motion_module_lora_configs:
    - path: "v2_lora_ZoomIn.ckpt"
      alpha: 1.0  # Strength of the MotionLoRA effect
  prompt: "a woman is walking in the forest, realistic, masterpiece"
  n_prompt: "bad quality, low resolution"
  steps: 25
  guidance_scale: 7.5
  width: 512
  height: 512
  L: 16  # Number of frames
```

Sources: [README.md:82-84](), [scripts/animate.py:172-183]()

### Using Multiple MotionLoRAs

You can combine multiple MotionLoRA adapters by listing them in the configuration file. This allows for more complex camera movements:

```yaml
motion_module_lora_configs:
  - path: "v2_lora_ZoomIn.ckpt"
    alpha: 0.6
  - path: "v2_lora_PanLeft.ckpt"
    alpha: 0.4
```

The alpha value controls the strength of each MotionLoRA effect, allowing you to blend different motion patterns.

Sources: [scripts/animate.py:172-183]()

### Web UI (Gradio App) Usage

AnimateDiff also provides a Gradio web interface that makes it easier to use MotionLoRA adapters:

1. Start the Gradio app:
   ```bash
   python -u app.py
   ```

2. In the web UI:
   - Select your base model
   - Enter your prompt and other generation parameters
   - In the MotionLoRA section, select the desired MotionLoRA adapters
   - Adjust the strength for each adapter using the slider
   - Click "Generate" to create your animation

The web interface runs locally at `localhost:7860` by default.

Sources: [README.md:93-99]()

## The MotionLoRA Loading Process

When you use MotionLoRA in your configuration, the following process takes place:

```mermaid
sequenceDiagram
    participant User
    participant Script as scripts/animate.py
    participant Pipeline as Animation Pipeline
    participant Utils as animatediff/utils/util.py
    participant Loader as animatediff/utils/convert_lora_safetensor_to_diffusers.py
    
    User->>Script: Run with config file
    Script->>Utils: load_weights(motion_module_lora_configs)
    Utils->>Utils: For each MotionLoRA config
    Utils->>Utils: auto_download(path)
    Utils->>Utils: Load checkpoint
    Utils->>Loader: load_diffusers_lora(pipeline, state_dict, alpha)
    Loader->>Loader: Apply LoRA weights to model
    Loader-->>Utils: Return updated pipeline
    Utils-->>Script: Return updated pipeline
    Script->>Pipeline: Run generation
    Pipeline-->>User: Return generated animation
```

Sources: [scripts/animate.py:172-183](), [animatediff/utils/util.py:172-183](), [animatediff/utils/convert_lora_safetensor_to_diffusers.py:27-47]()

## Technical Details of LoRA Application

When a MotionLoRA adapter is applied, it modifies the base model's weights according to the LoRA formula:

```
W = W₀ + α × (BA)
```

Where:
- W₀ is the original weight matrix
- B and A are low-rank matrices that form the LoRA adaptation
- α is the scaling factor that controls the strength of the adaptation

The actual code implementation finds the corresponding layers in the UNet model and applies the LoRA weights:

```python
# For each key in state_dict
weight_down = state_dict[key]
weight_up = state_dict[up_key]
curr_layer.weight.data += alpha * torch.mm(weight_up, weight_down).to(curr_layer.weight.data.device)
```

This allows for efficient modification of the motion behavior without changing the entire model.

Sources: [animatediff/utils/convert_lora_safetensor_to_diffusers.py:27-47]()

## Tips for Effective MotionLoRA Usage

1. **Adjust the alpha value** to control the intensity of the motion effect. Lower values (0.3-0.5) give subtle motion, while higher values (0.8-1.0) create more pronounced camera movements.

2. **Combine multiple MotionLoRAs** with different alpha values to create complex camera movements (e.g., zooming while panning).

3. **Match the motion to your content** - certain motions work better with specific types of content:
   - Zoom effects often work well for portraits or centrally focused images
   - Panning works well for landscapes or scenes with horizontal elements
   - Rolling can create dynamic or disorienting effects for experimental animations

4. **Be mindful of frame count** - some motion effects become more pronounced with longer animations. For instance, zooming effects may look better with more frames to allow for a smoother transition.

## Troubleshooting

If you encounter issues when using MotionLoRA:

1. **Models not found**: The system will automatically try to download models from the Hugging Face repository. If this fails, manually download the MotionLoRA files from the [official repository](https://huggingface.co/guoyww/animatediff).

2. **Unwanted motion artifacts**: Try reducing the alpha value to make the motion effect more subtle.

3. **Conflicting motion patterns**: When combining multiple MotionLoRAs, ensure they create complementary rather than conflicting motions.

4. **Motion not visible**: Increase the alpha value or check if the selected MotionLoRA is compatible with your prompt and base model.

Sources: [animatediff/utils/util.py:76-88]()

## Examples of Motion Patterns

Below are examples of different motion patterns produced by various MotionLoRA configurations:

| Motion Type | Description | Visual Effect |
|-------------|-------------|---------------|
| Zoom In | Camera moves closer to the subject | Scene progressively enlarges, creating a sense of approaching or focusing |
| Zoom Out | Camera moves away from the subject | Scene gradually shrinks, creating a sense of pulling back or revealing |
| Pan Left | Camera moves horizontally to the left | Scene appears to move rightward across the frame |
| Pan Right | Camera moves horizontally to the right | Scene appears to move leftward across the frame |
| Tilt Up | Camera rotates upward | View shifts upward as if looking progressively higher |
| Tilt Down | Camera rotates downward | View shifts downward as if looking progressively lower |
| Rolling Clockwise | Camera rotates clockwise | Scene rotates counterclockwise around the center |
| Rolling Anticlockwise | Camera rotates counterclockwise | Scene rotates clockwise around the center |

For visual examples, refer to the AnimateDiff gallery.

Sources: [README.md:252-285]()

## Conclusion

MotionLoRA adapters provide a flexible and efficient way to add specific camera movements to your animations in AnimateDiff. By understanding how to configure and combine these adapters, you can create complex and dynamic animations with minimal computational overhead. Experiment with different motion patterns and alpha values to find the perfect motion for your creative vision.

---

# Page: Custom Models Integration

# Custom Models Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [__assets__/demos/scribble/scribble_2_readme.png](__assets__/demos/scribble/scribble_2_readme.png)
- [__assets__/docs/animatediff.md](__assets__/docs/animatediff.md)
- [__assets__/docs/gallery.md](__assets__/docs/gallery.md)
- [__assets__/figs/adapter_explain.png](__assets__/figs/adapter_explain.png)
- [animatediff/utils/convert_lora_safetensor_to_diffusers.py](animatediff/utils/convert_lora_safetensor_to_diffusers.py)
- [animatediff/utils/util.py](animatediff/utils/util.py)
- [models/DreamBooth_LoRA/Put personalized T2I checkpoints here.txt](models/DreamBooth_LoRA/Put personalized T2I checkpoints here.txt)
- [models/Motion_Module/Put motion module checkpoints here.txt](models/Motion_Module/Put motion module checkpoints here.txt)
- [scripts/animate.py](scripts/animate.py)

</details>



This page explains how to integrate personalized text-to-image models (DreamBooth models and LoRA adapters) with AnimateDiff to generate customized animations with specific styles or concepts. For information about using motion control through MotionLoRA, see [Using MotionLoRA](#5.1).

## Overview of Model Integration

AnimateDiff allows you to incorporate various types of custom models to achieve personalized animation results. The system is designed to be modular, enabling you to plug in different components without requiring additional training.

```mermaid
flowchart TD
    A["Base SD Model"] --> |"Add motion capability"| B["AnimateDiff Pipeline"]
    C["DreamBooth Model"] -->|"Replace base weights"| B
    D["LoRA Adapter"] -->|"Fine-tune style"| B
    E["Motion Module"] -->|"Enable temporal coherence"| B
    F["Motion LoRA"] -->|"Control motion patterns"| B
    G["Domain Adapter"] -->|"Adjust for domain gap"| B
    B --> H["Animation Output"]
```

Sources: [README.md:1-64]()(https://github.com/guoyww/AnimateDiff/blob/main/README.md), [animatediff/utils/util.py:91-184]()

## Supported Model Types

AnimateDiff supports the following types of custom models:

| Model Type | Purpose | File Format | Location |
|------------|---------|-------------|----------|
| DreamBooth Model | Replaces base SD model with personalized concept/style | `.safetensors`, `.ckpt` | `models/DreamBooth_LoRA/` |
| LoRA Adapter | Fine-tunes the style without replacing the base model | `.safetensors` | `models/DreamBooth_LoRA/` |
| Motion Module | Adds temporal coherence to generate animations | `.ckpt` | `models/Motion_Module/` |
| Motion LoRA | Controls specific motion patterns (zoom, pan, etc.) | `.ckpt` | Auto-downloaded |
| Domain Adapter | Addresses domain gap between training and inference | `.ckpt` | Auto-downloaded |

Sources: [animatediff/utils/util.py:18-42](), [models/DreamBooth_LoRA/Put personalized T2I checkpoints here.txt](), [models/Motion_Module/Put motion module checkpoints here.txt]()

## Model Integration Workflow

The following diagram illustrates how custom models are integrated into the AnimateDiff pipeline:

```mermaid
sequenceDiagram
    participant Config as Configuration File
    participant Script as scripts/animate.py
    participant Loader as load_weights Function
    participant Pipeline as Animation Pipeline
    
    Config->>Script: Define model paths and parameters
    Script->>Pipeline: Initialize pipeline components
    Script->>Loader: Request model integration
    Loader->>Loader: Check if models exist locally
    Loader->>Loader: Auto-download if needed
    
    Note over Loader: Process models in order:
    
    Loader->>Pipeline: 1. Load motion module
    Loader->>Pipeline: 2. Load DreamBooth model
    Loader->>Pipeline: 3. Apply LoRA adapter
    Loader->>Pipeline: 4. Apply domain adapter
    Loader->>Pipeline: 5. Apply motion LoRA
    
    Pipeline->>Script: Return integrated pipeline
    Script->>Script: Run inference with integrated models
```

Sources: [scripts/animate.py:127-139](), [animatediff/utils/util.py:91-184]()

## Configuration File Structure

Custom models are specified in YAML configuration files. The relevant section of a configuration file for model integration looks like this:

```yaml
# Example model configuration section
- motion_module: "models/Motion_Module/mm_sd_v15_v2.ckpt"  # Motion module path
  dreambooth_path: "models/DreamBooth_LoRA/realisticVisionV60B1_v51VAE.safetensors"  # DreamBooth model path
  lora_model_path: "models/DreamBooth_LoRA/lora_example.safetensors"  # LoRA model path
  lora_alpha: 0.8  # LoRA influence scale
  adapter_lora_path: "v3_sd15_adapter.ckpt"  # Domain adapter path (auto-downloaded)
  adapter_lora_scale: 1.0  # Domain adapter influence scale
  motion_module_lora_configs:  # Motion LoRA configurations
    - path: "v2_lora_ZoomIn.ckpt"  # Motion LoRA path (auto-downloaded)
      alpha: 1.0  # Motion LoRA influence scale
```

Sources: [scripts/animate.py:48-53](), [scripts/animate.py:127-139]()

## Integration Process Details

The following diagram shows how different model components are loaded and integrated into the UNet architecture:

```mermaid
flowchart TD
    subgraph "UNet3DConditionModel Integration"
        UNet["UNet3DConditionModel"]
        MM["Motion Module"]
        DB["DreamBooth Weights"]
        LA["LoRA Adapter"]
        DomA["Domain Adapter LoRA"]
        MLA["Motion LoRA"]
        
        UNet --> |"1. Load motion module into"| UNetMM["UNet with Motion"]
        UNetMM --> |"2. Replace weights with"| UNetDB["UNet with DreamBooth style"]
        UNetDB --> |"3. Apply style adapter"| UNetLA["UNet with LoRA style"]
        UNetLA --> |"4. Apply domain adapter"| UNetDA["UNet with domain adaptation"]
        UNetDA --> |"5. Apply motion control"| UNetFinal["Final integrated UNet"]
    end
    
    subgraph "Weight Loading Functions"
        LoadMM["Load Motion Module\nFilter motion_modules"]
        LoadDB["Load DreamBooth\nConvert weights"]
        LoadLA["Load LoRA\nconvert_lora()"]
        LoadDA["Load Domain Adapter\nload_diffusers_lora()"]
        LoadML["Load Motion LoRA\nload_diffusers_lora()"]
    end
    
    MM --> LoadMM
    LoadMM --> UNetMM
    DB --> LoadDB
    LoadDB --> UNetDB
    LA --> LoadLA
    LoadLA --> UNetLA
    DomA --> LoadDA
    LoadDA --> UNetDA
    MLA --> LoadML
    LoadML --> UNetFinal
```

Sources: [animatediff/utils/util.py:91-184](), [animatediff/utils/convert_lora_safetensor_to_diffusers.py:27-47](), [animatediff/utils/convert_lora_safetensor_to_diffusers.py:50-112]()

### Loading DreamBooth Models

DreamBooth models replace the base weights of the UNet, VAE, and text encoder components. When a DreamBooth model is specified in the configuration, AnimateDiff:

1. Loads the model checkpoint (`.safetensors` or `.ckpt`)
2. Converts the weights for each component (UNet, VAE, text encoder)
3. Applies them to the respective components in the AnimateDiff pipeline

```mermaid
flowchart TD
    DB["DreamBooth Model\n(.safetensors/.ckpt)"]
    DB --> Convert["Convert Weights"]
    Convert --> UNet["UNet Weights"]
    Convert --> VAE["VAE Weights"]
    Convert --> TE["Text Encoder Weights"]
    
    UNet --> Pipeline["Animation Pipeline"]
    VAE --> Pipeline
    TE --> Pipeline
```

Sources: [animatediff/utils/util.py:124-144]()

### Applying LoRA Adapters

LoRA (Low-Rank Adaptation) adapters modify the base model's behavior without replacing it entirely. AnimateDiff supports LoRA adapters in `.safetensors` format:

1. The LoRA weights are loaded from the `.safetensors` file
2. The `convert_lora` function applies these weights to the pipeline's UNet
3. The `lora_alpha` parameter controls the influence of the LoRA adapter

Sources: [animatediff/utils/util.py:147-158](), [animatediff/utils/convert_lora_safetensor_to_diffusers.py:50-112]()

### Applying Domain Adapter and Motion LoRA

Both domain adapters and motion LoRA models are applied using the `load_diffusers_lora` function. The integration process is similar to regular LoRA adapters, but with specific uses:

- Domain adapters help overcome domain gaps between training and inference
- Motion LoRA models provide control over specific motion patterns (zoom, pan, etc.)

Each can have an associated scale parameter to control its influence on the final output.

Sources: [animatediff/utils/util.py:161-183](), [animatediff/utils/convert_lora_safetensor_to_diffusers.py:27-47]()

## Using Custom Models

### Step 1: Obtain Compatible Models

Place your custom models in the appropriate directories:

- DreamBooth and LoRA models: `models/DreamBooth_LoRA/`
- Motion modules: `models/Motion_Module/`

AnimateDiff supports models from sources like Civitai. Several community models are mentioned in the documentation, including:

- ToonYou
- Realistic Vision V2.0
- MajicMIX Realistic
- FilmVelvia
- RCNZCartoon
- Lyriel

Sources: [README.md:30-52](), [__assets__/docs/gallery.md:1-94]()

### Step 2: Create Configuration

Create or modify a YAML configuration file to specify the models you want to use. Example configurations can be found in the `configs/prompts/` directory.

Example for basic custom model integration:

```yaml
- motion_module: "models/Motion_Module/mm_sd_v15_v2.ckpt"
  dreambooth_path: "models/DreamBooth_LoRA/realisticVisionV60B1_v51VAE.safetensors"
  prompt: "a photo of a beautiful mountain landscape"
  n_prompt: "bad quality, blurry"
  steps: 25
  guidance_scale: 7.5
  seed: 42
  W: 512
  H: 512
  L: 16
```

Example combining DreamBooth with LoRA and motion control:

```yaml
- motion_module: "models/Motion_Module/mm_sd_v15_v2.ckpt"
  dreambooth_path: "models/DreamBooth_LoRA/realisticVisionV60B1_v51VAE.safetensors"
  lora_model_path: "models/DreamBooth_LoRA/leosamsFilmgirlUltra_velvia20Lora.safetensors"
  lora_alpha: 0.7
  motion_module_lora_configs:
    - path: "v2_lora_ZoomIn.ckpt"
      alpha: 0.8
  prompt: "a photo of a beautiful mountain landscape"
  n_prompt: "bad quality, blurry"
  steps: 25
  guidance_scale: 7.5
  seed: 42
  W: 512
  H: 512
  L: 16
```

Sources: [scripts/animate.py:40-53](), [scripts/animate.py:127-139]()

### Step 3: Run AnimateDiff

Run AnimateDiff with your configuration file:

```bash
python -m scripts.animate --config path/to/your/config.yaml
```

The system will:
1. Load all specified models (downloading them if needed)
2. Integrate them according to the configuration
3. Generate animations with the combined models' capabilities

Sources: [README.md:67-79](), [scripts/animate.py:31-197]()

## Troubleshooting

### Common Issues

| Issue | Possible Cause | Solution |
|-------|---------------|----------|
| Missing model error | Model file not found | Ensure the model path is correct or let AnimateDiff auto-download supported models |
| CUDA out of memory | Models too large for GPU memory | Reduce image dimensions (W, H) or video length (L) |
| Style not applied | LoRA alpha too low | Increase the `lora_alpha` value in the configuration |
| Motion not present | Motion module not loaded properly | Verify the motion module path |
| Unexpected style | Conflicting models | Try using models one at a time to identify conflicts |

### Notes on Auto-downloading

AnimateDiff can automatically download certain models:
- Official motion modules
- Motion LoRA models
- Domain adapter models

For DreamBooth and custom LoRA models, you need to manually download and place them in the appropriate directories.

Sources: [animatediff/utils/util.py:76-89](), [README.md:67-79]()

## Advanced: Understanding Weight Application

When applying LoRA weights or adapter weights, AnimateDiff uses the formula:

```
W = W₀ + α * (W_up * W_down)
```

Where:
- W₀ is the original weight
- W_up and W_down are the LoRA weights
- α is the scale factor (lora_alpha)

This allows for fine-tuned control over how much influence each adapter has on the final model behavior.

Sources: [animatediff/utils/convert_lora_safetensor_to_diffusers.py:27-47]()

---

# Page: Training AnimateDiff

# Training AnimateDiff

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [__assets__/demos/scribble/scribble_2_readme.png](__assets__/demos/scribble/scribble_2_readme.png)
- [__assets__/docs/animatediff.md](__assets__/docs/animatediff.md)
- [__assets__/docs/gallery.md](__assets__/docs/gallery.md)
- [__assets__/figs/adapter_explain.png](__assets__/figs/adapter_explain.png)

</details>



This document provides instructions for training your own AnimateDiff models. AnimateDiff is designed as a plug-and-play module that turns text-to-image diffusion models into animation generators without specific tuning. If you're looking for information on how to use pre-trained AnimateDiff models for inference, see [Using AnimateDiff](#4).

## Training Pipeline Overview

Training AnimateDiff involves three main stages as illustrated in the diagram below:

```mermaid
flowchart TB
    subgraph "1. Alleviate Negative Effects"
        DomainAdapter["Domain Adapter Training"]
    end
    
    subgraph "2. Learn Motion Priors"
        MotionModule["Motion Module Training"]
    end
    
    subgraph "3. Adapt to New Patterns (Optional)"
        MotionLoRA["MotionLoRA Training"]
    end
    
    DomainAdapter --> MotionModule
    MotionModule --> MotionLoRA
    
    class DomainAdapter,MotionModule,MotionLoRA secondaryNode
```

1. **Alleviate Negative Effects**: Training domain adapters to fit defective visual artifacts (e.g., watermarks) in the training dataset, which helps with disentangled learning of motion and spatial appearance.

2. **Learn Motion Priors**: Training motion modules to learn real-world motion patterns from videos.

3. **Adapt to New Patterns (Optional)**: Training MotionLoRA to efficiently adapt motion modules for specific motion patterns (camera zooming, rolling, etc.).

Sources: `README.md:106-119`

## Dataset Preparation

AnimateDiff is trained on the WebVid10M dataset, which contains 10 million video clips and their corresponding metadata.

### Dataset Setup

Before training, you need to:

1. Download the video files and the `.csv` annotations of WebVid10M to your local machine
2. Place all video files in a single folder (this is the default setup expected by the dataset loader)
3. Ensure the CSV annotation file is accessible

```mermaid
flowchart LR
    WebVid["WebVid10M"] --> Videos["Video Files\n(Single Folder)"]
    WebVid --> CSV["CSV Annotations"]
    Videos --> DataLoader["animatediff/data/dataset.py"]
    CSV --> DataLoader
    DataLoader --> TrainingPipeline["Training Pipeline"]
```

Sources: `__assets__/docs/animatediff.md:3-6`

### Configuration

After preparing the dataset, update the data paths in the configuration YAML files located in the `configs/training/` folder:

```yaml
train_data:
  csv_path: [Replace with .csv Annotation File Path]
  video_folder: [Replace with Video Folder Path]
  sample_size: 256
```

Other training parameters such as learning rate, epochs, and validation settings are also included in these configuration files.

Sources: `__assets__/docs/animatediff.md:8-14`

## Training Process

### Training System Architecture

The following diagram illustrates the overall training system architecture:

```mermaid
flowchart TB
    subgraph Data
        WebVid["WebVid10M Dataset"]
        WebVid --> DataLoader["WebVid10M DataLoader"]
    end
    
    subgraph Models
        DataLoader --> Process["Convert to Latents\nAdd Noise"]
        Process --> Forward["Forward Pass"]
        Forward --> Loss["Calculate Loss"]
        Loss --> Backward["Backward Pass"]
        Backward --> Update["Optimizer Step"]
        
        InitModels["Load Models"]
        InitModels --> Freeze["Freeze VAE\nFreeze Text Encoder"]
        InitModels --> UNetSetup["UNet"]
        UNetSetup --> Trainable["Set Trainable Modules"]
        Trainable --> OptimizerInit["Initialize Optimizer"]
        OptimizerInit --> Forward
    end
    
    subgraph Periodic
        Update --> Check["Check Current Step"]
        Check --> Validation["Run Validation"]
        Check --> Save["Save Checkpoint"]
        Check --> Continue["Continue Training"]
        Continue --> DataLoader
    end
    
    TrainScript["train.py"] --> DataLoader
    TrainScript --> InitModels
    ConfigFile["Configuration YAML"] --> TrainScript
```

In this architecture:
- The WebVid10M dataset is loaded and processed
- Models are initialized, with the VAE and Text Encoder frozen
- Only specific modules in the UNet are set as trainable
- Training proceeds with forward pass, loss calculation, backward pass, and optimization
- Checkpoints are saved periodically and validation is performed

Sources: `README.md:141-143`

### Training Commands

#### Stage 1: Fine-tuning the UNet's Image Layers

To train the domain adapter (alleviate negative effects from dataset):

```bash
torchrun --nnodes=1 --nproc_per_node=1 train.py --config configs/training/v1/image_finetune.yaml
```

#### Stage 2: Training Motion Modules

To train the motion modules (learn temporal patterns):

```bash
torchrun --nnodes=1 --nproc_per_node=1 train.py --config configs/training/v1/training.yaml
```

Sources: `__assets__/docs/animatediff.md:19-26`

### Motion Module Architecture

The motion module is integrated into different resolution levels of the UNet model:

```mermaid
flowchart TB
    subgraph "UNet3DConditionModel"
        Down["Down Blocks"] --> Mid["Mid Block"] --> Up["Up Blocks"]
        
        Down --> DownMM["Motion Modules"]
        Mid --> MidMM["Motion Module"]
        Up --> UpMM["Motion Modules"]
        
        DownMM --> TempTrans1["Temporal Transformer"]
        MidMM --> TempTrans2["Temporal Transformer"]
        UpMM --> TempTrans3["Temporal Transformer"]
        
        TempTrans1 --> TempAtt1["Temporal Attention"]
        TempTrans2 --> TempAtt2["Temporal Attention"]
        TempTrans3 --> TempAtt3["Temporal Attention"]
    end
```

During training, these motion modules learn to capture temporal relationships across video frames, enabling the generation of coherent animations.

Sources: `README.md:106-119`

## Model Versions and Training Requirements

Different versions of AnimateDiff have different training requirements and capabilities:

### AnimateDiff v1 (2023.07)

The initial release with basic motion modules.
- Models: `mm_sd_v14.ckpt`, `mm_sd_v15.ckpt`

### AnimateDiff v2 (2023.09)

Trained with larger resolution and batch size, significantly improving motion quality and diversity.
- Main model: `mm_sd_v15_v2.ckpt`
- Also includes MotionLoRA for eight basic camera movements (e.g., zoom in/out, pan left/right)

### AnimateDiff v3 (2023.12)

Uses Domain Adapter LoRA for image model fine-tuning and implements SparseCtrl encoders.
- Domain adapter: `v3_sd15_adapter.ckpt`
- Motion module: `v3_sd15_mm.ckpt`
- SparseCtrl encoders: `v3_sd15_sparsectrl_scribble.ckpt`, `v3_sd15_sparsectrl_rgb.ckpt`

Sources: `README.md:141-213`

## Advanced Training: MotionLoRA

MotionLoRA adapters allow for controlling specific motion patterns such as camera movements. They are much smaller than full motion modules (only 77MB per model) and can be trained after the main motion module training.

The training process for MotionLoRA would involve:

1. Starting with a pre-trained motion module
2. Training LoRA adapters for specific motion patterns using video examples of those motions
3. The LoRA adapters can then be applied to the motion module at inference time to control the generated animation

Sources: `README.md:229-232`

## Technical Implementation Details

The training implementation involves several key components:

1. **Data Loading**: The `animatediff/data/dataset.py` file handles loading and preprocessing of the WebVid10M dataset.

2. **Model Architecture**: The UNet3DConditionModel incorporates motion modules that add temporal processing capabilities.

3. **Training Loop**: The training loop includes:
   - Loading and preprocessing video frames
   - Converting frames to latent space using the VAE
   - Adding noise according to the diffusion schedule
   - Forward pass through the UNet with motion modules
   - Computing loss and backpropagation
   - Updating model parameters
   - Periodic validation and checkpoint saving

4. **Configuration**: YAML files in the `configs/training/` directory control all aspects of training, including:
   - Dataset paths and preprocessing
   - Model architecture
   - Training hyperparameters (learning rate, batch size, etc.)
   - Validation frequency and checkpointing

Sources: `README.md:141-143`

## Training Tips and Best Practices

1. **Hardware Requirements**:
   - A GPU with at least 24GB VRAM is recommended
   - Training the full motion module may require multiple GPUs or gradient accumulation

2. **Dataset Considerations**:
   - Start with a subset of WebVid10M to test your setup
   - Ensure videos are preprocessed consistently (resolution, frame rate, etc.)

3. **Training Stability**:
   - Begin with a lower learning rate and gradually increase if training is stable
   - Monitor training loss carefully and adjust hyperparameters as needed
   - Save checkpoints frequently to avoid losing progress

4. **Validation**:
   - Set up periodic validation to generate test animations
   - Subjective evaluation is important as metrics may not fully capture animation quality

5. **Resource Management**:
   - The full WebVid10M dataset is large (~2TB), so ensure sufficient storage
   - Consider using gradient checkpointing if memory is limited

Sources: `README.md`, `__assets__/docs/animatediff.md`

## Conclusion

Training AnimateDiff involves preparing the WebVid10M dataset, configuring training parameters, and running the training script for the different components (domain adapters, motion modules, and optionally MotionLoRA). The process requires substantial computational resources but results in a model that can convert static text-to-image diffusion models into animation generators.

For further details on using the trained models, refer to [Using AnimateDiff](#4) and [Advanced Usage](#5) in the wiki.

---

# Page: Troubleshooting and FAQs

# Troubleshooting and FAQs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [__assets__/demos/scribble/scribble_2_readme.png](__assets__/demos/scribble/scribble_2_readme.png)
- [__assets__/docs/animatediff.md](__assets__/docs/animatediff.md)
- [__assets__/docs/gallery.md](__assets__/docs/gallery.md)
- [__assets__/figs/adapter_explain.png](__assets__/figs/adapter_explain.png)
- [__assets__/figs/gradio.jpg](__assets__/figs/gradio.jpg)
- [app.py](app.py)
- [requirements.txt](requirements.txt)

</details>



## Purpose and Scope

This document addresses common issues and questions that arise when using AnimateDiff. It provides solutions to installation problems, generation issues, and usage concerns to help users efficiently troubleshoot their setup. For information about system architecture and components, refer to [Core Components](#3) or [Animation Pipeline](#3.1).

## Common Installation Issues

### Dependency Installation Failures

```mermaid
flowchart TD
    A["Installation Begins"] --> B["pip install -r requirements.txt"]
    B --> C{"Error?"}
    C -->|"Yes (CUDA/GPU)"| D["GPU Compatibility Issue"]
    C -->|"Yes (Package Conflict)"| E["Package Version Conflict"]
    C -->|"No"| F["Installation Complete"]
    
    D --> G["Check CUDA version"]
    G --> H["Install compatible torch version"]
    
    E --> I["Install packages individually"]
    I --> J["Resolve conflicts manually"]
```

#### Problem: CUDA/GPU Compatibility Issues

**Symptoms:**
- Error messages about CUDA versions
- `torch` installation fails with GPU-related errors

**Solution:**
1. Verify your CUDA version: 
   ```bash
   nvidia-smi
   ```
2. Install the PyTorch version that matches your CUDA version from the official website
3. Then install the remaining requirements:
   ```bash
   pip install -r requirements.txt
   ```

#### Problem: Package Version Conflicts

**Symptoms:**
- Dependency conflicts between packages 
- Error messages about incompatible versions

**Solution:**
1. Create a fresh virtual environment:
   ```bash
   conda create -n animatediff python=3.10
   conda activate animatediff
   ```
2. Install packages individually, starting with PyTorch:
   ```bash
   pip install torch==2.3.1 torchvision==0.18.1
   pip install diffusers==0.11.1 transformers==4.25.1
   pip install xformers==0.0.27
   ```
3. Continue with remaining packages

Sources: [requirements.txt:1-14]()

### Model Download Issues

#### Problem: Automatic Model Download Fails

**Symptoms:**
- Script hangs during model download
- Download timeout or network errors

**Solution:**
1. Manually download the required model files from HuggingFace:
   - Motion modules: https://huggingface.co/guoyww/animatediff
   - Community models: as specified in configs
2. Place them in the appropriate directories:
   - Motion modules: `models/Motion_Module/`
   - Base models: `models/DreamBooth_LoRA/`
3. Run your script again with the local models

## Generation and Inference Issues

### Memory Errors

#### Problem: CUDA Out of Memory

**Symptoms:**
- `RuntimeError: CUDA out of memory`
- Process terminates during generation

**Solution:**
1. Reduce generation parameters:
   - Decrease image dimensions (width/height)
   - Reduce video length (default is 16 frames)
   - Lower the number of inference steps
2. Enable memory-efficient attention:
   ```python
   # This is already enabled in the code if xformers is available
   ```
3. Free up VRAM by closing other GPU applications

```mermaid
flowchart LR
    A["Memory Error"] --> B["Reduce Parameters"]
    A --> C["Use Memory Optimization"]
    A --> D["Free VRAM"]
    
    B --> B1["Lower Resolution"]
    B --> B2["Fewer Frames"]
    B --> B3["Fewer Steps"]
    
    C --> C1["xformers Enabled"]
    
    D --> D1["Close Other Applications"]
    D --> D2["Monitor GPU Usage"]
```

Sources: [app.py:111-113]()

### Quality Issues

#### Problem: Poor Animation Quality

**Symptoms:**
- Flickering or inconsistent movement
- Poor temporal coherence
- Unintended artifacts

**Solution:**
1. Use the appropriate motion module for your base model:
   - For SD 1.5 models: Use v3_sd15_mm.ckpt
   - For SDXL models: Use mm_sdxl_v10_beta.ckpt
2. Adjust sampling parameters:
   - Increase sampling steps (25-50 recommended)
   - Try different schedulers (DDIM is often more stable)
3. Use a higher guidance scale (7-9) for more prompt adherence

#### Problem: Unnatural Movement

**Symptoms:**
- Movement doesn't match the intended animation style
- Camera motion issues (sudden jerks or unnatural panning)

**Solution:**
1. Use MotionLoRA adapters for specific movement types:
   - ZoomIn/ZoomOut for camera zoom effects
   - PanLeft/PanRight for horizontal camera movement
   - TiltUp/TiltDown for vertical camera movement
2. Adjust the LoRA alpha weight (0.6-0.8 recommended)
3. Use a consistent prompt that describes the motion

Sources: [app.py:262-275](), [README.md:81-84]()

## Model Compatibility Issues

```mermaid
flowchart TD
    A["Model Compatibility Issue"] --> B{"Model Type?"}
    B -->|"Base Model"| C["Check SD Version"]
    B -->|"Motion Module"| D["Check Version Compatibility"]
    B -->|"LoRA/DreamBooth"| E["Check Integration"]
    
    C --> C1["SD 1.5 → Use v3_sd15_mm.ckpt"]
    C --> C2["SDXL → Use mm_sdxl_v10_beta.ckpt"]
    
    D --> D1["v1 → Basic motion"]
    D --> D2["v2 → Improved motion + LoRA support"]
    D --> D3["v3 → Domain adapter + SparseCtrl"]
    
    E --> E1["Check model format (.ckpt/.safetensors)"]
    E --> E2["Verify base model compatibility"]
```

### Problem: Incompatible Motion Module

**Symptoms:**
- Error about shape mismatch
- Module fails to load

**Solution:**
1. Make sure you're using the correct motion module for your base model:
   - `v3_sd15_mm.ckpt` for Stable Diffusion 1.5 models
   - `mm_sdxl_v10_beta.ckpt` for SDXL models
2. Check the versions match:
   - If using v3 motion module, use the v3 config file
   - If using v2 motion module, use the v2 config file

### Problem: Community Model Integration Issues

**Symptoms:**
- Poor generation quality with custom models
- Model weight loading errors

**Solution:**
1. Ensure the community model is compatible with the AnimateDiff version
2. For DreamBooth models:
   - Place in `models/DreamBooth_LoRA/` folder
   - Select through the dropdown (Web UI) or config file (CLI)
3. For LoRA models:
   - Place in the same folder
   - Adjust LoRA alpha weight (0.6 recommended to start)

Sources: [app.py:100-106](), [README.md:65-79]()

## Specific Feature Troubleshooting

### SparseControlNet Issues

#### Problem: Control Images Not Working

**Symptoms:**
- Generated animations don't follow control images
- No visible effect from control inputs

**Solution:**
1. Make sure you're using the correct SparseCtrl encoder:
   - RGB images: use `v3_sd15_sparsectrl_rgb.ckpt`
   - Sketches: use `v3_sd15_sparsectrl_scribble.ckpt`
2. Format control images properly:
   - For multiple frames, combine images into a grid
   - Ensure images are properly sized
3. Use the correct config file that includes SparseCtrl settings

```mermaid
flowchart TD
    A["SparseCtrl Issue"] --> B{"Control Type?"}
    B -->|"RGB Image"| C["Use RGB Encoder"]
    B -->|"Sketch/Scribble"| D["Use Scribble Encoder"]
    
    C --> E["Check Image Format"]
    D --> E
    
    E --> F["Proper Configuration"]
    F --> G["Run Inference"]
    
    H["AnimationPipeline"] --> I["UNet3DConditionModel"]
    H --> J["SparseControlNet"]
    J --> K["Control Embedding"]
    J --> L["Residual Connections"]
    L --> I
```

Sources: [README.md:85-91](), [README.md:152-158]()

### MotionLoRA Troubleshooting

#### Problem: MotionLoRA Not Applying Expected Movement

**Symptoms:**
- No visible camera movement
- Movement pattern doesn't match selected LoRA

**Solution:**
1. Verify MotionLoRA file is correctly loaded
2. Adjust LoRA alpha weight:
   - Increase for stronger effect (0.8-1.0)
   - Decrease for subtler effect (0.2-0.4)
3. Use descriptive prompts that match the motion type
4. Combine multiple MotionLoRAs for complex movements

Sources: [app.py:150-166](), [README.md:229-285]()

## Gradio Web UI Troubleshooting

```mermaid
flowchart TD
    A["Gradio UI Issue"] --> B{"Issue Type?"}
    B -->|"UI Not Starting"| C["Port Conflict / Dependencies"]
    B -->|"Generation Error"| D["Pipeline Error"]
    B -->|"Display Issue"| E["Browser/UI Problem"]
    
    C --> C1["Check port availability"]
    C --> C2["Verify gradio installation"]
    
    D --> D1["Check console error logs"]
    D --> D2["Verify model paths"]
    
    E --> E1["Try different browser"]
    E --> E2["Clear cache/cookies"]
```

### Problem: Gradio UI Won't Start

**Symptoms:**
- Error when running `python -u app.py`
- Port conflict messages

**Solution:**
1. Check if port 7860 is already in use:
   ```bash
   netstat -tuln | grep 7860
   ```
2. If needed, specify a different port:
   ```python
   # Modify the last line of app.py
   demo.launch(share=True, server_port=7861)  # Use a different port
   ```
3. Verify Gradio is installed: `pip install gradio==3.36.1`

### Problem: Generation Button Does Nothing

**Symptoms:**
- Clicking generate doesn't start processing
- No errors shown but no generation happens

**Solution:**
1. Check browser console for JavaScript errors
2. Verify all required parameters are set
3. Look for errors in the terminal where the server is running
4. Restart the Gradio server

Sources: [app.py:221-344]()

## Performance Optimization

### Problem: Slow Generation Process

**Symptoms:**
- Excessively long generation times
- High CPU usage but low GPU utilization

**Solution:**
1. Enable xformers (should be automatic if installed)
2. Choose more efficient samplers:
   - Euler is faster than DDIM but may have quality tradeoffs
3. Reduce video length and resolution for faster iterations
4. Optimize number of inference steps (20-25 often sufficient)

### Problem: GPU Underutilization

**Symptoms:**
- Low GPU usage during generation
- CPU bottlenecks

**Solution:**
1. Set appropriate batch size (usually 1 for video generation)
2. Ensure you're using the GPU version of PyTorch
3. Verify CUDA toolkit is properly installed
4. Try different samplers (Euler, DDIM, PNDM)

Sources: [app.py:112-121]()

## General FAQs

### Q: What hardware is required to run AnimateDiff?

**A:** AnimateDiff requires:
- NVIDIA GPU with at least 8GB VRAM (12GB+ recommended for higher resolutions)
- CUDA-compatible system
- 16GB+ system RAM
- For optimal performance with high-resolution animations (1024×1024), 16GB+ VRAM is recommended

### Q: How do I use my own custom model with AnimateDiff?

**A:** To use a custom model:
1. Place the model file (.safetensors or .ckpt) in the `models/DreamBooth_LoRA/` directory
2. For command line:
   - Create or modify a config file in the `configs/prompts/` directory
   - Specify your model in the config
3. For Web UI:
   - Click the refresh button in the model selection section
   - Select your model from the dropdown menu

### Q: What's the difference between motion module versions?

**A:** AnimateDiff has several motion module versions:
- **v1**: The original motion module with basic animation capabilities
- **v2**: Improved module trained on larger resolution and batch size, supports MotionLoRA
- **v3**: Latest version with domain adapter LoRA and SparseCtrl support
- **SDXL Beta**: Special version compatible with SDXL models

Sources: [README.md:140-224]()

### Q: How can I control the animation style?

**A:** Several methods are available:
1. **Prompt engineering**: Use descriptive prompts that specify motion
2. **MotionLoRA**: Apply specific motion patterns (zoom, pan, tilt, roll)
3. **SparseCtrl**: Use reference images/sketches to guide animation
4. **Sampling parameters**: Adjust steps, scheduler, guidance scale

### Q: Can I create longer animations?

**A:** By default, AnimateDiff generates 16-frame animations, but:
1. You can adjust the `video_length` parameter (up to 24 frames in the UI)
2. For longer videos, you can generate multiple segments and stitch them
3. Increasing length requires more VRAM

Sources: [app.py:304]()

## Advanced Troubleshooting

### Debugging Animation Pipeline Issues

If you're experiencing persistent issues that aren't covered by common solutions:

1. Enable verbose logging to understand what's happening:
   ```python
   import logging
   logging.basicConfig(level=logging.DEBUG)
   ```

2. Inspect intermediate results during generation:
   - Check latent states after each denoising step
   - Visualize control inputs if using SparseCtrl

3. Try simpler test cases first:
   - Use the default model and motion module
   - Use sample prompts from the example configs

4. For developers, monitor the pipeline execution flow:

```mermaid
sequenceDiagram
    participant User
    participant Pipeline as AnimationPipeline
    participant UNet as UNet3DConditionModel
    participant MM as MotionModule
    participant Scheduler as DiffusionScheduler
    
    User->>Pipeline: Generate animation
    Pipeline->>Pipeline: Encode prompt
    Pipeline->>Pipeline: Create noise latents
    
    loop For each denoising step
        Pipeline->>UNet: Predict noise
        UNet->>MM: Process temporal information
        MM->>UNet: Return temporal features
        UNet->>Pipeline: Return noise prediction
        Pipeline->>Scheduler: Step scheduler
        Scheduler->>Pipeline: Updated latents
    end
    
    Pipeline->>Pipeline: Decode latents to pixels
    Pipeline->>User: Return animation
```

Sources: [app.py:168-218]()

### Checkpoint Compatibility Matrix

Here's a compatibility matrix to help troubleshoot model combination issues:

| Base Model Type | Compatible Motion Module | Config File | Notes |
|----------------|---------------------------|-------------|-------|
| SD 1.5 | v3_sd15_mm.ckpt | inference-v3.yaml | Latest version with all features |
| SD 1.5 | mm_sd_v15_v2.ckpt | inference-v2.yaml | Improved motion quality |
| SD 1.5 | mm_sd_v15.ckpt | inference-v1.yaml | Original version |
| SDXL | mm_sdxl_v10_beta.ckpt | Use sdxl branch | Beta support for SDXL |

Sources: [README.md:140-158](), [app.py:100-106]()

### Common Error Messages and Solutions

| Error Message | Possible Cause | Solution |
|---------------|----------------|----------|
| `RuntimeError: CUDA out of memory` | Insufficient VRAM | Reduce resolution, length, or steps |
| `ModuleNotFoundError: No module named...` | Missing dependency | Install the required package |
| `ValueError: Shapes don't match` | Model version mismatch | Use compatible model versions |
| `FileNotFoundError: [Errno 2]` | Missing model file | Download model or check path |
| `KeyError: 'motion_modules'` | Incompatible motion module | Use correct motion module version |
| `AttributeError: 'NoneType'` | Failed initialization | Check model loading sequence |

## Additional Resources

For issues not covered in this document:

1. Check the [GitHub repository issues](https://github.com/guoyww/AnimateDiff/issues)
2. Explore community resources:
   - [sd-webui-animatediff](https://github.com/continue-revolution/sd-webui-animatediff) for Stable Diffusion WebUI
   - [ComfyUI-AnimateDiff-Evolved](https://github.com/Kosinkadink/ComfyUI-AnimateDiff-Evolved) for ComfyUI

3. Consult the documentation for more detailed information:
   - [Using AnimateDiff](#4) for general usage guides
   - [Advanced Usage](#5) for MotionLoRA and custom model integration
   - [Training AnimateDiff](#6) for training your own models

Sources: [README.md:326-329]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [animatediff/models/attention.py](animatediff/models/attention.py)
- [animatediff/models/motion_module.py](animatediff/models/motion_module.py)
- [animatediff/models/resnet.py](animatediff/models/resnet.py)
- [animatediff/models/sparse_controlnet.py](animatediff/models/sparse_controlnet.py)
- [animatediff/models/unet.py](animatediff/models/unet.py)
- [animatediff/models/unet_blocks.py](animatediff/models/unet_blocks.py)
- [animatediff/pipelines/pipeline_animation.py](animatediff/pipelines/pipeline_animation.py)
- [animatediff/utils/convert_from_ckpt.py](animatediff/utils/convert_from_ckpt.py)

</details>



This API Reference provides detailed documentation for the AnimateDiff library's programming interfaces, focusing on core classes, methods, and parameters. This guide is intended for developers who want to programmatically integrate animation capabilities into their applications or extend the functionality of AnimateDiff.

For general usage instructions via the command line interface or web UI, see [Using AnimateDiff](#4).

## API Architecture Overview

AnimateDiff exposes several key components that work together to generate animations from text prompts. The main entry point is the `AnimationPipeline` class, which orchestrates the generation process by coordinating multiple specialized models.

```mermaid
classDiagram
    class AnimationPipeline {
        +__init__(vae, text_encoder, tokenizer, unet, scheduler, controlnet)
        +__call__(prompt, video_length, height, width, ...)
        +enable_vae_slicing()
        +disable_vae_slicing()
        +decode_latents(latents)
        +prepare_latents(batch_size, num_channels, video_length, ...)
    }
    
    class UNet3DConditionModel {
        +__init__(sample_size, in_channels, out_channels, ...)
        +forward(sample, timestep, encoder_hidden_states, ...)
        +from_pretrained_2d(pretrained_model_path, ...)
    }
    
    class SparseControlNetModel {
        +__init__(in_channels, conditioning_channels, ...)
        +forward(sample, timestep, encoder_hidden_states, controlnet_cond, ...)
        +from_unet(unet, ...)
    }
    
    class VanillaTemporalModule {
        +__init__(in_channels, num_attention_heads, ...)
        +forward(input_tensor, temb, encoder_hidden_states, ...)
    }
    
    AnimationPipeline --> UNet3DConditionModel: uses
    AnimationPipeline --> SparseControlNetModel: optionally uses
    UNet3DConditionModel --> VanillaTemporalModule: contains motion modules
```

Sources: [animatediff/pipelines/pipeline_animation.py](), [animatediff/models/unet.py](), [animatediff/models/motion_module.py](), [animatediff/models/sparse_controlnet.py]()

## Core Components

### AnimationPipeline

The `AnimationPipeline` is the primary interface for generating animations. It handles the end-to-end process from text prompt to video output.

#### Constructor

```python
def __init__(
    self,
    vae: AutoencoderKL,
    text_encoder: CLIPTextModel,
    tokenizer: CLIPTokenizer,
    unet: UNet3DConditionModel,
    scheduler: Union[DDIMScheduler, PNDMScheduler, LMSDiscreteScheduler, 
                    EulerDiscreteScheduler, EulerAncestralDiscreteScheduler, 
                    DPMSolverMultistepScheduler],
    controlnet: Union[SparseControlNetModel, None] = None,
)
```

**Parameters:**
- `vae`: Variational autoencoder for decoding latents to pixels
- `text_encoder`: Text encoder model (CLIP)
- `tokenizer`: Tokenizer for the text encoder
- `unet`: 3D UNet model with motion modules
- `scheduler`: Diffusion scheduler for the denoising process
- `controlnet`: Optional SparseControlNet for spatial control

#### Generation Method

```python
def __call__(
    self,
    prompt: Union[str, List[str]],
    video_length: Optional[int],
    height: Optional[int] = None,
    width: Optional[int] = None,
    num_inference_steps: int = 50,
    guidance_scale: float = 7.5,
    negative_prompt: Optional[Union[str, List[str]]] = None,
    num_videos_per_prompt: Optional[int] = 1,
    eta: float = 0.0,
    generator: Optional[Union[torch.Generator, List[torch.Generator]]] = None,
    latents: Optional[torch.FloatTensor] = None,
    output_type: Optional[str] = "tensor",
    return_dict: bool = True,
    callback: Optional[Callable[[int, int, torch.FloatTensor], None]] = None,
    callback_steps: Optional[int] = 1,
    controlnet_images: torch.FloatTensor = None,
    controlnet_image_index: list = [0],
    controlnet_conditioning_scale: Union[float, List[float]] = 1.0,
    **kwargs,
) -> Union[AnimationPipelineOutput, Tuple]
```

**Parameters:**
- `prompt`: Text description of the desired animation
- `video_length`: Number of frames to generate
- `height`/`width`: Dimensions of the output video (defaults to UNet's sample size)
- `num_inference_steps`: Number of denoising steps
- `guidance_scale`: Controls the influence of the text prompt (>1 enables classifier-free guidance)
- `negative_prompt`: What to avoid in the generated animation
- `num_videos_per_prompt`: Number of videos to generate per prompt
- `eta`: Controls the stochasticity (only used with DDIM scheduler)
- `generator`: Random number generator for reproducibility
- `latents`: Optional pre-generated latents
- `output_type`: "tensor" or other format
- `controlnet_images`: Control images for SparseControlNet
- `controlnet_image_index`: Which frames to apply control to
- `controlnet_conditioning_scale`: Strength of control signal

**Returns:**
- `AnimationPipelineOutput` containing the generated video as a tensor

#### Utility Methods

```python
def enable_vae_slicing(self)
def disable_vae_slicing(self)
def enable_sequential_cpu_offload(self, gpu_id=0)
def decode_latents(self, latents)
def prepare_latents(self, batch_size, num_channels_latents, video_length, height, width, dtype, device, generator, latents=None)
```

Sources: [animatediff/pipelines/pipeline_animation.py:42-465]()

### UNet3DConditionModel

The `UNet3DConditionModel` is the core diffusion model that's adapted to work with temporal data. It incorporates motion modules to ensure temporal consistency in animations.

#### Constructor

```python
def __init__(
    self,
    sample_size: Optional[int] = None,
    in_channels: int = 4,
    out_channels: int = 4,
    center_input_sample: bool = False,
    flip_sin_to_cos: bool = True,
    freq_shift: int = 0,      
    down_block_types: Tuple[str] = (
        "CrossAttnDownBlock3D",
        "CrossAttnDownBlock3D",
        "CrossAttnDownBlock3D",
        "DownBlock3D",
    ),
    mid_block_type: str = "UNetMidBlock3DCrossAttn",
    up_block_types: Tuple[str] = (
        "UpBlock3D",
        "CrossAttnUpBlock3D",
        "CrossAttnUpBlock3D",
        "CrossAttnUpBlock3D"
    ),
    # Many more parameters...
    use_motion_module: bool = False,
    motion_module_resolutions: Tuple[int] = (1, 2, 4, 8),
    motion_module_mid_block: bool = False,
    motion_module_decoder_only: bool = False,
    motion_module_type: Optional[str] = None,
    motion_module_kwargs: dict = {},
    # More parameters...
)
```

**Notable Parameters:**
- `sample_size`: Base resolution for the model
- `in_channels`/`out_channels`: Channel dimensions for input/output
- `down_block_types`/`up_block_types`: Architecture configuration
- `use_motion_module`: Whether to use motion modules
- `motion_module_resolutions`: At what resolutions to apply motion modules
- `motion_module_type`: Type of motion module to use ("Vanilla" is default)
- `motion_module_kwargs`: Configuration for motion modules

#### Forward Method

```python
def forward(
    self,
    sample: torch.FloatTensor,
    timestep: Union[torch.Tensor, float, int],
    encoder_hidden_states: torch.Tensor,
    class_labels: Optional[torch.Tensor] = None,
    attention_mask: Optional[torch.Tensor] = None,
    down_block_additional_residuals: Optional[Tuple[torch.Tensor]] = None,
    mid_block_additional_residual: Optional[torch.Tensor] = None,
    return_dict: bool = True,
) -> Union[UNet3DConditionOutput, Tuple]
```

**Parameters:**
- `sample`: Input tensor (batch, channels, frames, height, width)
- `timestep`: Current denoising timestep
- `encoder_hidden_states`: Text embeddings
- `down_block_additional_residuals`/`mid_block_additional_residual`: Used for ControlNet integration
- `return_dict`: Whether to return output as a dataclass

**Returns:**
- `UNet3DConditionOutput` containing the denoised sample

#### Loading Pretrained Models

```python
@classmethod
def from_pretrained_2d(cls, pretrained_model_name_or_path, unet_additional_kwargs={}, **kwargs)
```

**Parameters:**
- `pretrained_model_name_or_path`: Path to a pretrained 2D UNet
- `unet_additional_kwargs`: Additional arguments for the 3D UNet
- `**kwargs`: Additional loading options

**Returns:**
- Configured `UNet3DConditionModel` with loaded weights

Sources: [animatediff/models/unet.py:38-571]()

### Motion Modules

Motion modules provide temporal consistency in generated animations. The primary implementation is `VanillaTemporalModule`.

#### Getting a Motion Module

```python
def get_motion_module(
    in_channels,
    motion_module_type: str, 
    motion_module_kwargs: dict
)
```

**Parameters:**
- `in_channels`: Number of input channels
- `motion_module_type`: Type of motion module (currently supports "Vanilla")
- `motion_module_kwargs`: Configuration for the module

**Returns:**
- A motion module instance

#### VanillaTemporalModule

```python
class VanillaTemporalModule(nn.Module):
    def __init__(
        self,
        in_channels,
        num_attention_heads = 8,
        num_transformer_block = 2,
        attention_block_types = ("Temporal_Self", "Temporal_Self"),
        cross_frame_attention_mode = None,
        temporal_position_encoding = False,
        temporal_position_encoding_max_len = 24,
        temporal_attention_dim_div = 1,
        zero_initialize = True,
    )
```

**Parameters:**
- `in_channels`: Number of input channels
- `num_attention_heads`: Number of attention heads in temporal transformer
- `num_transformer_block`: Number of transformer blocks
- `attention_block_types`: Types of attention to use
- `temporal_position_encoding`: Whether to use positional encoding
- `temporal_position_encoding_max_len`: Maximum length for positional encoding
- `zero_initialize`: Whether to initialize the output projection to zero

#### Forward Method

```python
def forward(self, input_tensor, temb, encoder_hidden_states, attention_mask=None, anchor_frame_idx=None)
```

**Parameters:**
- `input_tensor`: Input feature map
- `temb`: Time embedding
- `encoder_hidden_states`: Text embeddings
- `attention_mask`: Optional attention mask
- `anchor_frame_idx`: Optional anchor frame index

**Returns:**
- Processed tensor with temporal consistency

Sources: [animatediff/models/motion_module.py:39-331]()

### SparseControlNetModel

The `SparseControlNetModel` allows for spatial control over generated animations using guide images.

#### Constructor

```python
def __init__(
    self,
    in_channels: int = 4,
    conditioning_channels: int = 3,
    flip_sin_to_cos: bool = True,
    freq_shift: int = 0,
    down_block_types: Tuple[str] = (
        "CrossAttnDownBlock2D",
        "CrossAttnDownBlock2D",
        "CrossAttnDownBlock2D",
        "DownBlock2D",
    ),
    # Many more parameters...
    use_motion_module = True,
    motion_module_resolutions = (1, 2, 4, 8),
    motion_module_mid_block = False,
    motion_module_type = "Vanilla",
    motion_module_kwargs = {
        # Default motion module configuration
    },
    concate_conditioning_mask: bool = True,
    use_simplified_condition_embedding: bool = False,
    set_noisy_sample_input_to_zero: bool = False,
)
```

**Notable Parameters:**
- `conditioning_channels`: Number of channels in control images
- `use_motion_module`: Whether to use motion modules
- `concate_conditioning_mask`: Whether to concatenate mask with conditioning
- `use_simplified_condition_embedding`: Use simpler conditioning embedding

#### Forward Method

```python
def forward(
    self,
    sample: torch.FloatTensor,
    timestep: Union[torch.Tensor, float, int],
    encoder_hidden_states: torch.Tensor,
    controlnet_cond: torch.FloatTensor,
    conditioning_mask: Optional[torch.FloatTensor] = None,
    conditioning_scale: float = 1.0,
    class_labels: Optional[torch.Tensor] = None,
    attention_mask: Optional[torch.Tensor] = None,
    cross_attention_kwargs: Optional[Dict[str, Any]] = None,
    guess_mode: bool = False,
    return_dict: bool = True,
) -> Union[SparseControlNetOutput, Tuple]
```

**Parameters:**
- `sample`: Input latent tensor
- `timestep`: Current denoising timestep
- `encoder_hidden_states`: Text embeddings
- `controlnet_cond`: Control images
- `conditioning_mask`: Where to apply control
- `conditioning_scale`: Strength of control
- `guess_mode`: Enable "guess mode" for stronger guidance

**Returns:**
- `SparseControlNetOutput` containing residual connections for the UNet

#### Creating from UNet

```python
@classmethod
def from_unet(
    cls,
    unet: UNet2DConditionModel,
    controlnet_conditioning_channel_order: str = "rgb",
    conditioning_embedding_out_channels: Optional[Tuple[int]] = (16, 32, 96, 256),
    load_weights_from_unet: bool = True,
    controlnet_additional_kwargs: dict = {},
)
```

**Parameters:**
- `unet`: UNet model to base the ControlNet on
- `load_weights_from_unet`: Whether to load weights from the UNet
- `controlnet_additional_kwargs`: Additional configuration

**Returns:**
- Configured `SparseControlNetModel`

Sources: [animatediff/models/sparse_controlnet.py:85-582]()

## Data Flow

The following diagram illustrates the data flow during the animation generation process:

```mermaid
flowchart TD
    subgraph "Input Components"
        Prompt["Text Prompt"]
        CtrlImg["Control Images (optional)"]
        SeedGen["Random Seed / Generator"]
    end
    
    subgraph "AnimationPipeline"
        TextProc["Text Processing\n_encode_prompt()"]
        InitLat["Initial Latents\nprepare_latents()"]
        
        subgraph "Denoising Loop"
            ScaleIn["Scale Input\nscale_model_input()"]
            CtrlNet["SparseControlNet\n(if enabled)"]
            UNetProc["UNet3DCondition\nforward()"]
            CFG["Classifier-Free Guidance\nApply guidance_scale"]
            SchedStep["Scheduler Step\nstep()"]
        end
        
        DecLatent["Decode Latents\ndecode_latents()"]
    end
    
    Output["Animation Output"]
    
    Prompt --> TextProc
    SeedGen --> InitLat
    CtrlImg --> CtrlNet
    
    TextProc --> Denoising Loop
    InitLat --> Denoising Loop
    
    ScaleIn --> CtrlNet --> UNetProc
    ScaleIn --> UNetProc
    UNetProc --> CFG --> SchedStep
    
    SchedStep --> |next iteration| ScaleIn
    SchedStep --> |final step| DecLatent
    
    DecLatent --> Output
```

Sources: [animatediff/pipelines/pipeline_animation.py:318-465]()

## UNet3D Architecture

The following diagram shows the architecture of the UNet3D model with motion modules:

```mermaid
flowchart TD
    Input["Input Latent\n[b, c, f, h, w]"]
    
    subgraph "Down Blocks"
        DownBlock1["Down Block 1\nCrossAttnDownBlock3D"]
        DownBlock2["Down Block 2\nCrossAttnDownBlock3D"]
        DownBlock3["Down Block 3\nCrossAttnDownBlock3D"]
        DownBlock4["Down Block 4\nDownBlock3D"]
        
        MM1["Motion Module\nResolution 1"]
        MM2["Motion Module\nResolution 2"]
        MM3["Motion Module\nResolution 4"]
        MM4["Motion Module\nResolution 8"]
    end
    
    subgraph "Mid Block"
        MidBlock["UNetMidBlock3DCrossAttn"]
        MidMM["Motion Module\n(if mid_block=True)"]
    end
    
    subgraph "Up Blocks"
        UpBlock1["Up Block 1\nUpBlock3D"]
        UpBlock2["Up Block 2\nCrossAttnUpBlock3D"]
        UpBlock3["Up Block 3\nCrossAttnUpBlock3D"]
        UpBlock4["Up Block 4\nCrossAttnUpBlock3D"]
        
        MMUP1["Motion Module\nResolution 8"]
        MMUP2["Motion Module\nResolution 4"]
        MMUP3["Motion Module\nResolution 2"]
        MMUP4["Motion Module\nResolution 1"]
    end
    
    Output["Output Latent\n[b, c, f, h, w]"]
    
    Input --> DownBlock1
    DownBlock1 --> MM1 --> DownBlock2
    DownBlock2 --> MM2 --> DownBlock3
    DownBlock3 --> MM3 --> DownBlock4
    DownBlock4 --> MM4 --> MidBlock
    
    MidBlock --> MidMM --> UpBlock1
    UpBlock1 --> MMUP1 --> UpBlock2
    UpBlock2 --> MMUP2 --> UpBlock3
    UpBlock3 --> MMUP3 --> UpBlock4
    UpBlock4 --> MMUP4 --> Output
    
    %% Skip connections are implied
```

Sources: [animatediff/models/unet.py:41-249](), [animatediff/models/unet_blocks.py:12-765]()

## Motion Module Architecture

The temporal transformer architecture inside motion modules:

```mermaid
flowchart TD
    Input["Input Feature Map\n[b, c, f, h, w]"]
    
    Reshape["Reshape to\n[b×f, c, h, w]"]
    Norm["GroupNorm"]
    Project["Project to Inner Dimension"]
    
    subgraph "Temporal Transformer Blocks"
        TempAttn["Temporal Self-Attention\nVersatileAttention"]
        FF["Feed Forward"]
    end
    
    Restore["Reshape back to\n[b, c, f, h, w]"]
    
    Input --> Reshape --> Norm --> Project
    Project --> TempAttn --> FF --> Restore --> Output
    
    Output["Output Feature Map\n[b, c, f, h, w]"]
```

Sources: [animatediff/models/motion_module.py:87-160]()

## Usage Examples

### Basic Animation Generation

```python
from animatediff.pipelines.pipeline_animation import AnimationPipeline
from diffusers import AutoencoderKL, DDIMScheduler, UNet2DConditionModel
from transformers import CLIPTextModel, CLIPTokenizer
from animatediff.models.unet import UNet3DConditionModel

# Load components
vae = AutoencoderKL.from_pretrained("stabilityai/sd-vae-ft-mse")
text_encoder = CLIPTextModel.from_pretrained("runwayml/stable-diffusion-v1-5", subfolder="text_encoder")
tokenizer = CLIPTokenizer.from_pretrained("runwayml/stable-diffusion-v1-5", subfolder="tokenizer")
unet = UNet3DConditionModel.from_pretrained_2d(
    "runwayml/stable-diffusion-v1-5", 
    subfolder="unet",
    unet_additional_kwargs={
        "use_motion_module": True,
        "motion_module_type": "Vanilla",
        "motion_module_kwargs": {
            "num_attention_heads": 8,
            "attention_head_dim": 64,
            "num_transformer_block": 2,
        }
    }
)
scheduler = DDIMScheduler.from_pretrained("runwayml/stable-diffusion-v1-5", subfolder="scheduler")

# Create pipeline
pipeline = AnimationPipeline(
    vae=vae,
    text_encoder=text_encoder,
    tokenizer=tokenizer,
    unet=unet,
    scheduler=scheduler
)

# Generate animation
output = pipeline(
    prompt="A beautiful sunset over the ocean",
    video_length=16,  # 16 frames
    height=512,
    width=512,
    num_inference_steps=50,
    guidance_scale=7.5
)

# Process output
video = output.videos[0]  # [channels, frames, height, width]
```

### Using SparseControlNet

```python
from animatediff.models.sparse_controlnet import SparseControlNetModel
import torch

# Load ControlNet
controlnet = SparseControlNetModel.from_unet(
    unet,
    controlnet_conditioning_channel_order="rgb",
    use_motion_module=True
)

# Create pipeline with ControlNet
pipeline = AnimationPipeline(
    vae=vae,
    text_encoder=text_encoder,
    tokenizer=tokenizer,
    unet=unet,
    scheduler=scheduler,
    controlnet=controlnet
)

# Prepare control images (first and last frames)
control_images = torch.randn(1, 3, 2, 512, 512)  # [batch, channels, frames, height, width]

# Generate with control
output = pipeline(
    prompt="A beautiful sunset over the ocean",
    video_length=16,
    height=512,
    width=512,
    num_inference_steps=50,
    guidance_scale=7.5,
    controlnet_images=control_images,
    controlnet_image_index=[0, 15],  # Control first and last frames
    controlnet_conditioning_scale=1.0
)
```

## Configuration Options

### Motion Module Configurations

| Parameter | Type | Description |
|-----------|------|-------------|
| `motion_module_type` | str | Type of motion module ("Vanilla") |
| `num_attention_heads` | int | Number of attention heads in temporal transformer |
| `num_transformer_block` | int | Number of transformer blocks |
| `attention_block_types` | Tuple[str] | Types of attention blocks (e.g., "Temporal_Self") |
| `temporal_position_encoding` | bool | Whether to use positional encoding |
| `temporal_position_encoding_max_len` | int | Maximum sequence length for positional encoding |
| `temporal_attention_dim_div` | int | Divider for attention dimension |

### Diffusion Schedulers

AnimateDiff supports the following schedulers from Diffusers:

| Scheduler | Description |
|-----------|-------------|
| `DDIMScheduler` | Denoising Diffusion Implicit Models scheduler |
| `PNDMScheduler` | Pseudo Numerical Methods for Diffusion Models scheduler |
| `LMSDiscreteScheduler` | Linear Multistep scheduler |
| `EulerDiscreteScheduler` | Euler scheduler |
| `EulerAncestralDiscreteScheduler` | Euler ancestral scheduler |
| `DPMSolverMultistepScheduler` | DPM-Solver++ scheduler |

## Error Handling

Common exceptions that may be raised:

1. `ValueError`: 
   - When input dimensions are invalid (e.g., height/width not divisible by 8)
   - When incompatible parameters are provided

2. `RuntimeError`:
   - When CUDA runs out of memory
   - When tensor shapes are incompatible

3. `ImportError`:
   - When optional dependencies like xformers are missing but required