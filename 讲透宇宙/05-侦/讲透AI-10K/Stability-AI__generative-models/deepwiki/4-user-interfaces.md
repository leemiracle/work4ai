<!-- source: DeepWiki mcp.deepwiki.com · repo Stability-AI/generative-models · page 4 User Interfaces · fetched 2026-11-19 -->

# User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [sgm/modules/spacetime_attention.py](sgm/modules/spacetime_attention.py)

</details>



This page documents the various user interfaces provided in the Stability AI generative models repository. These interfaces allow users to interact with the different generative models including SDXL, SD-Turbo, SVD, SV3D, and SV4D.

For information about the core architecture of these models, see [Core Architecture](#2), and for details about specific models, see [Models](#3).

## Interface Types Overview

The repository provides three main types of user interfaces:

```mermaid
graph TD
    subgraph "User Interface Types"
        StreamlitDemos["Streamlit Demos"]
        GradioApps["Gradio Applications"]
        ScriptInterfaces["Command-line Script Interfaces"]
    end
    
    subgraph "Streamlit Demos"
        GeneralSampling["sampling.py
        (SDXL, SD-2.1)"]
        TurboDemo["turbo.py
        (SDXL-Turbo, SD-Turbo)"]
        VideoSampling["video_sampling.py
        (SVD, SV3D)"]
    end
    
    subgraph "Gradio Applications"
        SVDGradio["gradio_app.py
        (SVD)"]
        SV4DGradio["gradio_app_sv4d.py
        (SV4D)"]
    end
    
    subgraph "Command-line Scripts"
        SimpleVideoSample["simple_video_sample.py
        (SVD, SV3D)"]
        SimpleVideoSample4D["simple_video_sample_4d.py
        (SV4D)"]
    end
    
    StreamlitDemos --> GeneralSampling
    StreamlitDemos --> TurboDemo
    StreamlitDemos --> VideoSampling
    
    GradioApps --> SVDGradio
    GradioApps --> SV4DGradio
    
    ScriptInterfaces --> SimpleVideoSample
    ScriptInterfaces --> SimpleVideoSample4D
```

Sources: [README.md:51-52](), [README.md:61-65](), [README.md:202-205]()

## Model Support Matrix

The table below shows which interface supports which model:

| Interface | SDXL | SD-Turbo | SVD | SV3D | SV4D |
|-----------|:----:|:--------:|:---:|:----:|:----:|
| `sampling.py` (Streamlit) | ✓ | ✓ | | | |
| `turbo.py` (Streamlit) | | ✓ | | | |
| `video_sampling.py` (Streamlit) | | | ✓ | ✓ | |
| `gradio_app.py` | | | ✓ | | |
| `gradio_app_sv4d.py` | | | | | ✓ |
| `simple_video_sample.py` | | | ✓ | ✓ | |
| `simple_video_sample_4d.py` | | | | | ✓ |

Sources: [README.md:61-65](), [README.md:38-39](), [README.md:12-15]()

## Interface Architecture

The user interfaces share a common architecture pattern that connects user input to the core DiffusionEngine:

```mermaid
graph TD
    subgraph "User Interface Layer"
        UI["User Interface (Streamlit/Gradio/CLI)"]
        ModelSelector["Model Selection"]
        ParameterControls["Parameter Controls"]
        InputHandler["Input Handler (text/image/video)"]
        OutputDisplay["Output Display"]
    end
    
    subgraph "Helper Layer"
        StreamlitHelpers["streamlit_helpers.py"]
        LoadModel["load_model_from_config()"]
        InitSampling["init_sampling()"]
        DoSample["do_sample()"]
        GetBatch["get_batch()"]
    end
    
    subgraph "Core Generation Layer"
        DiffusionEngine["DiffusionEngine"]
        Sampler["Samplers (Euler, DPMPP, etc.)"]
        Discretizer["Discretizations (EDM, DDPM)"]
        Guider["Guiders (CFG, etc.)"]
    end
    
    UI --> ModelSelector
    UI --> ParameterControls
    UI --> InputHandler
    UI --> OutputDisplay
    
    ModelSelector --> LoadModel
    ParameterControls --> InitSampling
    InputHandler --> GetBatch
    
    LoadModel --> DiffusionEngine
    InitSampling --> Sampler
    InitSampling --> Discretizer
    InitSampling --> Guider
    
    DoSample --> DiffusionEngine
    GetBatch --> DoSample
    
    DiffusionEngine --> OutputDisplay
```

Sources: [scripts/demo/streamlit_helpers.py:44-60](), [scripts/demo/streamlit_helpers.py:91-123](), [scripts/demo/streamlit_helpers.py:306-361]()

## Streamlit Demos

The Streamlit demos provide web-based interfaces with interactive controls for model parameters.

### General Sampling Demo (sampling.py)

This is the main interface for text-to-image and image-to-image generation with SDXL and SD 2.1 models.

Key features:
- Support for multiple model versions (SDXL-base-1.0, SDXL-base-0.9, SD-2.1, etc.)
- Text-to-image and image-to-image generation modes
- Customizable resolution with preset aspect ratios
- Two-stage generation pipeline with base and refiner models
- Low VRAM mode for systems with limited GPU memory

Example usage:
```bash
streamlit run scripts/demo/sampling.py
```

Sources: [scripts/demo/sampling.py:252-364](), [README.md:240-244]()

### Turbo Demo (turbo.py)

Specialized interface for the fast generation models SDXL-Turbo and SD-Turbo.

Example usage:
```bash
streamlit run scripts/demo/turbo.py
```

Sources: [README.md:61-65]()

### Video Sampling Demo (video_sampling.py)

Interface for SVD and SV3D models to generate videos from images or create novel-view videos.

Example usage:
```bash
streamlit run scripts/demo/video_sampling.py
```

Sources: [README.md:50-51]()

## Gradio Applications

Gradio applications provide alternative web interfaces with a different UI framework, focused particularly on video generation models.

### SVD Gradio App

Interface for generating videos from images using the Stable Video Diffusion model.

Example usage:
```bash
python -m scripts.demo.gradio_app
```

Sources: [README.md:77]()

### SV4D Gradio App

Interface for generating novel-view videos from input videos using the Stable Video 4D model.

Example usage:
```bash
python -m scripts.demo.gradio_app_sv4d
```

Sources: [README.md:12]()

## Command-line Script Interfaces

Python script interfaces provide direct access to the models without a graphical interface, suitable for advanced users or for integration into other applications.

### Simple Video Sample Script

Command-line interface for generating videos using SVD and SV3D models.

Example for SV3D_u:
```bash
python scripts/sampling/simple_video_sample.py --input_path <path/to/image.png> --version sv3d_u
```

Example for SV3D_p with specified elevation:
```bash
python scripts/sampling/simple_video_sample.py --input_path <path/to/image.png> --version sv3d_p --elevations_deg 10.0
```

Sources: [README.md:41-48]()

### Simple Video Sample 4D Script

Command-line interface for generating 4D novel-view videos using the SV4D model.

Example usage:
```bash
python scripts/sampling/simple_video_sample_4d.py --input_path <path/to/video.mp4> --output_folder outputs/sv4d
```

Additional options:
- `--num_steps`: Number of sampling steps (default 20, can increase to 50 for better quality)
- `--sv3d_version`: Specify which SV3D model to use for reference views
- `--elevations_deg`: Generate novel-view videos at specified elevation
- `--remove_bg`: Remove background from input frames
- `--encoding_t` and `--decoding_t`: For low VRAM environments, control number of frames processed simultaneously
- `--img_size`: Set lower resolution for performance

Sources: [README.md:15-28]()

## Core Helper Components

The interfaces rely on several helper components to handle model initialization, parameter setting, and generation.

### Streamlit Helpers

The `streamlit_helpers.py` module provides key utility functions:

1. **Model Management**:
   - `init_st()`: Initialize model state for a Streamlit session
   - `load_model_from_config()`: Load model from configuration
   - `load_model()` and `unload_model()`: Manage model placement (CPU/GPU)
   - `set_lowvram_mode()`: Enable memory-efficient operation

2. **UI Helpers**:
   - `init_embedder_options()`: Create UI elements for conditioning inputs
   - `init_sampling()`: Set up sampling parameter UI elements
   - `init_save_locally()`: Create UI for output saving

3. **Generation Functions**:
   - `do_sample()`: Run generation for text-to-image
   - `do_img2img()`: Run generation for image-to-image
   - `get_batch()`: Prepare batch data from user inputs

Sources: [scripts/demo/streamlit_helpers.py:44-60](), [scripts/demo/streamlit_helpers.py:91-123](), [scripts/demo/streamlit_helpers.py:306-361](), [scripts/demo/streamlit_helpers.py:507-632]()

### Sampling Configuration

The interfaces expose several key components for configuring the generation process:

```mermaid
graph TD
    subgraph "Sampling Configuration"
        SamplerConfig["Sampler Selection"] -->|selected by user| Sampler
        
        subgraph "Available Samplers"
            Sampler[("get_sampler()")]
            Sampler --> EulerEDM["EulerEDMSampler"]
            Sampler --> HeunEDM["HeunEDMSampler"]
            Sampler --> EulerAncestral["EulerAncestralSampler"]
            Sampler --> DPMPP2S["DPMPP2SAncestralSampler"]
            Sampler --> DPMPP2M["DPMPP2MSampler"]
            Sampler --> LinearMS["LinearMultistepSampler"]
        end
        
        DiscretizationConfig["Discretization Selection"] -->|selected by user| Discretization
        
        subgraph "Available Discretizations"
            Discretization[("get_discretization()")]
            Discretization --> LegacyDDPM["LegacyDDPMDiscretization"]
            Discretization --> EDM["EDMDiscretization"]
        end
        
        GuiderConfig["Guider Selection"] -->|selected by user| Guider
        
        subgraph "Available Guiders"
            Guider[("get_guider()")]
            Guider --> VanillaCFG["VanillaCFG"]
            Guider --> Identity["IdentityGuider"]
            Guider --> LinearPred["LinearPredictionGuider"]
            Guider --> TrianglePred["TrianglePredictionGuider"]
        end
    end
    
    Sampler --> SamplingProcess["Sampling Process"]
    Discretization --> SamplingProcess
    Guider --> SamplingProcess
    SamplingProcess --> GeneratedOutput["Generated Output"]
```

Sources: [scripts/demo/streamlit_helpers.py:224-303](), [scripts/demo/streamlit_helpers.py:364-386](), [scripts/demo/streamlit_helpers.py:389-462]()

## Interface Workflow

The typical workflow when using an interface follows this pattern:

```mermaid
sequenceDiagram
    actor User
    participant UI as User Interface
    participant Helpers as Helper Functions
    participant Model as DiffusionEngine
    
    User->>UI: Select model version
    UI->>Helpers: init_st()
    Helpers->>Model: load_model_from_config()
    
    User->>UI: Configure parameters
    User->>UI: Provide input (text/image/video)
    UI->>Helpers: init_sampling()
    
    User->>UI: Trigger generation
    UI->>Helpers: do_sample() / do_img2img()
    Helpers->>Model: Process inputs
    Model->>Model: Run diffusion process
    Model->>Helpers: Return samples
    Helpers->>UI: Process and display outputs
    
    opt Save Results
        User->>UI: Save outputs
        UI->>User: Save files to disk
    end
```

Sources: [scripts/demo/sampling.py:112-159](), [scripts/demo/sampling.py:162-207](), [scripts/demo/streamlit_helpers.py:507-632]()

## Advanced Features

### Two-Stage Generation Pipeline

The SDXL interface supports a two-stage generation pipeline combining the base and refiner models:

```mermaid
graph TD
    Input["Input (Text/Image)"] --> BaseModel["SDXL Base Model"]
    BaseModel --> LatentRepresentation["Latent Representation (samples_z)"]
    LatentRepresentation --> RefinerModel["SDXL Refiner Model"]
    RefinerModel --> Output["Final Output (samples)"]
```

This pipeline is configured in the main sampling script, where the latent output from the base model is passed to the refiner model for additional processing.

Sources: [scripts/demo/sampling.py:294-361]()

### Low VRAM Mode

For systems with limited GPU memory, the interfaces provide a low VRAM mode that:
- Uses model CPU offloading when not actively generating
- Employs half-precision (FP16) for the model
- Manages CUDA cache efficiently

This is controlled through the `set_lowvram_mode()` function and affects model loading behavior.

Sources: [scripts/demo/streamlit_helpers.py:67-88](), [scripts/demo/sampling.py:262]()

### Watermark Detection

The repository includes a watermark detection script (`scripts/demo/detect.py`) that can detect the invisible watermark embedded in generated images. This watermark is applied to all images generated by the models.

Example usage:
```bash
python scripts/demo/detect.py <your_image_file.png>
```

Sources: [README.md:246-276](), [scripts/demo/detect.py:77-107]()

## Summary

The user interfaces in the Stability AI generative models repository provide multiple ways to interact with the different models, from intuitive web interfaces to direct script interfaces. They share common components for handling model initialization, parameter configuration, and generation, while offering specialized features for specific models and use cases.

The modular design allows users to choose the most appropriate interface for their needs, whether that's experimenting with different parameters through the Streamlit demos, using the Gradio apps for video generation, or integrating the script interfaces into their own applications.

---

