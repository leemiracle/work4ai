# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [modules/ui_tempdir.py](modules/ui_tempdir.py)
- [webui.py](webui.py)

</details>



Stable Diffusion Web UI is a browser-based graphical user interface for Stable Diffusion, a deep learning text-to-image model. This interface enables users to generate, edit, and enhance images through various deep learning techniques without requiring extensive technical knowledge. The application provides a comprehensive suite of features for text-to-image, image-to-image, inpainting, outpainting, and various other image manipulation capabilities.

This overview introduces the architecture, key components, and workflows of the Stable Diffusion Web UI system. For installation instructions, see [Installation and Setup](#2), and for a detailed guide on using the interface, see [Web UI Guide](#3).

## System Architecture

The Stable Diffusion Web UI is built with a modular architecture that separates the user interface, image generation pipeline, model management, and extension systems. This design allows for flexibility, extensibility, and efficient resource usage.

### Core Components Diagram

```mermaid
graph TD
    User[User] --> WebUI[Web UI]
    User --> API[API]
    
    subgraph "Core Systems"
        WebUI --> SDModels[SD Model Management]
        WebUI --> ImageGen[Image Generation Pipeline]
        WebUI --> ExtNetworks[Extra Networks]
        API --> SDModels
        API --> ImageGen
        
        SDModels --> VAE[VAE Management]
        ImageGen --> Samplers[Samplers]
        ImageGen --> Processing[Processing]
        
        Config[Configuration System] --> WebUI
        Config --> API
        Config --> SDModels
        Config --> ImageGen
        
        ExtSys[Extension System] --> WebUI
        ExtSys --> ImageGen
        ExtSys --> Config
    end
    
    Launch[Launch & Initialization] --> WebUI
    Launch --> API
    Launch --> Config
    Launch --> SDModels
```

Sources: [webui.py:1-162](), [README.md:1-95]()

The architecture consists of several core components:

1. **Web UI**: The graphical interface users interact with, built using Gradio
2. **API**: RESTful API for programmatic access to all functionality
3. **SD Model Management**: Handles loading, switching, and optimizing Stable Diffusion models
4. **Image Generation Pipeline**: Processes user inputs and generates images
5. **Extra Networks**: Manages additional networks like LoRA, Textual Inversions, Hypernetworks
6. **Configuration System**: Handles user preferences and system settings
7. **Extension System**: Allows for extending functionality through custom scripts

## Initialization and Launch Process

The application's startup process follows a specific sequence to initialize components, load models, and prepare the user interface.

### Launch Sequence Diagram

```mermaid
sequenceDiagram
    participant User
    participant launcher as launch.py
    participant webui as webui.py
    participant initialize as initialize.py
    participant models as sd_models.py
    participant ui as ui.py
    participant api as api.py
    
    User->>launcher: Start application
    launcher->>launcher: Parse arguments
    launcher->>launcher: prepare_environment()
    launcher->>webui: start()
    
    webui->>initialize: initialize()
    initialize->>models: list_models()
    initialize->>models: select_checkpoint()
    models->>models: load_model()
    
    webui->>ui: create_ui()
    webui->>api: create_api() (if --api flag)
    
    alt nowebui flag
        webui->>api: api_only()
        api->>User: Serve API
    else normal mode
        webui->>webui: demo.launch()
        webui->>webui: setup_middleware()
        webui->>User: Launch browser UI
    end
```

Sources: [webui.py:18-46](), [webui.py:48-154]()

The launch sequence involves:

1. Parsing command-line arguments and preparing the environment
2. Initializing the system, which includes discovering and loading models
3. Creating the UI or API interface (or both)
4. Launching the server and opening the browser (if not in API-only mode)

The main entry point is in `webui.py`, which handles two primary launch modes:
- Standard mode with UI (`webui()` function)
- API-only mode without UI (`api_only()` function)

## Image Generation Pipeline

The heart of the system is the image generation pipeline, which transforms user prompts and parameters into images using the Stable Diffusion model.

### Generation Pipeline Diagram

```mermaid
flowchart TD
    subgraph "User Interface"
        UI_Input[Parameters & Prompts]
        UI_Output[Generated Images]
    end
    
    subgraph "Processing Setup"
        SD_Params[StableDiffusionProcessing]
        SD_Txt2Img[StableDiffusionProcessingTxt2Img]
        SD_Img2Img[StableDiffusionProcessingImg2Img]
        
        SD_Params --> SD_Txt2Img
        SD_Params --> SD_Img2Img
    end
    
    subgraph "Image Generation Core"
        Process[process_images]
        Sampler[Sampler]
        CFGDenoiser[CFGDenoiser]
        
        Process --> Sampler
        Sampler --> CFGDenoiser
    end
    
    subgraph "Model Components"
        SDModel[SD Model]
        CLIP[Text Encoder/CLIP]
        UNet[UNet]
        VAEDecode[VAE Decoder]
        
        SDModel --> CLIP
        SDModel --> UNet
        SDModel --> VAEDecode
    end
    
    subgraph "Script Extensions"
        Scripts[Script System]
        XYZ_Grid[XYZ Grid]
        Loopback[Loopback]
        PromptMatrix[Prompt Matrix]
        
        Scripts --> XYZ_Grid
        Scripts --> Loopback
        Scripts --> PromptMatrix
    end
    
    UI_Input --> SD_Params
    SD_Txt2Img --> Process
    SD_Img2Img --> Process
    
    Process --> CFGDenoiser
    CFGDenoiser --> UNet
    CLIP --> Process
    
    Process --> VAEDecode
    VAEDecode --> UI_Output
    
    Scripts -.-> Process
```

Sources: [README.md:6-73]()

The image generation pipeline consists of:

1. **Processing Classes**: `StableDiffusionProcessing` as the base class, with specialized subclasses for text-to-image (`StableDiffusionProcessingTxt2Img`) and image-to-image (`StableDiffusionProcessingImg2Img`)
2. **Core Generation**: The `process_images` function orchestrates the generation process
3. **Sampling**: Various sampling methods (DDIM, Euler, etc.) implemented as samplers
4. **Guidance**: The `CFGDenoiser` applies classifier-free guidance
5. **Model Components**: The SD model consists of a text encoder (CLIP), UNet for noise prediction, and VAE for encoding/decoding images
6. **Scripts**: Extensions can hook into the generation process at various points

## Extension System

The Stable Diffusion Web UI is highly extensible through its script and extension systems, allowing developers to add new functionality.

### Extension System Architecture

```mermaid
graph TD
    subgraph "Extension System Components"
        ScriptBase[Script base class]
        ScriptRunner[ScriptRunner]
        Extensions[extensions.py]
        ScriptCallbacks[script_callbacks.py]
        
        ScriptBase --> ScriptRunner
        Extensions --> ScriptRunner
        ScriptCallbacks --> ScriptRunner
    end
    
    subgraph "Script Types"
        AlwaysOn[AlwaysOn Scripts]
        Selectable[Selectable Scripts]
        CustomExt[Custom Extensions]
        
        AlwaysOn --> ScriptBase
        Selectable --> ScriptBase
        CustomExt --> Extensions
    end
    
    subgraph "Integration Points"
        UI_Integration[UI Integration]
        Processing_Integration[Processing Integration]
        Callbacks[Callback System]
        
        ScriptRunner --> UI_Integration
        ScriptRunner --> Processing_Integration
        ScriptCallbacks --> Callbacks
    end
    
    subgraph "Example Scripts"
        XYZ[XYZ Grid]
        PromptMatrix[Prompt Matrix]
        Loopback[Loopback]
        
        XYZ --> Selectable
        PromptMatrix --> Selectable
        Loopback --> Selectable
    end
```

Sources: [README.md:66-69](), [README.md:16-22]()

The extension system provides:

1. **Script Base Class**: A foundation for creating scripts that can be run during image generation
2. **Script Types**:
   - AlwaysOn: Scripts that run for every generation
   - Selectable: Scripts that users can choose to activate
3. **Callback System**: Hooks at various points in the application lifecycle
4. **Custom Extensions**: Complete extensions can be installed to add significant functionality

## Configuration System

The configuration system manages user preferences, system settings, and command-line options.

### Configuration System Diagram

```mermaid
graph TD
    subgraph "Configuration Components"
        CmdArgs[cmd_args.py]
        SharedOptions[shared_options.py]
        SharedState[shared.py]
        UIConfig[ui_config.json]
        ConfigStates[config_states.py]
    end
    
    subgraph "Settings Categories"
        GeneralSettings[General Settings]
        UISettings[UI Settings]
        SamplingSettings[Sampling Settings]
        SaveSettings[Saving Settings]
        SDSettings[SD Model Settings]
    end
    
    subgraph "Access Points"
        WebUI[Web UI Settings Tab]
        CommandLine[Command Line Args]
        ConfigFiles[Config Files]
        Defaults[Default Settings]
    end
    
    CmdArgs --> SharedState
    SharedOptions --> SharedState
    UIConfig --> SharedState
    ConfigStates --> SharedOptions
    
    CommandLine --> CmdArgs
    WebUI --> SharedOptions
    ConfigFiles --> SharedState
    Defaults --> SharedOptions
    
    SharedState --> GeneralSettings
    SharedState --> UISettings
    SharedState --> SamplingSettings
    SharedState --> SaveSettings
    SharedState --> SDSettings
```

Sources: [webui.py:48-70]()

The configuration system consists of:

1. **Command Line Arguments**: Processed by `cmd_args.py` for initial setup
2. **Shared Options**: Managed by `shared_options.py` for user preferences
3. **Shared State**: The `shared.py` module acts as a central repository for application state
4. **UI Config**: Stored in `ui_config.json` for UI-specific settings
5. **Configuration States**: Manages saving and loading of configuration

Settings are organized into categories for easy management in the UI settings tab.

## Temporary File Management

The Stable Diffusion Web UI uses a temporary directory system to manage generated images and other temporary files.

```mermaid
graph TD
    subgraph "Temporary File Management"
        TempDir[Temporary Directory]
        GradioTemp[Gradio Temp Files]
        UserTemp[User-defined Temp Dir]
        
        TempCleanup[cleanup_tmpdr Function]
        RegisterFile[register_tmp_file Function]
        SavePil[save_pil_to_file Function]
        
        TempDir --> GradioTemp
        TempDir --> UserTemp
        
        TempCleanup --> TempDir
        RegisterFile --> TempDir
        SavePil --> TempDir
    end
    
    subgraph "Image Processing Flow"
        Generate[Generate Image]
        Save[Save to Temp]
        Display[Display in UI]
        
        Generate --> Save
        Save --> Display
    end
    
    SavePil --> Save
    UserTemp --> Save
```

Sources: [modules/ui_tempdir.py:1-101]()

The temporary file system:

1. Allows users to specify a custom temporary directory
2. Registers generated images with Gradio for display
3. Handles PNG metadata to preserve generation parameters
4. Provides cleanup functionality to remove temporary files

## Key Features

The Stable Diffusion Web UI offers a rich set of features that extend the capabilities of the base Stable Diffusion model. For a comprehensive guide to these features, see [Key Features](#1.1).

Key capabilities include:

| Feature Category | Description |
|-----------------|-------------|
| Generation Modes | Text-to-image, Image-to-image, Inpainting, Outpainting |
| Special Techniques | Prompt Matrix, X/Y/Z plot, Textual Inversion, Hypernetworks, LoRA |
| Image Processing | GFPGAN face restoration, RealESRGAN upscaling, Various VAE options |
| User Experience | Live preview, Prompt editing, Styles system, Parameter management |
| Extensibility | Custom scripts, Extensions, API access |

Sources: [README.md:6-94]()

## System Requirements

The system has different hardware requirements depending on the desired functionality and performance. For detailed requirements, see [System Requirements](#1.2).

| Component | Minimum | Recommended |
|-----------|---------|-------------|
| GPU | 4GB VRAM (2GB possible with optimizations) | 8GB+ VRAM |
| RAM | 8GB | 16GB+ |
| Disk Space | 10GB | 20GB+ for models |
| OS | Windows 10/11, Linux, macOS | Windows 10/11, Linux |

Sources: [README.md:97-102]()

## Summary

The Stable Diffusion Web UI provides a comprehensive interface to Stable Diffusion models with a modular, extensible architecture. Its key components include the web interface, image generation pipeline, model management system, and extension system. The application follows a structured initialization process and provides powerful configuration options.

With support for various generation modes, model types, and extension capabilities, it offers a flexible platform for both casual users and developers. The system is designed to be accessible while still providing advanced functionality for power users.

---

# Page: Key Features

# Key Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [modules/ui_tempdir.py](modules/ui_tempdir.py)
- [webui.py](webui.py)

</details>



This page presents a comprehensive overview of the main features available in the Stable Diffusion web interface. It focuses on the technical capabilities of the system, explaining what's possible and how the primary features are structured. For specific installation instructions, see [Installation and Setup](#2), and for API documentation, see [API Reference](#8).

## Core Generation Capabilities

The Stable Diffusion web UI provides multiple approaches to AI image generation, all accessible through a user-friendly interface built with Gradio.

### Image Generation Modes

- **Text-to-Image (txt2img)**: Generate images from text prompts
- **Image-to-Image (img2img)**: Transform existing images using text prompts
- **Inpainting**: Selectively regenerate portions of images
- **Outpainting**: Extend images beyond their original boundaries
- **Extras**: Apply post-processing like upscaling, face restoration, and more

```mermaid
flowchart TD
    User(User) --> WebUI(Web UI Interface)
    WebUI --> Txt2Img(Text-to-Image)
    WebUI --> Img2Img(Image-to-Image)
    WebUI --> Inpainting(Inpainting)
    WebUI --> Outpainting(Outpainting)
    WebUI --> Extras(Extras/Post-Processing)
    
    Txt2Img --> Pipeline(Image Generation Pipeline)
    Img2Img --> Pipeline
    Inpainting --> Pipeline
    Outpainting --> Pipeline
    
    Pipeline --> ModelManagement(Model Management)
    Pipeline --> Samplers(Sampling Methods)
    Pipeline --> Configuration(Configuration System)
    Pipeline --> OutputImages(Generated Images)
    
    OutputImages --> ImageIO(Image I/O)
    OutputImages --> InfotextSystem(Infotext System)
    
    style Pipeline stroke-width:3px
    style ModelManagement stroke-width:3px
    style WebUI stroke-width:3px
```

Sources: [webui.py:1-162](), [README.md:6-95]()

### Advanced Generation Features

- **Prompt Matrix**: Generate multiple images with variations in prompt
- **X/Y/Z Plot**: Create a grid of images by varying multiple parameters
- **Textual Inversion Training**: Create embeddings to represent concepts
- **Hypernetworks & LoRA**: Use smaller networks to modify generation style
- **Checkpoint Merger**: Combine multiple models into a new one

```mermaid
flowchart LR
    subgraph "Core Image Generation"
        StdProcessing[StableDiffusionProcessing]
        Txt2ImgProcessing[StableDiffusionProcessingTxt2Img]
        Img2ImgProcessing[StableDiffusionProcessingImg2Img]
        
        StdProcessing --> Txt2ImgProcessing
        StdProcessing --> Img2ImgProcessing
    end
    
    subgraph "Advanced Features"
        PromptMatrix[Prompt Matrix]
        XYZPlot[X/Y/Z Plot]
        TextualInversion[Textual Inversion]
        HypernetworksLoRA[Hypernetworks & LoRA]
        CheckpointMerger[Checkpoint Merger]
    end
    
    subgraph "Script System"
        Scripts[Script Base Class]
        ScriptRunner[Script Runner]
        Callbacks[Script Callbacks]
        
        Scripts --> ScriptRunner
        Callbacks --> ScriptRunner
    end
    
    StdProcessing --> ScriptRunner
    PromptMatrix --> Scripts
    XYZPlot --> Scripts
    TextualInversion --uses--> StdProcessing
    HypernetworksLoRA --modifies--> StdProcessing
    CheckpointMerger --creates new--> Models
    
    Models[SD Models] --> StdProcessing
```

Sources: [README.md:13-82]()

## Model Management

The web UI includes a robust system for managing different AI models, VAEs, and extra networks:

- **Multiple model formats**: Support for .ckpt and .safetensors formats
- **Automatic VAE detection**: Automatic VAE selection and management
- **Model switching**: Switch between different models without UI restart
- **Memory management options**: Optimize VRAM usage with various settings

### Key Model Management Features

- Keep multiple models loaded in memory simultaneously
- Model hash verification to ensure consistency
- Support for SD1.x, SD2.x, and SDXL models
- Model metadata viewing and editing

```mermaid
flowchart TD
    ModelManagement[SD Model Management]
    
    ModelManagement --> ModelStorage[Model Storage]
    ModelManagement --> ModelSelection[Model Selection]
    ModelManagement --> ModelLoading[Model Loading]
    ModelManagement --> VAEHandling[VAE Management]
    
    ModelStorage --> Checkpoints[Checkpoints]
    ModelStorage --> VAEs[VAEs]
    ModelStorage --> ExtraNetworks[Extra Networks]
    
    ExtraNetworks --> LoRA[LoRA Networks]
    ExtraNetworks --> Embeddings[Textual Embeddings]
    ExtraNetworks --> Hypernetworks[Hypernetworks]
    
    ModelLoading --> LowVRAM[Low VRAM Mode]
    ModelLoading --> MedVRAM[Med VRAM Mode]
    ModelLoading --> FullPrecision[Full Precision]
    
    VAEHandling --> AutoVAE[Auto VAE Selection]
    VAEHandling --> ManualVAE[Manual VAE Selection]
    VAEHandling --> VAEPrecision[VAE Precision Control]
```

Sources: [README.md:59-80](), [README.md:85-92](), [CHANGELOG.md:590-596]()

## Sampler System

The web UI supports a wide variety of sampling methods and schedulers for diffusion models:

### Available Samplers

- **Euler a**: Ancestral Euler, popular for quality and speed
- **DPM++ 2M Karras**: High-quality results with good performance
- **DDIM**: Deterministic diffusion from original SD implementation
- **LCM**: Latent Consistency Models for extremely fast sampling
- **UniPC**: Advanced sampler with great quality/speed balance
- Many more samplers with different tradeoffs

### Scheduler System

Schedulers control noise levels during sampling and can be selected independently from samplers:

- **Karras**: Improved spacing of noise levels
- **Normal**: Standard noise scheduling
- **Simple**: Simplified approach
- **DDIM**: Original scheduler
- **Exponential**: Different noise decay pattern

```mermaid
flowchart TB
    subgraph "Sampling System"
        Sampler[Sampler Selection]
        Scheduler[Scheduler Selection]
        
        Sampler --> EulerA[Euler a]
        Sampler --> DPM[DPM++ 2M Karras]
        Sampler --> DDIM[DDIM]
        Sampler --> LCM[LCM]
        Sampler --> UniPC[UniPC]
        Sampler --> Others[Other Samplers...]
        
        Scheduler --> KarrasSch[Karras]
        Scheduler --> NormalSch[Normal]
        Scheduler --> SimpleSch[Simple]
        Scheduler --> DDIMSch[DDIM]
        Scheduler --> ExpSch[Exponential]
        
        Sampler --> SamplerParams[Sampling Parameters]
        SamplerParams --> Steps[Steps]
        SamplerParams --> CFG[CFG Scale]
        SamplerParams --> Seed[Seed]
        SamplerParams --> DenoisingStr[Denoising Strength]
    end
    
    Sampler --> ImageGeneration[Image Generation]
    Scheduler --> ImageGeneration
```

Sources: [CHANGELOG.md:14-22](), [CHANGELOG.md:165-166](), [README.md:34-36]()

## Extension System

The web UI features a powerful extension system that allows users to add new functionality:

- **Script architecture**: Extensions can define new scripts and UI elements
- **Callback system**: Hook into different stages of the generation process
- **Model extensions**: Add support for custom model architectures
- **Extension manager**: Install, update and manage extensions from within the UI

```mermaid
flowchart TD
    ExtensionSystem[Extension System]
    
    ExtensionSystem --> ScriptBase[Script Base Class]
    ExtensionSystem --> ScriptRunner[Script Runner]
    ExtensionSystem --> Callbacks[Script Callbacks]
    ExtensionSystem --> ExtManager[Extension Manager]
    
    ScriptBase --> AlwaysOn[AlwaysOn Scripts]
    ScriptBase --> Selectable[Selectable Scripts]
    
    Callbacks --> StartupCB[Startup Callbacks]
    Callbacks --> BeforeUICB[Before UI Callbacks]
    Callbacks --> BeforeProcessCB[Before Processing Callbacks]
    Callbacks --> PostprocessCB[Postprocessing Callbacks]
    
    ExtManager --> Install[Install Extensions]
    ExtManager --> Update[Update Extensions]
    ExtManager --> Enable[Enable/Disable]
    
    AlwaysOn --> Examples1[XYZ Plot, Prompt Matrix]
    Selectable --> Examples2[Loopback, Upscale, etc.]
```

Sources: [README.md:65-67](), [CHANGELOG.md:326-342](), [CHANGELOG.md:437-477]()

## API Integration

The web UI provides a comprehensive REST API for programmatic access:

- **Full control**: Generate images through API calls
- **Parameter access**: Same options as in the UI
- **Headless mode**: Run without launching browser interface
- **Authentication**: Optional API authentication
- **Extensions access**: Extensions can add their own API endpoints

```mermaid
flowchart LR
    subgraph "API Access"
        API[/sdapi/v1/]
        
        API --> Txt2ImgAPI[/txt2img]
        API --> Img2ImgAPI[/img2img]
        API --> OptionsAPI[/options]
        API --> ModelsAPI[/sd-models]
        API --> ProgressAPI[/progress]
        API --> ExtensionsAPI[/extensions]
        API --> OtherAPIs[Other Endpoints...]
    end
    
    Client[API Client] --HTTP Requests--> API
    API --JSON Responses--> Client
    
    Txt2ImgAPI --> ImageGenPipeline[Image Generation Pipeline]
    Img2ImgAPI --> ImageGenPipeline
    OptionsAPI --> ConfigSystem[Configuration System]
    ModelsAPI --> ModelManagement[Model Management]
    ProgressAPI --> ProgressTracking[Progress Tracking]
    ExtensionsAPI --> ExtSystem[Extension System]
```

Sources: [webui.py:17-45](), [README.md:84](), [CHANGELOG.md:328-330]()

## Configuration System

The web UI offers extensive configuration options:

- **Command-line arguments**: Control startup behavior
- **Settings UI**: User-friendly interface for changing settings
- **UI Customization**: Reorder elements, hide features, change themes
- **Persistent configuration**: Settings saved between sessions
- **Presets**: Save and load configuration presets

```mermaid
flowchart TD
    ConfigSystem[Configuration System]
    
    ConfigSystem --> CmdArgs[Command-line Arguments]
    ConfigSystem --> SettingsUI[Settings UI]
    ConfigSystem --> DefaultsEditor[Defaults Editor]
    ConfigSystem --> UICustomization[UI Customization]
    
    CmdArgs --> StartupFlags[Startup Flags]
    CmdArgs --> ModelPaths[Model Paths]
    CmdArgs --> SystemConfig[System Configuration]
    
    SettingsUI --> UserPrefs[User Preferences]
    SettingsUI --> GenerationParams[Generation Parameters]
    SettingsUI --> SavedPresets[Saved Presets]
    
    DefaultsEditor --> EditDefaults[Edit Default Values]
    
    UICustomization --> Themes[UI Themes]
    UICustomization --> ElementOrder[Element Ordering]
    UICustomization --> VisibleElements[Visible Elements]
```

Sources: [CHANGELOG.md:631-632](), [README.md:48-51]()

## Image Saving and Metadata

The web UI includes comprehensive image saving and metadata features:

- **Parameters saved in images**: Generation parameters stored in PNG chunks or EXIF
- **Infotext system**: Comprehensive record of all generation settings
- **Filename patterns**: Customizable filename templates
- **PNG info tab**: Retrieve settings from existing images
- **Auto-metadata restoration**: Automatically restore settings from images

```mermaid
flowchart TD
    InfText[Infotext System]
    
    InfText --> Metadata[Image Metadata]
    InfText --> FilenamePattern[Filename Patterns]
    InfText --> PNGInfo[PNG Info Tab]
    
    Metadata --> PNGC[PNG Chunks]
    Metadata --> EXIF[EXIF Data]
    Metadata --> ParamsSaving[Parameters Saving]
    
    FilenamePattern --> Patterns[Pattern Tokens]
    FilenamePattern --> DatePatterns[Date/Time Patterns]
    FilenamePattern --> ModelPatterns[Model-related Patterns]
    
    PNGInfo --> ParamsExtraction[Extract Parameters]
    PNGInfo --> SendToUI[Send to UI]
    
    ParamsSaving --> TempDir[Temporary Files]
    TempDir --> CleanupOnStart[Cleanup on Start]
    
    ParamsSaving --writes to--> ImageIO[Image I/O module]
    ImageIO --> SavePNG[Save PNG]
    ImageIO --> SaveJPG[Save JPG]
    ImageIO --> TmpStorage[Temporary Storage]
```

Sources: [modules/ui_tempdir.py:1-101](), [README.md:41-47]()

## Performance Optimization Features

The web UI includes numerous optimizations for various hardware setups:

- **VRAM usage modes**: Full, Balanced, Low VRAM options
- **Precision control**: Full precision, half precision, and mixed precision options
- **Attention optimization methods**: Various cross-attention optimizations
- **Memory efficient extensions**: xformers, sub-quadratic attention, etc.
- **Batching optimizations**: Batch prompts, conditional/unconditional batching

### Hardware Support

- **NVIDIA GPU support**: Optimized for CUDA devices
- **AMD GPU support**: ROCm support for AMD graphics cards
- **Intel GPUs**: Support for Intel GPUs via DirectML/IPEX
- **Apple Silicon**: Support for M1/M2 Macs with Metal
- **CPU fallback**: Can run on CPU-only systems

```mermaid
flowchart TD
    OptimizationSystem[Performance Optimization System]
    
    OptimizationSystem --> VRAMUsage[VRAM Usage Modes]
    OptimizationSystem --> PrecisionOpts[Precision Options]
    OptimizationSystem --> AttentionOpts[Attention Optimizations]
    OptimizationSystem --> BatchingOpts[Batching Options]
    OptimizationSystem --> HardwareSupport[Hardware Support]
    
    VRAMUsage --> FullVRAM[Full VRAM]
    VRAMUsage --> MedVRAM[Med VRAM]
    VRAMUsage --> LowVRAM[Low VRAM]
    
    PrecisionOpts --> FP32[Full Precision]
    PrecisionOpts --> FP16[Half Precision]
    PrecisionOpts --> BF16[BF16 Precision]
    PrecisionOpts --> FP8[FP8 Support]
    
    AttentionOpts --> Xformers[Xformers]
    AttentionOpts --> SDP[Scaled Dot Product]
    AttentionOpts --> InvokeAI[InvokeAI Attention]
    AttentionOpts --> DoggettxOpt[Doggettx Optimization]
    
    BatchingOpts --> CondUncond[Cond/Uncond Batching]
    BatchingOpts --> PromptBatch[Prompt Batching]
    
    HardwareSupport --> NVIDIA[NVIDIA GPUs]
    HardwareSupport --> AMD[AMD GPUs]
    HardwareSupport --> Intel[Intel GPUs]
    HardwareSupport --> Apple[Apple Silicon]
    HardwareSupport --> CPU[CPU]
```

Sources: [README.md:38-39](), [README.md:72-80](), [README.md:97-101](), [CHANGELOG.md:42-51](), [CHANGELOG.md:284-286]()

## UI Features and Customization

The web UI includes numerous features to enhance the user experience:

- **Live preview**: See generation progress in real-time
- **Theme system**: Customize UI appearance
- **Tooltips**: Helpful mouseover hints for UI elements
- **Parameter editor**: Fine-tune generation parameters
- **Responsive design**: Works on desktop and mobile devices
- **Keyboard shortcuts**: Quick access to common functions

```mermaid
flowchart TD
    UI[User Interface Features]
    
    UI --> Preview[Live Preview]
    UI --> ThemeSystem[Theme System]
    UI --> LayoutCustomization[Layout Customization]
    UI --> InteractiveElements[Interactive Elements]
    
    Preview --> FullPreview[Full Preview]
    Preview --> TAESD[TAESD Preview]
    Preview --> ProgressBar[Progress Bar]
    
    ThemeSystem --> GradioThemes[Gradio Themes]
    ThemeSystem --> CustomColors[Custom Colors]
    
    LayoutCustomization --> ResizeHandles[Resize Handles]
    LayoutCustomization --> ReorderTabs[Reorder Tabs]
    LayoutCustomization --> QuickSettings[Quicksettings]
    
    InteractiveElements --> DragDrop[Drag & Drop]
    InteractiveElements --> ImageViewer[Image Viewer]
    InteractiveElements --> KeyboardShortcuts[Keyboard Shortcuts]
```

Sources: [README.md:53-55](), [CHANGELOG.md:601-602](), [CHANGELOG.md:630-633]()

## Table of Supported Model Types

| Model Type | Formats | Description |
|------------|---------|-------------|
| SD Checkpoints | .ckpt, .safetensors | Main diffusion models |
| VAE | .pt, .ckpt, .safetensors | Variational Autoencoders for latent encoding/decoding |
| LoRA | .safetensors, .pt | Low-Rank Adaptation models for fine-tuning |
| Hypernetworks | .pt, .safetensors | Secondary networks that modify SD model behavior |
| Textual Inversions | .pt, .safetensors | Embeddings that represent specific concepts |
| LyCORIS | .safetensors | Extended LoRA format with additional capabilities |
| SDXL | .safetensors, .ckpt | Stable Diffusion XL models |
| Inpainting Models | .safetensors, .ckpt | Specialized models for inpainting tasks |
| Upscalers | Various | Models for image upscaling |
| GFPGAN/CodeFormer | .pth | Face restoration models |

Sources: [README.md:59-92](), [CHANGELOG.md:283-286](), [CHANGELOG.md:590-596]()

## System Architecture Overview

```mermaid
flowchart TD
    User --> WebUI
    WebUI --> CoreSystems
    WebUI --> AuxillarySystems
    WebUI --> ExtensionSystem
    
    subgraph CoreSystems
        ImageGenerationPipeline[Image Generation Pipeline]
        ModelManagement[Model Management]
        SamplerSystem[Sampler System]
        VAESystem[VAE System]
        ConfigSystem[Configuration System]
    end
    
    subgraph AuxillarySystems
        ImageIO[Image I/O]
        Infotext[Infotext/Metadata]
        ExtraNetworks[Extra Networks UI]
        ProgressTracking[Progress Tracking]
        Training[Training Functions]
    end
    
    subgraph ExtensionSystem
        Scripts[Scripts]
        APIExtensions[API Extensions]
        UIExtensions[UI Extensions]
        ModelExtensions[Model Extensions]
    end
    
    ImageGenerationPipeline --> ModelManagement
    ImageGenerationPipeline --> SamplerSystem
    ImageGenerationPipeline --> VAESystem
    ImageGenerationPipeline --> ImageIO
    
    ModelManagement --> ExtraNetworks
    
    ExtensionSystem --> CoreSystems
    ExtensionSystem --> AuxillarySystems
    
    API[API Layer] --> CoreSystems
    API --> AuxillarySystems
    API --> ExtensionSystem
    
    User --> API
```

Sources: [webui.py:1-162](), [README.md:6-95]()

---

# Page: System Requirements

# System Requirements

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [environment-wsl2.yaml](environment-wsl2.yaml)
- [extensions-builtin/LDSR/vqvae_quantize.py](extensions-builtin/LDSR/vqvae_quantize.py)
- [launch.py](launch.py)
- [modules/cmd_args.py](modules/cmd_args.py)
- [requirements.txt](requirements.txt)
- [requirements_versions.txt](requirements_versions.txt)
- [webui-macos-env.sh](webui-macos-env.sh)
- [webui-user.bat](webui-user.bat)
- [webui-user.sh](webui-user.sh)
- [webui.bat](webui.bat)
- [webui.sh](webui.sh)

</details>



This document outlines the hardware and software requirements for running the Stable Diffusion Web UI. It covers the minimum and recommended specifications for different devices and operating systems to ensure optimal performance. For installation instructions, see [Installation and Setup](#2).

## 1. Hardware Requirements

Running Stable Diffusion Web UI effectively requires specific hardware capabilities, particularly for GPU acceleration.

### 1.1 Minimum Requirements

| Component | Minimum Requirements | Recommended |
|-----------|----------------------|-------------|
| CPU | Any x86-64 compatible CPU | 4+ core CPU |
| RAM | 8GB | 16GB or more |
| GPU | 4GB VRAM (NVIDIA or AMD) | 8GB+ VRAM |
| Storage | 10GB free space | 20GB+ free space |

### 1.2 GPU Compatibility

Stable Diffusion Web UI supports the following GPU configurations:

```mermaid
flowchart TD
    subgraph "GPU Support"
        NVIDIA[NVIDIA GPUs]
        AMD[AMD GPUs]
        Intel[Intel GPUs/NPUs]
        CPU[CPU-only Mode]
        
        NVIDIA --> CUDA[CUDA Support]
        AMD --> ROCM[ROCm Support]
        Intel --> IPEX[Intel XPU]
        
        CUDA --> PT_CUDA[PyTorch with CUDA]
        ROCM --> PT_ROCM[PyTorch with ROCm]
        IPEX --> PT_IPEX[PyTorch with IPEX]
        CPU --> PT_CPU[PyTorch CPU]
        
        PT_CUDA --> STABLE[Stable Diffusion Web UI]
        PT_ROCM --> STABLE
        PT_IPEX --> STABLE
        PT_CPU --> STABLE
    end
```

**NVIDIA GPUs**: Best supported with CUDA acceleration. Models require different amounts of VRAM:
- 4GB: Can run with optimization flags (`--lowvram` or `--medvram`)
- 6GB: Can run most models with some optimizations
- 8GB+: Recommended for comfortable use with most models

**AMD GPUs**: Supported through ROCm
- Detected AMD GPU architectures in code: Navi 1, Navi 2, Navi 3, Renoir
- Special handling for certain AMD GPUs is defined in [webui.sh:132-165]()

**Intel GPUs/NPUs**: Experimental support through IPEX

**CPU-only mode**: Available but extremely slow for image generation

Sources: [webui.sh:131-175](), [modules/cmd_args.py:74-75]()

## 2. Software Requirements

### 2.1 Operating System Support

```mermaid
flowchart TD
    OS[Operating Systems]
    Windows[Windows]
    Linux[Linux]
    MacOS[macOS]
    
    OS --> Windows
    OS --> Linux
    OS --> MacOS
    
    Windows --> WinLaunch[webui.bat]
    Linux --> LinuxLaunch[webui.sh]
    MacOS --> MacLaunch[webui-macos-env.sh]
    
    WinLaunch --> Python[Python 3.7-3.10]
    LinuxLaunch --> Python
    MacLaunch --> Python
    
    Python --> Torch[PyTorch]
    Torch --> SDWEBUI[Stable Diffusion Web UI]
```

- **Windows**: Fully supported
- **Linux**: Fully supported (tested on Debian/Ubuntu, Fedora, openSUSE)
- **macOS**: Supported with specific optimizations for Apple Silicon and Intel Macs

Sources: [webui.bat](), [webui.sh:94-96](), [webui-macos-env.sh]()

### 2.2 Python Requirements

- Python 3.10 recommended (referenced in [webui.sh:47]() and [environment-wsl2.yaml:6]())
- Python 3.7-3.11 should be compatible, but 3.10 is preferred
- Virtual environment is created automatically unless disabled

### 2.3 Core Dependencies

The application depends on several key Python packages:

| Package | Version | Purpose |
|---------|---------|---------|
| torch | Compatible with GPU | Core ML framework |
| torchvision | Compatible with torch | Image processing utilities |
| transformers | 4.30.2 | Handles text models/processing |
| safetensors | 0.4.2 | Safe model loading |
| accelerate | 0.21.0 | Optimization utilities |
| gradio | 3.41.2 | Web interface framework |
| numpy | 1.26.2 | Numerical operations |

For the complete list of dependencies, see [requirements_versions.txt]() which contains specific version constraints.

Sources: [requirements_versions.txt](), [requirements.txt]()

## 3. Memory Optimization Options

Stable Diffusion Web UI provides several command-line arguments to optimize memory usage for different hardware configurations:

```mermaid
flowchart LR
    VRAMOptions[Memory Management Options]
    Normal[Default Mode]
    MedVRAM[--medvram]
    LowVRAM[--lowvram]
    LowRAM[--lowram]
    
    VRAMOptions --> Normal
    VRAMOptions --> MedVRAM
    VRAMOptions --> LowVRAM
    VRAMOptions --> LowRAM
    
    Normal --> FullPerf[Full Performance\n8GB+ VRAM]
    MedVRAM --> MedPerf[Medium Performance\n6GB+ VRAM]
    LowVRAM --> LowPerf[Low Performance\n4GB+ VRAM]
    LowRAM --> RAMOpt[RAM Optimization\nSacrifices RAM for VRAM]
```

- **Default**: Uses all available VRAM for optimal performance
- **--medvram**: Sacrifices some speed for lower VRAM usage
- **--lowvram**: Greatly reduces VRAM requirements at significant performance cost
- **--lowram**: Optimizes system RAM usage (loads model weights to VRAM instead of RAM)

Additional optimization flags:
- `--opt-split-attention`: Alternative attention optimization
- `--xformers`: Uses xformers library for efficient attention computation (requires compatible GPU)
- `--opt-sdp-attention`: Uses scaled dot product attention on PyTorch 2.0+

Sources: [modules/cmd_args.py:39-45](), [modules/cmd_args.py:59-72]()

## 4. Platform-Specific Considerations

### 4.1 Windows

- Launched through `webui.bat`
- Python is automatically detected or can be specified in `webui-user.bat`
- Virtual environment is created in the `venv` directory by default

Sources: [webui.bat](), [webui-user.bat]()

### 4.2 Linux

- Launched through `webui.sh`
- Automatically attempts to use TCMalloc for better memory management if available
- Special handling for AMD GPUs based on architecture
- Python 3.10 is preferred by default
- Cannot be run as root by default (can override with `-f` flag)

Sources: [webui.sh](), [webui-user.sh]()

### 4.3 macOS

- Special optimizations for macOS in `webui-macos-env.sh`
- Default command-line arguments: `--skip-torch-cuda-test --upcast-sampling --no-half-vae --use-cpu interrogate`
- Different PyTorch installations for Apple Silicon vs Intel Macs:
  - Apple Silicon: `torch==2.3.1 torchvision==0.18.1`
  - Intel: `torch==2.1.2 torchvision==0.16.2`

Sources: [webui-macos-env.sh]()

## 5. Checking System Compatibility

The Web UI includes a system information dump feature that can help diagnose compatibility issues:

```
python launch.py --dump-sysinfo
```

This generates a JSON file with system information that can be shared for troubleshooting.

Sources: [launch.py:27-33]()

## 6. Common System Configurations

| Configuration | VRAM | RAM | Launch Parameters |
|---------------|------|-----|------------------|
| High-end | 12GB+ | 16GB+ | Default or `--xformers` |
| Mid-range | 8GB | 16GB | `--xformers` or `--medvram` |
| Low-end GPU | 4-6GB | 8GB+ | `--lowvram --opt-split-attention` |
| CPU-only | N/A | 16GB+ | `--use-cpu all --no-half` |
| macOS | N/A | 16GB+ | Default macOS parameters |

Sources: [modules/cmd_args.py](), [webui-macos-env.sh]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [environment-wsl2.yaml](environment-wsl2.yaml)
- [extensions-builtin/LDSR/vqvae_quantize.py](extensions-builtin/LDSR/vqvae_quantize.py)
- [launch.py](launch.py)
- [modules/cmd_args.py](modules/cmd_args.py)
- [requirements.txt](requirements.txt)
- [requirements_versions.txt](requirements_versions.txt)
- [webui-macos-env.sh](webui-macos-env.sh)
- [webui-user.bat](webui-user.bat)
- [webui-user.sh](webui-user.sh)
- [webui.bat](webui.bat)
- [webui.py](webui.py)
- [webui.sh](webui.sh)

</details>



This document provides detailed instructions for installing and configuring the Stable Diffusion Web UI on various operating systems and hardware configurations. It covers prerequisites, installation methods, and essential configuration options to get the interface up and running correctly.

For information about system requirements, see [System Requirements](#1.2).

## Quick Installation Guide

The Stable Diffusion Web UI offers installation methods for all major platforms. Choose the appropriate method for your system.

### Windows

```mermaid
flowchart TD
    A[Install Requirements] --> B[Download Repository]
    B --> C[Run Launcher Script]
    
    subgraph Requirements
    A1[Python 3.10.6] --> A
    A2[Git] --> A
    end
    
    subgraph Installation Methods
    C1[Automatic: Run webui-user.bat] --> C
    C2[Release Package: Download zip] --> C
    end
    
    C --> D[Web UI Opens in Browser]
```

1. **Prerequisites:**
   - Install [Python 3.10.6](https://www.python.org/downloads/release/python-3106/) (check "Add Python to PATH")
   - Install [Git](https://git-scm.com/download/win)

2. **Automatic Installation:**
   - Clone the repository: `git clone https://github.com/AUTOMATIC1111/stable-diffusion-webui.git`
   - Run `webui-user.bat` as a normal (non-administrator) user

3. **Using the Release Package:**
   - Download `sd.webui.zip` from the [releases page](https://github.com/AUTOMATIC1111/stable-diffusion-webui/releases/tag/v1.0.0-pre)
   - Extract the contents
   - Run `update.bat` to update to the latest version
   - Run `run.bat` to start the web UI

Sources: [README.md:107-118](), [webui.bat:1-99]()

### Linux

```mermaid
flowchart TD
    A[Install Dependencies] --> B[Download Repository]
    B --> C[Run Launcher Script]
    
    subgraph Dependencies
    A1[Python 3.10+] --> A
    A2[Git] --> A
    A3[System Libraries] --> A
    end
    
    C --> D[Web UI Opens in Browser]
```

1. **Install Dependencies:**
   ```bash
   # Debian-based:
   sudo apt install wget git python3 python3-venv libgl1 libglib2.0-0
   # Red Hat-based:
   sudo dnf install wget git python3 gperftools-libs libglvnd-glx
   # openSUSE-based:
   sudo zypper install wget git python3 libtcmalloc4 libglvnd
   # Arch-based:
   sudo pacman -S wget git python3
   ```

2. **Getting the Web UI:**
   - Option 1: Download the script and run it:
     ```bash
     wget -q https://raw.githubusercontent.com/AUTOMATIC1111/stable-diffusion-webui/master/webui.sh
     bash webui.sh
     ```
   - Option 2: Clone the repository:
     ```bash
     git clone https://github.com/AUTOMATIC1111/stable-diffusion-webui
     cd stable-diffusion-webui
     bash webui.sh
     ```

Sources: [README.md:119-158](), [webui.sh:1-305]()

### macOS (including Apple Silicon)

1. **Run the Installation Script:**
   - Clone the repository: `git clone https://github.com/AUTOMATIC1111/stable-diffusion-webui.git`
   - Run `bash webui.sh`
   - The script automatically detects Apple Silicon and configures suitable PyTorch versions

2. **Default Configuration:** 
   - The script automatically sets necessary optimizations for macOS, including:
     - `--skip-torch-cuda-test`
     - `--upcast-sampling`
     - `--no-half-vae`
     - `--use-cpu interrogate`
   - Sets the proper PyTorch version based on Intel/ARM architecture

Sources: [README.md:159-161](), [webui-macos-env.sh:1-18]()

## System Architecture and Startup Sequence

### Initialization and Launch Process

```mermaid
sequenceDiagram
    participant User
    participant Script as webui-user.bat/sh
    participant Launch as launch.py
    participant WebUI as webui.py
    participant Initialize as initialize.py
    participant Environment as prepare_environment()
    participant Models as sd_models.py
    
    User->>Script: Run startup script
    Script->>Launch: Execute launch.py
    Launch->>Environment: prepare_environment()
    Note over Environment: Install dependencies<br>Set up Python environment<br>Check for updates
    Environment-->>Launch: Environment ready
    Launch->>WebUI: start()
    WebUI->>Initialize: initialize()
    Initialize->>Models: list_models()
    Initialize->>Models: select_checkpoint()
    WebUI->>WebUI: Create UI/API
    WebUI-->>User: Open browser with UI
```

The startup sequence involves:

1. The user executes a platform-specific launcher script (`webui-user.bat` or `webui.sh`)
2. The launcher prepares the Python environment and executes `launch.py`
3. `launch.py` calls `prepare_environment()` to set up dependencies
4. `webui.py` initializes the application, loads models, and creates the UI or API

Sources: [launch.py:1-48](), [webui.py:1-162]()

## Configuration Options

### Launch Arguments

The Web UI supports numerous command-line arguments to customize its behavior. You can specify these in the `webui-user.bat` (Windows) or `webui-user.sh` (Linux/macOS) files.

#### Common Launch Arguments

| Argument | Description |
|----------|-------------|
| `--xformers` | Enable xformers for cross attention layers (improves performance) |
| `--medvram` | Optimize for medium VRAM usage |
| `--lowvram` | Optimize for low VRAM usage |
| `--precision [full/half/autocast]` | Set model precision |
| `--no-half` | Don't use half precision |
| `--port [number]` | Specify custom port (default: 7860) |
| `--share` | Create a public URL using Gradio |
| `--listen` | Make the server listen on network connections |
| `--api` | Enable the API |
| `--theme [light/dark]` | Set UI theme |

Example of setting arguments in `webui-user.sh`:
```bash
export COMMANDLINE_ARGS="--medvram --xformers --theme dark"
```

For a complete list of available arguments, see [Launch Options](#2.1).

Sources: [cmd_args.py:1-129](), [webui-user.sh:1-49](), [webui-user.bat:1-9]()

### Environment Variables

You can customize the Web UI behavior using environment variables in the user script files.

#### Key Environment Variables

| Variable | Description |
|----------|-------------|
| `PYTHON` | Python executable to use |
| `GIT` | Git executable to use |
| `VENV_DIR` | Directory for Python virtual environment |
| `TORCH_COMMAND` | Custom PyTorch installation command |
| `COMMANDLINE_ARGS` | Arguments passed to the Web UI |
| `REQS_FILE` | Requirements file to use (`requirements.txt` or `requirements_versions.txt`) |

Sources: [webui-user.sh:1-49](), [webui.sh:14-65](), [webui-user.bat:1-9](), [webui.bat:1-99]()

## Virtual Environment Setup

The launcher scripts automatically create and manage a Python virtual environment for the Web UI to ensure correct dependencies without interfering with your system Python installation.

```mermaid
flowchart TD
    A[Check venv_dir setting] -->|venv_dir specified| B[Look for existing venv]
    A -->|venv_dir="-"| C[Skip venv creation]
    B -->|Exists| D[Activate venv]
    B -->|Not found| E[Create new venv]
    E --> F[Install/upgrade pip]
    F --> D
    D --> G[Install dependencies]
    C --> G
    G --> H[Launch application]
```

To disable the virtual environment, you can:
- In Linux/macOS: Set `venv_dir="-"` in `webui-user.sh`
- In Windows: Set `VENV_DIR="-"` in `webui-user.bat`

Sources: [webui.sh:26-236](), [webui.bat:30-53]()

## Dependencies and Requirements

The Web UI requires several Python packages to function properly. These are listed in the requirements files:

- `requirements.txt`: General package requirements without version constraints
- `requirements_versions.txt`: Exact version requirements for reproducible environments

Key dependencies include:

| Package | Purpose |
|---------|---------|
| torch | PyTorch for deep learning operations |
| transformers | Hugging Face Transformers for text processing |
| gradio | Web interface framework |
| accelerate | Hugging Face Accelerate for model optimization |
| safetensors | Safe tensor serialization format |
| numpy | Numerical computing |
| Pillow | Image processing |
| fastapi | API support |

The installation scripts automatically install the appropriate version of PyTorch based on your hardware detection.

Sources: [requirements.txt:1-34](), [requirements_versions.txt:1-36]()

## Hardware-Specific Configurations

The installation process detects your hardware and applies appropriate optimizations:

### NVIDIA GPUs
- Default configuration works well with NVIDIA GPUs
- `--xformers` option is recommended for improved performance

### AMD GPUs
- Special PyTorch versions are automatically selected based on GPU model
- ROCM-specific optimizations are applied
- For Navi 1 GPUs: `HSA_OVERRIDE_GFX_VERSION=10.3.0` is set automatically

### CPU-only systems
- Use `--use-cpu all --no-half` to run on CPU only
- Performance will be significantly slower than GPU acceleration

### Apple Silicon
- Automatically configures MPS (Metal Performance Shaders) acceleration
- Sets appropriate PyTorch versions for Intel or ARM architecture

Sources: [webui.sh:128-177](), [webui-macos-env.sh:1-18]()

## Troubleshooting Installation Issues

### Common Problems

1. **Python version issues**
   - Use Python 3.10.6 for best compatibility
   - Newer versions may not work with all torch dependencies

2. **CUDA compatibility**
   - If you see CUDA errors, try updating your GPU drivers
   - Use `--skip-torch-cuda-test` to bypass CUDA testing

3. **Memory issues**
   - If you get "out of memory" errors, try using `--medvram` or `--lowvram`
   - For extreme cases, enable `--lowram` option

4. **Package installation failures**
   - Try running with `--reinstall-torch` or `--reinstall-xformers`
   - On Windows, temporary antivirus disabling might help during installation

For more comprehensive troubleshooting, see [Troubleshooting](#10).

Sources: [cmd_args.py:1-129](), [launch.py:1-48](), [README.md:95-161]()

## What's Next?

After successful installation, the Web UI will automatically download a default Stable Diffusion model (if none are present) and open in your default browser. You can now:

1. Start generating images using the text-to-image interface
2. Install extensions to enhance functionality
3. Add additional models to your models directory

For detailed information on using the Web UI interface, refer to [Web UI Guide](#3).

---

# Page: Launch Options

# Launch Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [launch.py](launch.py)
- [modules/cmd_args.py](modules/cmd_args.py)
- [modules/errors.py](modules/errors.py)
- [modules/launch_utils.py](modules/launch_utils.py)
- [modules/paths.py](modules/paths.py)
- [modules/sysinfo.py](modules/sysinfo.py)
- [requirements.txt](requirements.txt)
- [requirements_versions.txt](requirements_versions.txt)

</details>



This page documents the command-line arguments and launch options available for the Stable Diffusion Web UI. These options control how the application starts, configures resources, enables features, and establishes network connectivity. For information about environment configuration, see [Environment Configuration](#2.2).

## Launch Process Overview

The Web UI launch process consists of several stages, from parsing command-line arguments to starting either the web interface or API server.

```mermaid
sequenceDiagram
    participant User
    participant launch as launch.py
    participant launch_utils as launch_utils.py
    participant cmd_args as cmd_args.py
    participant env as Environment
    participant webui as webui.py
    
    User->>launch: Execute script with arguments
    launch->>cmd_args: Parse arguments
    Note over cmd_args: Define all available options
    
    launch->>launch_utils: prepare_environment()
    activate launch_utils
    launch_utils->>launch_utils: check_python_version()
    launch_utils->>launch_utils: Install torch (if needed)
    launch_utils->>launch_utils: Install requirements
    launch_utils->>launch_utils: Clone repositories
    launch_utils->>launch_utils: run_extensions_installers()
    deactivate launch_utils
    
    launch->>launch_utils: start()
    activate launch_utils
    
    launch_utils->>webui: Import module
    
    alt --nowebui flag present
        launch_utils->>webui: api_only()
        webui->>User: Start API server
    else No --nowebui flag
        launch_utils->>webui: webui()
        webui->>User: Start web interface
    end
    deactivate launch_utils
```

Sources: [launch.py:27-48](), [modules/launch_utils.py:463-469]()

## Command-Line Arguments

Command-line arguments are defined in `modules/cmd_args.py` and can be passed directly when launching the script. Arguments can be provided in two ways:

1. Directly on the command line: `python launch.py --argument1 --argument2 value2`
2. Via the `COMMANDLINE_ARGS` environment variable

### Core Launch Arguments

These arguments control fundamental aspects of the startup process.

| Argument | Description |
|----------|-------------|
| `--skip-python-version-check` | Bypasses Python version compatibility check |
| `--skip-torch-cuda-test` | Skips checking if CUDA is working properly with PyTorch |
| `--skip-prepare-environment` | Skips the preparation of environment (installing packages, etc.) |
| `--precision {full,half,autocast}` | Sets computation precision mode |
| `--upcast-sampling` | Upcast sampling to higher precision for better quality |
| `--no-half` | Prevents model from being switched to 16-bit floats |
| `--no-half-vae` | Prevents VAE model from being switched to 16-bit floats |
| `--skip-install` | Skips installation of packages |
| `--data-dir` | Sets base path for all user data storage |
| `--reinstall-torch` | Forces reinstallation of torch |
| `--reinstall-xformers` | Forces reinstallation of xformers |
| `--update-check` | Checks for updates at startup |
| `--dump-sysinfo` | Dumps system information to a JSON file and exits |

Sources: [modules/cmd_args.py:6-128](), [modules/launch_utils.py:367-446]()

### Hardware and Optimization Arguments

These arguments configure hardware usage and performance optimizations.

| Argument | Description |
|----------|-------------|
| `--xformers` | Enables xformers for cross-attention layers |
| `--force-enable-xformers` | Forces xformers even if compatibility checks fail |
| `--xformers-flash-attention` | Enables xformers with Flash Attention for SD2.x models |
| `--opt-channelslast` | Changes memory type for stable diffusion to channels last |
| `--medvram` | Enables optimizations for medium VRAM usage (sacrifices some speed) |
| `--lowvram` | Enables optimizations for low VRAM usage (significantly slower) |
| `--lowram` | Loads model weights into VRAM instead of RAM |
| `--opt-split-attention` | Prefers Doggettx's cross-attention optimization |
| `--opt-sub-quad-attention` | Prefers sub-quadratic cross-attention optimization |
| `--opt-split-attention-invokeai` | Prefers InvokeAI's cross-attention optimization |
| `--opt-sdp-attention` | Prefers scaled dot product attention (requires PyTorch 2.*) |
| `--opt-sdp-no-mem-attention` | Like above, but without memory efficient attention |
| `--disable-opt-split-attention` | Disables cross-attention optimizations |
| `--use-cpu` | Uses CPU for specified modules instead of GPU |
| `--disable-nan-check` | Disables checking for NaN outputs |
| `--use-ipex` | Uses Intel XPU as torch device |
| `--device-id` | Selects specific CUDA device |

Sources: [modules/cmd_args.py:58-107](), [modules/launch_utils.py:381-397]()

### Network and API Arguments

These arguments configure network connectivity and API settings.

```mermaid
flowchart TB
    Launch[launch.py] --> CMDArgs[cmd_args.py]
    
    subgraph "Network Configuration"
        Listen["--listen\nRespond to network requests"]
        Port["--port\nSpecify server port"]
        Share["--share\nShare via gradio.app"]
        Ngrok["--ngrok\nShare via ngrok"]
        CORS1["--cors-allow-origins\nSet CORS origins"]
        CORS2["--cors-allow-origins-regex\nCORS regex pattern"]
        TLS1["--tls-keyfile\nTLS private key file"]
        TLS2["--tls-certfile\nTLS certificate file"]
        ServerName["--server-name\nSet hostname"]
    end
    
    subgraph "API Configuration"
        API["--api\nEnable API alongside UI"]
        NoWebUI["--nowebui\nAPI only, no UI"]
        APIAuth["--api-auth\nUsername:password for API"]
        APILog["--api-log\nLog all API requests"]
        APIServer["--api-server-stop\nEnable server control via API"]
    end
    
    subgraph "Gradio UI Configuration"
        GradioAuth["--gradio-auth\nUsername:password for UI"]
        GradioAuthPath["--gradio-auth-path\nAuth file path"]
        GradioDebug["--gradio-debug\nEnable gradio debug mode"]
        GradioQueue["--gradio-queue\nEnable gradio queue (default)"]
        NoGradioQueue["--no-gradio-queue\nDisable queue, use HTTP"]
        Subpath["--subpath\nCustomize gradio subpath"]
        Autolaunch["--autolaunch\nOpen browser automatically"]
    end

    CMDArgs --> Network
    CMDArgs --> API
    
    API Configuration --> start[start()]
    Network Configuration --> start
    Gradio UI Configuration --> start
    
    start --> WebUI[webui.py]
```

| Argument | Description |
|----------|-------------|
| `--listen` | Makes the server listen to network connections |
| `--port` | Specifies which port to use (default: 7860) |
| `--share` | Creates a public URL via gradio.app |
| `--ngrok` | Creates a public URL via ngrok (requires auth token) |
| `--api` | Enables API alongside the web UI |
| `--nowebui` | Runs only the API server without web UI |
| `--api-auth` | Sets username:password for API access |
| `--api-log` | Logs all API requests |
| `--gradio-auth` | Sets username:password for web UI access |
| `--gradio-auth-path` | Path to file containing auth credentials |
| `--cors-allow-origins` | Sets allowed CORS origins (comma-separated) |
| `--cors-allow-origins-regex` | Sets allowed CORS origins as regex |
| `--tls-keyfile` | Path to TLS private key file |
| `--tls-certfile` | Path to TLS certificate file |
| `--server-name` | Sets server hostname (default: localhost) |
| `--timeout-keep-alive` | Sets timeout_keep_alive for uvicorn (default: 30) |
| `--subpath` | Customizes subpath for gradio (useful with reverse proxy) |

Sources: [modules/cmd_args.py:77-128](), [modules/launch_utils.py:463-469]()

### Model Loading Arguments

These arguments control which models are loaded and how they're configured.

| Argument | Description |
|----------|-------------|
| `--ckpt` | Path to specific checkpoint file to load |
| `--ckpt-dir` | Directory containing model checkpoints |
| `--vae-dir` | Directory containing VAE files |
| `--vae-path` | Specific VAE checkpoint to use |
| `--config` | Path to config file for model construction |
| `--no-download-sd-model` | Prevents downloading default model if none found |
| `--models-dir` | Base directory for models storage |
| `--ui-debug-mode` | Skips loading model to quickly launch UI |
| `--skip-load-model-at-start` | Skips loading model at startup (API only) |

Sources: [modules/cmd_args.py:22-29](), [modules/cmd_args.py:99-126]()

### Extension Arguments

These arguments control how extensions are loaded and managed.

| Argument | Description |
|----------|-------------|
| `--allow-code` | Allows custom script execution from the web UI |
| `--disable-all-extensions` | Disables all extensions completely |
| `--disable-extra-extensions` | Disables all extensions except built-in ones |
| `--enable-insecure-extension-access` | Enables extensions tab regardless of settings |
| `--update-all-extensions` | Updates all extensions at startup |

Sources: [modules/cmd_args.py:38-52](), [modules/cmd_args.py:123-124](), [modules/launch_utils.py:440-442]()

### UI Customization Arguments

These arguments affect the user interface appearance and behavior.

| Argument | Description |
|----------|-------------|
| `--theme` | Sets light or dark theme |
| `--use-textbox-seed` | Uses textbox for seeds instead of slider |
| `--disable-console-progressbars` | Disables progress bars in console |
| `--no-progressbar-hiding` | Shows progress bar in UI (may affect performance) |
| `--freeze-settings` | Disables editing all settings globally |
| `--freeze-settings-in-sections` | Disables editing specific settings sections |
| `--freeze-specific-settings` | Disables editing specific individual settings |
| `--ui-config-file` | Path to UI configuration file |
| `--ui-settings-file` | Path to UI settings file |
| `--gradio-debug` | Launches gradio with debug option |
| `--no-prompt-history` | Disables prompt history feature |
| `--styles-file` | Path to styles file (can specify multiple) |
| `--autolaunch` | Opens browser automatically at startup |
| `--hide-ui-dir-config` | Hides directory configuration in web UI |

Sources: [modules/cmd_args.py:80-128]()

## Environment Variables

Several environment variables can influence the launch process:

| Environment Variable | Description | Default Value |
|----------------------|-------------|---------------|
| `GIT` | Path to git executable | "git" |
| `INDEX_URL` | PyPI index URL for pip | "" |
| `TORCH_INDEX_URL` | PyTorch package index | "https://download.pytorch.org/whl/cu121" |
| `TORCH_COMMAND` | Command to install torch | "pip install torch==2.1.2 torchvision==0.16.2 --extra-index-url {torch_index_url}" |
| `REQS_FILE` | Requirements file to use | "requirements_versions.txt" |
| `XFORMERS_PACKAGE` | Xformers package to install | "xformers==0.0.23.post1" |
| `CLIP_PACKAGE` | CLIP package source | GitHub URL |
| `OPENCLIP_PACKAGE` | OpenCLIP package source | GitHub URL |
| `WEBUI_LAUNCH_LIVE_OUTPUT` | Whether to print command output | "0" |

Sources: [modules/launch_utils.py:23-33](), [modules/launch_utils.py:318-348](), [modules/sysinfo.py:13-35]()

## Launch Process Details

### Preparation Phase

During startup, the system performs several preparation steps:

1. Checks Python version compatibility
2. Installs or verifies torch and other dependencies
3. Clones necessary repositories
4. Installs requirements from the requirements file
5. Runs extension installers

This preparation phase can be customized with various arguments or skipped entirely with `--skip-prepare-environment`.

```mermaid
flowchart TB
    Start[launch.py main()] --> Check{--skip-prepare-environment?}
    Check -->|Yes| Skip[Skip environment preparation]
    Check -->|No| PrepareEnv[prepare_environment()]
    
    subgraph "prepare_environment()"
        PyCheck[Check Python version]
        TorchInstall[Install torch if needed]
        CloneRepos[Clone repositories]
        InstallReqs[Install requirements]
        ExtInstall[Run extension installers]
    end
    
    PrepareEnv --> PyCheck
    PyCheck --> TorchInstall
    TorchInstall --> CloneRepos
    CloneRepos --> InstallReqs
    InstallReqs --> ExtInstall
    
    Skip --> TestFlag{--test-server?}
    ExtInstall --> TestFlag
    
    TestFlag -->|Yes| ConfigTest[configure_for_tests()]
    TestFlag -->|No| StartWebUI[start()]
    ConfigTest --> StartWebUI
    
    StartWebUI --> LaunchMode{--nowebui flag?}
    LaunchMode -->|Yes| APIOnly[webui.api_only()]
    LaunchMode -->|No| WebUI[webui.webui()]
```

Sources: [launch.py:27-46](), [modules/launch_utils.py:318-446]()

### Repository Management

During preparation, several repositories are cloned or updated:

| Repository | Purpose | Environment Variable for URL |
|------------|---------|------------------------------|
| stable-diffusion-webui-assets | UI assets | `ASSETS_REPO` |
| stable-diffusion-stability-ai | Stable Diffusion core | `STABLE_DIFFUSION_REPO` |
| generative-models | Stable Diffusion XL | `STABLE_DIFFUSION_XL_REPO` |
| k-diffusion | K-diffusion sampler | `K_DIFFUSION_REPO` |
| BLIP | BLIP for captioning | `BLIP_REPO` |

Each repository is cloned to a specific commit hash, which can be overridden with corresponding environment variables (e.g., `STABLE_DIFFUSION_COMMIT_HASH`).

Sources: [modules/launch_utils.py:348-358](), [modules/launch_utils.py:411-415]()

## Common Use Cases

### Basic Launch

For standard launch with default settings:
```
python launch.py
```

### Low VRAM Configuration
For systems with limited VRAM:
```
python launch.py --lowvram --medvram --opt-split-attention
```

### API Server Only
To run only the API server without web UI:
```
python launch.py --nowebui --api
```

### Public Access
To make the server accessible over the internet:
```
python launch.py --listen --port 7860 --share
```

### Enhanced Security
For setting up authentication:
```
python launch.py --gradio-auth username:password --api-auth username:password
```

### Developer Mode
For development purposes:
```
python launch.py --allow-code --gradio-debug --api
```

Sources: [modules/cmd_args.py:6-128](), [modules/launch_utils.py:463-469]()

## Command-Line vs Environment File Configuration

Launch options can be provided in two ways:
1. Command-line arguments when launching the script
2. Configuration in `webui-user.bat` (Windows) or `webui-user.sh` (Linux/Mac)

The configuration files allow for persistent settings without needing to specify arguments every time.

Example `webui-user.sh` content:
```bash
export COMMANDLINE_ARGS="--medvram --xformers --api"
```

Sources: [.gitignore:24-25]()

---

# Page: Environment Configuration

# Environment Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [environment-wsl2.yaml](environment-wsl2.yaml)
- [extensions-builtin/LDSR/vqvae_quantize.py](extensions-builtin/LDSR/vqvae_quantize.py)
- [launch.py](launch.py)
- [modules/cmd_args.py](modules/cmd_args.py)
- [modules/errors.py](modules/errors.py)
- [modules/launch_utils.py](modules/launch_utils.py)
- [modules/paths.py](modules/paths.py)
- [modules/sysinfo.py](modules/sysinfo.py)
- [requirements.txt](requirements.txt)
- [requirements_versions.txt](requirements_versions.txt)
- [webui-macos-env.sh](webui-macos-env.sh)
- [webui-user.bat](webui-user.bat)
- [webui-user.sh](webui-user.sh)
- [webui.bat](webui.bat)
- [webui.sh](webui.sh)

</details>



This page explains how the environment is configured for Stable Diffusion Web UI, including dependencies, Python packages, repositories, and hardware-specific optimizations. For information about command-line launch options, see [Launch Options](#2.1).

## Overview

The Stable Diffusion Web UI requires a properly configured environment with specific dependencies to run correctly. The environment configuration process:

1. Sets up the Python interpreter and virtual environment
2. Installs required Python packages and dependencies
3. Clones necessary repositories
4. Applies hardware-specific optimizations
5. Configures platform-specific settings

### Environment Configuration Flow

```mermaid
flowchart TD
    Start[Launch Script] --> CheckPython[Check Python Version]
    CheckPython --> PrepareDeps[Prepare Dependencies]
    PrepareDeps --> InstallTorch[Install PyTorch]
    InstallTorch --> TestGPU[Test GPU Availability]
    TestGPU --> InstallPackages[Install Required Packages]
    InstallPackages --> CloneRepos[Clone Repositories]
    CloneRepos --> ExtensionInstallers[Run Extension Installers]
    ExtensionInstallers --> Launch[Launch Application]
    
    UserConfig[User Configuration Files] -.-> Start
    EnvVars[Environment Variables] -.-> PrepareDeps
    CmdArgs[Command Line Arguments] -.-> Start
```

Sources: [launch.py:26-44](). [modules/launch_utils.py:318-447]().

## Configuration Methods

The Web UI environment can be configured through three primary methods, listed in order of precedence:

1. **Command-line arguments** - Override all other settings
2. **Environment variables** - Set default configurations
3. **User configuration files** - Provide persistent user settings

### Command-line Arguments

Key arguments for environment configuration include:

| Argument | Purpose |
|----------|---------|
| `--skip-prepare-environment` | Skip all environment preparation |
| `--skip-python-version-check` | Do not check Python version |
| `--skip-torch-cuda-test` | Skip testing CUDA capability |
| `--reinstall-torch` | Reinstall PyTorch even if already installed |
| `--reinstall-xformers` | Reinstall xformers even if already installed |
| `--skip-install` | Skip installation of packages |
| `--update-check` | Check for updates at startup |
| `--use-ipex` | Use Intel XPU as torch device |
| `--xformers` | Enable xformers for cross attention layers |

Sources: [modules/cmd_args.py:6-129](). [launch.py:26-44]().

### Environment Variables

Common environment variables that affect configuration:

| Variable | Purpose | Default Value |
|----------|---------|---------------|
| `TORCH_COMMAND` | Command to install PyTorch | `pip install torch==2.1.2 torchvision==0.16.2 --extra-index-url https://download.pytorch.org/whl/cu121` |
| `TORCH_INDEX_URL` | URL for PyTorch wheels | `https://download.pytorch.org/whl/cu121` |
| `REQS_FILE` | Requirements file to use | `requirements_versions.txt` |
| `XFORMERS_PACKAGE` | xformers package specification | `xformers==0.0.23.post1` |
| `GIT` | Git executable to use | `git` |
| `INDEX_URL` | PyPI index URL | Empty string |
| `COMMANDLINE_ARGS` | Additional command-line arguments | Platform-dependent |

Sources: [modules/launch_utils.py:23-26](). [modules/launch_utils.py:319-352](). [webui-macos-env.sh:1-18]().

### User Configuration Files

Platform-specific user configuration files:

- **Linux/macOS**: `webui-user.sh`
- **Windows**: `webui-user.bat`

These files define environment variables and settings that persist across launches. They are not overwritten during updates.

```mermaid
flowchart TD
    subgraph "User Configuration Files"
        webui-user.sh[webui-user.sh\n<i>Linux/macOS</i>]
        webui-user.bat[webui-user.bat\n<i>Windows</i>]
        webui-macos-env.sh[webui-macos-env.sh\n<i>macOS defaults</i>]
    end

    subgraph "Launch Scripts"
        webui.sh[webui.sh\n<i>Linux/macOS launcher</i>]
        webui.bat[webui.bat\n<i>Windows launcher</i>]
        launch.py[launch.py\n<i>Main Python launcher</i>]
        launch_utils.py[launch_utils.py\n<i>Core utility functions</i>]
    end

    webui-user.sh --> webui.sh
    webui-user.bat --> webui.bat
    webui-macos-env.sh --> webui.sh
    webui.sh --> launch.py
    webui.bat --> launch.py
    launch.py --> launch_utils.py
```

Sources: [webui-user.sh:1-49](). [webui-user.bat:1-9](). [webui.sh:18-23](). [webui.bat:3-7]().

## Dependency Management

The Web UI manages dependencies through several systems:

### Python Package Dependencies

The Web UI uses pinned package versions to ensure compatibility. Dependencies are specified in two files:

1. `requirements_versions.txt` - Contains exact package versions (preferred)
2. `requirements.txt` - Contains more flexible version specifications

Key dependencies include:

| Package | Purpose | Default Version |
|---------|---------|----------------|
| torch/torchvision | PyTorch framework | 2.1.2/0.16.2 |
| gradio | Web interface | 3.41.2 |
| transformers | Hugging Face models | 4.30.2 |
| safetensors | Safe model storage | 0.4.2 |
| xformers | Memory optimization | 0.0.23.post1 |
| accelerate | Training acceleration | 0.21.0 |

Sources: [requirements_versions.txt:1-36](). [modules/launch_utils.py:319-350]().

### External Repositories

The environment setup clones several required repositories:

| Repository | Purpose | Location |
|------------|---------|----------|
| stable-diffusion-stability-ai | Stable Diffusion models | ./repositories/stable-diffusion-stability-ai |
| generative-models | Stable Diffusion XL | ./repositories/generative-models |
| k-diffusion | Sampling methods | ./repositories/k-diffusion |
| BLIP | Image captioning | ./repositories/BLIP |
| stable-diffusion-webui-assets | UI assets | ./repositories/stable-diffusion-webui-assets |

Sources: [modules/launch_utils.py:347-358](). [modules/launch_utils.py:411-415]().

## Platform and Hardware Configuration

### Python Version Requirements

- Windows: Python 3.10 supported
- Linux/macOS: Python 3.7-3.11 supported
- Default test version: 3.10.6

Sources: [modules/launch_utils.py:34-62]().

### GPU-Specific Configurations

The system automatically detects and configures for different GPU types:

```mermaid
flowchart TD
    GPUDetection[GPU Detection] --> NVIDIA{NVIDIA GPU?}
    NVIDIA -->|Yes| NVConfig[Use CUDA Configuration]
    NVIDIA -->|No| AMD{AMD GPU?}
    AMD -->|Yes| AMDType{GPU Type}
    AMD -->|No| NPU{Ascend NPU?}
    NPU -->|Yes| NPUConfig[Configure for NPU]
    NPU -->|No| CPUConfig[CPU Configuration]
    
    AMDType -->|Navi 1| Navi1Config[Apply HSA Override\nUse ROCm 5.2]
    AMDType -->|Navi 2| Navi2Config[Apply HSA Override]
    AMDType -->|Navi 3| Navi3Config[Use ROCm 5.7]
    AMDType -->|Renoir| RenoirConfig[Limited VRAM Support\nApply HSA Override]
```

Sources: [webui.sh:130-175](). [modules/launch_utils.py:319-335]().

### macOS-Specific Configuration

macOS has specific settings to handle the Metal GPU backend:

- Enables Metal Performance Shaders (MPS)
- Disables half-precision for VAE
- Forces CPU for certain operations like interrogate
- Uses platform-specific PyTorch versions for Intel/Apple Silicon

Sources: [webui-macos-env.sh:1-18]().

## Virtual Environment Management

The WebUI uses Python virtual environments to isolate dependencies.

### Virtual Environment Setup

```mermaid
flowchart TD
    Start[Start Launcher] --> VenvCheck{Use venv?}
    VenvCheck -->|Yes| VenvExists{venv exists?}
    VenvCheck -->|No| SkipVenv[Use system Python]
    
    VenvExists -->|Yes| ActivateVenv[Activate Existing venv]
    VenvExists -->|No| CreateVenv[Create New venv]
    CreateVenv --> UpgradePip[Upgrade pip]
    UpgradePip --> ActivateVenv
    
    ActivateVenv --> LaunchApp[Launch Application]
    SkipVenv --> LaunchApp
```

### Virtual Environment Options

| Setting | Platform | Description |
|---------|----------|-------------|
| `VENV_DIR` | All | Directory for virtual environment (defaults to `venv`) |
| `SKIP_VENV` | Windows | Set to 1 to skip venv creation |
| `venv_dir="-"` | Linux/macOS | Set to `-` to disable venv |

Sources: [webui.sh:25-43](). [webui.sh:208-236](). [webui.bat:9-52]().

## Environment Preparation Process

The main environment preparation happens in `prepare_environment()` in `launch_utils.py`:

1. Checks Python version compatibility
2. Retrieves git version information
3. Installs/configures PyTorch for the appropriate hardware
4. Tests GPU/CUDA availability if applicable
5. Installs required packages (CLIP, OpenCLIP, xformers)
6. Clones required repositories
7. Installs dependencies from requirements file
8. Runs extension installers

Sources: [modules/launch_utils.py:318-447](). [launch.py:35-39]().

## Troubleshooting

### Common Error Scenarios

| Error | Possible Solutions |
|-------|-------------------|
| Incompatible Python version | Use Python 3.10 (recommended 3.10.6) |
| CUDA not available | Add `--skip-torch-cuda-test` or check GPU drivers |
| Package installation failures | Check internet connection, try `--reinstall-torch` |
| "Couldn't find Stable Diffusion" | Check repository cloning or run with `--skip-prepare-environment` |
| Out of memory errors | Try `--medvram`, `--lowvram`, or `--lowram` options |
| Virtual environment issues | Delete `venv` folder and recreate or use `--skip-venv` |

### Diagnostics

The system can generate a diagnostic report with:

```bash
python launch.py --dump-sysinfo
```

This creates a JSON file with comprehensive environment information.

Sources: [modules/sysinfo.py:45-53](). [launch.py:27-33]().

### TCMalloc Optimization for Linux

On Linux systems, the launcher attempts to use TCMalloc to improve memory usage if available:

1. Checks for TCMalloc library on the system
2. Verifies compatibility with system libc version
3. Sets LD_PRELOAD to use TCMalloc when found

Sources: [webui.sh:239-282]().

## Folder Structure

Important folders managed by the environment configuration:

| Folder | Purpose |
|--------|---------|
| ./venv | Python virtual environment |
| ./repositories | Cloned external repositories |
| ./models | Model storage |
| ./extensions | User and built-in extensions |
| ./tmp | Temporary files |

Sources: [.gitignore:1-45]().

---

# Page: Web UI Guide

# Web UI Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [extensions-builtin/prompt-bracket-checker/javascript/prompt-bracket-checker.js](extensions-builtin/prompt-bracket-checker/javascript/prompt-bracket-checker.js)
- [javascript/extraNetworks.js](javascript/extraNetworks.js)
- [javascript/hints.js](javascript/hints.js)
- [javascript/progressbar.js](javascript/progressbar.js)
- [javascript/ui.js](javascript/ui.js)
- [modules/call_queue.py](modules/call_queue.py)
- [modules/img2img.py](modules/img2img.py)
- [modules/processing.py](modules/processing.py)
- [modules/progress.py](modules/progress.py)
- [modules/sd_samplers.py](modules/sd_samplers.py)
- [modules/shared.py](modules/shared.py)
- [modules/txt2img.py](modules/txt2img.py)
- [modules/ui.py](modules/ui.py)
- [modules/ui_extra_networks.py](modules/ui_extra_networks.py)
- [script.js](script.js)
- [style.css](style.css)

</details>



This guide provides a comprehensive overview of the Stable Diffusion Web UI interface, focusing on its layout, components, and core functionality. It explains how to interact with the main features of the interface to generate and manipulate images using the Stable Diffusion model.

For installation instructions, see [Installation and Setup](#2). For detailed information about the image generation process, see [Image Generation Pipeline](#4). For specific information about model management, see [Model Management](#5).

## 1. Interface Overview

The Stable Diffusion Web UI is built using Gradio, providing a browser-based graphical interface to Stable Diffusion. The interface is organized into several main tabs, each with a specific purpose:

```mermaid
graph TD
    subgraph "Main Tabs"
        txt2img["Text to Image"]
        img2img["Image to Image"]
        extras["Extras"]
        settings["Settings"]
        extensions["Extensions"]
    end

    subgraph "Interface Components"
        prompts["Prompt Input"]
        params["Generation Parameters"]
        gallery["Image Gallery"]
        buttons["Action Buttons"]
        progress["Progress Indicators"]
        extranet["Extra Networks Panel"]
    end

    txt2img --> prompts
    txt2img --> params
    txt2img --> gallery
    txt2img --> buttons
    txt2img --> progress
    txt2img --> extranet

    img2img --> prompts
    img2img --> params
    img2img --> gallery
    img2img --> buttons
    img2img --> progress
    img2img --> extranet
```

### 1.1 Common Interface Elements

All main generation tabs (txt2img and img2img) share several common interface elements:

1. **Prompts Area**: Contains text fields for entering positive and negative prompts
2. **Parameters Area**: Contains sliders, dropdowns, and checkboxes for configuring generation
3. **Generate Button**: Starts the image generation process
4. **Gallery**: Displays generated images
5. **Extra Networks Panel**: Provides access to extra networks like LoRAs, embeddings, etc.
6. **Progress Bar**: Shows generation progress and ETA

Sources: 
- [modules/ui.py:253-497](modules/ui.py:253-497)
- [modules/img2img.py:152-253](modules/img2img.py:152-253)
- [modules/txt2img.py:14-120](modules/txt2img.py:14-120)

### 1.2 Navigation and Tab Structure

The UI uses a tab-based navigation system with top-level tabs and subtabs within certain sections:

```mermaid
graph TD
    root["Web UI Root"]
    txt2img["txt2img Tab"]
    img2img["img2img Tab"]
    extras["Extras Tab"]
    settings["Settings Tab"]
    
    root --> txt2img
    root --> img2img
    root --> extras
    root --> settings
    
    subgraph "img2img Modes"
        mode_img2img["img2img"]
        mode_sketch["Sketch"]
        mode_inpaint["Inpaint"]
        mode_inpaint_sketch["Inpaint Sketch"]
        mode_inpaint_upload["Inpaint Upload"]
        mode_batch["Batch"]
    end
    
    img2img --> mode_img2img
    img2img --> mode_sketch
    img2img --> mode_inpaint
    img2img --> mode_inpaint_sketch
    img2img --> mode_inpaint_upload
    img2img --> mode_batch
```

Sources:
- [modules/ui.py:267-497](modules/ui.py:267-497)
- [modules/ui.py:502-615](modules/ui.py:502-615)
- [javascript/ui.js:57-91](javascript/ui.js:57-91)

## 2. Text to Image (txt2img) Interface

The txt2img tab allows you to generate images from text prompts. This is the primary interface for creating new images with Stable Diffusion.

```mermaid
flowchart TD
    subgraph "txt2img Interface"
        prompt["Prompt Input"]
        neg_prompt["Negative Prompt"]
        params["Generation Parameters"]
        generate["Generate Button"]
        gallery["Output Gallery"]
    end
    
    subgraph "Generation Parameters"
        sampling["Sampling Settings"]
        dimensions["Image Dimensions"]
        batch["Batch Settings"]
        cfg["CFG Scale"]
        seed["Seed Control"]
        hr_fix["Hires Fix Options"]
    end
    
    prompt --> generate
    neg_prompt --> generate
    params --> generate
    
    sampling --> params
    dimensions --> params
    batch --> params
    cfg --> params
    seed --> params
    hr_fix --> params
    
    generate --> gallery
```

### 2.1 Prompt Fields

The prompt area consists of:

1. **Positive Prompt**: What you want to see in the image
2. **Negative Prompt**: What you want to avoid in the image
3. **Styles**: Dropdown to apply predefined prompt styles
4. **Token Counter**: Shows the number of tokens in your prompt

Sources:
- [modules/ui.py:282-286](modules/ui.py:282-286)
- [extensions-builtin/prompt-bracket-checker/javascript/prompt-bracket-checker.js:1-42](extensions-builtin/prompt-bracket-checker/javascript/prompt-bracket-checker.js:1-42)

### 2.2 Generation Parameters

The parameters section includes controls for:

| Parameter | Description | Typical Values |
|-----------|-------------|----------------|
| Width/Height | Image dimensions in pixels | 512×512, 768×512, etc. |
| Batch count | Number of batches to generate | 1-10 |
| Batch size | Number of images per batch | 1-8 |
| CFG Scale | How closely to follow the prompt | 7.0 (higher = more faithful) |
| Sampling steps | Iterations of denoising | 20-50 |
| Sampling method | Algorithm used for generation | Euler a, DPM++ 2M Karras, etc. |
| Seed | Controls randomness | -1 for random or specific number |

The interface also includes advanced options like Highres. fix, which provides a two-pass generation process for higher resolution outputs.

Sources:
- [modules/ui.py:289-347](modules/ui.py:289-347)
- [modules/ui.py:379-380](modules/ui.py:379-380)
- [modules/processing.py:137-217](modules/processing.py:137-217)

### 2.3 Generation Controls

The generate button and associated controls include:

1. **Generate Button**: Starts the generation process
2. **Interrupt**: Stops the current generation
3. **Skip**: Skips the current image and moves to the next
4. **Restore Progress**: Resumes a previously interrupted generation

Keyboard shortcuts are also available:
- Ctrl+Enter: Start/restart generation
- Alt/Option+Enter: Skip generation
- Esc: Interrupt generation

Sources:
- [modules/ui.py:414-423](modules/ui.py:414-423)
- [script.js:139-191](script.js:139-191)
- [javascript/ui.js:150-160](javascript/ui.js:150-160)

## 3. Image to Image (img2img) Interface

The img2img tab allows you to modify existing images using Stable Diffusion. It has several modes, each with specific capabilities.

### 3.1 img2img Modes

The img2img tab contains several modes, accessible through subtabs:

| Mode | Description |
|------|-------------|
| img2img | Transforms an uploaded image using text prompts |
| Sketch | Transforms a sketch into a detailed image |
| Inpaint | Regenerates only the masked part of an image |
| Inpaint sketch | Combines sketching and inpainting |
| Inpaint upload | Separate upload fields for image and mask |
| Batch | Process multiple images at once |

Sources:
- [modules/ui.py:537-591](modules/ui.py:537-591)
- [modules/img2img.py:152-176](modules/img2img.py:152-176)

### 3.2 img2img-Specific Parameters

In addition to the parameters shared with txt2img, img2img has several unique controls:

| Parameter | Description |
|-----------|-------------|
| Denoising strength | How much to change the input (0-1) |
| Resize mode | How to handle image resizing |
| Mask blur | Blur amount for inpainting masks |
| Masking mode | How to fill the masked area before processing |
| Inpaint at full resolution | Whether to process just the masked area at high resolution |

Sources:
- [modules/ui.py:617-673](modules/ui.py:617-673)
- [modules/processing.py:375-396](modules/processing.py:375-396)

### 3.3 Image Input Methods

Different img2img modes provide different ways to input images:

```mermaid
flowchart TD
    img2img["img2img Mode"]
    sketch["Sketch Mode"]
    inpaint["Inpaint Mode"]
    inpaint_sketch["Inpaint Sketch Mode"]
    inpaint_upload["Inpaint Upload Mode"]
    batch["Batch Mode"]
    
    img2img --> upload["Upload Image"]
    sketch --> draw["Draw from Scratch"]
    inpaint --> mask_draw["Draw Mask on Image"]
    inpaint_sketch --> cs["Color Sketch with Auto-mask"]
    inpaint_upload --> sep["Separate Image & Mask Upload"]
    batch --> multi["Multiple Image Upload or Directory"]
    
    upload --> processing["Image Processing"]
    draw --> processing
    mask_draw --> processing
    cs --> processing
    sep --> processing
    multi --> processing
    
    processing --> results["Generated Results"]
```

Sources:
- [modules/ui.py:537-591](modules/ui.py:537-591)
- [modules/img2img.py:20-149](modules/img2img.py:20-149)

## 4. Extra Networks Panel

The Extra Networks panel provides access to additional models and embeddings that can be used to enhance generation. It appears as a collapsible section below the main interface in both txt2img and img2img tabs.

### 4.1 Accessing Extra Networks

The Extra Networks panel can be toggled with the 🎴 button in the interface. It contains tabs for different types of additional networks:

```mermaid
flowchart TD
    en["Extra Networks Panel"]
    
    lora["LoRA Tab"]
    embeddings["Textual Inversions Tab"]
    hypernetworks["Hypernetworks Tab"]
    checkpoints["Checkpoints Tab"]
    
    en --> lora
    en --> embeddings
    en --> hypernetworks
    en --> checkpoints
    
    lora --> cards["Card View"]
    lora --> tree["Tree View"]
    
    cards --> apply["Apply to Prompt"]
    tree --> apply
```

Sources:
- [modules/ui_extra_networks.py:186-353](modules/ui_extra_networks.py:186-353)
- [modules/ui.py:494-497](modules/ui.py:494-497)
- [javascript/extraNetworks.js:18-129](javascript/extraNetworks.js:18-129)

### 4.2 Using Extra Networks

Extra networks can be used by:

1. **Clicking a card**: Adds the network trigger to your prompt
2. **Navigating the tree view**: Organizes networks by folder structure
3. **Searching**: Use the search field to find specific networks
4. **Sorting**: Sort networks by name, date, or other criteria

To add an extra network to your prompt, simply click on its card or entry in the tree view. The appropriate syntax will be added to your prompt automatically.

Sources:
- [javascript/extraNetworks.js:204-264](javascript/extraNetworks.js:204-264)
- [modules/ui_extra_networks.py:154-183](modules/ui_extra_networks.py:154-183)

## 5. Progress and Status Tracking

The Web UI provides detailed feedback about the generation process, including progress indicators, live previews, and performance statistics.

### 5.1 Progress Bar

During generation, a progress bar appears above the output gallery, showing:

1. **Completion percentage**
2. **ETA** (Estimated Time of Arrival)
3. **Step information** (current step/total steps)

```mermaid
sequenceDiagram
    participant User
    participant UI
    participant Backend
    participant Model
    
    User->>UI: Click Generate
    UI->>Backend: Send generation request
    Backend->>Model: Start generation
    Backend->>UI: Create progress tracking task
    activate Model
    
    loop Progress Updates
        Model->>Backend: Update progress state
        Backend->>UI: Send progress update
        UI->>User: Update progress bar and preview
    end
    
    Model->>Backend: Complete generation
    deactivate Model
    Backend->>UI: Send completed images
    UI->>User: Display results in gallery
```

Sources:
- [javascript/progressbar.js:12-215](javascript/progressbar.js:12-215)
- [modules/progress.py:75-141](modules/progress.py:75-141)
- [javascript/ui.js:156-187](javascript/ui.js:156-187)

### 5.2 Live Preview

If enabled in settings, a live preview of the image being generated will appear during the generation process. This preview updates periodically, showing the current state of the image.

The live preview feature:

1. Updates at a rate specified in settings
2. Shows the actual in-progress image from the generation process
3. Can be disabled for performance reasons

Sources:
- [javascript/progressbar.js:178-207](javascript/progressbar.js:178-207)
- [modules/progress.py:119-140](modules/progress.py:119-140)

### 5.3 Performance Metrics

After generation completes, performance statistics are displayed below the gallery:

| Metric | Description |
|--------|-------------|
| Time taken | Total generation time |
| VRAM usage | Active, reserved, and system memory used |
| Profile | Link to a performance profile (if enabled) |

Sources:
- [modules/call_queue.js:92-129](modules/call_queue.js:92-129)
- [style.css:272-301](style.css:272-301)

## 6. Settings and Configuration

The Web UI provides extensive settings to customize its behavior and appearance.

### 6.1 Accessing Settings

Settings can be accessed through:

1. The Settings tab in the main interface
2. The Quick Settings bar at the top of the UI

### 6.2 Settings Categories

Settings are organized into categories:

```mermaid
flowchart TD
    settings["Settings Panel"]
    
    user_interface["User Interface"]
    live_previews["Live Previews"]
    sampler_params["Sampler Parameters"]
    token_merging["Token Merging"]
    performance["Performance"]
    saving["Saving"]
    prompting["Prompting"]
    
    settings --> user_interface
    settings --> live_previews
    settings --> sampler_params
    settings --> token_merging
    settings --> performance
    settings --> saving
    settings --> prompting
```

Important settings include:

| Category | Setting | Description |
|----------|---------|-------------|
| User Interface | Theme | Light/Dark mode selection |
| User Interface | Extra Networks Height | Controls card height in Extra Networks panel |
| Live Previews | Enable | Toggles live preview during generation |
| Performance | VRAM Usage Level | Controls memory optimization strategies |
| Saving | Samples Format | Image format for saved outputs (PNG, JPG, WEBP) |
| Prompting | Prompt Style | How prompt styles are applied |

Sources:
- [style.css:430-556](style.css:430-556)
- [modules/shared.py:77-85](modules/shared.py:77-85)
- [javascript/ui.js:299-331](javascript/ui.js:299-331)

## 7. Keyboard Shortcuts and Quick Actions

The Web UI provides several keyboard shortcuts to enhance user productivity:

| Shortcut | Action |
|----------|--------|
| Ctrl+Enter | Start/restart generation |
| Alt/Option+Enter | Skip current generation |
| Esc | Interrupt generation |
| Paste (in width/height) | Parse "WxH" format and fill both fields |
| Click 🎲 | Randomize seed |
| Click ♻️ | Reuse last seed |
| Click ↙ | Load settings from last generation |

Sources:
- [script.js:144-191](script.js:144-191)
- [javascript/ui.js:248-269](javascript/ui.js:248-269)
- [javascript/ui.js:398-404](javascript/ui.js:398-404)

## 8. Common Workflows

### 8.1 Basic Text to Image Generation

1. Enter a prompt describing the image you want
2. (Optional) Enter a negative prompt with elements to avoid
3. Adjust parameters (dimensions, CFG scale, sampling steps, etc.)
4. Click Generate
5. Images appear in the gallery below

### 8.2 Image to Image Modification

1. Switch to the img2img tab
2. Upload or draw an image (depending on mode)
3. Enter prompts to guide the transformation
4. Adjust the denoising strength (higher = more change)
5. Click Generate
6. Modified images appear in the gallery

### 8.3 Using Extra Networks

1. Click the 🎴 button to show the Extra Networks panel
2. Browse or search for the desired network
3. Click on a card to add it to your prompt
4. Adjust the weight if needed (e.g., `<lora:network:0.7>`)
5. Generate as normal

## 9. Troubleshooting and Tips

### 9.1 Common Issues

| Issue | Possible Solution |
|-------|-------------------|
| VRAM errors | Reduce image dimensions, batch size, or enable memory optimizations in Settings |
| Slow generation | Consider using fewer sampling steps or a faster sampler like Euler a |
| Bracket errors | Check prompt for unmatched brackets (shown by red token counter) |
| Images not changing | Make sure denoising strength is high enough in img2img mode |

### 9.2 Performance Tips

1. **Batch size vs. batch count**: Increase batch size for better performance, batch count for more variations
2. **Sampler selection**: DPM++ family samplers often provide good quality/speed balance
3. **VRAM optimization**: Settings like "Xformers" can significantly reduce memory usage
4. **Live preview**: Disable for better performance on lower-end systems

Sources:
- [modules/processing.py:617-687](modules/processing.py:617-687)
- [modules/sd_samplers.py:11-132](modules/sd_samplers.py:11-132)
- [extensions-builtin/prompt-bracket-checker/javascript/prompt-bracket-checker.js:6-26](extensions-builtin/prompt-bracket-checker/javascript/prompt-bracket-checker.js:6-26)

## 10. Advanced Features

### 10.1 Highres. fix

Highres. fix is a two-step process that:
1. Generates a low-resolution image first
2. Upscales and refines it to create a higher-resolution result

This is useful for creating larger images while maintaining quality. Enable it in the txt2img interface under the Highres. fix accordion.

### 10.2 Restore Progress

If generation is interrupted (by browser refresh, crash, etc.), you can often restore progress using the 🌀 button. This retrieves the last in-progress generation.

### 10.3 Inpainting Techniques

In the inpainting modes, you can:
1. Use a brush to mask areas to regenerate
2. Adjust mask blur to control the transition between original and new content
3. Choose how to fill the masked area before processing (original content, fill, latent noise, etc.)

Sources:
- [modules/ui.py:309-340](modules/ui.py:309-340)
- [javascript/ui.js:214-241](javascript/ui.js:214-241)
- [modules/ui.py:548-570](modules/ui.py:548-570)

This guide covers the core aspects of the Stable Diffusion Web UI interface. For more detailed information about specific features or advanced usage, refer to the other sections of the documentation.

---

# Page: Main Interface Components

# Main Interface Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [modules/img2img.py](modules/img2img.py)
- [modules/processing.py](modules/processing.py)
- [modules/sd_samplers.py](modules/sd_samplers.py)
- [modules/shared.py](modules/shared.py)
- [modules/txt2img.py](modules/txt2img.py)
- [modules/ui.py](modules/ui.py)

</details>



This document provides a detailed explanation of the main user interface components in the Stable Diffusion Web UI. It covers the organization, functionality, and relationships between the core UI elements that users interact with. For detailed information about specific generation controls, see [Image Generation Controls](#3.2). For information about the extension panel, see [Extra Networks Panel](#3.3).

## Overview

The Stable Diffusion Web UI provides a comprehensive interface for generating and manipulating images using Stable Diffusion models. The interface is built using the Gradio library and is organized into several main tabs, with each tab containing various components for different aspects of image generation.

The main interface is divided into the following primary components:
- Top Row: Contains prompt inputs, generation buttons, and utility functions
- Tab Navigation: Allows switching between different functional modes
- Generation Settings: Controls for configuring the image generation process
- Output Panel: Displays generated images and information

### UI Structure

```mermaid
flowchart TD
    User(User) --> WebUI{Web UI}
    
    WebUI --> TopRow[Top Row]
    WebUI --> Tabs[Main Tabs]
    
    TopRow --> Prompt[Prompt Input]
    TopRow --> NegPrompt[Negative Prompt]
    TopRow --> GenButton[Generate Button]
    TopRow --> StyleSelector[Style Selector]
    
    Tabs --> Txt2Img[txt2img Tab]
    Tabs --> Img2Img[img2img Tab]
    Tabs --> Extras[Extras Tab]
    Tabs --> PNG[PNG Info Tab]
    Tabs --> Training[Training Tab]
    Tabs --> Settings[Settings Tab]
    
    Txt2Img --> GenerationSettings1[Generation Settings]
    Txt2Img --> OutputPanel1[Output Panel]
    
    Img2Img --> GenerationSettings2[Generation Settings]
    Img2Img --> InputImages[Input Images]
    Img2Img --> OutputPanel2[Output Panel]
    
    GenerationSettings1 --> Dimensions[Width/Height]
    GenerationSettings1 --> BatchSize[Batch Settings]
    GenerationSettings1 --> CFG[CFG Scale]
    GenerationSettings1 --> Sampler[Sampler Selection]
    GenerationSettings1 --> Steps[Steps]
    GenerationSettings1 --> HiRes[Hires Fix]
    
    OutputPanel1 --> Gallery[Image Gallery]
    OutputPanel1 --> InfoText[Generation Info]
    OutputPanel1 --> SendButtons[Send to Buttons]
```

Sources: [modules/ui.py:253-506](). This diagram shows the main UI components and their hierarchical structure.

## Top Row Components

The Top Row contains the most frequently used controls and is consistent across the main generation tabs (txt2img and img2img). It's implemented through the `Toprow` class.

### Prompt Interface

The prompt interface consists of:

1. **Prompt Area**: A text area where users enter positive prompts describing what they want in the image
2. **Negative Prompt Area**: A text area where users enter prompts describing what they want to exclude
3. **Styles Dropdown**: For selecting and applying predefined prompt styles
4. **Token Counter**: Shows the token count for the entered prompts
5. **Generate Button**: Initiates the generation process
6. **Utility Buttons**: Including random seed, restore progress, and clear prompt options

```mermaid
classDiagram
    class Toprow {
        prompt : Textbox
        negative_prompt : Textbox
        submit : Button
        ui_styles : StyleDatabase
        paste : Button
        token_counter : HTML
        negative_token_counter : HTML
        restore_progress_button : Button
        create_toprow()
        create_inline_toprow_prompts()
    }
    
    Toprow --> UIStyles : contains
    Toprow --> PromptTextbox : contains
    Toprow --> NegativePromptTextbox : contains
    Toprow --> ButtonRow : contains
    
    class UIStyles {
        dropdown : Dropdown
        apply_styles_to_prompt()
    }
    
    class ButtonRow {
        generate : Button
        paste : Button
        token_counter : HTML
        clear_prompt_button : Button
    }
```

Sources: [modules/ui.py:66-84](), [modules/ui.py:254-263](), [modules/ui.py:283-286]()

The top row implementation is created for both txt2img and img2img interfaces in the `create_ui()` function, with the `Toprow` class handling the creation of the prompt fields and associated buttons.

## Main Tabs

The UI consists of several main tabs, each providing different functionality:

| Tab | Description | Primary Functions |
|-----|-------------|------------------|
| txt2img | Text-to-image generation | Generate images from text prompts |
| img2img | Image-to-image transformation | Modify existing images using prompts |
| Extras | Post-processing tools | Upscale, restore faces, and process images |
| PNG Info | Image metadata viewer | View and extract generation parameters from images |
| Training | Model training tools | Train embeddings, hypernetworks |
| Settings | UI configuration | Configure application settings |
| Extensions | Extension management | Manage and configure installed extensions |

### txt2img Tab

The txt2img tab is the primary interface for generating images from text prompts. It includes:

1. **Generation Settings**: Controls for configuring the generation process
2. **Extra Networks Panel**: Access to additional models like LoRAs and embeddings
3. **Output Panel**: Where generated images are displayed

The txt2img tab is created using a Gradio Blocks layout in the `create_ui()` function.

Sources: [modules/ui.py:267-497]()

### img2img Tab

The img2img tab allows transforming existing images using text prompts. It includes:

1. **Input Image Tabs**:
   - img2img: Basic image-to-image
   - Sketch: Draw a sketch to transform
   - Inpaint: Selectively modify parts of an image
   - Inpaint sketch: Sketch on an existing image
   - Inpaint upload: Upload separate image and mask
   - Batch: Process multiple images

2. **Generation Settings**: Similar to txt2img but with additional parameters like denoising strength
3. **Output Panel**: Displays transformed images

The img2img tab is created after the txt2img tab in the `create_ui()` function.

Sources: [modules/ui.py:502-616](), [modules/img2img.py:152-253]()

## Generation Settings

The generation settings control how images are created. These settings are organized into sections:

### Dimension Controls

Controls for setting the output image dimensions:

- Width and height sliders
- Dimension tools (switch width/height, detect from input image)
- Batch count and size controls

Sources: [modules/ui.py:288-300](), [modules/ui.py:622-660]()

### Sampling Controls

Controls for the sampling process:

- Sampling method selection
- Steps control
- CFG Scale slider 
- Seed settings

The sampler selection determines the algorithm used for generating images. Samplers are managed through the `sd_samplers.py` module.

Sources: [modules/ui.py:301-304](), [modules/sd_samplers.py:10-59]()

### Hires Fix Accordion

The Hires Fix feature enables generating an initial low-resolution image and then upscaling and refining it:

- Enable/disable switch
- Upscaler selection
- Denoising strength
- Resolution controls
- Optional separate sampler and prompt settings

Sources: [modules/ui.py:310-339]()

## Output Panel

The output panel displays generation results and provides tools for working with generated images:

1. **Gallery**: Displays generated images in a grid
2. **Generation Info**: Shows the parameters used to generate the images
3. **Infotext**: Technical details including prompts and settings 
4. **Send-to Buttons**: Options to send images to other tabs or external tools
5. **Save Buttons**: Options to save images or their parameters

The output panel is created using the `create_output_panel()` function.

Sources: [modules/ui.py:230-231](), [modules/ui.py:379]()

## Processing Flow

The following diagram illustrates how user inputs flow through the system to generate images:

```mermaid
sequenceDiagram
    participant User
    participant UI as UI Components
    participant Processing as Processing Module
    participant Sampler as Sampler
    participant Model as SD Model
    
    User->>UI: Enter prompt & settings
    User->>UI: Click Generate
    
    alt txt2img mode
        UI->>Processing: txt2img_create_processing()
    else img2img mode
        UI->>Processing: StableDiffusionProcessingImg2Img()
    end
    
    Processing->>Processing: setup_prompts()
    Processing->>Processing: parse_extra_network_prompts()
    Processing->>Model: encode_prompt()
    
    Processing->>Sampler: create_sampler()
    Sampler->>Model: sample()
    Model->>Processing: Return latents
    Processing->>Model: decode_first_stage()
    Model->>Processing: Return images
    
    Processing->>UI: Return Processed object
    UI->>User: Display images and info
```

Sources: [modules/processing.py:817-863](), [modules/txt2img.py:14-120](), [modules/img2img.py:152-253]()

## UI Component to Code Mapping

The following diagram maps UI components to their corresponding code entities:

```mermaid
graph TD
    subgraph "User Interface Components"
        UI_TextToImg[txt2img Tab]
        UI_ImgToImg[img2img Tab]
        UI_Prompt[Prompt Input]
        UI_Generate[Generate Button]
        UI_Settings[Generation Settings]
        UI_Output[Output Gallery]
    end
    
    subgraph "Processing Classes"
        Proc_Base[StableDiffusionProcessing]
        Proc_Txt2Img[StableDiffusionProcessingTxt2Img]
        Proc_Img2Img[StableDiffusionProcessingImg2Img]
        Proc_Process[process_images]
    end
    
    subgraph "Core Functions"
        Func_Txt2Img[txt2img]
        Func_Img2Img[img2img]
        Func_CreateUI[create_ui]
    end
    
    UI_TextToImg -->|created by| Func_CreateUI
    UI_ImgToImg -->|created by| Func_CreateUI
    
    UI_TextToImg -->|submit triggers| Func_Txt2Img
    UI_ImgToImg -->|submit triggers| Func_Img2Img
    
    Func_Txt2Img -->|creates| Proc_Txt2Img
    Func_Img2Img -->|creates| Proc_Img2Img
    
    Proc_Txt2Img -->|inherits from| Proc_Base
    Proc_Img2Img -->|inherits from| Proc_Base
    
    Proc_Txt2Img -->|passed to| Proc_Process
    Proc_Img2Img -->|passed to| Proc_Process
    
    Proc_Process -->|sends results to| UI_Output
```

Sources: [modules/ui.py:253-263](), [modules/processing.py:136-227](), [modules/txt2img.py:14-54](), [modules/img2img.py:152-215]()

## Key UI Code Components

The UI is built primarily through the `create_ui()` function in `modules/ui.py`, which sets up the entire interface using Gradio components. The key structures in the code include:

1. **Gradio Blocks**: Used to create the overall UI structure
2. **Tabs and TabItems**: Used for navigation between different functions
3. **FormRow and FormGroup**: Used to organize controls into logical groups
4. **Custom UI Components**: Defined in `modules/ui_components.py` for specialized UI elements

The UI creation follows this general pattern:
1. Create the main gradio blocks container
2. Set up the txt2img interface
3. Set up the img2img interface
4. Set up additional tabs (extras, PNG info, etc.)
5. Connect event handlers for interactive functionality

Sources: [modules/ui.py:253-616]()

## Interface Configuration and Customization

The UI can be customized through:

1. **Command Line Options**: Set at startup and stored in `cmd_opts`
2. **Settings Tab**: Persistent options stored in configuration files
3. **UI Scripts**: Extensions that can add or modify UI elements

The appearance and behavior of the UI are controlled by options in the `shared.opts` object, which is initialized from configuration files and command-line arguments.

Sources: [modules/shared.py:14-46](), [modules/ui.py:261-263]()

---

# Page: Image Generation Controls

# Image Generation Controls

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [modules/img2img.py](modules/img2img.py)
- [modules/processing.py](modules/processing.py)
- [modules/sd_samplers.py](modules/sd_samplers.py)
- [modules/shared.py](modules/shared.py)
- [modules/txt2img.py](modules/txt2img.py)
- [modules/ui.py](modules/ui.py)

</details>



This document explains the parameters and controls used for generating images in Stable Diffusion Web UI. It covers the specific input controls that influence the generation process, their effects, and how they relate to the underlying system. For information about the generation pipeline itself, see [Image Generation Pipeline](#4).

## Overview of Image Generation Controls

The Web UI provides a comprehensive set of controls for guiding the image generation process. These controls can be divided into several categories:

1. **Prompt controls** - Text inputs that guide what appears in the image
2. **Dimensional controls** - Settings that determine image size and batch parameters
3. **Sampling controls** - Parameters that affect the sampling process
4. **Generation modifiers** - Additional settings that modify the generation process
5. **Mode-specific controls** - Settings specific to txt2img or img2img modes

### Control Flow Diagram

```mermaid
flowchart TD
    User[User Input] --> UI[Web UI Controls]
    
    UI --> PromptControls[Prompt Controls]
    UI --> DimControls[Dimensional Controls]
    UI --> SamplingControls[Sampling Controls]
    UI --> ModeControls[Mode-specific Controls]
    
    PromptControls --> |Creates| Processing[StableDiffusionProcessing]
    DimControls --> |Sets parameters in| Processing
    SamplingControls --> |Configures| Processing
    ModeControls --> |Modifies| Processing
    
    Processing --> |txt2img| Txt2ImgProc[StableDiffusionProcessingTxt2Img]
    Processing --> |img2img| Img2ImgProc[StableDiffusionProcessingImg2Img]
    
    Txt2ImgProc --> SamplerCreation[create_sampler function]
    Img2ImgProc --> SamplerCreation
    
    SamplerCreation --> |Creates| Sampler[Sampler instance]
    
    Sampler --> |Performs denoising in| process_images[process_images function]
    
    process_images --> |Creates| Results[Generated images]
```

Sources: 
- [modules/ui.py:254-496]()
- [modules/processing.py:136-227]()
- [modules/processing.py:819-863]()
- [modules/txt2img.py:14-55]()
- [modules/img2img.py:152-215]()

## Prompt Controls

Prompt controls are the most fundamental way to guide the AI in generating images.

### Prompts and Negative Prompts

| Control | Description | Effect on Generation |
|---------|-------------|----------------------|
| **Prompt** | Positive text describing what should appear in the image | Guides the model to include specific elements |
| **Negative Prompt** | Text describing what should be avoided in the image | Guides the model to exclude specific elements |
| **Styles** | Preset combinations of prompts/negative prompts | Applies predefined text patterns to your prompt |

The prompts are processed through the CLIP text encoder and used to condition the diffusion process. Longer, more detailed prompts tend to produce more detailed images aligned with the description.

The token counter shows the number of tokens used by the prompt, which can be important as very long prompts may be truncated.

Sources:
- [modules/ui.py:482-492]()
- [modules/processing.py:434-438]()

## Dimensional Controls

Dimensional controls determine the size and quantity of generated images.

| Control | Description | Range | Default |
|---------|-------------|-------|---------|
| **Width** | Width of the generated image in pixels | 64-2048, step 8 | 512 |
| **Height** | Height of the generated image in pixels | 64-2048, step 8 | 512 |
| **Batch count** | Number of batches to process | 1+ | 1 |
| **Batch size** | Number of images per batch | 1-8 | 1 |

The dimensional parameters directly affect:
- Memory usage (larger dimensions require more VRAM)
- Generation time (larger dimensions and larger batch sizes take longer)
- Image quality (larger dimensions can produce more detailed images)

Total number of images generated = Batch count × Batch size

Sources:
- [modules/ui.py:289-299]()
- [modules/processing.py:156-157]()

### Parameter Mapping to Processing Class

```mermaid
classDiagram
    class StableDiffusionProcessing {
        +width: int
        +height: int
        +batch_size: int
        +n_iter: int
        +prompt: str
        +negative_prompt: str
        +steps: int
        +cfg_scale: float
        +sampler_name: str
        +seed: int
        +subseed: int
        +subseed_strength: float
        +process_images()
    }
    
    class UIControls {
        +width_slider
        +height_slider
        +batch_count_slider
        +batch_size_slider
        +prompt_textbox
        +negative_prompt_textbox
        +steps_slider
        +cfg_scale_slider
        +sampler_dropdown
        +seed_textbox
        +subseed_textbox
        +subseed_strength_slider
    }
    
    UIControls --> StableDiffusionProcessing : parameters flow to
```

Sources:
- [modules/processing.py:136-227]()
- [modules/ui.py:289-347]()

## Sampling Controls

Sampling controls determine how the diffusion process works, affecting both image quality and generation speed.

| Control | Description | Effect |
|---------|-------------|--------|
| **Sampling method** | Algorithm used for denoising | Different methods balance quality and speed |
| **Sampling steps** | Number of denoising steps | Higher values generally give better quality but take longer |
| **CFG Scale** | Classifier-Free Guidance scale | Higher values make images more prompt-aligned but potentially less natural (1-30) |

### Sampler Effects

The choice of sampler has a significant impact on image generation:

- **Euler a** - Fast and versatile, good general-purpose sampler
- **DPM++ 2M Karras** - Often produces high quality results, good for detailed images
- **DDIM** - Faster but may produce less detailed images
- **LCM** - Very fast but requires LCM-trained models

Samplers are implemented in different modules based on their type:
- K-diffusion samplers: [modules/sd_samplers_kdiffusion.py]()
- Timesteps samplers: [modules/sd_samplers_timesteps.py]()
- LCM samplers: [modules/sd_samplers_lcm.py]()

Sources:
- [modules/sd_samplers.py:11-16]()
- [modules/ui.py:302-304]()

## Seed Controls

Seed controls allow for reproducibility and variations of images.

| Control | Description | Effect |
|---------|-------------|--------|
| **Seed** | Initial random seed for generation | Same seed + same parameters = same image |
| **Random seed** | Generates a new random seed | Produces a different image each time |
| **Reuse seed** | Reuses the seed from last generation | Allows for iterative adjustments |
| **Variation seed** | Secondary seed for variations | Combines with main seed based on strength |
| **Variation strength** | How much the variation affects the result | 0 = no effect, 1 = full variation effect |

The seed value determines the initial noise pattern that gets denoised into an image. Using the same seed with the same parameters produces the same image, making results reproducible.

Sources:
- [modules/processing.py:616-618]()
- [modules/processing.py:690-692]()

## Text-to-Image Specific Controls

### Highres. Fix

Highres. fix (accessible as an accordion in the txt2img tab) is a two-stage generation process that creates a higher resolution image.

| Control | Description | Effect |
|---------|-------------|--------|
| **Highres. fix** | Toggle for the feature | Enables/disables second pass generation |
| **Upscaler** | Method to upscale the initial image | Different upscalers have different quality/artifacts |
| **Denoising strength** | How much to change the upscaled image | Lower values preserve more details, higher values change more (0-1) |
| **Upscale by** | Scaling factor for the image | Higher values produce larger images |
| **Resize width/height to** | Alternative to scaling factor | Specify exact target dimensions |
| **Hires steps** | Steps for the second pass | 0 means use the same as first pass |
| **Hires checkpoint** | Optional different model for second pass | Can use specialized models for upscaling |
| **Hires sampler** | Optional different sampler for second pass | Some samplers work better for refining details |

Highres. fix works by:
1. Generating an initial image at the specified dimensions
2. Upscaling this image using the selected upscaler
3. Running a second diffusion pass on the upscaled image with the specified denoising strength

Sources:
- [modules/ui.py:311-332]()
- [modules/txt2img.py:20-45]()

## Image-to-Image Specific Controls

Image-to-image mode uses an input image as a starting point and modifies it according to the prompt.

### Core Img2img Controls

| Control | Description | Effect |
|---------|-------------|--------|
| **Denoising strength** | How much to deviate from the input image | Lower values (near 0) preserve more of the original, higher values (near 1) allow more changes |
| **Resize mode** | How to handle different dimensions | Options include cropping, resizing, filling, etc. |
| **Image CFG Scale** | Balances between prompt and image conditioning | Higher values preserve more of the original image structure |

### Inpainting Controls

When using the inpainting modes:

| Control | Description | Effect |
|---------|-------------|--------|
| **Mask blur** | How much to blur the mask edges | Higher values create smoother transitions between modified and unmodified areas |
| **Inpainting fill** | How to fill the masked area initially | Options include fill with background color, original content, etc. |
| **Inpaint at full resolution** | Whether to perform inpainting at the original image resolution | Useful for preserving details in unmasked areas |
| **Inpaint padding** | How much to extend the masked area | Higher values help blend the inpainted area with surroundings |

Sources:
- [modules/img2img.py:152-215]()
- [modules/ui.py:617-673]()

## Advanced Parameters

### Override Settings

The override settings dropdown allows temporarily changing global settings for a specific generation without affecting the global configuration. These settings apply only to the current generation session.

Common overrides include:
- CLIP skip value
- VAE to use
- Upscaler options
- Face restoration settings

Sources:
- [modules/ui.py:241-250]()
- [modules/processing.py:824-840]()

## Parameter Flow Through the System

### How Controls Flow Through the Codebase

```mermaid
sequenceDiagram
    participant User
    participant UI as UI Controls
    participant Processing as Processing Classes
    participant Sampler as Sampler
    participant Model as SD Model
    participant Decode as VAE Decoder
    
    User->>UI: Set generation parameters
    UI->>Processing: Create processing object<br>(StableDiffusionProcessingTxt2Img or<br>StableDiffusionProcessingImg2Img)
    Processing->>Processing: setup_prompts()
    Processing->>Processing: parse_extra_network_prompts()
    Processing->>Sampler: create_sampler(name, model)
    Processing->>Processing: setup_conds()
    Processing->>Model: get_learned_conditioning()
    Processing->>Sampler: sample()
    Sampler->>Model: Apply UNet for denoising steps
    Model->>Decode: decode_first_stage()
    Decode->>Processing: Return decoded images
    Processing->>UI: Display results
```

Sources:
- [modules/processing.py:819-863]()
- [modules/processing.py:399-438]()
- [modules/sd_samplers.py:33-44]()

## Effect of Parameters on Generation

The following table summarizes how key parameters affect the generation process:

| Parameter | Low Values | High Values | Performance Impact |
|-----------|------------|-------------|-------------------|
| **Steps** | Faster generation, less detail | More detailed images, slower generation | Linear impact on generation time |
| **CFG Scale** | More creative, less prompt adherence | Strongly follows prompt, potentially less natural | Minimal impact on performance |
| **Dimensions** | Faster, less detailed | More detailed, slower | Quadratic impact on memory usage and time |
| **Batch Size** | Less memory usage | More memory usage | Linear impact on memory usage |
| **Denoising Strength** | Preserves more of input image | Creates more changes from prompt | Minimal impact on performance |

Sources:
- [modules/processing.py:136-227]()

## Notes on Memory Usage

Image generation controls have a significant impact on memory usage:

1. **Image Dimensions** - Memory usage scales with the square of dimensions (doubling both width and height requires ~4x the memory)
2. **Batch Size** - Memory usage scales linearly with batch size
3. **Sampler** - Some samplers require more memory than others
4. **Model Size** - Different base models have different memory requirements

When encountering out-of-memory errors, consider reducing image dimensions or batch size first, as these have the largest impact on memory usage.

Sources:
- [modules/processing.py:136-227]()

---

# Page: Extra Networks Panel

# Extra Networks Panel

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [javascript/extraNetworks.js](javascript/extraNetworks.js)
- [modules/ui_extra_networks.py](modules/ui_extra_networks.py)
- [style.css](style.css)

</details>



The Extra Networks Panel is a central component of the Stable Diffusion Web UI that provides a consolidated interface for browsing, searching, and applying various types of network models, such as textual inversions (embeddings), LoRAs, hypernetworks, and model checkpoints. This document explains how the panel works, its architecture, and how users can interact with it.

For information about the specific types of networks that can be managed through this panel, see [Model Management](#5).

## 1. Purpose and Functionality

The Extra Networks Panel serves as an organized gallery for model assets that can be added to your generation process. It allows you to:

- Browse different categories of models in a visual card-based interface
- Search and filter models by name or location
- Sort models by different criteria (name, creation date, etc.)
- Add model references to your prompts with a single click
- View metadata associated with models
- Organize models in tree/directory views

## 2. Panel Architecture

The Extra Networks Panel is organized as a tabbed interface that appears beneath the main generation controls in both the txt2img and img2img tabs. Each tab represents a different category of model (e.g., Textual Inversions, Hypernetworks, Checkpoints).

```mermaid
flowchart TD
    subgraph "Extra Networks Panel"
        ExtraTabs[Tab Navigation]
        ExtraControls[Control Buttons]
        ViewPanel[View Panel]
        
        ExtraTabs --> |selects| ViewPanel
        ExtraControls --> |affects| ViewPanel
        
        subgraph "View Panel"
            TreeView[Tree View]
            DirView[Directories View]
            CardView[Card View]
            
            TreeView --> CardView
            DirView --> CardView
        end
    end
    
    subgraph "Model Storage"
        ModelFiles[Model Files]
        PreviewImages[Preview Images]
        Metadata[Metadata]
    end
    
    subgraph "Main UI"
        PromptArea[Prompt Textarea]
        NegPromptArea[Negative Prompt Textarea]
    end
    
    ViewPanel --> |reads| ModelFiles
    ViewPanel --> |displays| PreviewImages
    ViewPanel --> |shows| Metadata
    
    CardView --> |adds to| PromptArea
    CardView --> |adds to| NegPromptArea
```

Sources: [modules/ui_extra_networks.py:186-209](), [modules/ui_extra_networks.py:702-744]()

## 3. Core Components

### 3.1 Page System

The Extra Networks Panel uses a page-based architecture where each type of model is managed by a specific page class derived from `ExtraNetworksPage`. This allows for extensible and customized handling of different model types.

```mermaid
classDiagram
    class ExtraNetworksPage {
        +title: string
        +name: string
        +extra_networks_tabname: string
        +allow_prompt: bool
        +allow_negative_prompt: bool
        +metadata: dict
        +items: dict
        +lister: MassFileLister
        +create_html(tabname, empty)
        +refresh()
        +list_items()
        +create_item(name, index)
        +allowed_directories_for_previews()
    }
    
    class ExtraNetworkPageTextualInversion {
        +list_items()
        +create_item(name)
        +allowed_directories_for_previews()
    }
    
    class ExtraNetworkPageHypernetworks {
        +list_items()
        +create_item(name)
        +allowed_directories_for_previews()
    }
    
    class ExtraNetworkPageCheckpoints {
        +list_items()
        +create_item(name)
        +allowed_directories_for_previews()
    }
    
    ExtraNetworksPage <|-- ExtraNetworkPageTextualInversion
    ExtraNetworksPage <|-- ExtraNetworkPageHypernetworks
    ExtraNetworksPage <|-- ExtraNetworkPageCheckpoints
```

Sources: [modules/ui_extra_networks.py:186-633](), [modules/ui_extra_networks.py:693-700]()

### 3.2 Data Structure

Each network is represented as an "item" - a dictionary containing information about the model:

| Key | Description |
|-----|-------------|
| `name` | Display name of the model |
| `filename` | Full path to the model file |
| `preview` | URL to the preview image |
| `description` | Text description (from associated txt file) |
| `prompt` | JavaScript string to insert into prompt |
| `local_preview` | Local path to preview image |
| `metadata` | Model metadata (from the file or user-defined) |
| `search_terms` | Terms used for filtering |
| `sort_keys` | Keys used for sorting |

Sources: [modules/ui_extra_networks.py:224-247](), [modules/ui_extra_networks.py:252-351]()

## 4. View Modes

The Extra Networks Panel provides three different ways to browse and navigate the available models:

### 4.1 Card View

The Card View is the primary interface for browsing models. Each model is represented as a card with:

- A preview image (if available)
- The model name
- Description (optional)
- Action buttons (metadata, copy path, edit)

Cards are displayed in a grid and can be sorted and filtered.

```
┌──────────────────────────┐
│                          │
│         [Preview]        │
│                          │
│ Model Name           [⋮] │
│ Description              │
│                          │
└──────────────────────────┘
```

Sources: [modules/ui_extra_networks.py:552-573](), [style.css:1013-1075]()

### 4.2 Tree View

The Tree View provides a hierarchical file system view of models, organized by their directory structure:

```mermaid
graph TD
    root["/"] --> lora["lora/"]
    root --> embeddings["embeddings/"]
    lora --> characterA["characterA/"]
    lora --> styleA["styleA/"]
    characterA --> model1["model1.safetensors"]
    characterA --> model2["model2.safetensors"]
    styleA --> model3["model3.safetensors"]
    embeddings --> embed1["concept1.pt"]
    embeddings --> embed2["concept2.pt"]
```

Sources: [modules/ui_extra_networks.py:455-509](), [style.css:1212-1646]()

### 4.3 Directories View

The Directories View provides a flattened directory navigation with buttons for each folder:

```
[all] [lora/] [lora/characters/] [lora/styles/] [embeddings/]
```

Sources: [modules/ui_extra_networks.py:511-550](), [style.css:900-913]()

## 5. User Interaction

### 5.1 Adding Models to Prompts

When a user clicks on a model card, the `cardClicked` JavaScript function is triggered, which:

1. Determines if the model should be added to the prompt or negative prompt
2. Checks if the model is already in the prompt (to avoid duplication)
3. Adds the model reference to the appropriate textarea

```javascript
// JavaScript function that handles card clicks
cardClicked(tabname, textToAdd, textToAddNegative, allowNegativePrompt)
```

The model prompt format varies depending on the type of network:

- Textual Inversions: `embedding:concept`
- LoRAs: `<lora:model:strength>`
- Hypernetworks: `<hypernet:model:strength>`

Sources: [javascript/extraNetworks.js:256-264](), [javascript/extraNetworks.js:209-253]()

### 5.2 Search and Filtering

The search functionality allows filtering models by name or path. The search is performed client-side using JavaScript:

```javascript
// Extract search terms from models
text = Array.prototype.map.call(
    elem.querySelectorAll('.search_terms, .description'), 
    function(t) { return t.textContent.toLowerCase(); }
).join(" ");

// Check if the search term is in the extracted text
visible = text.indexOf(searchTerm) != -1;
```

Sources: [javascript/extraNetworks.js:51-70](), [modules/ui_extra_networks.py:314-323]()

### 5.3 Sorting

Models can be sorted by:
- Name (alphabetical)
- Path (directory location)
- Date Created
- Date Modified

The sorting is implemented in JavaScript and dynamically reorders the cards:

```javascript
sortedCards.sort(function(cardA, cardB) {
    var a = cardA.dataset[sortKeyDataField];
    var b = cardB.dataset[sortKeyDataField];
    if (!isNaN(a) && !isNaN(b)) {
        return parseInt(a) - parseInt(b);
    }
    return (a < b ? -1 : (a > b ? 1 : 0));
});
```

Sources: [javascript/extraNetworks.js:73-109](), [modules/ui_extra_networks.py:634-645]()

## 6. Advanced Features

### 6.1 Metadata Viewing

Model metadata can be viewed by clicking the info button on a card. The metadata is fetched from the server via an API endpoint and displayed in a popup:

```javascript
requestGet("./sd_extra_networks/metadata", 
    {page: extraPage, item: cardName}, 
    function(data) {
        if (data && data.metadata) {
            extraNetworksShowMetadata(data.metadata);
        } else {
            showError();
        }
    }, showError);
```

Sources: [javascript/extraNetworks.js:613-629](), [modules/ui_extra_networks.py:139-152]()

### 6.2 Preview Management

The system handles model previews in several ways:

1. External preview files (`model.png`, `model.preview.png`)
2. Embedded previews in safetensors metadata
3. Generation of new previews from generated images

The system uses a specific endpoint to serve these previews:

```
./sd_extra_networks/thumb?filename={quoted_filename}&mtime={mtime}
```

Sources: [modules/ui_extra_networks.py:97-111](), [modules/ui_extra_networks.py:647-670]()

### 6.3 User Metadata Editing

Users can add custom metadata to models, which is stored separately from the model files. This is handled by the `UserMetadataEditor` class:

```javascript
function extraNetworksEditUserMetadata(event, tabname, extraPage) {
    var id = tabname + '_' + extraPage + '_edit_user_metadata';
    // ...
    var cardName = event.target.parentElement.parentElement.getAttribute("data-name");
    editor.nameTextarea.value = cardName;
    updateInput(editor.nameTextarea);
    
    editor.button.click();
    popup(editor.page);
    
    event.stopPropagation();
}
```

Sources: [javascript/extraNetworks.js:633-654](), [modules/ui_extra_networks.py:687]()

## 7. Integration with UI

The Extra Networks Panel is integrated into the main UI through the `create_ui` function, which:

1. Creates tabs for each registered extra network page
2. Sets up event handlers for tab selection
3. Connects to the prompt areas for adding network references

```python
def create_ui(interface: gr.Blocks, unrelated_tabs, tabname):
    ui = ExtraNetworksUi()
    ui.pages = []
    ui.pages_contents = []
    ui.user_metadata_editors = []
    ui.stored_extra_pages = pages_in_preferred_order(extra_pages.copy())
    ui.tabname = tabname
    
    # Create tabs and panels...
```

Sources: [modules/ui_extra_networks.py:735-790]()

## 8. Extensibility

The Extra Networks Panel is designed to be extensible. New types of networks can be added by:

1. Creating a new class derived from `ExtraNetworksPage`
2. Implementing the required methods (`list_items`, `create_item`, etc.)
3. Registering the page using `register_page`

```python
def register_page(page):
    """registers extra networks page for the UI; recommend doing it in on_before_ui() callback for extensions"""
    
    extra_pages.append(page)
    allowed_dirs.clear()
    allowed_dirs.update(set(sum([x.allowed_directories_for_previews() for x in extra_pages], [])))
```

Sources: [modules/ui_extra_networks.py:89-95]()

## 9. Conclusion

The Extra Networks Panel provides a powerful and extensible interface for managing and using various types of networks with Stable Diffusion. Its architecture allows for easy browsing, searching, and application of models to prompts, with support for different view modes and metadata management.

The panel's design accommodates both basic usage patterns and advanced workflows, with features like tree view navigation, sorting, and metadata editing that help users organize and work with large collections of models efficiently.

---

# Page: Settings Panel

# Settings Panel

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [extensions-builtin/extra-options-section/scripts/extra_options_section.py](extensions-builtin/extra-options-section/scripts/extra_options_section.py)
- [modules/config_states.py](modules/config_states.py)
- [modules/extensions.py](modules/extensions.py)
- [modules/scripts.py](modules/scripts.py)
- [modules/shared_options.py](modules/shared_options.py)
- [modules/ui_common.py](modules/ui_common.py)
- [modules/ui_extensions.py](modules/ui_extensions.py)
- [modules/ui_settings.py](modules/ui_settings.py)

</details>



The Settings Panel is a comprehensive configuration interface in Stable Diffusion Web UI that allows users to customize various aspects of the application's behavior. This page documents the structure, organization, and functionality of the Settings Panel, along with details on how settings are managed and extended.

For information about the main interface components, see [Main Interface Components](#3.1).

## Overview

The Settings Panel provides access to hundreds of configurable options organized into logical categories. It can be accessed from the top navigation bar of the Web UI. Some frequently-used settings are also made available as "quicksettings" at the top of the interface for easier access.

**The Settings Panel Architecture**

```mermaid
flowchart TD
    User -->|interacts with| SettingsUI[Settings UI]
    SettingsUI -->|displays| SettingsOptions[Settings Options]
    SettingsUI -->|organizes by| SettingsCategories[Settings Categories]
    
    SettingsOptions -->|stored in| ConfigFile[config.json]
    
    SettingsOptions -->|affect| ModelManagement[Model Management]
    SettingsOptions -->|affect| ImageGeneration[Image Generation]
    SettingsOptions -->|affect| UI[User Interface]
    SettingsOptions -->|affect| System[System Functions]
    
    Extensions -->|can add| SettingsOptions
    
    subgraph "Settings Components"
        OptionsDefinition[Options Definition]
        UIComponents[UI Components]
        SettingsCallback[Settings Callbacks]
    end
    
    OptionsDefinition -->|defines| SettingsOptions
    UIComponents -->|renders| SettingsUI
    SettingsCallback -->|extends| SettingsOptions
```

Sources:
- [modules/shared_options.py:27-33]()
- [modules/ui_settings.py:58-71]()

## Settings Organization

The Settings Panel is organized into multiple tabs, with each tab containing related settings. This hierarchical organization makes it easier to locate specific settings among the hundreds available.

### Categories

Settings are organized into the following main categories:

| Category | Description |
|----------|-------------|
| Saving images | Configure how generated images are saved |
| Stable Diffusion | Core model settings and generation parameters |
| User Interface | Customize the appearance and behavior of the UI |
| System | System-level settings such as performance options |
| Postprocessing | Settings for image enhancement after generation |
| Training | Options for model training and fine-tuning |
| Callbacks | Control the order of extension callbacks |

Each category has its own tab in the Settings Panel.

Sources:
- [modules/shared_options.py:27-33]()

### Quicksettings

Quicksettings are frequently-used options that appear at the top of the interface for easier access. Users can customize which settings appear in the quicksettings area.

```mermaid
flowchart LR
    User -->|configures| QuicksettingsList["quicksettings_list"]
    QuicksettingsList -->|displays at top| QuicksettingsUI[Quicksettings Bar]
    QuicksettingsUI -->|contains| SettingComponents[Setting Components]
    SettingComponents -->|updates| ConfigValues[Configuration Values]
    ConfigValues -->|affects| Application[Application Behavior]
```

Sources:
- [modules/ui_settings.py:291-295]()
- [modules/ui_settings.py:128-129]()

## Key Setting Categories

### Saving Images

Controls how images are saved, including:
- File formats and quality
- Filename patterns
- Output directories
- Metadata inclusion

Example settings include:
- `samples_save`: Always save all generated images
- `samples_format`: File format for images (png, jpg, etc.)
- `grid_save`: Save image grids
- `save_images_add_number`: Add number to filename when saving

Sources:
- [modules/shared_options.py:34-77]()

### Stable Diffusion Settings

Core settings affecting the model behavior and generation process:
- Model selection and management
- Sampling parameters
- VAE configuration
- Optimization settings

Key settings include:
- `sd_model_checkpoint`: Select which model to use
- `CLIP_stop_at_last_layers`: Clip skip setting for prompt processing
- `enable_quantization`: Enable quantization for better quality
- `sd_vae`: Choose which VAE to use

Sources:
- [modules/shared_options.py:170-185]()
- [modules/shared_options.py:199-213]()

### User Interface

Customize the appearance and behavior of the Web UI:
- Theme selection
- Layout options
- Component visibility
- Localization

Notable settings:
- `gradio_theme`: Select Gradio theme for the interface
- `quicksettings_list`: Choose which settings to show at the top
- `localization`: Set interface language
- `compact_prompt_box`: Use a more compact layout for prompts

Sources:
- [modules/shared_options.py:331-344]()
- [modules/shared_options.py:319-329]()

### System Settings

Configure system-level behaviors:
- Performance optimizations
- Memory usage
- Logging and debugging
- API configuration

Important settings:
- `memmon_poll_rate`: VRAM usage polling frequency
- `auto_launch_browser`: Automatically open web browser on startup
- `show_warnings`: Show warnings in console
- `api_enable_requests`: Allow HTTP requests in API

Sources:
- [modules/shared_options.py:117-131]()
- [modules/shared_options.py:149-153]()

## Managing Settings

### Saving Settings

When settings are changed through the UI, they are saved to a configuration file (`config.json`) in the Web UI directory. Changes are applied by clicking the "Apply settings" button at the top of the Settings Panel.

Some settings require reloading the UI to take effect, which can be done by clicking the "Reload UI" button.

```mermaid
sequenceDiagram
    participant User
    participant SettingsUI as Settings UI
    participant OptionsSystem as Options System
    participant ConfigFile as config.json
    participant App as Application
    
    User->>SettingsUI: Change setting value
    User->>SettingsUI: Click "Apply settings"
    SettingsUI->>OptionsSystem: run_settings()
    OptionsSystem->>OptionsSystem: set(key, value)
    OptionsSystem->>ConfigFile: save()
    
    alt Setting needs reload
        SettingsUI->>App: request_restart()
        App->>App: Reload UI
    end
```

Sources:
- [modules/ui_settings.py:84-89]()
- [modules/ui_settings.py:251-256]()

### Config States

Config states allow saving and restoring configurations, which is useful for creating backups or managing different configurations for different purposes.

A config state captures:
- Web UI version and commit hash
- Enabled/disabled extensions
- Extension versions
- Current settings

The system allows restoring either:
- Just the extensions state
- Just the Web UI state
- Both extensions and Web UI state

Sources:
- [modules/config_states.py:46-78]()
- [modules/config_states.py:115-144]()
- [modules/ui_extensions.py:59-98]()

## Extending Settings

### Extension Settings

Extensions can add their own settings to the Settings Panel. These settings are integrated seamlessly into the appropriate category tabs.

```mermaid
flowchart TD
    Extension[Extension] -->|registers| SettingsCallback[Settings Callback]
    SettingsCallback -->|adds| OptionInfo[OptionInfo Objects]
    OptionInfo -->|integrated into| SettingPanel[Settings Panel]
    User -->|interacts with| SettingPanel
    SettingPanel -->|affects| Extension
```

Sources:
- [modules/scripts.py:103-106]()

### Extra Options in Main UI

The "Extra Options Section" feature allows displaying selected settings directly in the txt2img and img2img tabs, providing easier access to frequently used settings without having to open the Settings Panel.

This is managed through:
- `extra_options_txt2img`: Settings to show in txt2img tab
- `extra_options_img2img`: Settings to show in img2img tab
- `extra_options_cols`: Number of columns for displaying extra options
- `extra_options_accordion`: Whether to place extra options in an accordion

Sources:
- [extensions-builtin/extra-options-section/scripts/extra_options_section.py:8-70]()
- [extensions-builtin/extra-options-section/scripts/extra_options_section.py:72-80]()

## Settings Implementation

### Option Definition

Settings are defined using the `OptionInfo` class, which contains:
- Default value
- Label
- Component type (e.g., Checkbox, Slider, Dropdown)
- Component arguments
- Help text
- Callbacks for refreshing dependencies

Options are organized into sections using the `options_section` function.

Sources:
- [modules/shared_options.py:34-77]()
- [modules/shared_options.py:170-185]()

### UI Generation

The Settings Panel UI is generated dynamically based on the option definitions. The process:

1. Iterates through all registered options
2. Groups them by category
3. Creates appropriate Gradio components based on option type
4. Sets up event handlers for value changes
5. Handles special cases like quicksettings

### Technical Components

**Settings Panel Component Structure**

```mermaid
classDiagram
    class UiSettings {
        +submit: Button
        +result: HTML
        +components: List
        +component_dict: Dict
        +quicksettings_list: List
        +create_ui()
        +add_quicksettings()
        +add_functionality()
        +run_settings()
    }
    
    class OptionInfo {
        +default: Any
        +label: String
        +component: GradioComponent
        +component_args: Dict
        +section: Tuple
        +info: String
        +needs_reload_ui: Boolean
    }
    
    UiSettings -- OptionInfo : displays
    
    class tabs {
        +saving-images
        +saving-paths
        +sd
        +ui
        +system
        +etc.
    }
    
    UiSettings -- tabs : organizes into
```

Sources:
- [modules/ui_settings.py:58-71]()
- [modules/ui_settings.py:105-203]()

## Common Tasks

### Adding a Setting to Quicksettings

1. Go to the Settings Panel
2. Under "User Interface", find "Quicksettings list"
3. Add the desired setting name to the list
4. Apply and reload the UI

### Restoring Settings from Backup

1. Go to the "Extensions" tab
2. Select the "Config states" tab
3. Choose a saved configuration state
4. Select whether to restore extensions, WebUI, or both
5. Confirm the restoration

### Exporting and Importing Settings

Settings can be exported and imported through the "Defaults" tab in the Settings Panel:
- Export: Save current settings to a file
- Import: Load settings from a previously exported file

Sources:
- [modules/ui_settings.py:169-170]()

### Troubleshooting

If settings are not being applied correctly:
1. Check if the setting requires a UI reload
2. Verify that the config.json file is writable
3. Look for error messages in the console
4. Try restarting the application completely

For settings that affect model behavior but don't seem to work, unloading and reloading the model (available in the "Actions" tab) may be necessary.

Sources:
- [modules/ui_settings.py:183-196]()

---

# Page: Progress and Status Tracking

# Progress and Status Tracking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [extensions-builtin/prompt-bracket-checker/javascript/prompt-bracket-checker.js](extensions-builtin/prompt-bracket-checker/javascript/prompt-bracket-checker.js)
- [javascript/hints.js](javascript/hints.js)
- [javascript/progressbar.js](javascript/progressbar.js)
- [javascript/ui.js](javascript/ui.js)
- [modules/call_queue.py](modules/call_queue.py)
- [modules/progress.py](modules/progress.py)
- [script.js](script.js)

</details>



This document explains the progress and status tracking system in Stable Diffusion Web UI, which provides visual feedback during image generation processes. This includes progress bars, estimation of remaining time, live previews, and task queue management.

For information about the overall image generation pipeline, see [Image Generation Pipeline](#4).

## 1. Progress Tracking Architecture

The progress tracking system is divided into server-side and client-side components that communicate via API endpoints. This architecture allows for real-time updates while keeping the UI responsive during computationally intensive operations.

### Architecture Diagram

```mermaid
sequenceDiagram
    participant User
    participant Browser as Client-side JS
    participant Server as Python Backend
    participant Generation as Generation Process
    
    User->>Browser: Click generate button
    Browser->>Server: submit() request with task_id
    Server->>Browser: Return initial response
    
    Browser->>Browser: Show progress bar
    
    loop Every 500ms
        Browser->>Server: requestProgress(task_id)
        Server->>Generation: Check current status
        Generation->>Server: Return progress info
        Server->>Browser: Return ProgressResponse
        Browser->>Browser: Update progress bar, ETA, preview
    end
    
    Generation->>Server: Finish generation
    Browser->>Server: Final progress request
    Server->>Browser: Return completed=true
    Browser->>Browser: Remove progress bar
    Browser->>Browser: Display results
```

Sources: [javascript/progressbar.js:75-215](), [modules/progress.py:87-141]()

### Component Overview

```mermaid
graph TD
    User([User]) --> WebUI[Web Interface]
    
    subgraph "Client-side (JavaScript)"
        WebUI --> UI[UI Controls]
        UI --> ProgressBar[Progress Bar Display]
        UI --> LivePreview[Live Preview]
        UI --> TaskRestoration[Task Restoration]
        
        ProgressBar --> ProgressPolling[Progress Polling]
        LivePreview --> ProgressPolling
    end
    
    subgraph "Server-side (Python)"
        ProgressPolling --> ProgressAPI[/internal/progress API]
        ProgressAPI --> TaskTracker[Task State Tracker]
        
        TaskTracker --> CurrentTask[Current Task]
        TaskTracker --> PendingTasks[Task Queue]
        TaskTracker --> FinishedTasks[Finished Tasks]
        
        Generation[Generation Process] --> TaskTracker
        Generation --> SharedState[shared.state]
    end
    
    style ProgressAPI stroke-width:2px
    style TaskTracker stroke-width:2px
    style ProgressPolling stroke-width:2px
```

Sources: [modules/progress.py:16-20](), [javascript/progressbar.js:75-215]()

## 2. Task Management

### 2.1 Task States

Tasks in the WebUI progress through different states:

- **Pending**: Task is waiting in queue
- **Active**: Task is currently being processed
- **Completed**: Task has finished processing

These states are tracked in the server's global variables:
- `current_task`: Stores ID of currently executing task
- `pending_tasks`: OrderedDict of tasks waiting to be processed
- `finished_tasks`: List of recently completed tasks

Sources: [modules/progress.py:16-20](), [modules/progress.py:23-39]()

### 2.2 Task Creation and Identification

When generating images, a unique task ID is created using `randomId()` in JavaScript and passed to the backend. This ID is used to track the task throughout its lifecycle.

```mermaid
flowchart LR
    A[User clicks generate] --> B[randomId() creates ID]
    B --> C[ID stored in localStorage]
    B --> D[ID sent with generation request]
    D --> E[Server adds task to queue]
    E --> F[Progress tracking begins]
```

Task IDs are formatted as `task(TYPE-RANDOM)` where:
- `TYPE` identifies the generation type (txt2img, img2img, etc.)
- `RANDOM` is a unique alphanumeric string

Sources: [javascript/ui.js:150-166](), [javascript/progressbar.js:68-70](), [modules/progress.py:40-44]()

## 3. Progress Bar UI

### 3.1 Progress Bar Components

The progress bar UI consists of several elements:

1. **Progress bar**: Visual indicator of completion percentage
2. **Text information**: Shows percentage complete and ETA
3. **Live preview**: Shows the current state of the image being generated
4. **Title updates**: Adds progress percentage to browser tab title

During generation, submit buttons are hidden and replaced with interrupt/skip buttons.

Sources: [javascript/progressbar.js:100-151](), [javascript/ui.js:130-142]()

### 3.2 Progress Display Flow

```mermaid
flowchart TD
    Start[Start generation] --> CreateProgressBar[Create progress bar]
    CreateProgressBar --> RequestProgress[Request progress update]
    RequestProgress --> ProcessResponse[Process server response]
    
    ProcessResponse --> UpdateProgress[Update progress bar width]
    ProcessResponse --> UpdateText[Update text info & ETA]
    ProcessResponse --> UpdateTitle[Update browser title]
    ProcessResponse --> CheckLivePreview{Live preview available?}
    
    CheckLivePreview -->|Yes| UpdatePreview[Update live preview]
    CheckLivePreview -->|No| SkipPreview[Skip preview update]
    
    UpdateProgress --> CheckFinished{Is task complete?}
    UpdateText --> CheckFinished
    UpdateTitle --> CheckFinished
    UpdatePreview --> CheckFinished
    SkipPreview --> CheckFinished
    
    CheckFinished -->|No| Wait[Wait for refresh interval]
    Wait --> RequestProgress
    
    CheckFinished -->|Yes| RemoveProgress[Remove progress bar]
    RemoveProgress --> End[End]
```

Sources: [javascript/progressbar.js:75-215]()

## 4. Progress API

The server exposes an internal REST API endpoint at `/internal/progress` that provides progress information to the client. This API is the bridge between the generation process and the UI.

### 4.1 API Request/Response Format

**Request (ProgressRequest):**
```
{
  "id_task": "task(txt2img-ABC1234)",  // ID of the task to track
  "id_live_preview": 42,                // ID of last received preview
  "live_preview": true                  // Whether to include preview
}
```

**Response (ProgressResponse):**
```
{
  "active": true,            // Whether task is currently being processed
  "queued": false,           // Whether task is waiting in queue
  "completed": false,        // Whether task has completed
  "progress": 0.45,          // Progress from 0 to 1
  "eta": 23.5,               // Estimated time remaining in seconds
  "live_preview": "data:...", // Base64 encoded preview image
  "id_live_preview": 43,     // ID of current preview image
  "textinfo": "Sampling..."  // Text info about the current state
}
```

Sources: [modules/progress.py:55-73](), [modules/progress.py:87-141]()

### 4.2 Progress Calculation

Progress is calculated based on:
1. Number of jobs completed (`job_no / job_count`)
2. Current sampling step (`sampling_step / sampling_steps`) within the current job

The formula combines these to give an overall progress value from 0 to 1:

```
progress = job_no / job_count + (1 / job_count) * (sampling_step / sampling_steps)
```

The ETA is estimated by:
```
elapsed_time = current_time - start_time
predicted_duration = elapsed_time / progress
eta = predicted_duration - elapsed_time
```

Sources: [modules/progress.py:100-114]()

## 5. Live Preview

The live preview feature shows the current state of the image being generated, updated in real-time.

### 5.1 Preview Generation

When a client requests progress with `live_preview=true`:

1. The server captures the current image state from `shared.state.current_image`
2. The image is encoded in the format specified by `opts.live_previews_image_format` (PNG or JPEG)
3. The encoded image is converted to a data URI and sent to the client
4. The client displays the preview in the gallery area

The live preview is optimized based on image size to balance quality and performance.

Sources: [modules/progress.py:116-140](), [javascript/progressbar.js:178-207]()

## 6. Task Queue Management

The WebUI can handle multiple generation requests. When tasks exceed available resources, they're placed in a queue.

### 6.1 Queue Implementation

```mermaid
flowchart LR
    NewTask[New Task] --> TaskQueue[Pending Tasks]
    TaskQueue --> CurrentTask[Current Task]
    CurrentTask --> FinishedTasks[Finished Tasks]
    
    subgraph "Task States"
        TaskQueue
        CurrentTask
        FinishedTasks
    end
    
    style TaskQueue stroke-width:2px
    style CurrentTask stroke-width:2px
```

Tasks move through three collections:
1. `pending_tasks`: Tasks waiting to be processed (OrderedDict)
2. `current_task`: The currently active task (single task ID)
3. `finished_tasks`: Recently completed tasks (list, limited to 16 entries)

Sources: [modules/progress.py:16-20](), [modules/progress.py:23-39]()

### 6.2 Queue Display

For queued tasks, the progress bar shows queue position:
```
"In queue: X/Y"
```
Where X is the task's position and Y is the total queue size.

This information helps users understand when their task will start processing.

Sources: [modules/progress.py:92-98]()

## 7. Integration with Gradio UI

The progress tracking system integrates with the Gradio-based UI through JavaScript functions that show/hide UI elements based on generation state.

### 7.1 Submit Button States

The UI provides three states for the submit button area:
1. **Normal**: Submit button visible
2. **Generating**: Interrupt and Skip buttons visible
3. **Interrupting**: Interrupt button hidden, Skip and "interrupting" placeholder visible

These states provide visual feedback and control options during generation.

Sources: [javascript/ui.js:130-142]()

### 7.2 Progress Restoration

The WebUI stores active task IDs in browser localStorage, enabling restoration of progress tracking after page reloads or crashes. This is implemented via:

1. Task ID storage: `localSet("txt2img_task_id", id)` 
2. Progress restoration buttons: "🌀 Restore progress"
3. Restoration function: `restoreProgressTxt2img()` and `restoreProgressImg2img()`

Sources: [javascript/ui.js:144-241]()

## 8. Keyboard Shortcuts

The progress tracking system integrates with the keyboard shortcut system to provide control during generation:

- **Ctrl+Enter**: Restart generation (interrupt if running, then generate)
- **Alt/Option+Enter**: Skip current image in batch
- **Esc**: Interrupt generation

These shortcuts improve user experience by providing quick access to generation controls.

Sources: [script.js:143-191]()

## 9. Advanced Features

### 9.1 Wake Lock

To prevent device screens from turning off during long generation processes, the system can request a wake lock:

```javascript
wakeLock = await navigator.wakeLock.request('screen');
```

This is controlled by the `opts.prevent_screen_sleep_during_generation` setting.

Sources: [javascript/progressbar.js:81-98]()

### 9.2 Performance Statistics

At the end of generation, the system collects and displays performance statistics:
- Time taken
- VRAM usage (if memory monitoring is enabled)
  - Active peak memory
  - Reserved memory
  - System memory usage

This information helps users understand resource usage and optimize their workflow.

Sources: [modules/call_queue.py:93-131]()

---

# Page: Image Generation Pipeline

# Image Generation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [modules/img2img.py](modules/img2img.py)
- [modules/processing.py](modules/processing.py)
- [modules/sd_samplers.py](modules/sd_samplers.py)
- [modules/shared.py](modules/shared.py)
- [modules/txt2img.py](modules/txt2img.py)
- [modules/ui.py](modules/ui.py)

</details>



This document explains the core pipeline that transforms prompts or input images into generated images in the Stable Diffusion Web UI. It covers the processing workflow, key components, and how they interact to create images from text prompts (txt2img) or modify existing images (img2img).

For information about model management, see [Model Management](#5). For extension integration with the pipeline, see [Extension System](#6). For UI controls related to image generation, see [Image Generation Controls](#3.2).

## 1. Pipeline Overview

The image generation pipeline in Stable Diffusion Web UI orchestrates the process of converting user inputs (prompts and parameters) into generated images. The pipeline handles both text-to-image and image-to-image workflows through a unified architecture with specialized components.

```mermaid
flowchart TD
    User(User Input) --> UI[Web UI / API]
    UI --> Processing(Processing Setup)
    
    subgraph "Pipeline Core"
        Processing -->|creates| StableDiffusionProcessing[StableDiffusionProcessing]
        StableDiffusionProcessing -.->|variants| SDPTxt2Img[StableDiffusionProcessingTxt2Img]
        StableDiffusionProcessing -.->|variants| SDPImg2Img[StableDiffusionProcessingImg2Img]
        
        SDPTxt2Img --> process_images
        SDPImg2Img --> process_images
        
        process_images --> process_images_inner
        process_images_inner --> sample
        
        sample --> Sampler[Sampler Object]
        Sampler --> CFGDenoiser[CFGDenoiser]
    end
    
    subgraph "Model Components"
        StableDiffusionModel[SD Model] --> CLIP[Text Encoder/CLIP]
        StableDiffusionModel --> UNet[UNet]
        StableDiffusionModel --> VAE[VAE]
        
        CFGDenoiser --> UNet
        CLIP -.-> StableDiffusionProcessing
        process_images_inner --> VAE
    end
    
    subgraph "Script Integration"
        Scripts[Scripts System] -.-> process_images
        Scripts -.-> StableDiffusionProcessing
    end
    
    process_images_inner --> Results[Generated Images]
    Results --> UI
```

The pipeline follows these key steps:
1. User submits a generation request through the UI or API
2. A processing object is created with appropriate parameters
3. The `process_images()` function handles model setup and processing
4. The sampler progressively denoises the latent representation
5. The VAE decoder transforms the latent representation into an image
6. Results are returned to the user interface

Sources: [modules/processing.py:819-863](), [modules/txt2img.py:102-120](), [modules/img2img.py:152-253]()

## 2. Processing Classes

The pipeline uses a hierarchy of processing classes to handle different generation tasks:

```mermaid
classDiagram
    class StableDiffusionProcessing {
        +prompt: str
        +negative_prompt: str
        +width: int
        +height: int
        +steps: int
        +cfg_scale: float
        +sampler_name: str
        +seed: int
        +batch_size: int
        +n_iter: int
        +setup_prompts()
        +sample()
        +get_conds()
        +close()
    }
    
    class StableDiffusionProcessingTxt2Img {
        +enable_hr: bool
        +denoising_strength: float
        +hr_scale: float
        +hr_upscaler: str
        +hr_second_pass_steps: int
        +calculate_target_resolution()
    }
    
    class StableDiffusionProcessingImg2Img {
        +init_images: list
        +resize_mode: int
        +denoising_strength: float
        +mask: Image
        +inpainting_fill: int
        +inpaint_full_res: bool
        +inpaint_full_res_padding: int
    }
    
    StableDiffusionProcessing <|-- StableDiffusionProcessingTxt2Img
    StableDiffusionProcessing <|-- StableDiffusionProcessingImg2Img
    
    class Processed {
        +images: list
        +prompt: str
        +seed: int
        +info: str
        +width: int
        +height: int
        +infotext(p, index)
        +js()
    }
```

### 2.1. StableDiffusionProcessing

The base processing class contains shared functionality and parameters for all generation types:

- **Purpose**: Encapsulates generation parameters and provides methods for the generation process
- **Key fields**: 
  - Generation parameters (width, height, cfg_scale, steps, etc.)
  - Prompt and negative prompt
  - Model references and cache
- **Key methods**:
  - `setup_prompts()`: Prepares all prompts for batch processing
  - `get_conds()`: Gets conditioning tensors for positive and negative prompts
  - `sample()`: Abstract method implemented by subclasses to perform sampling
  - `close()`: Cleanup method to free resources

Sources: [modules/processing.py:137-240](), [modules/processing.py:398-416]()

### 2.2. Specialized Processing Classes

#### StableDiffusionProcessingTxt2Img
Handles text-to-image generation with additional support for high-resolution fix:

- **Specific fields**:
  - `enable_hr`: Enables high-resolution refinement pass
  - `hr_scale`: Scale factor for high-resolution
  - `hr_upscaler`: Upscaler to use for high-resolution
  - `hr_second_pass_steps`: Steps for the high-resolution refinement pass

#### StableDiffusionProcessingImg2Img
Handles image-to-image transformation:

- **Specific fields**:
  - `init_images`: List of input images to process
  - `denoising_strength`: Controls how much to preserve of the original image
  - `mask`: Optional mask for inpainting
  - `inpainting_fill`: Method to fill masked areas before processing
  - `resize_mode`: How to handle resizing of input images

Sources: [modules/processing.py:136-240]()

## 3. Core Pipeline Execution

The central function in the pipeline is `process_images()`, which orchestrates the entire generation process:

```mermaid
sequenceDiagram
    participant UI as UI/API
    participant process_images
    participant scripts as Script System
    participant process_inner as process_images_inner
    participant model as SD Model
    participant sampler as Sampler
    
    UI->>+process_images: Call with processing object
    process_images->>scripts: before_process(p)
    
    process_images->>model: Apply token merging
    process_images->>+process_inner: Call inner processing
    
    process_inner->>model: Load model if needed
    process_inner->>process_inner: Setup seeds & prompts
    process_inner->>scripts: process(p)
    
    process_inner->>process_inner: Create latent tensors
    
    loop For each batch
        process_inner->>+sampler: Sample
        sampler->>-process_inner: Return latents
        process_inner->>model: Decode latents to images
        process_inner->>process_inner: Post-process images
    end
    
    process_inner->>-process_images: Return Processed object
    
    process_images->>model: Clean up token merging
    process_images->>-UI: Return results
```

### 3.1. Process Images Function

The `process_images()` function is the entry point for all image generation:

1. It handles script callbacks before processing starts
2. Applies override settings and token merging
3. Calls the inner processing loop
4. Cleans up and restores any override settings

Sources: [modules/processing.py:819-863]()

### 3.2. Process Images Inner

The `process_images_inner()` function contains the main generation loop:

1. Sets up seeds and prompts for batch processing
2. Initializes the processing object and runs script callbacks
3. Creates random latent tensors as starting points
4. Loops through batches, calling the sampler for each batch
5. Decodes the latent representations to images
6. Applies post-processing like face restoration
7. Returns a `Processed` object with results

Sources: [modules/processing.py:863-918](), [modules/processing.py:919-1045]()

## 4. Sampling Process

The sampling process is where the actual image generation occurs, progressively denoising random latents into coherent images.

```mermaid
flowchart TD
    sample[p.sample] --> create_random[Create random tensors]
    create_random --> setup_conds[Setup prompt conditioning]
    
    setup_conds --> get_sampler[Get sampler for model]
    get_sampler --> CFGDenoiser[Create CFG denoiser]
    
    CFGDenoiser --> sample_loop[Sampling loop]
    sample_loop --> result_latents[Resulting latents]
    
    result_latents --> decode[Decode via VAE]
    decode --> post_process[Post-process images]
    
    subgraph "Sampling Loop"
        CFGDenoiser --> |per step| UNet[UNet predictions]
        UNet --> |noise prediction| NextLatent[Update latent]
        NextLatent --> |until done| FinalLatent[Final denoised latent]
    end
```

### 4.1. Samplers

The Web UI supports various sampling algorithms, each with different characteristics:

- **K-Diffusion samplers**: DPM++ 2M, Euler a, DPM++ SDE, etc.
- **DDIM-based samplers**: DDIM, PLMS
- **LCM samplers**: Fast specialized samplers

Samplers are selected via the UI, and the appropriate sampler object is constructed by the `create_sampler()` function. Each sampler implements a different algorithm for the denoising process.

Sources: [modules/sd_samplers.py:11-16](), [modules/sd_samplers.py:33-44]()

### 4.2. Conditioning

The conditioning process is what guides the generation based on prompts:

1. Text prompts (positive and negative) are processed by the CLIP text encoder
2. For img2img, additional image conditioning is created from input images
3. Classifier-Free Guidance (CFG) is applied using both positive and negative conditioning
4. The `CFGDenoiser` class combines conditioning results during the sampling process

Sources: [modules/processing.py:492-506](), [modules/processing.py:375-396]()

## 5. Text-to-Image vs. Image-to-Image

The pipeline supports two primary generation modes:

### 5.1. Text-to-Image (txt2img)

Text-to-image generation starts from random noise and is fully guided by the text prompt:

1. Random latent tensors are created as the starting point
2. Text prompts are processed into conditioning
3. The sampler denoises from pure noise to image
4. Optional high-resolution refinement pass can be applied

```mermaid
flowchart LR
    prompt[Text Prompt] --> conditioning[CLIP Conditioning]
    random[Random Noise] --> sampling[Sampling Process]
    conditioning --> sampling
    sampling --> latent[Denoised Latent]
    latent --> VAE[VAE Decoder]
    VAE --> image[Final Image]
    
    subgraph "Optional High-Res Fix"
        image --> upscale[Upscale]
        upscale --> refine[Second Sampling Pass]
        refine --> hires[High-Res Image]
    end
```

Sources: [modules/txt2img.py:14-55](), [modules/txt2img.py:102-120]()

### 5.2. Image-to-Image (img2img)

Image-to-image starts with an existing image and modifies it according to the prompt:

1. Initial image is encoded into the latent space
2. Noise is added proportional to the denoising strength
3. The sampler denoises from this partially-noised state
4. Special handling for masks when inpainting

```mermaid
flowchart LR
    image[Input Image] --> encode[VAE Encoder]
    encode --> initial_latent[Initial Latent]
    initial_latent --> add_noise[Add Noise]
    
    prompt[Text Prompt] --> conditioning[CLIP Conditioning]
    
    add_noise --> |denoising_strength| noisy_latent[Noisy Latent]
    noisy_latent --> sampling[Sampling Process]
    conditioning --> sampling
    
    sampling --> denoised[Denoised Latent]
    denoised --> VAE[VAE Decoder]
    VAE --> result[Result Image]
    
    subgraph "Inpainting Mode"
        mask[Mask] -.-> |optional| masked_encode[Masked Encoding]
        masked_encode -.-> initial_latent
    end
```

Sources: [modules/img2img.py:152-253](), [modules/processing.py:375-396]()

## 6. High-Resolution Fix

The high-resolution fix is a two-stage process used in txt2img to generate higher resolution images:

1. First, an image is generated at the base resolution
2. Then, this image is upscaled using the specified upscaler
3. Finally, a second pass of Stable Diffusion refines the upscaled image

```mermaid
sequenceDiagram
    participant p as Processing Object
    participant model as SD Model
    participant sampler as Sampler
    participant vae as VAE
    
    p->>p: Calculate target resolution
    p->>+model: First pass at base resolution
    model->>+sampler: Sampling at base res
    sampler->>-model: Return base latents
    model->>vae: Decode to image
    vae->>-p: Return base image
    
    p->>p: Upscale image with selected upscaler
    p->>+model: Second pass with hr params
    model->>+sampler: Sampling with denoising_strength
    sampler->>-model: Return refined latents
    model->>vae: Decode to final image
    vae->>-p: Return high-res image
```

The high-resolution parameters in `StableDiffusionProcessingTxt2Img` control this process:

- `enable_hr`: Enables the high-resolution pass
- `hr_scale`: Factor to scale by (e.g., 2.0 doubles both dimensions)
- `hr_upscaler`: Method to use for initial upscaling
- `denoising_strength`: How much to modify the upscaled image
- `hr_second_pass_steps`: Steps for the refinement pass
- `hr_resize_x/y`: Target dimensions for resizing

Sources: [modules/processing.py:97-100](), [modules/txt2img.py:32-44]()

## 7. Inpainting and Masking

Inpainting allows for targeted image modification using masks:

1. A mask defines which areas of the image should be modified
2. The masked areas are filled according to the inpainting method
3. Special conditioning is created that combines the original image and mask
4. The sampler preserves unmasked areas while generating content for masked regions

The Web UI supports several inpainting modes:
- Regular inpainting with a mask
- Inpaint sketch mode
- Inpaint upload mode (separate image and mask)

Sources: [modules/processing.py:337-371](), [modules/img2img.py:163-176]()

## 8. Pipeline Results

The result of the pipeline is a `Processed` object containing:

- `images`: List of generated images
- `seed`, `subseed`: Seeds used for generation
- `prompt`, `negative_prompt`: The prompts used
- `info`: Generation parameters formatted as text
- Various metadata about the generation process

This information is passed back to the UI for display and can be saved with the images as metadata.

Sources: [modules/processing.py:516-608](), [modules/processing.py:705-817]()

## 9. Extension Points

The pipeline provides several integration points for extensions:

1. **Script system**: Called at various points during processing
   - `before_process`: Before processing starts
   - `process`: During the main processing setup
   - `postprocess`: After images are generated

2. **Callback system**: Allows extensions to modify behavior at specific points
   - Token counting
   - Model loading
   - Image saving

3. **Custom samplers**: Extensions can register additional sampling methods

Sources: [modules/processing.py:820-822](), [modules/processing.py:864-916]()

## 10. Performance Considerations

The pipeline includes several optimizations:

1. **Batching**: Processing multiple images at once for efficiency
2. **Caching**: Caching conditioning results to avoid redundant computation
3. **Token merging**: Optional optimization to reduce memory usage
4. **Prompt attention**: Parse prompts with weighting to emphasize important concepts

Sources: [modules/processing.py:440-490](), [modules/processing.py:841-850]()

---

The image generation pipeline is the heart of Stable Diffusion Web UI, orchestrating the complex process of transforming text or images into new AI-generated artwork. Understanding the components and flow of this pipeline is key to effectively using and potentially extending the Web UI.

---

# Page: Text-to-Image (txt2img)

# Text-to-Image (txt2img)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [modules/img2img.py](modules/img2img.py)
- [modules/processing.py](modules/processing.py)
- [modules/sd_samplers.py](modules/sd_samplers.py)
- [modules/shared.py](modules/shared.py)
- [modules/txt2img.py](modules/txt2img.py)
- [modules/ui.py](modules/ui.py)

</details>



Text-to-Image (txt2img) is the primary image generation system in Stable Diffusion Web UI, allowing users to create images from text descriptions (prompts). This page documents the txt2img pipeline, its components, and how they interact to generate images.

For information about modifying existing images using Stable Diffusion, see [Image-to-Image (img2img)](#4.2).

## Overview

The txt2img system takes a text prompt and optional parameters, processes them through a Stable Diffusion model, and outputs one or more generated images. The system supports batch processing, various samplers, and advanced features like high-resolution refinement.

```mermaid
flowchart TD
    subgraph User_Interface
        prompt[Text Prompt]
        neg_prompt[Negative Prompt]
        params[Generation Parameters]
        submit[Generate Button]
    end

    subgraph Processing_Pipeline
        SDProcessingTxt2Img[StableDiffusionProcessingTxt2Img]
        process_images[process_images function]
        sampler[Sampler]
        denoiser[CFG Denoiser]
    end

    subgraph Model_Components
        clip[CLIP Text Encoder]
        unet[UNet]
        vae[VAE Decoder]
    end

    prompt --> SDProcessingTxt2Img
    neg_prompt --> SDProcessingTxt2Img
    params --> SDProcessingTxt2Img
    submit --> txt2img_function

    txt2img_function[txt2img function] --> SDProcessingTxt2Img
    SDProcessingTxt2Img --> process_images
    process_images --> sampler
    sampler --> denoiser
    denoiser --> unet

    clip --> SDProcessingTxt2Img
    
    unet --> latents[Latent Representation]
    latents --> vae
    vae --> final_images[Generated Images]
```

Sources: [modules/txt2img.py:102-120](), [modules/processing.py:819-863]()

## Core Components

### txt2img Function

The central function of the txt2img system is the `txt2img` function in `modules/txt2img.py`. This function:

1. Creates a processing object with user parameters
2. Runs any applicable scripts
3. Processes the images
4. Returns the results to the UI

```mermaid
sequenceDiagram
    participant UI as Web UI
    participant txt2img as txt2img function
    participant Processing as StableDiffusionProcessingTxt2Img
    participant Scripts as Script System
    participant Core as process_images

    UI->>txt2img: User parameters
    txt2img->>Processing: Create processing object
    txt2img->>Scripts: Run scripts
    alt Scripts returned results
        Scripts->>txt2img: Processed images
    else No script results
        txt2img->>Core: Process images
        Core->>txt2img: Processed images
    end
    txt2img->>UI: Return images and info
```

Sources: [modules/txt2img.py:102-120]()

### StableDiffusionProcessingTxt2Img

This class extends the base `StableDiffusionProcessing` class with specific functionality for text-to-image generation. It handles:

- Prompt and negative prompt processing
- Parameter setup and validation
- Integration with the model

The processing class contains all the parameters needed for generation, including dimensions, samplers, batch sizes, and special features like high-resolution fix.

Sources: [modules/processing.py:136-218]()

## User Interface Components

The txt2img interface is built using Gradio components and is organized into several sections:

| Section | Components | Purpose |
|---------|------------|---------|
| Prompt  | Text input, styles dropdown | Define what you want to generate |
| Negative Prompt | Text input | Define what to avoid in generation |
| Dimensions | Width/height sliders | Set image size |
| Batch Count/Size | Sliders | Control number of images |
| CFG Scale | Slider | Control prompt influence strength |
| Sampler | Dropdown | Select sampling algorithm |
| Steps | Slider | Set denoising steps |
| Hires Fix | Accordion panel | Enable two-pass high-resolution generation |

The UI is defined in the `create_ui` function in `modules/ui.py`, which sets up all components and their interactions.

Sources: [modules/ui.py:253-497]()

## Generation Process

When a user initiates generation, the following process occurs:

1. **Initialization**:
   - User parameters are collected and a `StableDiffusionProcessingTxt2Img` object is created
   - Seeds are set (either from user input or randomly generated)
   
2. **Prompt Processing**:
   - Prompts are processed and styles are applied
   - Extra network tags (like LoRA, Textual Inversion) are parsed
   - Prompts are encoded through CLIP to create conditioning vectors

3. **Script Execution**:
   - Any active scripts are run, which may modify parameters or the process

4. **Image Generation**:
   - Random noise is generated based on the seed
   - The sampler gradually denoises the noise while being guided by the conditioning
   - The UNet predicts noise residuals at each step
   - CFG (Classifier-Free Guidance) steers generation toward the prompt

5. **VAE Decoding**:
   - The final latent representation is decoded by the VAE to produce a visible image

6. **Post-processing**:
   - Optional face restoration may be applied
   - Images are saved (if enabled)
   - Generation info is recorded

Sources: [modules/processing.py:819-863](), [modules/processing.py:863-928]()

## High-Resolution Fix

A special feature of txt2img is the high-resolution fix (hires fix), which uses a two-stage generation process:

1. First, generate an image at a lower resolution
2. Then upscale this image and refine it with a second pass of denoising

This allows generating larger images with better detail while using less VRAM.

```mermaid
flowchart TD
    prompt[Text Prompt] --> initial_gen[Initial Generation]
    initial_gen --> latent_img[Initial Latent Image]
    latent_img --> upscale[Upscale Latent]
    upscale --> refined[Refined Latent Image]
    refined --> vae[VAE Decode]
    vae --> final[Final High-Res Image]
    
    hr_params[Hires Parameters] --> upscale
    hr_params --> refined
```

The hires fix parameters include:
- Upscaler selection
- Scale factor or target resolution
- Denoising strength for the second pass
- Optional separate prompt for the second pass

Sources: [modules/ui.py:311-339](), [modules/processing.py:93-100]()

## Parameter Deep Dive

### CFG Scale

Classifier-Free Guidance scale controls how strongly the image generation is influenced by your prompt. Higher values result in images that more closely match the prompt but may have lower quality or artifacts.

### Sampler Selection

The WebUI supports multiple sampling algorithms, each with different characteristics:

| Sampler Type | Properties | Best Use Cases |
|--------------|------------|----------------|
| Euler a | Fast, good quality | General purpose |
| DPM++ 2M Karras | High quality | Detailed images |
| LCM | Very fast | Quick iterations |
| DDIM | Deterministic | Reproducible results |

Sources: [modules/sd_samplers.py:11-16]()

### Seeds and Variations

- **Seed**: Controls the initial noise pattern, allowing reproducible results
- **Variation Seed**: Allows blending between two different seeds
- **Variation Strength**: Controls how much the variation seed influences the result

Sources: [modules/processing.py:616-618](), [modules/processing.py:674-686]()

## Integration with Script System

The txt2img system integrates with the WebUI's script system, allowing extensions to modify the generation process. Scripts can:

- Add new UI elements
- Modify parameters before generation
- Process or modify the generated images
- Implement entirely new generation workflows

When txt2img is called, the system checks for any active scripts and executes them first. If a script returns a result, that result is used; otherwise, the normal generation process continues.

```mermaid
flowchart LR
    txt2img_call[txt2img function called] --> scripts_run{Run scripts?}
    scripts_run -->|Yes| script_processing[Script Processing]
    scripts_run -->|No| normal_processing[Normal Processing]
    
    script_processing -->|Result?| yes_result{Yes}
    script_processing -->|No result| normal_processing
    
    yes_result -->|Return| script_result[Script Result]
    normal_processing -->|Return| normal_result[Processing Result]
```

Sources: [modules/txt2img.py:104-109]()

## Infotext Generation

After images are generated, the system creates detailed "infotext" containing all the parameters used for generation. This enables:

- Reproducibility of results
- Sharing settings with others
- Analyzing what parameters led to good results

The infotext is stored in the PNG metadata and displayed in the UI.

Sources: [modules/processing.py:705-815]()

## Technical Implementation Details

The txt2img system is implemented across several files:

- `modules/txt2img.py`: Main functions for handling txt2img requests
- `modules/processing.py`: Core processing logic for image generation
- `modules/ui.py`: User interface components
- `modules/sd_samplers.py`: Sampling methods
- `modules/shared.py`: Global state and configuration

The main generation process happens in `process_images` and its companion `process_images_inner` functions, which handle the complex workflow of image generation.

Sources: [modules/processing.py:819-863](), [modules/txt2img.py:14-55]()

---

# Page: Image-to-Image (img2img)

# Image-to-Image (img2img)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [modules/img2img.py](modules/img2img.py)
- [modules/processing.py](modules/processing.py)
- [modules/sd_samplers.py](modules/sd_samplers.py)
- [modules/shared.py](modules/shared.py)
- [modules/txt2img.py](modules/txt2img.py)
- [modules/ui.py](modules/ui.py)

</details>



Image-to-Image (img2img) is a core feature of Stable Diffusion Web UI that transforms existing images based on text prompts and other parameters. Unlike Text-to-Image ([see section 4.1](#4.1)), which generates images from scratch, img2img uses an existing image as a starting point, allowing you to modify, enhance, or completely transform it while preserving some aspects of the original structure.

## 1. Overview

The img2img system provides several operation modes:

- **Standard img2img**: Transform an existing image according to a text prompt
- **Sketch**: Use a drawn sketch as the basis for image generation
- **Inpaint**: Selectively modify parts of an image using a mask
- **Inpaint Sketch**: Combine sketching and inpainting
- **Batch Processing**: Process multiple images with the same parameters

All modes rely on the same underlying processing pipeline but differ in how they prepare the input image and mask.

## 2. System Architecture

### Img2Img Pipeline

```mermaid
flowchart TD
    subgraph "User Interface"
        UI_Input["User Input\n- Image\n- Prompt\n- Parameters"]
        UI_Tabs["Mode Selection\n- Standard\n- Sketch\n- Inpaint\n- Batch"]
        UI_Output["Generated Images"]
    end

    subgraph "Processing Setup"
        SD_Processing["StableDiffusionProcessingImg2Img\n- init_images\n- mask\n- denoising_strength\n- resize_mode"]
    end

    subgraph "Image Generation Core"
        Process["process_images()"]
        Sampler["Sampler"]
        CFG_Denoiser["CFGDenoiser"]
        
        Image_Conditioning["img2img_image_conditioning()"]
    end

    subgraph "Model Components"
        SD_Model["SD Model"]
        CLIP["Text Encoder/CLIP"]
        UNet["UNet"]
        VAE_Encode["VAE Encoder"]
        VAE_Decode["VAE Decoder"]
    end

    UI_Input --> UI_Tabs
    UI_Tabs --> SD_Processing
    SD_Processing --> Process
    
    Process --> VAE_Encode
    VAE_Encode --> Sampler
    Sampler --> CFG_Denoiser
    CFG_Denoiser --> UNet
    
    Process --> Image_Conditioning
    Image_Conditioning --> CFG_Denoiser
    
    CLIP --> Process
    
    Process --> VAE_Decode
    VAE_Decode --> UI_Output
```

Sources: [modules/processing.py:375-396](), [modules/processing.py:819-864](), [modules/img2img.py:152-253]()

### Mode Selection and Image Preparation

```mermaid
flowchart LR
    Input["User Input"] --> ModeSelect["Mode Selection"]
    
    ModeSelect --> Standard["Mode 0: Standard\nInit Image"]
    ModeSelect --> Sketch["Mode 1: Sketch\nSketch Drawing"]
    ModeSelect --> Inpaint["Mode 2: Inpaint\nImage + Mask"]
    ModeSelect --> InpaintSketch["Mode 3: Inpaint Sketch\nSketch + Original"]
    ModeSelect --> InpaintUpload["Mode 4: Inpaint Upload\nImage + Separate Mask"]
    ModeSelect --> Batch["Mode 5: Batch\nMultiple Images"]
    
    Standard --> ImagePrep["Image Preparation"]
    Sketch --> ImagePrep
    Inpaint --> ImagePrep
    InpaintSketch --> ImagePrep
    InpaintUpload --> ImagePrep
    Batch --> BatchProcess["Batch Processing"]
    
    ImagePrep --> Processing["StableDiffusionProcessingImg2Img"]
    BatchProcess --> Processing
    
    Processing --> Output["Generated Images"]
```

Sources: [modules/img2img.py:152-182](), [modules/img2img.py:20-149]()

## 3. Processing Workflow

The img2img processing follows these steps:

1. **Input Preparation**: The user provides an input image, a text prompt, and various parameters
2. **Image Encoding**: The input image is encoded into the latent space by the VAE encoder
3. **Noise Addition**: Based on the denoising strength, a certain amount of noise is added to the latent representation
4. **Denoising**: The model gradually removes noise from the latent representation, guided by the prompt
5. **Decoding**: The final latent representation is decoded back into an image

### Key Processing Class

The primary class responsible for img2img processing is `StableDiffusionProcessingImg2Img`, which extends the base `StableDiffusionProcessing` class and adds img2img-specific functionality.

| Parameter | Description |
|-----------|-------------|
| `init_images` | List of input images to process |
| `resize_mode` | How to resize images (0=Just resize, 1=Crop and resize, 2=Resize and fill, 3=Just resize (latent upscale)) |
| `denoising_strength` | Controls how much to preserve from the original image (0.0-1.0) |
| `mask` | Optional mask for inpainting |
| `mask_blur` | Amount of blur to apply to the mask |
| `inpainting_fill` | Method for filling masked regions |
| `inpaint_full_res` | Whether to inpaint at full resolution |
| `inpaint_full_res_padding` | Padding for full-resolution inpainting |

Sources: [modules/processing.py:136-227](), [modules/img2img.py:192-215]()

## 4. Operation Modes

### 4.1 Standard Img2Img

In standard mode, the entire input image is transformed according to the prompt. The denoising strength parameter controls how much of the original image is preserved:

- Low denoising strength (0.0-0.3): Subtle changes, preserves most of the original
- Medium denoising strength (0.3-0.7): Moderate transformation
- High denoising strength (0.7-1.0): Extensive transformation, uses input mostly for composition

```
Original Image → VAE Encode → Add Noise (based on denoising_strength) → Denoise → VAE Decode → Result
```

Sources: [modules/img2img.py:157-159](), [modules/processing.py:375-396]()

### 4.2 Sketch Mode

Sketch mode allows using a simple drawing or sketch as input. The model will try to interpret the sketch and generate a detailed image based on it:

```
Sketch → VAE Encode → Add Noise → Denoise → VAE Decode → Detailed Image
```

Sketch mode works best with high denoising strength (0.8-1.0) since sketches typically lack detail.

Sources: [modules/img2img.py:160-162](), [modules/ui.py:545-546]()

### 4.3 Inpainting Modes

Inpainting allows selective modification of parts of an image by specifying a mask:

#### Standard Inpainting
Uses a dedicated drawing interface where you can paint a mask over the image:

```
Image + Mask → VAE Encode → Apply Mask → Add Noise to Masked Region → Denoise → VAE Decode → Result
```

#### Inpaint Sketch
Combines sketching and inpainting. Changes between the sketch and original image create the mask automatically:

```
Original + Sketch → Generate Mask from Differences → Apply Inpainting → Result
```

#### Inpaint Upload
Allows uploading a separate image and mask:

```
Image + Separate Mask → Apply Inpainting → Result
```

Sources: [modules/img2img.py:163-176](), [modules/ui.py:548-568](), [modules/processing.py:336-371]()

### 4.4 Batch Processing

Batch mode processes multiple images using the same parameters:

```
Multiple Images → Process Each with Same Parameters → Multiple Results
```

Batch processing supports two source types:
- Upload: Process a batch of uploaded images
- From directory: Process images from a specified directory

Sources: [modules/img2img.py:20-149](), [modules/ui.py:570-592]()

## 5. Image Conditioning

A critical part of the img2img process is image conditioning, which informs the diffusion model about the input image. Different conditioning methods are used depending on the mode:

```mermaid
flowchart TD
    Start["img2img_image_conditioning()"] --> CheckType{"Conditioning Type"}
    
    CheckType -->|"Depth2Image"| DepthCond["depth2img_image_conditioning()\nHandles depth model"]
    CheckType -->|"Edit"| EditCond["edit_image_conditioning()\nFor image editing models"]
    CheckType -->|"Inpainting"| InpaintCond["inpainting_image_conditioning()\nFor masked regions"]
    CheckType -->|"SDXL Inpaint"| SDXLCond["SDXL inpainting conditioning"]
    CheckType -->|"UnCLIP"| UnCLIPCond["unclip_image_conditioning()\nFor UnCLIP models"]
    CheckType -->|"Other"| DummyCond["Creates dummy conditioning"]
    
    DepthCond --> Return["Return Image Conditioning"]
    EditCond --> Return
    InpaintCond --> Return
    SDXLCond --> Return
    UnCLIPCond --> Return
    DummyCond --> Return
```

Sources: [modules/processing.py:375-396](), [modules/processing.py:336-371]()

## 6. Key Parameters

### 6.1 Denoising Strength

This is perhaps the most important parameter for img2img. It controls how much of the original image is preserved:

- **0.0**: No change to the original image
- **1.0**: Complete transformation (equivalent to txt2img with the same seed and input image as a reference)

Technically, denoising strength determines how much noise is added to the latent representation of the input image before the denoising process begins.

### 6.2 Resize Modes

| Mode | Description |
|------|-------------|
| Just resize | Simply resizes the image to target dimensions |
| Crop and resize | Crops the image to maintain aspect ratio, then resizes |
| Resize and fill | Resizes and fills empty areas with content |
| Just resize (latent upscale) | Resizes in the latent space |

Sources: [modules/ui.py:618]()

### 6.3 Mask Settings (for Inpainting)

| Parameter | Description |
|-----------|-------------|
| Mask blur | Blurs the edges of the mask for smoother transitions |
| Mask alpha | Controls the opacity/strength of the mask |
| Inpainting fill | Method for filling masked areas (fill, original, latent noise, latent nothing) |
| Inpaint at full resolution | Processes only the masked area at full resolution |

Sources: [modules/ui.py:548-568](), [modules/img2img.py:163-176]()

## 7. Image Conditioning Methods

The `img2img_image_conditioning` function in processing.py handles different methods of conditioning depending on the model type:

### 7.1 Standard Conditioning

For most models, the function creates a simple conditioning tensor from the encoded latent image.

### 7.2 Inpainting Conditioning

For inpainting models (those with conditioning_key 'hybrid' or 'concat'), the function:
1. Creates a masked version of the original image
2. Encodes this masked image
3. Concatenates the mask and the encoded image as conditioning

### 7.3 Special Model Conditioning

- **Depth2Image models**: Creates conditioning from depth information
- **UnCLIP models**: Uses the model's embedder to create conditioning
- **SDXL Inpainting**: Uses specialized conditioning for SDXL models

Sources: [modules/processing.py:375-396](), [modules/processing.py:336-371]()

## 8. Integration with Scripts

The img2img system is designed to work with extension scripts through the ScriptRunner system. Before processing begins:

1. The scripts for img2img are initialized
2. Script callbacks can modify the processing parameters
3. After processing, scripts can further modify the results

This allows for extensive customization of the img2img process through extensions.

Sources: [modules/img2img.py:131-142](), [modules/img2img.py:240-242]()

## 9. Technical Implementation

### 9.1 Core Function: `img2img`

The `img2img` function in modules/img2img.py is the main entry point for the img2img process. It:

1. Processes input parameters from the UI
2. Determines the operation mode
3. Prepares the image and mask
4. Creates a `StableDiffusionProcessingImg2Img` instance
5. Runs processing and returns results to the UI

Sources: [modules/img2img.py:152-253]()

### 9.2 Batch Processing: `process_batch`

The `process_batch` function handles processing multiple images with the same parameters. It:

1. Collects images from the specified source
2. Processes each image with the same parameters
3. Optionally uses inpainting masks from a specified directory
4. Can extract parameters from PNG info if requested

Sources: [modules/img2img.py:20-149]()

### 9.3 UI Components

The img2img UI is defined in modules/ui.py and includes:

1. Multiple tab interfaces for different modes
2. Image editors with mask drawing capabilities
3. Parameter controls for all aspects of the process
4. Batch processing interface
5. Copy buttons to move images between tabs

Sources: [modules/ui.py:507-615]()

## 10. Examples of Use Cases

1. **Style Transfer**: Transform a photo to match an artistic style
2. **Content Modification**: Change elements in a scene while preserving composition
3. **Refinement**: Enhance or clean up rough sketches or low-quality images
4. **Variations**: Create multiple variations of an existing image
5. **Inpainting**: Fix or replace specific parts of an image
6. **Outpainting**: Extend an image beyond its original boundaries
7. **Batch Processing**: Apply consistent modifications to a set of images

## 11. Comparison with Text-to-Image

| Feature | Img2Img | Txt2Img |
|---------|---------|---------|
| Input | Requires an initial image | Starts from random noise |
| Control | Higher control over composition | Less control over precise details |
| Denoising | Uses denoising strength parameter | Always uses full noise (equivalent to strength=1.0) |
| Modes | Multiple (standard, sketch, inpaint, etc.) | Single mode |
| Use cases | Modification, refinement, targeted generation | Creation from scratch, open-ended generation |

Sources: [modules/img2img.py:152-253](), [modules/txt2img.py:14-120]()

---

# Page: Samplers and Schedulers

# Samplers and Schedulers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [modules/img2img.py](modules/img2img.py)
- [modules/processing.py](modules/processing.py)
- [modules/sd_samplers.py](modules/sd_samplers.py)
- [modules/sd_samplers_kdiffusion.py](modules/sd_samplers_kdiffusion.py)
- [modules/shared.py](modules/shared.py)
- [modules/txt2img.py](modules/txt2img.py)
- [modules/ui.py](modules/ui.py)
- [scripts/xyz_grid.py](scripts/xyz_grid.py)

</details>



This page explains the sampling methods and noise schedulers used in the Stable Diffusion WebUI. Samplers are algorithms that control how the diffusion process generates images from noise, while schedulers determine the noise reduction rate during this process. Together, they significantly impact both image quality and generation speed.

For information about processing parameters that can be used with samplers, see [Processing Parameters](#4.4).

## 1. Overview of the Sampling System

The Stable Diffusion WebUI provides multiple sampling algorithms that dictate how the denoising process occurs during image generation. Each sampler has specific characteristics affecting quality, speed, and artifacts in the generated images.

```mermaid
flowchart TD
    subgraph "Sampling Architecture"
        Processing[Processing]
        Sampler[Sampler]
        CFGDenoiser[CFGDenoiser]
        Scheduler[Scheduler]
        
        Processing -->|uses| Sampler
        Sampler -->|uses| CFGDenoiser
        Sampler -->|configures with| Scheduler
    end
    
    subgraph "Sampler Types"
        KDiffusion[K-Diffusion Samplers]
        Timesteps[Timestep Samplers]
        LCM[LCM Samplers]
        
        Sampler --- KDiffusion
        Sampler --- Timesteps
        Sampler --- LCM
    end
    
    subgraph "External Components"
        UNet[UNet]
        VaeDecoder[VAE Decoder]
        
        CFGDenoiser -->|calls| UNet
        Sampler -->|final output to| VaeDecoder
    end
```

Sources:  
[modules/sd_samplers.py:11-20]()  
[modules/sd_samplers_kdiffusion.py:11-27]()  
[modules/processing.py:397-406]()  

## 2. Sampler Architecture

Samplers are organized in a hierarchical architecture that allows for flexibility and extensibility. The system uses a common interface through the `Sampler` base class with specialized implementations for different sampling algorithms.

```mermaid
classDiagram
    class SamplerData {
        +String name
        +function constructor
        +list aliases
        +dict options
    }
    
    class Sampler {
        +String name
        +model_wrap
        +model_wrap_cfg
        +initialize(p)
        +sample()
        +sample_img2img()
    }
    
    class KDiffusionSampler {
        +String funcname
        +options
        +get_sigmas(p, steps)
        +sample()
        +sample_img2img()
    }
    
    SamplerData --> Sampler : instantiates
    Sampler <|-- KDiffusionSampler : extends
    
    class CFGDenoiser {
        +model
        +inner_model
        +mask
        +nmask
        +init_latent
        +forward(x, sigma, uncond, cond)
    }
    
    KDiffusionSampler --> CFGDenoiser : uses
```

Sources:  
[modules/sd_samplers_common.py]()  
[modules/sd_samplers_kdiffusion.py:52-67]()  
[modules/sd_samplers.py:25-44]()  

## 3. Available Samplers

The WebUI includes three categories of samplers:

### 3.1 K-Diffusion Samplers

K-Diffusion samplers are the most commonly used and provide a variety of algorithms with different quality and speed tradeoffs:

| Sampler Name | Internal Function | Description |
|--------------|-------------------|-------------|
| DPM++ 2M | sample_dpmpp_2m | Second-order Midpoint method, good quality/speed balance |
| DPM++ SDE | sample_dpmpp_sde | Stochastic Differential Equation method, useful for creative results |
| DPM++ 2M SDE | sample_dpmpp_2m_sde | Combines 2M with SDE, versatile sampler |
| DPM++ 3M SDE | sample_dpmpp_3m_sde | 3-stage variation with better convergence |
| Euler a | sample_euler_ancestral | Fast ancestral sampling with added noise, creative results |
| Euler | sample_euler | Fast deterministic algorithm |
| LMS | sample_lms | Linear Multistep method |
| Heun | sample_heun | Second-order correction method, high quality |
| DPM2 | sample_dpm_2 | Second-order deterministic sampler |
| DPM2 a | sample_dpm_2_ancestral | Ancestral version of DPM2 |
| DPM fast | sample_dpm_fast | Faster variant with adaptive steps |
| DPM adaptive | sample_dpm_adaptive | Fully adaptive step size version |

Each sampler has specific options and parameters that affect its behavior.

Sources:  
[modules/sd_samplers_kdiffusion.py:11-27]()  
[modules/sd_samplers.py:11-16]()  

### 3.2 Special Parameters for K-Diffusion Samplers

Certain K-Diffusion samplers accept additional parameters that can be configured in the UI:

| Parameter | Applies to | Description |
|-----------|------------|-------------|
| s_churn | Euler, Heun, DPM2 | Amount of stochasticity |
| s_tmin | Euler, Heun, DPM2 | Minimum timestep for stochasticity |
| s_tmax | Euler, Heun, DPM2 | Maximum timestep for stochasticity |
| s_noise | Multiple samplers | Amount of noise to add during sampling |

Sources:  
[modules/sd_samplers_kdiffusion.py:36-46]()  

## 4. Scheduler System

Schedulers determine how quickly the denoising process removes noise at each step. They work in conjunction with samplers to control the sampling trajectory.

```mermaid
flowchart LR
    subgraph "Scheduler Selection"
        Input[User Selection]
        Auto[Automatic]
        Karras[Karras]
        Exponential[Exponential]
        Polyexponential[Poly Exponential]
        Linear[Linear]
        
        Input -->|Default| Auto
        Input -->|Manual| Karras
        Input -->|Manual| Exponential
        Input -->|Manual| Polyexponential
        Input -->|Manual| Linear
    end
    
    subgraph "Sampler Integration"
        Sampler[KDiffusionSampler]
        Sigmas[get_sigmas method]
        
        Sampler -->|calls| Sigmas
        Karras -->|provides schedule to| Sigmas
        Exponential -->|provides schedule to| Sigmas
        Polyexponential -->|provides schedule to| Sigmas
        Linear -->|provides schedule to| Sigmas
        Auto -->|uses sampler default| Sigmas
    end
    
    subgraph "Sampling Process"
        Denoising[Denoising Loop]
        
        Sigmas -->|provides noise levels| Denoising
    end
```

Sources:  
[modules/sd_samplers_kdiffusion.py:79-132]()  
[modules/sd_schedulers.py]()  

### 4.1 Scheduler Functions

The scheduler determines how noise levels (sigmas) are distributed across the sampling steps:

| Scheduler | Description |
|-----------|-------------|
| Automatic | Uses the default scheduler for the selected sampler |
| Karras | Non-linear schedule that concentrates steps where they matter most |
| Exponential | Exponentially decreasing noise schedule |
| Polyexponential | Combination of polynomial and exponential decay |
| Linear | Linear reduction in noise (equally spaced steps) |
| Beta | Beta distribution for noise schedule control |

Sources:  
[modules/sd_schedulers.py]()  
[modules/sd_samplers_kdiffusion.py:79-132]()  

### 4.2 Scheduler Parameters

Advanced users can customize scheduler behavior with these parameters:

| Parameter | Description |
|-----------|-------------|
| sigma_min | Minimum noise level (lower bound) |
| sigma_max | Maximum noise level (upper bound) |
| rho | Controls the shape of scheduler curves |
| beta_dist_alpha | Alpha parameter for Beta scheduler |
| beta_dist_beta | Beta parameter for Beta scheduler |

Sources:  
[modules/sd_samplers_kdiffusion.py:108-126]()  

## 5. Integration with Processing System

Samplers integrate with the StableDiffusionProcessing system to generate images:

```mermaid
sequenceDiagram
    participant Processing as StableDiffusionProcessing
    participant Sampler as Sampler/KDiffusionSampler
    participant CFGDenoiser
    participant Model as UNet Model
    participant VAE as VAE Decoder
    
    Processing->>Sampler: create_sampler(sampler_name, model)
    Processing->>Processing: setup_prompts()
    Processing->>Processing: setup_conds()
    Processing->>Sampler: sample(p, x, conditioning, unconditional_conditioning)
    
    Sampler->>Sampler: get_sigmas(p, steps)
    
    loop For each step
        Sampler->>CFGDenoiser: forward(x, sigma, uncond, cond)
        CFGDenoiser->>Model: call UNet for denoising
        CFGDenoiser-->>Sampler: return denoised x
    end
    
    Sampler-->>Processing: return samples
    Processing->>VAE: decode_first_stage(samples)
    VAE-->>Processing: return decoded images
```

Sources:  
[modules/processing.py:397-406]()  
[modules/sd_samplers_kdiffusion.py:190-234]()  
[modules/sd_samplers.py:33-44]()  

### 5.1 Txt2Img vs Img2Img Sampling

The sampling process varies slightly between txt2img and img2img modes:

- **txt2img**: Starts with pure noise scaled by the initial sigma
- **img2img**: Starts with the input image and adds noise based on the denoising strength

For img2img, the `denoising_strength` parameter determines how much of the original image is preserved. A value of 1.0 completely replaces the image with noise (equivalent to txt2img), while lower values preserve more of the original image.

Sources:  
[modules/sd_samplers_kdiffusion.py:134-188]()  
[modules/sd_samplers_kdiffusion.py:190-234]()  
[modules/processing.py:397-406]()  

## 6. User Interface Integration

The UI provides several ways to interact with samplers and schedulers:

1. **Main dropdown**: Select the primary sampling algorithm
2. **Scheduler dropdown**: Available in settings to select the noise schedule
3. **Steps slider**: Control the number of sampling steps
4. **CFG Scale slider**: Control the influence of the prompt (Classifier-Free Guidance)
5. **Hires fix settings**: Options to select different samplers for the high-resolution pass

The XYZ Plot script also allows testing multiple samplers and scheduler configurations in a single batch.

Sources:  
[modules/ui.py:326-331]()  
[scripts/xyz_grid.py:239-282]()  

### 6.1 Hires Fix and Samplers

When using the Hires fix feature, you can specify different samplers and schedulers for the high-resolution pass:

```mermaid
flowchart TD
    FirstPass[First Pass with Primary Sampler]
    HRfix{Hires Fix Enabled?}
    SameSampler[Use Same Sampler]
    DifferentSampler[Use Specified HR Sampler]
    SameScheduler[Use Same Scheduler]
    DifferentScheduler[Use Specified HR Scheduler]
    SecondPass[Second Pass/Upscale]
    
    FirstPass --> HRfix
    HRfix -->|Yes| SameSampler
    HRfix -->|Yes, with override| DifferentSampler
    HRfix -->|Yes| SameScheduler
    HRfix -->|Yes, with override| DifferentScheduler
    SameSampler --> SecondPass
    DifferentSampler --> SecondPass
    SameScheduler --> SecondPass
    DifferentScheduler --> SecondPass
    HRfix -->|No| Output
    SecondPass --> Output
```

Sources:  
[modules/ui.py:326-331]()  
[modules/txt2img.py:14-46]()  

## 7. Performance and Quality Considerations

### 7.1 Performance vs. Quality Tradeoffs

| Sampler Category | Speed | Quality | When to Use |
|------------------|-------|---------|-------------|
| Euler, Euler a | Very Fast | Good | Quick iterations and tests |
| DPM fast, DPM adaptive | Fast | Better | When balancing speed and quality |
| DPM2, DPM2 a | Medium | Very Good | General purpose |
| DPM++ 2M, DPM++ SDE | Medium-Slow | Excellent | High quality images |
| DPM++ 3M SDE | Slow | Highest | When quality is critical |

### 7.2 Step Count Recommendations

The optimal number of steps varies by sampler:

| Sampler | Recommended Steps | Notes |
|---------|-------------------|-------|
| Euler, Euler a | 20-30 | Fast, works well with fewer steps |
| DPM++ family | 25-35 | Good results in mid-range |
| DPM2, Heun | 40+ | Benefit from higher step counts |
| LMS | 30-60 | Varies based on complexity |

Sources:  
[modules/sd_samplers_kdiffusion.py:11-27]()  
[modules/processing.py:397-406]()  

## 8. Advanced Usage: Custom Parameters

Several parameters allow fine-tuning the sampling process:

1. **DDIM ETA**: Controls the stochasticity of DDIM samplers
2. **sigma_min/sigma_max**: Control the range of noise levels
3. **s_churn/s_tmin/s_tmax/s_noise**: Adjust the behavior of specific samplers
4. **UniPC Order**: Parameter for UniPC samplers

These can be customized through the Settings tab or via the XYZ Plot script for testing different combinations.

Sources:  
[modules/sd_samplers_kdiffusion.py:36-46]()  
[scripts/xyz_grid.py:254-275]()  

## 9. Code Implementation Details

The sampler implementation is distributed across several files:

- `modules/sd_samplers.py`: Main sampler registry and factory functions
- `modules/sd_samplers_kdiffusion.py`: K-Diffusion sampler implementations
- `modules/sd_samplers_timesteps.py`: DDIM/PLMS sampler implementations
- `modules/sd_samplers_lcm.py`: LCM (Latent Consistency Model) samplers
- `modules/sd_schedulers.py`: Scheduler implementations
- `modules/sd_samplers_common.py`: Common base classes and utilities
- `modules/sd_samplers_cfg_denoiser.py`: CFG (Classifier-Free Guidance) denoiser implementation

The `KDiffusionSampler` class in `modules/sd_samplers_kdiffusion.py` handles most of the commonly used samplers, with customization through different sampling functions from the k-diffusion library.

Sources:  
[modules/sd_samplers.py:11-20]()  
[modules/sd_samplers_kdiffusion.py:67-234]()

---

# Page: Processing Parameters

# Processing Parameters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [modules/img2img.py](modules/img2img.py)
- [modules/processing.py](modules/processing.py)
- [modules/sd_samplers.py](modules/sd_samplers.py)
- [modules/shared.py](modules/shared.py)
- [modules/txt2img.py](modules/txt2img.py)
- [modules/ui.py](modules/ui.py)

</details>



This document provides a comprehensive overview of the processing parameters in Stable Diffusion Web UI that control image generation. Processing parameters determine how the AI model interprets prompts, generates images, and applies various effects and modifications. For information about samplers specifically, see [Samplers and Schedulers](#4.3). For details on image post-processing, see [Image I/O and Post-Processing](#4.5).

## Overview of Processing Parameters

Processing parameters in Stable Diffusion Web UI are the configuration values that control every aspect of the image generation process. They are encapsulated in the `StableDiffusionProcessing` class and its derivatives, which serve as the central data structure for passing generation settings between different components of the system.

```mermaid
flowchart TD
    subgraph UI
        txt2img_ui[Text-to-Image UI]
        img2img_ui[Image-to-Image UI]
    end
    
    subgraph "Processing Objects"
        SDProc[StableDiffusionProcessing]
        Txt2ImgProc[StableDiffusionProcessingTxt2Img]
        Img2ImgProc[StableDiffusionProcessingImg2Img]
        
        SDProc --> Txt2ImgProc
        SDProc --> Img2ImgProc
    end
    
    subgraph "Generation Pipeline"
        process_images[process_images]
        sample[sample]
        sampler[Sampler]
    end
    
    txt2img_ui --> Txt2ImgProc
    img2img_ui --> Img2ImgProc
    Txt2ImgProc --> process_images
    Img2ImgProc --> process_images
    process_images --> sample
    sample --> sampler
```

**Parameter Processing Flow Diagram**

Sources:
- [modules/processing.py:136-801]()
- [modules/txt2img.py:14-55]()
- [modules/img2img.py:152-215]()

## Core Processing Parameters

The core processing parameters can be grouped into several categories based on their function and effect on the generation process.

### Basic Parameters

| Parameter | Description | Typical Values |
|-----------|-------------|----------------|
| `prompt` | The text prompt describing the desired image | Text string |
| `negative_prompt` | Text describing what to avoid in the image | Text string |
| `seed` | Random seed for reproducible generation | Integer (-1 for random) |
| `subseed` | Secondary seed for variations | Integer (-1 for random) |
| `subseed_strength` | How much the subseed influences the result | 0.0-1.0 |
| `sampler_name` | Algorithm used for sampling | "Euler a", "DPM++ 2M Karras", etc. |
| `scheduler` | Noise schedule type | "Automatic", "Karras", etc. |
| `steps` | Number of denoising steps | 20-50 |
| `cfg_scale` | How strictly to follow the prompt | 7.0-12.0 |

Sources:
- [modules/processing.py:136-217]()
- [modules/sd_samplers.py:11-16]()

### Dimensional Parameters

| Parameter | Description | Typical Values |
|-----------|-------------|----------------|
| `width` | Width of generated image in pixels | 512, 768, etc. |
| `height` | Height of generated image in pixels | 512, 768, etc. |
| `batch_size` | Number of images per batch | 1-8 |
| `n_iter` | Number of batches to generate | 1+ |

Sources:
- [modules/processing.py:153-158]()
- [modules/ui.py:290-300]()

### Advanced Sampling Parameters

| Parameter | Description | Values |
|-----------|-------------|--------|
| `eta` | Noise multiplier for certain samplers | 0.0-1.0 |
| `s_churn` | Sigma churn rate | 0.0-100.0 |
| `s_tmin` | Sigma tmin value | 0.0-10.0 |
| `s_tmax` | Sigma tmax value | 0.0-999.0 |
| `s_noise` | Sigma noise value | 0.0-1.0 |
| `s_min_uncond` | Sigma for classifier-free guidance | 0.0-10.0 |

These advanced sampling parameters fine-tune how the sampling algorithms work and can dramatically affect the image generation quality and characteristics.

Sources:
- [modules/processing.py:165-175]() 
- [modules/processing.py:254-259]()

## Parameter Control Flow

The following diagram illustrates how parameters flow through the system during the image generation process:

```mermaid
sequenceDiagram
    participant UI as User Interface
    participant Proc as StableDiffusionProcessing
    participant Scripts as Scripts System
    participant Pipeline as process_images
    participant Sampler as Sampler
    participant Model as SD Model
    
    UI->>Proc: Create processing object with parameters
    Proc->>Scripts: Run scripts.before_process
    Scripts-->>Proc: Possibly modify parameters
    Proc->>Proc: setup_prompts()
    Proc->>Proc: parse_extra_network_prompts()
    Proc->>Pipeline: process_images(p)
    Pipeline->>Proc: init(prompts, seeds, subseeds)
    Pipeline->>Proc: setup_conds()
    Pipeline->>Sampler: Create sampler with parameters
    
    loop For each iteration and batch
        Pipeline->>Proc: sample(conditioning, uc, seeds, etc)
        Proc->>Sampler: sample(...)
        Sampler->>Model: Apply model with parameters
        Model-->>Sampler: Latent representation
        Sampler-->>Proc: Sampled latents
        Proc->>Pipeline: Process latents to images
    end
    
    Pipeline-->>UI: Return processed images and info
```

**Processing Parameters Flow Diagram**

Sources:
- [modules/processing.py:818-983]()
- [modules/txt2img.py:101-120]()
- [modules/img2img.py:152-253]()

## Specialized Parameters

### Hires Fix Parameters

Hires fix is a two-pass generation technique that first creates a lower-resolution image and then upscales and refines it.

| Parameter | Description | Notes |
|-----------|-------------|-------|
| `enable_hr` | Enable hires fix | Boolean |
| `denoising_strength` | Strength of noise added during second pass | 0.0-1.0 |
| `hr_scale` | Scale factor for upscaling | 1.0-4.0 |
| `hr_upscaler` | Method used for upscaling | "Latent", "ESRGAN", etc. |
| `hr_second_pass_steps` | Sampling steps for second pass | Integer |
| `hr_resize_x` / `hr_resize_y` | Target resolution for second pass | Integer |
| `hr_checkpoint_name` | Optional different model for second pass | Model name or "Use same checkpoint" |
| `hr_sampler_name` | Optional different sampler for second pass | Sampler name or "Use same sampler" |
| `hr_prompt` / `hr_negative_prompt` | Optional different prompts for second pass | Text strings |

Sources:
- [modules/processing.py:178-182]()
- [modules/ui.py:311-339]()
- [modules/txt2img.py:20-45]()

### Image-to-Image Specific Parameters

These parameters are specific to img2img mode, which transforms an existing image.

| Parameter | Description | Values |
|-----------|-------------|--------|
| `init_images` | Source images for transformation | List of images |
| `resize_mode` | How to handle resizing | Integer (0-3) |
| `denoising_strength` | How much to change the image | 0.0-1.0 |
| `mask` | Mask for inpainting | Image or None |
| `mask_blur` | Blur radius for mask | Integer |
| `inpainting_fill` | Fill method for masked areas | Integer (0-3) |
| `inpaint_full_res` | Inpaint only masked areas at full resolution | Boolean |
| `inpaint_full_res_padding` | Padding around inpainting area | Integer |
| `inpainting_mask_invert` | Invert the mask | Integer (0-1) |
| `image_cfg_scale` | Image CFG scale for img2img | 1.5 (default) |

Sources:
- [modules/img2img.py:192-216]()
- [modules/ui.py:568-618]()
- [modules/ui.py:663-668]()

## Parameter Structure in Code

The processing parameters are primarily managed through the `StableDiffusionProcessing` class hierarchy:

```mermaid
classDiagram
    class StableDiffusionProcessing {
        +prompt: str
        +negative_prompt: str
        +seed: int
        +subseed: int
        +subseed_strength: float
        +width: int
        +height: int
        +cfg_scale: float
        +steps: int
        +batch_size: int
        +n_iter: int
        +sampler_name: str
        +scheduler: str
        +fill_fields_from_opts()
        +setup_prompts()
        +sample()
        +init()
    }
    
    class StableDiffusionProcessingTxt2Img {
        +enable_hr: bool
        +denoising_strength: float
        +hr_scale: float
        +hr_upscaler: str
        +calculate_target_resolution()
    }
    
    class StableDiffusionProcessingImg2Img {
        +init_images: List[Image]
        +resize_mode: int
        +denoising_strength: float
        +mask: Image
        +image_cfg_scale: float
    }
    
    StableDiffusionProcessing <|-- StableDiffusionProcessingTxt2Img
    StableDiffusionProcessing <|-- StableDiffusionProcessingImg2Img
```

**Processing Classes Hierarchy**

Sources:
- [modules/processing.py:136-417]()
- [modules/txt2img.py:20-45]()
- [modules/img2img.py:192-216]()

## Parameter Workflow

The parameters flow through the system in a specific sequence:

1. **Parameter Collection**: UI components gather parameter values from the user
   
2. **Processing Object Creation**: 
   - For txt2img: `txt2img_create_processing()` creates a `StableDiffusionProcessingTxt2Img` object
   - For img2img: `img2img()` creates a `StableDiffusionProcessingImg2Img` object

3. **Script Processing**:
   - `scripts.before_process(p)` allows scripts to modify parameters
   - Custom script parameters are processed

4. **Parameter Override**:
   - `override_settings` are applied, potentially changing model, VAE, etc.

5. **Processing Initialization**:
   - `process_images_inner(p)` prepares the processing environment
   - `p.fill_fields_from_opts()` applies defaults from shared options
   - `p.setup_prompts()` processes prompt templates and styles

6. **Conditioning Setup**:
   - `p.setup_conds()` converts prompts to model conditioning
   - Tokens are encoded and processed for the model

7. **Sampling**:
   - `p.sample()` uses parameters to control the sampling process
   - Parameters affect step count, noise levels, guidance scale, etc.

8. **Post-processing**:
   - Generated images are processed according to parameters
   - Save and display based on configuration

Sources:
- [modules/processing.py:818-983]()
- [modules/txt2img.py:101-120]()
- [modules/img2img.py:152-253]()

## Parameter Persistence and Transfer

Parameters can be saved and loaded between sessions in several ways:

1. **PNG Info**: Generated images contain metadata with all parameters used
   - Used for reconstructing the exact generation settings
   - Accessible via "Send to txt2img/img2img" buttons

2. **Infotext**: Parameter values are encoded in a text string
   - Format: `prompt [parameters] negative prompt`
   - Example: `a cat, detailed, 4k [Steps: 30, Sampler: Euler a, CFG scale: 7, Seed: 123456789, Size: 512x512] ugly, blurry`

3. **Settings Overrides**: Specific parameters can be overridden for a generation
   - Useful for batch jobs or scripted workflows
   - Set via `override_settings` parameter

4. **Styles**: Common parameter combinations can be saved as styles
   - Applied to prompts with `{}` syntax
   - Affects both positive and negative prompts

Sources:
- [modules/processing.py:704-801]()
- [modules/infotext_utils.py]() (referenced but not provided)

## Common Parameter Combinations and Effects

Different parameter combinations can dramatically affect the output. Here are some common parameter patterns:

| Goal | Parameter Combination |
|------|----------------------|
| High detail images | Higher steps (30-50), "DPM++ 2M Karras" sampler |
| Quick drafts | Lower steps (15-20), "Euler a" sampler |
| Creative/artistic | Higher CFG (8-12), more samplers steps |
| Photorealistic | Lower CFG (5-7), "DDIM" sampler |
| Memory-efficient | Smaller dimensions, batch size 1 |
| Variation exploration | Same seed, varying CFG scale or steps |

## Conclusion

Processing parameters form the core configuration system of Stable Diffusion Web UI, controlling every aspect of image generation. Understanding these parameters is essential for producing desired results and troubleshooting issues.

The parameter system is designed to be flexible, allowing for basic usage with sensible defaults while providing advanced options for fine-tuning. Parameters can be saved, shared, and reused through various mechanisms including PNG metadata, infotext strings, and the UI's preset system.

For optimal results, experiment with different parameter combinations while keeping track of which settings produce your preferred outputs.

---

# Page: Image I/O and Post-Processing

# Image I/O and Post-Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [modules/extras.py](modules/extras.py)
- [modules/images.py](modules/images.py)

</details>



## Purpose and Scope

The Image I/O and Post-Processing system is responsible for handling image file operations, metadata management, and image manipulation tasks in the Stable Diffusion Web UI. This system enables loading and saving images with generation parameters, creating image grids, manipulating image dimensions, and processing image transparency.

This document covers the core functionality of image reading/writing, metadata extraction/embedding, filename generation, and image manipulation utilities. For information about image generation processing parameters, see [Processing Parameters](#4.4).

## Image I/O Operations

### Reading Images

The system provides functions for reading images from files or byte streams while ensuring proper formatting and transparency handling.

```mermaid
flowchart TD
    A[Image File/Byte Stream] --> B[Image.open]
    B --> C[fix_image]
    C --> D[ImageOps.exif_transpose]
    C --> E[fix_png_transparency]
    D --> F[Fixed Image]
    E --> F
```

Key functions:
- `read(fp, **kwargs)`: Opens an image file and applies fixes
- `fix_image(image)`: Applies EXIF transposition and transparency fixes
- `fix_png_transparency(image)`: Ensures correct handling of PNG transparency

Sources: [modules/images.py:852-877]()

### Saving Images

Images can be saved in various formats (PNG, JPEG, WebP, AVIF, GIF) with generation information embedded as metadata.

```mermaid
flowchart TD
    A[Image + Metadata] --> B[save_image]
    B --> C{Format?}
    C -->|PNG| D[Save with PngInfo]
    C -->|JPG/JPEG/WebP| E[Save with EXIF]
    C -->|AVIF| F[Save with EXIF]
    C -->|GIF| G[Save with comment]
    C -->|Other| H[Save without metadata]
    B --> I[before_image_saved_callback]
    B --> J[image_saved_callback]
    B --> K[Atomically save via temp file]
```

The `save_image` function handles the following operations:
- Generates filenames based on templates
- Creates directory structure if needed
- Saves images with generation parameters as metadata
- Triggers script callbacks before and after saving
- Handles automatic downscaling for large images

Sources: [modules/images.py:565-767]()

## Metadata Management

### Embedding Metadata

The system embeds generation parameters in images to preserve creation details:

- **PNG**: Stored in custom PNG chunks using `PngImagePlugin.PngInfo`
- **JPG/JPEG/WebP**: Stored in EXIF metadata using `piexif`
- **AVIF**: Stored in EXIF metadata
- **GIF**: Stored in the comment field

```mermaid
flowchart TD
    A[Generation Info] --> B{Image Format}
    B -->|PNG| C[Store in PngInfo]
    B -->|JPG/JPEG/WebP| D[Store in EXIF]
    B -->|AVIF| E[Store in EXIF]
    B -->|GIF| F[Store in comment]
    C --> G[Final Image with Metadata]
    D --> G
    E --> G
    F --> G
```

Sources: [modules/images.py:565-622]()

### Extracting Metadata

The system can extract generation information from previously saved images:

```mermaid
flowchart TD
    A[Image with Metadata] --> B[read_info_from_image]
    B --> C{Check Format}
    C -->|PNG| D[Extract from parameters field]
    C -->|Has EXIF| E[Extract from UserComment field]
    C -->|Has comment| F[Extract from comment field]
    C -->|NovelAI format| G[Parse NovelAI JSON format]
    D --> H[Generation Info + Other Metadata]
    E --> H
    F --> H
    G --> H
```

The `read_info_from_image` function:
- Extracts "parameters" field from PNG info
- Reads EXIF UserComment field for JPG/WebP
- Parses comments from GIF
- Handles special processing for NovelAI images

Sources: [modules/images.py:777-817](), [modules/extras.py:16-36]()

## Filename Generation

The system provides a flexible filename pattern system for saving images.

### FilenameGenerator

The `FilenameGenerator` class enables dynamic filename creation from templates:

```mermaid
flowchart LR
    A[Template Pattern] --> B[FilenameGenerator.apply]
    B --> C{Parse Pattern}
    C --> D[Replace Tokens]
    D --> E[Sanitize Parts]
    E --> F[Final Filename]
    
    subgraph "Replacement Tokens"
        R1[seed, prompt, cfg]
        R2[width, height, steps]
        R3[datetime, model_name]
        R4[sampler, scheduler]
    end
    
    R1 --> D
    R2 --> D
    R3 --> D
    R4 --> D
```

Available replacement tokens include:
- Basic attributes: `[seed]`, `[prompt]`, `[cfg]`, `[steps]`
- Image dimensions: `[width]`, `[height]`
- Model details: `[model_name]`, `[model_hash]`
- Sampler info: `[sampler]`, `[sampler_scheduler]`, `[scheduler]`
- Timestamps: `[datetime]`, `[date]`, `[job_timestamp]`
- Hashes: `[prompt_hash]`, `[image_hash]`

Custom formatting for tokens is supported using angle brackets: `[token<format>]`

Sources: [modules/images.py:381-542]()

### Filename Sanitization and Sequencing

The system ensures safe, valid filenames:

- Sanitizes filenames by replacing invalid characters
- Enforces maximum length restrictions
- Generates sequential numbers for files
- Creates directory structures based on prompts

Sources: [modules/images.py:329-352](), [modules/images.py:543-562]()

## Image Processing Utilities

### Image Resizing

The `resize_image` function supports three resizing modes:

1. **Simple Resize**: Resizes to exact dimensions
2. **Resize and Crop**: Maintains aspect ratio and crops excess
3. **Resize and Fill**: Maintains aspect ratio and fills empty areas

The function also supports upscaling for enlargements using configurable upscalers.

```mermaid
flowchart TD
    A[Input Image] --> B[resize_image]
    B --> C{Resize Mode}
    C -->|Mode 0| D[Simple Resize]
    C -->|Mode 1| E[Maintain Ratio + Crop]
    C -->|Mode 2| F[Maintain Ratio + Fill]
    B --> G{Scale > 1.0?}
    G -->|Yes| H[Use Upscaler]
    G -->|No| I[Use LANCZOS]
    H --> J[Resized Image]
    I --> J
    D --> J
    E --> J
    F --> J
```

Sources: [modules/images.py:252-326]()

### Grid Creation

The system provides functions to arrange multiple images into grids:

- `image_grid`: Creates a simple grid from multiple images
- `draw_grid_annotations`: Adds text annotations to grid images
- `draw_prompt_matrix`: Specialized grid for prompt matrix outputs

```mermaid
flowchart TD
    A[Multiple Images] --> B[image_grid]
    B --> C[Calculate Grid Dimensions]
    C --> D[Create Empty Grid Image]
    D --> E[Paste Images into Grid]
    E --> F[Final Grid Image]
    
    G[Grid Image] --> H[draw_grid_annotations]
    H --> I[Add Horizontal Texts]
    H --> J[Add Vertical Texts]
    I --> K[Annotated Grid]
    J --> K
```

Sources: [modules/images.py:36-66](), [modules/images.py:151-236](), [modules/images.py:239-249]()

### Split and Combine Grids

The system provides functionality to split large images into tiles and recombine them later:

- `split_grid`: Splits an image into overlapping tiles
- `combine_grid`: Recombines tiles with blended overlapping regions

```mermaid
flowchart LR
    A[Large Image] --> B[split_grid]
    B --> C[Tiles with Overlap]
    C --> D[Process Individual Tiles]
    D --> E[combine_grid]
    E --> F[Create Blend Masks]
    F --> G[Apply Masks at Boundaries]
    G --> H[Combined Image]
```

This functionality is particularly useful for processing large images that exceed GPU memory limitations by breaking them into smaller, manageable tiles.

Sources: [modules/images.py:69-141]()

## PNG Info Viewer

The Web UI includes a PNG Info tab to view metadata from images:

- `run_pnginfo`: Extracts and formats metadata from images
- Displays generation parameters and other metadata in a user-friendly format

```mermaid
flowchart TD
    A[Upload Image] --> B[run_pnginfo]
    B --> C[read_info_from_image]
    C --> D[Format Parameters as HTML]
    D --> E[Display in UI]
```

Sources: [modules/extras.py:16-36]()

## Configuration Options

The system behavior is controlled by several configuration options:

| Option | Description | Default |
|--------|-------------|---------|
| `opts.save_images_add_number` | Add sequence numbers to filenames | True |
| `opts.samples_filename_pattern` | Pattern for filenames | `[seed]-[prompt_spaces]` |
| `opts.directories_filename_pattern` | Pattern for directories | `[prompt_words]` |
| `opts.save_to_dirs` | Save to subdirectories based on prompt | False |
| `opts.grid_save_to_dirs` | Save grids to subdirectories based on prompt | False |
| `opts.save_txt` | Save text files with generation parameters | False |
| `opts.enable_pnginfo` | Save generation information in PNG images | True |
| `opts.jpeg_quality` | Quality setting for JPEG images | 80 |
| `opts.webp_lossless` | Use lossless compression for WebP | False |
| `opts.export_for_4chan` | Downscale large images for posting to sites with size limits | False |

Sources: [modules/images.py:323-334](), [modules/images.py:565-767]()

---

# Page: Model Management

# Model Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [modules/interrogate.py](modules/interrogate.py)
- [modules/sd_disable_initialization.py](modules/sd_disable_initialization.py)
- [modules/sd_models.py](modules/sd_models.py)
- [modules/sd_vae.py](modules/sd_vae.py)
- [modules/ui_extra_networks_checkpoints_user_metadata.py](modules/ui_extra_networks_checkpoints_user_metadata.py)

</details>



This document explains how Stable Diffusion Web UI manages different types of models, including model checkpoints and VAEs. It covers the loading, unloading, and caching mechanisms that enable efficient model switching, as well as optimization techniques used to reduce memory usage during model operation.

For information about the image generation process itself, see [Image Generation Pipeline](#4). For details on how extensions interact with models, see [Extension System](#6).

## 1. Checkpoint System Architecture

The model management system in Stable Diffusion Web UI provides a way to organize, load, and cache different model checkpoints. This allows users to switch between different models while maintaining reasonable memory usage.

```mermaid
flowchart TD
    User[User] --> |Selects Model| WebUI[Web UI]
    WebUI --> |Requests Model Load| ModelManager[Model Manager]
    
    subgraph "Model Management System"
        ModelManager --> CheckpointInfo[CheckpointInfo Class]
        ModelManager --> LoadModel[load_model]
        ModelManager --> ReloadWeights[reload_model_weights]
        ModelManager --> ModelData[SdModelData Class]
        
        CheckpointInfo --> |Creates| ModelList[checkpoints_list]
        CheckpointInfo --> |Registers| ModelAliases[checkpoint_aliases]
        
        LoadModel --> ModelCache[Model Cache]
        ReloadWeights --> ModelCache
        
        ModelCache --> |Stores| LoadedModels[checkpoints_loaded]
        
        ModelData --> |Manages| CurrentModel[Current Active Model]
        ModelData --> |Tracks| LoadedModels
    end
    
    ModelManager --> VAESystem[VAE Management]
    ModelManager --> ModelOptimizer[Optimization Techniques]
    
    VAESystem --> |Associates with| CurrentModel
    ModelOptimizer --> |Applies to| CurrentModel
```

Sources: [modules/sd_models.py:25-30](), [modules/sd_models.py:676-718](), [modules/sd_models.py:786-875]()

### 1.1 Checkpoint Information Structure

Each model checkpoint is represented by the `CheckpointInfo` class, which contains metadata about the model file including:

- Filename and path information
- Model hash and SHA256 for identification
- Model type (SD1, SD2, SDXL, SSD, SD3)
- Metadata extracted from safetensors files

```mermaid
classDiagram
    class CheckpointInfo {
        +filename: str
        +name: str
        +model_name: str
        +hash: str
        +sha256: str
        +title: str
        +metadata: dict
        +is_safetensors: bool
        +register()
        +calculate_shorthash()
    }
    
    CheckpointInfo --> "checkpoints_list" : registers to
    CheckpointInfo --> "checkpoint_aliases" : registers IDs to
```

Sources: [modules/sd_models.py:56-128]()

### 1.2 Model Types and Detection

The system supports several model types that are automatically detected when loading:

| Model Type | Class Constant | Detection Method |
|------------|----------------|-----------------|
| SD1        | ModelType.SD1  | Default if no other type detected |
| SD2        | ModelType.SD2  | Checks model.cond_stage_model.model |
| SDXL       | ModelType.SDXL | Checks model.conditioner |
| SSD        | ModelType.SSD  | SDXL variant with specific transformer pattern |
| SD3        | ModelType.SD3  | Checks for x_embedder in model |

Sources: [modules/sd_models.py:30-35](), [modules/sd_models.py:379-402]()

## 2. Model Loading Process

The model loading process is a core part of the system that handles loading weights from disk, applying them to model structures, and optimizing memory usage.

```mermaid
sequenceDiagram
    participant UI as Web UI
    participant Manager as Model Manager
    participant SD as SD Models
    participant VAE as VAE System
    participant Device as Devices
    participant Cache as Model Cache
    
    UI->>Manager: Request model load
    Manager->>SD: select_checkpoint()
    SD->>SD: Find checkpoint file
    
    alt First load or forced reload
        Manager->>SD: load_model()
        SD->>SD: Read state dict from disk
        SD->>SD: Instantiate model from config
        SD->>SD: set_model_type()
        SD->>SD: load_model_weights()
        SD->>Device: Move model to device
        SD->>VAE: Load appropriate VAE
    else Cached model available
        Manager->>SD: reuse_model_from_already_loaded()
        SD->>Cache: Get model from cache
        SD->>Device: Move to device if needed
    end
    
    SD->>UI: Return loaded model
```

Sources: [modules/sd_models.py:786-935](), [modules/sd_models.py:410-539]()

### 2.1 Loading Model Weights

The process of loading model weights is handled by `load_model_weights()` which:

1. Applies state dictionary to model structure
2. Converts model to appropriate precision (half/full)
3. Handles special cases like UNet settings
4. Applies optimizations (channels_last, fp8 storage)

```python
# Simplified flow of load_model_weights
1. Convert model to target precision (float16/float32)
2. Apply state_dict to model
3. Move VAE to appropriate device/dtype
4. Apply optimizations (if enabled)
5. Compute empty prompt conditioning
```

Sources: [modules/sd_models.py:410-539]()

### 2.2 Model Caching

The model management system implements a caching mechanism to avoid reloading models from disk when switching between models.

Key features of the model cache:
- Uses `OrderedDict` to maintain a list of recently used models
- Configurable cache size via options
- LRU (Least Recently Used) eviction policy
- Separate caches for model weights and VAEs

| Cache Component | Description | Controlled By |
|-----------------|-------------|--------------|
| `checkpoints_loaded` | Caches model weights | `sd_checkpoint_cache` setting |
| VAE cache | Caches VAE weights | `sd_vae_checkpoint_cache` setting |

Sources: [modules/sd_models.py:24-27](), [modules/sd_models.py:876-935](), [modules/sd_vae.py:20]()

## 3. VAE Management

The VAE (Variational Autoencoder) component is a separable part of Stable Diffusion models that handles encoding and decoding between pixel space and latent space. The web UI allows using different VAEs with different models.

```mermaid
flowchart TD
    Model[SD Model] --> |Contains| DefaultVAE[Default VAE]
    
    subgraph "VAE Management"
        VAEResolver[VAE Resolver] --> |Resolves| SelectedVAE[Selected VAE]
        VAEResolver --> FromCmdLine[From command line]
        VAEResolver --> FromSettings[From global settings]
        VAEResolver --> FromMetadata[From model metadata]
        VAEResolver --> NearCheckpoint[Same name as model]
        
        SelectedVAE --> |Replaces| DefaultVAE
        
        VAECache[VAE Cache] --> |Stores| LoadedVAEs[Loaded VAEs]
        SelectedVAE --> |Uses| VAECache
    end
    
    VAEDict[vae_dict] --> |Available VAEs| VAEResolver
```

Sources: [modules/sd_vae.py:11-20](), [modules/sd_vae.py:132-185](), [modules/sd_vae.py:194-234]()

### 3.1 VAE Resolution Process

When loading a model, the system determines which VAE to use through the `resolve_vae` function, which follows this priority order:

1. VAE specified via command line argument (`--vae-path`)
2. VAE specified in global settings (if `sd_vae_overrides_per_model_preferences` is enabled)
3. VAE specified in model metadata
4. VAE with matching name to the model
5. Default VAE setting (from settings)

This process returns a `VaeResolution` with both the VAE file and the source of the resolution.

Sources: [modules/sd_vae.py:118-185]()

### 3.2 VAE Loading and Switching

VAE loading is handled by the `load_vae` function which:

1. Stores the original model's VAE if needed
2. Loads the new VAE weights
3. Handles caching for faster switching
4. Updates the model's VAE references

The system also provides functionality to reload VAEs without reloading the entire model, which is much faster for changing VAEs at runtime.

Sources: [modules/sd_vae.py:194-283]()

## 4. Memory Optimization Techniques

The web UI implements several techniques to reduce memory usage during model loading and generation.

```mermaid
flowchart TD
    subgraph "Memory Optimization Techniques"
        LowVRAM[Low VRAM Mode] -->|Moves unused parts to CPU| UNetCPU[UNet to CPU]
        LowVRAM -->|Moves unused parts to CPU| VAECPU[VAE to CPU]
        
        HalfPrecision[Half Precision] -->|Reduces precision| Float16[FP16 Storage]
        HalfPrecision -->|Option| NoHalfVAE[--no-half-vae]
        
        FP8[FP8 Storage] -->|Ultra-low precision| FP8EMode[FP8 E4M3 Format]
        
        MetaInit[Meta Device Initialization] -->|Defers allocation| LazyInit[Lazy Parameter Init]
        MetaInit -->|Works with| StateLoader[LoadStateDictOnMeta]
        
        TorchCompile[Torch Compile] -->|Optional| CompiledUNet[Compiled UNet]
        
        TokenMerge[Token Merging] -->|tomesd| ReduceAttention[Reduce Attention Complexity]
    end
```

Sources: [modules/sd_models.py:364-516](), [modules/sd_disable_initialization.py:30-233](), [modules/sd_models.py:1011-1034]()

### 4.1 Deferred Initialization

One of the most significant optimizations is the use of "meta device" initialization that defers parameter allocation until weights are actually loaded:

1. `InitializeOnMeta` context manager places parameters on the meta device during model creation
2. `LoadStateDictOnMeta` moves parameters directly from the state dict to the target device
3. This avoids duplicating model weights in memory during loading

This technique is particularly important for large models like SDXL where normal initialization would require significant additional memory.

Sources: [modules/sd_disable_initialization.py:115-143](), [modules/sd_disable_initialization.py:145-232]()

### 4.2 Precision Control

The system provides several options for controlling model precision:

| Option | Description | Controlled By |
|--------|-------------|--------------|
| Half Precision | Store model in FP16 | Default behavior unless `--no-half` |
| No Half VAE | Keep VAE in full precision | `--no-half-vae` |
| FP8 Storage | Ultra-low precision for weights | `fp8_storage` setting |
| Downcast alpha | Half precision noise schedule | `use_downcasted_alpha_bar` setting |

Sources: [modules/sd_models.py:464-516](), [modules/sd_models.py:644-668]()

### 4.3 Advanced Memory Saving

Additional memory optimization techniques include:

- Token Merging (ToMe) - Reduces attention complexity by merging similar tokens
- Low VRAM Mode - Moves model components to CPU when not needed
- Device-specific optimizations (channels_last memory format, tensor locations)

Sources: [modules/sd_models.py:1011-1034](), [modules/sd_models.py:738-752]()

## 5. Model-Related Features

### 5.1 User Metadata for Models

Models can have user-defined metadata that affects their behavior, including preferred VAE settings. This metadata is stored separately from the model file and can be edited through the UI.

```mermaid
flowchart LR
    subgraph "User Metadata System"
        Editor[Metadata Editor] -->|Edits| ModelMetadata[Model Metadata]
        ModelMetadata -->|Contains| VAEPreference[Preferred VAE]
        VAEPreference -->|Affects| VAEResolver[VAE Resolution]
    end
```

Sources: [modules/ui_extra_networks_checkpoints_user_metadata.py:7-66](), [modules/sd_vae.py:146-157]()

### 5.2 Custom Model Configuration

Models are loaded based on configuration files that define the model architecture. The system supports automatic detection of the appropriate config based on the model state dictionary.

| Configuration Step | Purpose |
|-------------------|----------|
| `find_checkpoint_config` | Detects appropriate configuration file |
| `repair_config` | Adjusts config values for compatibility |
| `set_model_type` | Determines model type (SD1/SD2/SDXL/etc.) |

Sources: [modules/sd_models.py:379-402](), [modules/sd_models.py:599-626]()

## 6. Practical Usage

### 6.1 Switching Between Models

When switching models, the system attempts to optimize the process:

1. Check if the requested model is already loaded
2. If model is in cache but not active, move it to the device
3. If model is not in cache:
   a. If cache limit allows, load as additional model
   b. If cache is full, reuse an existing model structure

This approach minimizes loading time and memory fragmentation when switching between models frequently.

Sources: [modules/sd_models.py:876-935](), [modules/sd_models.py:939-1002]()

### 6.2 Handling Resource Constraints

For systems with limited VRAM, several strategies are available:

| Strategy | Implementation | Benefit |
|----------|---------------|---------|
| Model Caching | `sd_checkpoint_cache` setting | Faster model switching |
| Low VRAM Mode | Automatic detection or manual setting | Runs on lower VRAM GPUs |
| CPU Offloading | Moves unused components to CPU | Reduces peak VRAM usage |
| Precision Control | Various settings | Trades precision for memory |

These strategies can be combined to optimize performance on different hardware configurations.

Sources: [modules/sd_models.py:738-752](), [modules/sd_models.py:464-516]()

## Summary

The Model Management system in Stable Diffusion Web UI provides a comprehensive framework for handling different types of models and VAEs. It implements numerous optimizations to minimize memory usage and maximize performance across different hardware configurations. The system balances flexibility (allowing mix-and-match of models and VAEs) with performance through intelligent caching and memory management techniques.

Key features include:
- Efficient model checkpoint loading and caching
- Flexible VAE resolution and switching
- Advanced memory optimization techniques
- Support for multiple model types and architectures

These capabilities enable the web UI to function effectively across a wide range of hardware, from high-end GPUs to more constrained environments.

---

# Page: Checkpoint System

# Checkpoint System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [modules/interrogate.py](modules/interrogate.py)
- [modules/sd_disable_initialization.py](modules/sd_disable_initialization.py)
- [modules/sd_models.py](modules/sd_models.py)
- [modules/sd_vae.py](modules/sd_vae.py)
- [modules/ui_extra_networks_checkpoints_user_metadata.py](modules/ui_extra_networks_checkpoints_user_metadata.py)

</details>



The Checkpoint System is responsible for managing, loading, and switching between different Stable Diffusion model checkpoints (also called weights files). This system handles the discovery of checkpoint files on disk, their loading into memory, and optimization for efficient resource usage. For information about VAE management specifically, see [VAE Management](#5.2).

## Overview

Stable Diffusion Web UI supports multiple model architectures (SD1, SD2, SDXL, SSD, SD3), each requiring different weights files. The Checkpoint System provides a unified way to handle these model files, regardless of their internal structure. It automatically detects the model type, applies appropriate optimizations, and manages model switching with minimal memory overhead.

```mermaid
flowchart TD
    subgraph "Checkpoint System"
        List[List Models] --> Cache{In Cache?}
        Cache -->|Yes| LoadCache[Load from Cache]
        Cache -->|No| LoadDisk[Load from Disk]
        LoadDisk --> ModelType{Detect Model Type}
        LoadCache --> ApplyWeights[Apply Weights to Model]
        ModelType --> ApplyWeights
        ApplyWeights --> Optimize[Apply Optimizations]
        Optimize --> Return[Return Model]
    end

    subgraph "Model Types"
        SD1[SD1 Model]
        SD2[SD2 Model]
        SDXL[SDXL Model]
        SSD[SSD Model]
        SD3[SD3 Model]
    end

    ModelType -.->|Determines| SD1
    ModelType -.->|Determines| SD2
    ModelType -.->|Determines| SDXL
    ModelType -.->|Determines| SSD
    ModelType -.->|Determines| SD3

    subgraph "Memory Optimizations"
        FP16[FP16 Precision]
        FP8[FP8 Storage]
        CPU[CPU Offloading]
        LowVRAM[Low VRAM Mode]
    end

    Optimize -.->|May Apply| FP16
    Optimize -.->|May Apply| FP8
    Optimize -.->|May Apply| CPU
    Optimize -.->|May Apply| LowVRAM
```

Sources: [modules/sd_models.py:784-875]()

## Checkpoint Representation

Each checkpoint is represented by the `CheckpointInfo` class, which stores metadata about the checkpoint file.

```mermaid
classDiagram
    class CheckpointInfo {
        +filename: str
        +name: str
        +name_for_extra: str
        +model_name: str
        +hash: str
        +sha256: str
        +shorthash: str
        +title: str
        +short_title: str
        +ids: list
        +metadata: dict
        +is_safetensors: bool
        +register()
        +calculate_shorthash()
    }
```

Key attributes include:
- `filename`: Full path to the checkpoint file
- `name`: Relative path or basename for display purposes
- `hash`: Quick hash (first 8 bytes of sha256) for identification
- `sha256`: Full SHA256 hash for exact identification
- `title`: Display name shown in the UI, includes hash
- `metadata`: Additional information (for safetensors format)
- `ids`: List of identifiers that can be used to reference this checkpoint

Sources: [modules/sd_models.py:56-128]()

## Checkpoint Discovery

The system searches for checkpoint files in several locations:

1. The main model directory (`models/Stable-diffusion/`)
2. Custom directory specified by the `--ckpt_dir` command line option
3. Path of the specific checkpoint specified by `--ckpt`

```mermaid
flowchart TD
    Start[Start Model Discovery] --> Locations[Check locations]
    Locations --> ModelDir[models/Stable-diffusion/]
    Locations --> CkptDir[--ckpt_dir]
    Locations --> SpecificFile[--ckpt file]
    
    ModelDir --> Files[Find .ckpt and .safetensors files]
    CkptDir --> Files
    SpecificFile --> Single[Add specific file]
    
    Files --> Register[Register each file]
    Single --> Register
    
    Register --> CheckpointInfo[Create CheckpointInfo]
    CheckpointInfo --> AddToList[Add to checkpoints_list]
    CheckpointInfo --> AddToAliases[Add IDs to checkpoint_aliases]
```

The checkpoint discovery is implemented in `list_models()` function, which populates:
- `checkpoints_list`: A dictionary mapping titles to `CheckpointInfo` objects
- `checkpoint_aliases`: A dictionary mapping various IDs to `CheckpointInfo` objects

Sources: [modules/sd_models.py:153-179]()

## Checkpoint Loading Process

Loading a checkpoint involves several steps:

1. **Selection**: Find the appropriate checkpoint to load
2. **State Dictionary Loading**: Read the weights from disk
3. **Model Creation**: Instantiate model class according to config
4. **Weight Application**: Apply weights to the model
5. **Optimization**: Apply memory optimizations and precision settings
6. **Device Transfer**: Move the model to the appropriate device

This sequence is handled by the `load_model()` and `reload_model_weights()` functions.

### Checkpoint Selection

The `select_checkpoint()` function determines which checkpoint to load:

1. Tries to find a checkpoint matching the name in settings
2. Falls back to the first checkpoint if none specified
3. Raises an error if no checkpoints are found

Sources: [modules/sd_models.py:218-240]()

### State Dictionary Loading

The `get_checkpoint_state_dict()` function loads the weight values:

1. Checks if the checkpoint is already in memory cache
2. If not, reads from disk using appropriate format (safetensors or PyTorch)
3. Stores in cache if caching is enabled

Sources: [modules/sd_models.py:332-347](), [modules/sd_models.py:312-329]()

### Model Creation and Weight Application

```mermaid
sequenceDiagram
    participant UI as User Interface
    participant Load as load_model()
    participant Config as OmegaConf
    participant Model as SD Model
    participant Dict as State Dict
    participant VAE as sd_vae
    
    UI->>Load: Request load_model()
    Load->>Dict: get_checkpoint_state_dict()
    Dict-->>Load: Return weights
    Load->>Config: find_checkpoint_config()
    Config-->>Load: Return config
    Load->>Model: instantiate_from_config()
    Model-->>Load: Return uninitialized model
    Load->>Model: load_model_weights()
    Load->>Model: Send to device
    Load->>VAE: load_vae()
    Model-->>UI: Return initialized model
```

The `load_model_weights()` function applies weights to the model:

1. Determines model type (SD1, SD2, SDXL, SSD, SD3)
2. Applies weights with appropriate conversions
3. Applies memory optimizations (half-precision, channels_last format)
4. Loads appropriate VAE

Sources: [modules/sd_models.py:410-539]()

## Memory Optimization Techniques

The checkpoint system implements several memory optimization strategies:

### Checkpoint Caching

The system can keep multiple model checkpoints in memory:
- Controlled by `sd_checkpoint_cache` setting
- Uses an OrderedDict (`checkpoints_loaded`) to track loaded checkpoints
- Implements LRU (least recently used) eviction policy

### Precision Options

Controls model precision to balance quality and memory usage:
- Full precision mode (`--no-half`)
- Half precision (FP16) by default
- FP8 storage option for maximum memory savings

### VRAM Management Modes

Different modes to accommodate various GPU VRAM capacities:
- Standard mode: Keeps model entirely on GPU
- Low VRAM mode: Offloads parts of model when not in use
- Medvram mode: Compromise between performance and memory usage

## VAE Integration

The checkpoint system integrates with the VAE system:

1. Each model checkpoint can have an associated VAE
2. VAEs can be specified through:
   - User metadata
   - File with matching name near checkpoint
   - Global setting
   - Automatic detection

The `load_model_weights()` function calls `sd_vae.load_vae()` to apply the appropriate VAE after loading the model.

Sources: [modules/sd_models.py:535-539](), [modules/sd_vae.py:132-234]()

## User Metadata

Checkpoints can have user-defined metadata, including:
- Description
- Notes
- Preferred VAE

This metadata is stored separately from the checkpoint file and can be edited through the UI.

```mermaid
flowchart TD
    Checkpoint[Checkpoint File] --> CheckpointInfo[CheckpointInfo Object]
    UserMetadata[User Metadata] --> CheckpointInfo
    
    CheckpointInfo --> |Displayed in| UI[Web UI]
    UI --> |Can Edit| UserMetadata
    
    UserMetadata --> PreferredVAE[Preferred VAE]
    PreferredVAE --> |Used by| VAEResolver[VAE Resolution]
    VAEResolver --> |Loads| VAE[VAE for Model]
```

Sources: [modules/ui_extra_networks_checkpoints_user_metadata.py:1-66]()

## Model Types Detection

The system automatically detects the type of model from the state dictionary by examining key patterns:

1. SD3: Checks for "model.diffusion_model.x_embedder.proj.weight"
2. SDXL: Checks for "conditioner" attribute
3. SSD: For SDXL models, checks if the transformer blocks are missing
4. SD2: Checks if the cond_stage_model has a "model" attribute
5. SD1: Default if no other type matches

Sources: [modules/sd_models.py:379-402]()

## API and Integration

The checkpoint system provides several key functions for other parts of the codebase:

- `get_closet_checkpoint_match()`: Finds a checkpoint by name
- `model_hash()`: Generates a quick hash for checkpoint identification
- `reload_model_weights()`: Changes to a new checkpoint efficiently
- `apply_token_merging()`: Applies token merging optimization

The system is used by:
- Web UI for model selection
- API for remote model operations
- Extensions for advanced model manipulation

Sources: [modules/sd_models.py:183-200](), [modules/sd_models.py:940-1008]()

## Checkpoint Format Support

The system supports two main checkpoint formats:

1. **SafeTensors** (.safetensors): A secure format that prevents code execution
   - Provides better security
   - Can include metadata
   - Often faster to load
   
2. **PyTorch** (.ckpt, .pt): Traditional PyTorch checkpoint format
   - Widely used in older models
   - Compatible with all model types

The format is automatically detected based on file extension.

Sources: [modules/sd_models.py:312-329]()

---

# Page: VAE Management

# VAE Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [modules/interrogate.py](modules/interrogate.py)
- [modules/sd_disable_initialization.py](modules/sd_disable_initialization.py)
- [modules/sd_models.py](modules/sd_models.py)
- [modules/sd_vae.py](modules/sd_vae.py)
- [modules/ui_extra_networks_checkpoints_user_metadata.py](modules/ui_extra_networks_checkpoints_user_metadata.py)

</details>



## Purpose and Overview

The VAE (Variational Autoencoder) Management system handles how VAEs are discovered, selected, loaded, and cached within the Stable Diffusion Web UI. VAEs are responsible for encoding images into latent space and decoding latents back to images, serving as a critical component of the image generation pipeline. This document explains how the system determines which VAE to use for a given model, how VAEs are loaded and managed in memory, and how users can configure VAE preferences.

For information about model checkpoints themselves, see [Checkpoint System](#5.1).

Sources: [modules/sd_vae.py:1-20](), [modules/sd_models.py:535-539]()

## VAE Resolution System

The system uses a hierarchical approach to determine which VAE to use with a model. This process is known as "VAE resolution."

```mermaid
flowchart TD
    Start[Start VAE Resolution] --> CommandLine{Command Line Argument?}
    CommandLine -- Yes --> CommandLineVAE[Use VAE from --vae-path]
    CommandLine -- No --> OverrideCheck{Override Per-Model?}
    
    OverrideCheck -- Yes --> GlobalSetting[Use VAE from global settings]
    OverrideCheck -- No --> UserMetadata{User Metadata?}
    
    UserMetadata -- Yes --> UserMetadataVAE[Use VAE from user metadata]
    UserMetadata -- No --> NearCheckpoint{VAE near checkpoint?}
    
    NearCheckpoint -- Yes --> NearCheckpointVAE[Use VAE with matching name]
    NearCheckpoint -- No --> GlobalSettingFallback[Fall back to global settings]
    
    GlobalSettingFallback --> AutomaticCheck{Setting is 'Automatic'?}
    GlobalSetting --> AutomaticCheck
    
    AutomaticCheck -- Yes --> NoneVAE[Use None/built-in VAE]
    AutomaticCheck -- No --> SpecifiedVAE[Use specified VAE]
    
    CommandLineVAE --> Complete[Apply VAE to model]
    UserMetadataVAE --> Complete
    NearCheckpointVAE --> Complete
    NoneVAE --> Complete
    SpecifiedVAE --> Complete
```

The resolution order is as follows:

1. Command-line argument (`--vae-path`) if specified
2. Global setting if "override per model preferences" is enabled
3. User metadata preference for the specific checkpoint
4. VAE file with a matching name found near the checkpoint
5. Global VAE setting (if not "Automatic")
6. None (use built-in VAE from model)

Sources: [modules/sd_vae.py:132-185]()

## VAE Storage and Discovery

### Storage Locations

VAEs are discovered from multiple locations:

| Location | Pattern |
|-|-|
| Models directory | `**/*.vae.ckpt`, `**/*.vae.pt`, `**/*.vae.safetensors` |
| Dedicated VAE directory | `models/VAE/**/*.ckpt`, `**/*.pt`, `**/*.safetensors` |
| Custom checkpoint directory | Same patterns as above (if specified with `--ckpt-dir`) |
| Custom VAE directory | Same patterns as above (if specified with `--vae-dir`) |

### VAE Dictionary

All discovered VAEs are stored in a dictionary (`vae_dict`) that maps filenames to their full paths. This dictionary is used for quick lookup when resolving which VAE to use.

```mermaid
flowchart LR
    subgraph "VAE Discovery"
        Paths[Search Paths] --> GlobSearch[Find all VAE files]
        GlobSearch --> VAEDict[VAE Dictionary]
        VAEDict --> Selection[VAE Selection]
    end
    
    subgraph "Storage Locations"
        ModelsDir[models/Stable-diffusion]
        VAEDir[models/VAE]
        CustomCkptDir[--ckpt-dir]
        CustomVAEDir[--vae-dir]
    end
    
    ModelsDir --> Paths
    VAEDir --> Paths
    CustomCkptDir -.-> Paths
    CustomVAEDir -.-> Paths
```

Sources: [modules/sd_vae.py:72-106]()

## VAE Matching

The system can automatically find a matching VAE for a checkpoint using a naming convention. If a VAE file exists with a name that starts with the checkpoint's name (without extension), it will be considered a match.

For example:
- Checkpoint: `v1-5-pruned-emaonly.safetensors`
- Matching VAE: `v1-5-pruned-emaonly.vae.pt`

Sources: [modules/sd_vae.py:109-115]()

## VAE Loading Process

### Loading and Caching

VAEs are loaded on demand and can be cached to improve performance:

1. When a model is loaded, the system resolves which VAE to use
2. If the VAE is in the cache, it's loaded from memory
3. Otherwise, it's loaded from disk
4. The loaded VAE is applied to the model
5. If caching is enabled, the VAE is added to the cache

```mermaid
flowchart TD
    Start[Start VAE Loading] --> CacheCheck{VAE in cache?}
    CacheCheck -- Yes --> LoadFromCache[Load from cache]
    CacheCheck -- No --> LoadFromDisk[Load from disk]
    
    LoadFromDisk --> StoreBaseVAE[Store base VAE]
    LoadFromCache --> StoreBaseVAE
    
    StoreBaseVAE --> ApplyWeights[Apply VAE weights to model]
    ApplyWeights --> CacheEnabled{Caching enabled?}
    
    CacheEnabled -- Yes --> AddToCache[Add to cache]
    CacheEnabled -- No --> Complete
    AddToCache --> CheckLimit[Check cache limit]
    CheckLimit --> CleanCache[Remove oldest if needed]
    CleanCache --> Complete[Complete]
```

### Base VAE Management

The system maintains a concept of a "base VAE" - the original VAE that comes with a model. When a custom VAE is loaded, the base VAE is stored so it can be restored later if needed.

Sources: [modules/sd_vae.py:194-241](), [modules/sd_models.py:535-539]()

## Cache Management

VAEs can consume significant memory, so the system includes caching mechanisms:

1. A cache of loaded VAEs is maintained in `checkpoints_loaded`
2. The cache size is controlled by the `sd_vae_checkpoint_cache` setting
3. When the cache limit is reached, the oldest VAEs are removed (LRU policy)
4. When switching models, the cache helps avoid reloading frequently used VAEs

Sources: [modules/sd_vae.py:18-21](), [modules/sd_vae.py:198-221]()

## User Interface for VAE Management

### Global VAE Preference

Users can set a global VAE preference in the settings:

- "Automatic" - Let the system choose based on the resolution order
- "None" - Use the built-in VAE from the model
- Any specific VAE - Always use this VAE regardless of the model

### Per-Checkpoint VAE Preferences

Users can also set VAE preferences for specific checkpoints through the user metadata editor:

```mermaid
flowchart LR
    CheckpointsList[Checkpoints List] --> EditButton[Edit Button]
    EditButton --> MetadataEditor[Metadata Editor]
    MetadataEditor --> VAEDropdown[VAE Dropdown]
    VAEDropdown --> SaveButton[Save Button]
    SaveButton --> UserMetadata[User Metadata]
    UserMetadata --> VAEResolution[VAE Resolution]
```

These preferences are stored in the checkpoint's user metadata and are consulted during VAE resolution.

Sources: [modules/ui_extra_networks_checkpoints_user_metadata.py:1-66](), [modules/sd_vae.py:146-157]()

## VAE Inheritance and Resolution

When a model is loaded, its VAE is determined through the resolution process:

1. The model's built-in VAE is temporarily stored as the "base VAE"
2. The resolution process determines which VAE to use
3. If a custom VAE is selected, it replaces the built-in VAE
4. The base VAE can be restored if needed (e.g., when switching back to "None")

This inheritance system allows models to use their built-in VAEs or adopt custom ones as needed.

Sources: [modules/sd_vae.py:39-66](), [modules/sd_models.py:535-539]()

## VAE Reloading

When the VAE preference changes, the system can reload the VAE without reloading the entire model:

1. The model is temporarily moved to CPU if using low VRAM mode
2. The model hijacking is undone
3. The new VAE is loaded
4. The model hijacking is reapplied
5. The model is moved back to the original device

This process is more efficient than reloading the entire model.

Sources: [modules/sd_vae.py:251-283]()

## Integration with Model Loading

The VAE management system is tightly integrated with the model loading process:

1. When a model is loaded, the VAE resolution happens automatically
2. The resolved VAE is applied to the model
3. When the model is unloaded, the VAE state is cleared

This integration ensures that models always have the appropriate VAE available for image generation.

Sources: [modules/sd_models.py:535-539]()

---

# Page: Model Optimization

# Model Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [html/licenses.html](html/licenses.html)
- [modules/devices.py](modules/devices.py)
- [modules/gitpython_hack.py](modules/gitpython_hack.py)
- [modules/interrogate.py](modules/interrogate.py)
- [modules/mac_specific.py](modules/mac_specific.py)
- [modules/rng.py](modules/rng.py)
- [modules/sd_disable_initialization.py](modules/sd_disable_initialization.py)
- [modules/sd_hijack.py](modules/sd_hijack.py)
- [modules/sd_hijack_optimizations.py](modules/sd_hijack_optimizations.py)
- [modules/sd_models.py](modules/sd_models.py)
- [modules/sd_vae.py](modules/sd_vae.py)
- [modules/sub_quadratic_attention.py](modules/sub_quadratic_attention.py)
- [modules/ui_extra_networks_checkpoints_user_metadata.py](modules/ui_extra_networks_checkpoints_user_metadata.py)

</details>



This document explains the various optimization techniques used in Stable Diffusion Web UI to improve performance, reduce memory usage, and enhance compatibility across different hardware setups. It covers how models are optimized after loading, how memory is managed, and how different attention mechanisms are implemented to improve efficiency.

For information on model loading and initialization, see [Model Management](#5.1). For information about VAE handling, see [VAE Management](#5.2).

## Overview of Optimization Approaches

Stable Diffusion models require significant computational resources. The Web UI implements several strategies to optimize performance:

1. **Precision Optimization** - Using lower precision (half/FP16) to reduce memory requirements
2. **Cross-Attention Optimization** - Implementing efficient attention mechanisms
3. **Memory Management** - Techniques to reduce VRAM usage
4. **Device-Specific Optimizations** - Special handling for different hardware

### Optimization Flow

```mermaid
flowchart TD
    Start([Model Loading]) --> LoadWeights[Load Model Weights]
    LoadWeights --> SetPrecision[Set Precision]
    SetPrecision --> ApplyOptimizations[Apply Cross Attention Optimizations]
    ApplyOptimizations --> TokenMerging[Apply Token Merging]
    
    SetPrecision --> |FP16| HalfPrecision[Convert to half precision]
    SetPrecision --> |FP8| FP8Precision[Convert to FP8]
    SetPrecision --> |Float32| FullPrecision[Keep full precision]
    
    ApplyOptimizations --> |Automatic| AutoOpt[Choose Best Available]
    ApplyOptimizations --> |xformers| Xformers[Use xformers]
    ApplyOptimizations --> |SDP| ScaledDot[Use Scaled Dot Product]
    ApplyOptimizations --> |Sub-Quadratic| SubQuad[Use Sub-Quadratic]
    
    HalfPrecision --> VAEPrecision[Set VAE Precision]
    FP8Precision --> VAEPrecision
    FullPrecision --> VAEPrecision
    
    AutoOpt --> FinalizeModel[Finalize Model]
    Xformers --> FinalizeModel
    ScaledDot --> FinalizeModel
    SubQuad --> FinalizeModel
    
    VAEPrecision --> TokenMerging
    TokenMerging --> FinalizeModel
    FinalizeModel --> End([Optimized Model])
```

Sources: 
- [modules/sd_models.py:366-516]()
- [modules/sd_hijack.py:168-251]()

## Precision Optimization

The codebase supports multiple precision levels to balance quality and performance:

| Precision Mode | Description | Activation Method | Memory Impact |
|----------------|-------------|-------------------|---------------|
| FP32 (Full) | 32-bit floating point | `--no-half` command line option | Highest memory usage |
| FP16 (Half) | 16-bit floating point | Default for most operations | ~50% memory reduction |
| FP8 | 8-bit floating point | `fp8_storage` option | ~75% memory reduction |

The precision settings are applied during model loading, with specific handling for different model components:

```mermaid
flowchart TD
    CheckOpts{Check Options}
    CheckOpts -->|--no-half| Float32[Full Precision FP32]
    CheckOpts -->|Default| ApplyHalf[Apply Half Precision FP16]
    CheckOpts -->|fp8_storage enabled| ApplyFP8[Apply FP8 Storage]
    
    ApplyHalf --> RemoveVAE[Temporarily Remove VAE]
    ApplyHalf --> RemoveDepth[Temporarily Remove Depth Model]
    ApplyHalf --> ConvertModel[Convert Model to FP16]
    ConvertModel --> RestoreVAE[Restore VAE]
    ConvertModel --> RestoreDepth[Restore Depth Model]
    
    ApplyFP8 --> StoreWeights[Store FP16 Weights as Cache]
    ApplyFP8 --> ConvertToFP8[Convert to FP8]
    
    Float32 --> SetUnetDtype[Set UNet dtype to FP32]
    ApplyHalf --> SetUnetDtype2[Set UNet dtype to FP16]
    ApplyFP8 --> SetFP8Flag[Set FP8 Flag]
    
    SetUnetDtype --> ConvertVAE[Convert VAE to Configured Type]
    SetUnetDtype2 --> ConvertVAE
    SetFP8Flag --> ConvertVAE
```

Sources:
- [modules/sd_models.py:464-521]()
- [modules/devices.py:114-129]()

### Half Precision (FP16)

Half precision is the default mode and reduces memory usage by approximately 50% compared to full precision.

```python
# FP16 (half precision) implementation
if not shared.cmd_opts.no_half:
    # Special handling for VAE and depth model
    vae = model.first_stage_model
    depth_model = getattr(model, 'depth_model', None)
    
    # Temporarily remove components that should remain in different precision
    if shared.cmd_opts.no_half_vae:
        model.first_stage_model = None
    if shared.cmd_opts.upcast_sampling and depth_model:
        model.depth_model = None
    
    # Convert model to half precision
    model.half()
    
    # Restore components
    model.first_stage_model = vae
    if depth_model:
        model.depth_model = depth_model
    
    devices.dtype_unet = torch.float16
```

Sources:
- [modules/sd_models.py:471-492]()

### FP8 Mode

FP8 is an extreme memory optimization option that allows running models on GPUs with very limited VRAM:

```python
if check_fp8(model):
    devices.fp8 = True
    first_stage = model.first_stage_model
    model.first_stage_model = None
    for module in model.modules():
        if isinstance(module, (torch.nn.Conv2d, torch.nn.Linear)):
            if shared.opts.cache_fp16_weight:
                module.fp16_weight = module.weight.data.clone().cpu().half()
                if module.bias is not None:
                    module.fp16_bias = module.bias.data.clone().cpu().half()
            module.to(torch.float8_e4m3fn)
    model.first_stage_model = first_stage
```

Sources:
- [modules/sd_models.py:502-516]()

## Cross-Attention Optimization

The codebase includes multiple implementations of attention mechanisms to optimize performance across different hardware:

| Optimization | Priority | Description | Best For |
|--------------|----------|-------------|----------|
| xformers | 100 | Uses the xformers library for efficient attention | NVIDIA GPUs with xformers support |
| sdp-no-mem | 80 | Scaled dot product attention without memory-efficient version | Recent GPUs with PyTorch 2.0+ |
| sdp | 70 | Standard scaled dot product attention | Modern GPUs |
| sub-quadratic | 10-1000* | O(n) attention that uses less memory | Memory-constrained devices |
| Doggettx | 90 | Memory chunk-based implementation | High-end GPUs |

*Priority is 1000 on MPS (Mac) devices, 10 elsewhere

```mermaid
flowchart TD
    Start([Attention Initialization]) --> CheckOpt{Check Optimization Setting}
    
    CheckOpt -->|Automatic| CheckAvailable{Check Available Optimizers}
    CheckOpt -->|Specific| UseSelected[Use Selected Optimizer]
    
    CheckAvailable --> PrioritizeByDevice[Prioritize Based on Device]
    
    PrioritizeByDevice --> CheckXF{xformers Available?}
    CheckXF -->|Yes| UseXF[Use xformers]
    CheckXF -->|No| CheckSDP{SDP Available?}
    
    CheckSDP -->|Yes| UseSDP[Use Scaled Dot Product]
    CheckSDP -->|No| UseDogg[Use Doggettx]
    
    UseXF --> Apply[Apply to CrossAttention.forward]
    UseSDP --> Apply
    UseDogg --> Apply
    UseSelected --> Apply
    
    Apply --> ReplaceForward[Replace forward methods]
    ReplaceForward --> End([Optimized Attention])
```

Sources:
- [modules/sd_hijack.py:58-100]()
- [modules/sd_hijack_optimizations.py:25-155]()

### xformers Optimization

xformers provides the highest performance on supported hardware:

```python
def xformers_attention_forward(self, x, context=None, mask=None, **kwargs):
    h = self.heads
    q_in = self.to_q(x)
    context = default(context, x)

    context_k, context_v = hypernetwork.apply_hypernetworks(shared.loaded_hypernetworks, context)
    k_in = self.to_k(context_k)
    v_in = self.to_v(context_v)

    q, k, v = (t.reshape(t.shape[0], t.shape[1], h, -1) for t in (q_in, k_in, v_in))

    dtype = q.dtype
    if shared.opts.upcast_attn:
        q, k, v = q.float(), k.float(), v.float()

    out = xformers.ops.memory_efficient_attention(q, k, v, attn_bias=None, op=get_xformers_flash_attention_op(q, k, v))

    out = out.to(dtype)

    b, n, h, d = out.shape
    out = out.reshape(b, n, h * d)
    return self.to_out(out)
```

Sources:
- [modules/sd_hijack_optimizations.py:480-503]()

### Scaled Dot Product Attention

PyTorch 2.0+ offers built-in scaled dot product attention:

```python
def scaled_dot_product_attention_forward(self, x, context=None, mask=None, **kwargs):
    batch_size, sequence_length, inner_dim = x.shape

    h = self.heads
    q_in = self.to_q(x)
    context = default(context, x)

    context_k, context_v = hypernetwork.apply_hypernetworks(shared.loaded_hypernetworks, context)
    k_in = self.to_k(context_k)
    v_in = self.to_v(context_v)

    head_dim = inner_dim // h
    q = q_in.view(batch_size, -1, h, head_dim).transpose(1, 2)
    k = k_in.view(batch_size, -1, h, head_dim).transpose(1, 2)
    v = v_in.view(batch_size, -1, h, head_dim).transpose(1, 2)

    dtype = q.dtype
    if shared.opts.upcast_attn:
        q, k, v = q.float(), k.float(), v.float()

    # The main optimization - using PyTorch's built-in function
    hidden_states = torch.nn.functional.scaled_dot_product_attention(
        q, k, v, attn_mask=mask, dropout_p=0.0, is_causal=False
    )

    hidden_states = hidden_states.transpose(1, 2).reshape(batch_size, -1, h * head_dim)
    hidden_states = hidden_states.to(dtype)

    return self.to_out[0](hidden_states)
```

Sources:
- [modules/sd_hijack_optimizations.py:508-546]()

### Sub-Quadratic Attention

For memory-constrained devices, the codebase includes a sub-quadratic complexity attention implementation:

```python
def sub_quad_attention_forward(self, x, context=None, mask=None, **kwargs):
    assert mask is None, "attention-mask not currently implemented for SubQuadraticCrossAttnProcessor."

    h = self.heads
    q = self.to_q(x)
    context = default(context, x)

    context_k, context_v = hypernetwork.apply_hypernetworks(shared.loaded_hypernetworks, context)
    k = self.to_k(context_k)
    v = self.to_v(context_v)

    q = q.unflatten(-1, (h, -1)).transpose(1,2).flatten(end_dim=1)
    k = k.unflatten(-1, (h, -1)).transpose(1,2).flatten(end_dim=1)
    v = v.unflatten(-1, (h, -1)).transpose(1,2).flatten(end_dim=1)

    # Uses efficient_dot_product_attention which has O(sqrt(n)) memory complexity
    x = sub_quad_attention(q, k, v, q_chunk_size=shared.cmd_opts.sub_quad_q_chunk_size, 
                          kv_chunk_size=shared.cmd_opts.sub_quad_kv_chunk_size, 
                          chunk_threshold=shared.cmd_opts.sub_quad_chunk_threshold, 
                          use_checkpoint=self.training)

    x = x.unflatten(0, (-1, h)).transpose(1,2).flatten(start_dim=2)
    
    out_proj, dropout = self.to_out
    x = out_proj(x)
    x = dropout(x)

    return x
```

Sources:
- [modules/sd_hijack_optimizations.py:390-424]()
- [modules/sub_quadratic_attention.py:141-216]()

## Memory Management Techniques

Several techniques are implemented to reduce memory usage:

### Low VRAM Mode

The system supports keeping models in CPU memory and only moving necessary parts to GPU as needed:

```mermaid
flowchart TD
    Start([Model Processing]) --> CheckMode{Check Mode}
    
    CheckMode -->|Normal Mode| UseGPU[Keep Model on GPU]
    CheckMode -->|Low VRAM Mode| OffloadToCPU[Store Model on CPU]
    
    OffloadToCPU --> ProcessingStep{Processing Step Needed}
    ProcessingStep -->|Yes| MoveNeededToGPU[Move Required Layers to GPU]
    ProcessingStep -->|No| StayOnCPU[Keep on CPU]
    
    MoveNeededToGPU --> FinishStep[Complete Processing Step]
    FinishStep --> ReturnToCPU[Return Layers to CPU]
    ReturnToCPU --> ProcessingStep
    
    UseGPU --> ProcessNormally[Process Normally on GPU]
    StayOnCPU --> Wait[Wait for Next Step]
    
    ProcessNormally --> End([Processing Complete])
    Wait --> End
```

Sources:
- [modules/sd_models.py:738-751]()
- [modules/devices.py:66-75]()

### Checkpoint Caching

The model system implements caching to avoid reloading models:

```python
# Cache system for checkpoints
if shared.opts.sd_checkpoint_cache > 0:
    # cache newly loaded model
    checkpoints_loaded[checkpoint_info] = state_dict.copy()

# clean up cache if limit is reached
while len(checkpoints_loaded) > shared.opts.sd_checkpoint_cache:
    checkpoints_loaded.popitem(last=False)
```

Sources:
- [modules/sd_models.py:433-435]()
- [modules/sd_models.py:523-525]()

### Meta Device Initialization

To save memory during model loading, parameters can be allocated on the "meta" device (no actual memory):

```python
def __enter__(self):
    if shared.cmd_opts.disable_model_loading_ram_optimization:
        return

    def set_device(x):
        x["device"] = "meta"
        return x

    linear_init = self.replace(torch.nn.Linear, '__init__', lambda *args, **kwargs: linear_init(*args, **set_device(kwargs)))
    conv2d_init = self.replace(torch.nn.Conv2d, '__init__', lambda *args, **kwargs: conv2d_init(*args, **set_device(kwargs)))
    mha_init = self.replace(torch.nn.MultiheadAttention, '__init__', lambda *args, **kwargs: mha_init(*args, **set_device(kwargs)))
    self.replace(torch.nn.Module, 'to', lambda *args, **kwargs: None)
```

Sources:
- [modules/sd_disable_initialization.py:115-142]()

## Token Merging (ToMe)

Token Merging is a technique that reduces memory usage and increases inference speed by merging similar tokens:

```python
def apply_token_merging(sd_model, token_merging_ratio):
    """
    Applies speed and memory optimizations from tomesd.
    """

    current_token_merging_ratio = getattr(sd_model, 'applied_token_merged_ratio', 0)

    if current_token_merging_ratio == token_merging_ratio:
        return

    if current_token_merging_ratio > 0:
        tomesd.remove_patch(sd_model)

    if token_merging_ratio > 0:
        tomesd.apply_patch(
            sd_model,
            ratio=token_merging_ratio,
            use_rand=False,  # can cause issues with some samplers
            merge_attn=True,
            merge_crossattn=False,
            merge_mlp=False
        )

    sd_model.applied_token_merged_ratio = token_merging_ratio
```

Sources:
- [modules/sd_models.py:1011-1035]()

## Device-Specific Optimizations

The codebase includes special handling for different hardware types:

### Mac MPS Optimizations

Apple Silicon devices use Metal Performance Shaders (MPS) with specific optimizations:

```python
# MPS workaround for various issues
if has_mps:
    if platform.mac_ver()[0].startswith("13.2."):
        # MPS workaround for nn.Linear on macOS 13.2.X
        CondFunc('torch.nn.functional.linear', 
                lambda _, input, weight, bias: (torch.matmul(input, weight.t()) + bias) if bias is not None else torch.matmul(input, weight.t()), 
                lambda _, input, weight, bias: input.numel() > 10485760)

    # MPS workaround for interpolate
    CondFunc('torch.nn.functional.interpolate', interpolate_with_fp32_fallback, None)
```

Sources:
- [modules/mac_specific.py:66-93]()

### Mixed Precision Autocast

The system implements custom autocast depending on the device type:

```python
def autocast(disable=False):
    if disable:
        return contextlib.nullcontext()

    if force_fp16:
        # No casting during inference if force_fp16 is enabled.
        return contextlib.nullcontext()

    if fp8 and device==cpu:
        return torch.autocast("cpu", dtype=torch.bfloat16, enabled=True)

    if fp8 and dtype_inference == torch.float32:
        return manual_cast(dtype)

    if dtype == torch.float32 or dtype_inference == torch.float32:
        return contextlib.nullcontext()

    if has_xpu() or has_mps() or cuda_no_autocast():
        return manual_cast(dtype)

    return torch.autocast("cuda")
```

Sources:
- [modules/devices.py:210-232]()

## Alpha Schedule Optimization

For improved diffusion results, the codebase allows for custom noise schedules:

```python
def apply_alpha_schedule_override(sd_model, p=None):
    """
    Applies an override to the alpha schedule of the model according to settings.
    - downcasts the alpha schedule to half precision
    - rescales the alpha schedule to have zero terminal SNR
    """

    if not hasattr(sd_model, 'alphas_cumprod') or not hasattr(sd_model, 'alphas_cumprod_original'):
        return

    sd_model.alphas_cumprod = sd_model.alphas_cumprod_original.to(shared.device)

    if opts.use_downcasted_alpha_bar:
        if p is not None:
            p.extra_generation_params['Downcast alphas_cumprod'] = opts.use_downcasted_alpha_bar
        sd_model.alphas_cumprod = sd_model.alphas_cumprod.half().to(shared.device)

    if opts.sd_noise_schedule == "Zero Terminal SNR":
        if p is not None:
            p.extra_generation_params['Noise Schedule'] = opts.sd_noise_schedule
        sd_model.alphas_cumprod = rescale_zero_terminal_snr_abar(sd_model.alphas_cumprod).to(shared.device)
```

Sources:
- [modules/sd_models.py:647-668]()

## Optimizations Selection System

The optimization system allows users to choose the most appropriate optimization for their hardware:

```mermaid
flowchart TD
    Start([Select Optimization]) --> GetOptimizers[Load Available Optimizers]
    GetOptimizers --> CheckOption{Check Selected Option}
    
    CheckOption -->|Automatic| PrioritySelect[Select Highest Priority Available]
    CheckOption -->|Specific| FindMatching[Find Matching Optimizer]
    CheckOption -->|None| DisableOpt[Disable Optimization]
    
    PrioritySelect --> CheckCmdOpt{Check Command Line Flags}
    CheckCmdOpt -->|Has Flag| UseOptWithFlag[Use Optimizer with Flag]
    CheckCmdOpt -->|No Flag| UseHighestPriority[Use Highest Priority]
    
    FindMatching --> ValidateMatching{Optimizer Found?}
    ValidateMatching -->|Yes| UseSelected[Use Selected Optimizer]
    ValidateMatching -->|No| UseDefault[Use Default Optimizer]
    
    UseOptWithFlag --> Apply[Apply Optimization]
    UseHighestPriority --> Apply
    UseSelected --> Apply
    UseDefault --> Apply
    DisableOpt --> NoOptimization[Skip Optimization]
    
    Apply --> End([Optimized Model])
    NoOptimization --> End
```

Sources:
- [modules/sd_hijack.py:47-100]()
- [modules/sd_hijack_optimizations.py:146-155]()

## Conclusion

Model optimization in Stable Diffusion Web UI employs multiple techniques to balance performance and memory usage. Users can select from various optimization options based on their specific hardware and requirements:

1. Choose the appropriate precision (FP32, FP16, FP8) based on VRAM constraints
2. Select the optimal attention mechanism for your GPU
3. Enable token merging for additional memory savings
4. Use device-specific optimizations for platforms like Mac

These optimizations allow Stable Diffusion models to run efficiently on a wide range of hardware from high-end GPUs to more constrained environments.

---

# Page: Extension System

# Extension System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [extensions-builtin/extra-options-section/scripts/extra_options_section.py](extensions-builtin/extra-options-section/scripts/extra_options_section.py)
- [modules/config_states.py](modules/config_states.py)
- [modules/extensions.py](modules/extensions.py)
- [modules/scripts.py](modules/scripts.py)
- [modules/shared_options.py](modules/shared_options.py)
- [modules/ui_common.py](modules/ui_common.py)
- [modules/ui_extensions.py](modules/ui_extensions.py)
- [modules/ui_settings.py](modules/ui_settings.py)

</details>



The Stable Diffusion Web UI provides a powerful extension system that allows developers to extend its functionality without modifying the core codebase. This document explains how extensions are structured, loaded, and integrated into the Web UI, as well as how to create your own extensions.

## 1. Extension System Architecture

The extension system consists of several key components that work together to provide a flexible framework for extending the Web UI.

```mermaid
flowchart TD
    User[User] --> WebUI[Web UI]
    
    subgraph "Extension System"
        ExtMgr[Extensions Manager]
        ScriptSys[Script System]
        ExtUI[Extensions UI]
        ScriptCallbacks[Script Callbacks]
    end
    
    WebUI <--> ExtMgr
    WebUI <--> ExtUI
    ExtMgr --> ScriptSys
    ScriptSys --> ScriptCallbacks
    
    subgraph "Extension Types"
        Scripts[Script Extensions]
        ProcessingScripts[Processing Scripts]
        UiComponents[UI Components]
        ExtraNetworks[Extra Networks]
    end
    
    ScriptSys --> Scripts
    ScriptSys --> ProcessingScripts
    ScriptCallbacks --> UiComponents
    ExtMgr --> ExtraNetworks
    
    subgraph "Image Generation"
        Processing[Image Processing]
    end
    
    Scripts --> Processing
    ProcessingScripts --> Processing
    ScriptCallbacks --> Processing
```

**Extension System Architecture Diagram**

Sources:
- [modules/extensions.py]()
- [modules/scripts.py]()
- [modules/ui_extensions.py]()

## 2. Extension Directory Structure

Extensions are stored in two main directories:
- `extensions`: User-installed extensions
- `extensions-builtin`: Built-in extensions that come with the Web UI

Each extension is contained in its own directory and follows a specific structure:

```mermaid
flowchart TD
    ExtRoot[extension-name/] --> Scripts[scripts/]
    ExtRoot --> JavaScript[javascript/]
    ExtRoot --> Styles[style.css]
    ExtRoot --> Readme[README.md]
    ExtRoot --> Metadata[metadata.ini]
    ExtRoot --> InitPy[__init__.py]
    ExtRoot --> InstallPy[install.py]
    Scripts --> ScriptFiles[Custom script files]
    JavaScript --> JSFiles[Custom JS files]
```

**Extension Directory Structure Diagram**

Sources:
- [modules/extensions.py:228-267]()
- [modules/scripts.py:393-467]()

## 3. Extension Loading Process

When the Web UI starts, it loads all extensions from both the built-in and user directories. The loading process includes several steps:

1. Scanning extension directories
2. Loading extension metadata
3. Checking dependencies
4. Initializing extensions
5. Loading scripts

```mermaid
sequenceDiagram
    participant WebUI
    participant ExtMgr as Extensions Manager
    participant ScriptSys as Script System
    participant Extension
    
    WebUI->>ExtMgr: list_extensions()
    ExtMgr->>ExtMgr: scan directories
    loop For each extension directory
        ExtMgr->>Extension: create Extension object
        Extension->>Extension: read metadata.ini
        Note over Extension: Check if extension is disabled
        ExtMgr->>ExtMgr: add to extensions list
    end
    WebUI->>ScriptSys: load_scripts()
    loop For each script file
        ScriptSys->>ScriptSys: load module
        ScriptSys->>ScriptSys: register Script classes
    end
    
    WebUI->>ScriptSys: initialize_scripts()
    ScriptSys->>ScriptSys: create script instances
    ScriptSys->>ScriptSys: separate alwayson and selectable scripts
```

**Extension Loading Process Diagram**

Sources:
- [modules/extensions.py:228-296]()
- [modules/scripts.py:487-525]()

## 4. The Script Base Class

The foundation of the extension system is the `Script` class defined in `scripts.py`. This class provides a structured way for extensions to hook into various parts of the Web UI and image generation pipeline.

### 4.1 Key Attributes and Methods

| Method/Attribute | Purpose |
|------------------|---------|
| `title()` | Returns the title displayed in the UI dropdown |
| `show(is_img2img)` | Controls when the script is visible in the UI |
| `ui(is_img2img)` | Creates Gradio UI components for the script |
| `run(p, *args)` | Main entry point for selectable scripts |
| `process(p, *args)` | Called for AlwaysVisible scripts before processing |
| `before_process_batch(p, *args, **kwargs)` | Called before each batch |
| `process_batch(p, *args, **kwargs)` | Called for each batch |
| `postprocess_batch(p, *args, **kwargs)` | Called after each batch |
| `postprocess_image(p, pp, *args)` | Called for each generated image |
| `alwayson` | Flag indicating if script is always active |
| `infotext_fields` | List of fields to be saved in generation information |

Sources:
- [modules/scripts.py:52-348]()

### 4.2 Script Types

Scripts can be categorized into two main types:

1. **Selectable Scripts**: Chosen from a dropdown menu and run explicitly by the user
2. **Always-on Scripts**: Run automatically for every generation

```mermaid
classDiagram
    class Script {
        +title()
        +show(is_img2img)
        +ui(is_img2img)
        +run(p, *args)
        +process(p, *args)
        +before_process_batch(p, *args, **kwargs)
        +process_batch(p, *args, **kwargs)
        +postprocess_batch(p, *args, **kwargs)
        +postprocess_image(p, pp, *args)
    }
    
    class SelectableScript {
        +run(p, *args)
    }
    
    class AlwaysOnScript {
        +process(p, *args)
        +before_process(p, *args)
    }
    
    class ScriptBuiltinUI {
        +show(is_img2img) = AlwaysVisible
    }
    
    Script <|-- SelectableScript
    Script <|-- AlwaysOnScript
    Script <|-- ScriptBuiltinUI
```

**Script Class Hierarchy Diagram**

Sources:
- [modules/scripts.py:52-364]()

## 5. Script Execution Flow

Scripts are executed at different stages during the image generation process:

```mermaid
flowchart TD
    Start[Start generation] --> Setup[Setup processing]
    Setup --> BeforeProcess[before_process callbacks]
    BeforeProcess --> Process[process callbacks]
    Process --> ForEachBatch[For each batch]
    
    ForEachBatch --> BeforeProcessBatch[before_process_batch]
    BeforeProcessBatch --> AfterExtraNetworks[after_extra_networks_activate]
    AfterExtraNetworks --> ProcessBatch[process_batch]
    ProcessBatch --> ForEachStep[For each sampling step]
    ForEachStep --> ProcessBeforeEverySampling[process_before_every_sampling]
    ProcessBeforeEverySampling --> Sampling[Sampling]
    Sampling --> PostSample[post_sample]
    PostSample --> VAEDecode[VAE Decode]
    VAEDecode --> PostprocessBatch[postprocess_batch]
    PostprocessBatch --> PostprocessBatchList[postprocess_batch_list]
    
    PostprocessBatchList --> ForEachImg[For each image]
    ForEachImg --> PostprocessImage[postprocess_image]
    PostprocessImage --> MaskBlend[on_mask_blend]
    MaskBlend --> PostprocessMaskoverlay[postprocess_maskoverlay]
    PostprocessMaskoverlay --> PostprocessImageAfterComposite[postprocess_image_after_composite]
    
    PostprocessImageAfterComposite --> EndBatch[End of batch]
    EndBatch --> NextBatch{More batches?}
    NextBatch -->|Yes| ForEachBatch
    NextBatch -->|No| Postprocess[postprocess callbacks]
    Postprocess --> End[End generation]
```

**Script Execution Flow Diagram**

Sources:
- [modules/scripts.py:767-835]()
- [modules/scripts.py:124-288]()

## 6. ScriptRunner

The `ScriptRunner` class manages the loading, initialization, and execution of scripts. It handles both selectable scripts (chosen from the dropdown) and always-on scripts (run automatically).

```mermaid
classDiagram
    class ScriptRunner {
        +scripts: list
        +selectable_scripts: list
        +alwayson_scripts: list
        +callback_map: dict
        +initialize_scripts(is_img2img)
        +setup_ui()
        +run(p, *args)
        +ordered_callbacks(method_name)
    }
    
    ScriptRunner "1" --> "*" Script: manages
```

**ScriptRunner Class Diagram**

Sources:
- [modules/scripts.py:542-819]()

## 7. Creating a Basic Extension

To create a basic extension:

1. Create a directory in the `extensions` folder with your extension name
2. Add a `scripts` subdirectory
3. Create Python script files in the `scripts` directory that define classes extending the `Script` class
4. Optionally add a `metadata.ini` file to define dependencies

### 7.1 Basic Extension Structure

```
extensions/
└── my-extension/
    ├── scripts/
    │   └── my_script.py
    ├── javascript/
    │   └── my_script.js
    ├── metadata.ini
    └── README.md
```

### 7.2 Minimal Script Example

```python
import gradio as gr
from modules import scripts

class MyScript(scripts.Script):
    def title(self):
        return "My Extension"
        
    def show(self, is_img2img):
        return True  # Show in both txt2img and img2img tabs
        
    def ui(self, is_img2img):
        with gr.Row():
            my_slider = gr.Slider(minimum=0, maximum=10, step=0.1, label="My Parameter")
        return [my_slider]
        
    def run(self, p, my_param):
        print(f"Running with parameter: {my_param}")
        # Modify the processing object p as needed
        return p
```

### 7.3 Always-On Script Example

```python
import gradio as gr
from modules import scripts

class MyAlwaysOnScript(scripts.Script):
    def title(self):
        return "My Always-On Extension"
        
    def show(self, is_img2img):
        return scripts.AlwaysVisible
        
    def ui(self, is_img2img):
        with gr.Row():
            my_checkbox = gr.Checkbox(label="Enable Feature")
        return [my_checkbox]
        
    def process(self, p, enable_feature):
        if enable_feature:
            print("Feature enabled for this generation")
            # Modify the processing object p as needed
```

## 8. Extension Metadata

Extensions can include a `metadata.ini` file to provide additional information:

```ini
[Extension]
Name = My Extension
Version = 1.0
Description = An example extension
Author = Your Name
Requires = sd-webui-controlnet, another-extension

[Installation]
Requirements = numpy>=1.20.0, torch>=1.7.0
```

The metadata file can be used to:
- Define dependencies on other extensions
- Specify Python package requirements
- Control script loading order
- Provide additional information for the UI

Sources:
- [modules/extensions.py:37-102]()

## 9. Callbacks System

The extension system provides a rich set of callbacks that allow scripts to hook into various parts of the image generation process.

```mermaid
flowchart TD
    subgraph "Script Callbacks"
        before_component
        after_component
        before_process
        process
        before_process_batch
        after_extra_networks_activate
        process_batch
        process_before_every_sampling
        postprocess_batch
        postprocess_batch_list
        post_sample
        on_mask_blend
        postprocess_image
        postprocess_maskoverlay
        postprocess_image_after_composite
        postprocess
    end
    
    subgraph "Image Generation Pipeline"
        UI[UI Components]
        Processing[Processing Setup]
        Batch[Batch Processing]
        Sampling[Sampling Loop]
        VAE[VAE Decoding]
        Postprocessing[Image Postprocessing]
    end
    
    UI --> before_component
    UI --> after_component
    
    Processing --> before_process
    Processing --> process
    
    Batch --> before_process_batch
    Batch --> after_extra_networks_activate
    Batch --> process_batch
    
    Sampling --> process_before_every_sampling
    Sampling --> post_sample
    
    VAE --> postprocess_batch
    VAE --> postprocess_batch_list
    
    Postprocessing --> on_mask_blend
    Postprocessing --> postprocess_image
    Postprocessing --> postprocess_maskoverlay
    Postprocessing --> postprocess_image_after_composite
    Postprocessing --> postprocess
```

**Callback System Integration Diagram**

Sources:
- [modules/scripts.py:124-288]()
- [modules/scripts.py:554-570]()

## 10. Extensions UI

The Web UI provides dedicated tabs for managing extensions:

1. **Installed Tab**: Shows currently installed extensions with options to:
   - Enable/disable extensions
   - Check for updates
   - Apply changes and restart

2. **Available Tab**: Allows browsing and installing extensions from a repository with:
   - Filtering by tags
   - Searching by name/description
   - Sorting options

3. **Extension Settings**: Some extensions add their own settings to the main settings page

Sources:
- [modules/ui_extensions.py:544-703]()

## 11. Extension Management

### 11.1 Installing Extensions

Extensions can be installed through several methods:

1. Using the "Available" tab in the Extensions section of the Web UI
2. Manually cloning a git repository into the `extensions` directory
3. Using the "Install from URL" feature in the Web UI

### 11.2 Updating Extensions

Extensions can be updated through:

1. The "Check for updates" button in the Extensions tab
2. Manually pulling updates using Git
3. Selecting specific extensions to update and clicking "Apply and restart"

### 11.3 Extension State Management

The Web UI can save and restore the state of all extensions, including:

- Which extensions are enabled/disabled
- Specific Git commit hashes
- Configuration settings

This allows users to revert to a known working state if needed.

Sources:
- [modules/ui_extensions.py:331-397]()
- [modules/config_states.py:1-199]()

## 12. Extension Configuration Options

Extensions can define their own configuration options that integrate with the Web UI settings system:

```python
from modules import shared

shared.options_templates.update(shared.options_section(('my_section', "My Section", "ui"), {
    "my_option": shared.OptionInfo(False, "Enable my feature"),
    "my_slider": shared.OptionInfo(0.5, "My parameter", gr.Slider, {"minimum": 0, "maximum": 1})
}))
```

These options will appear in the settings tab and can be accessed through `shared.opts.my_option`.

Sources:
- [modules/shared_options.py:1-347]()
- [extensions-builtin/extra-options-section/scripts/extra_options_section.py:1-82]()

## 13. Best Practices

When creating extensions:

1. **Use the Script class properly**: Extend the provided classes rather than creating your own infrastructure
2. **Respect the callback system**: Use the appropriate callbacks for your needs
3. **Minimize performance impact**: Be mindful of performance, especially in frequently called callbacks
4. **Handle errors gracefully**: Catch exceptions to prevent them from breaking the entire UI
5. **Document your extension**: Include a README.md with usage instructions
6. **Specify dependencies**: Use metadata.ini to specify dependencies on other extensions
7. **Version control**: Use Git for your extension to enable automatic updates

## 14. Common Extension Types

### 14.1 Processing Extensions

These modify the generation process (samplers, conditioning, etc.)

### 14.2 UI Extensions

These add new UI controls or entire tabs to the Web UI

### 14.3 Output Processing Extensions

These modify generated images after they're created

### 14.4 Tooling Extensions

These add development or debugging tools

### 14.5 Integration Extensions

These connect the Web UI to external services or applications

## Conclusion

The extension system in Stable Diffusion Web UI provides a powerful and flexible way to enhance and expand its functionality. By understanding the underlying architecture and utilizing the provided hooks and callbacks, developers can create extensions that seamlessly integrate with the Web UI.

---

# Page: Script Architecture

# Script Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [extensions-builtin/extra-options-section/scripts/extra_options_section.py](extensions-builtin/extra-options-section/scripts/extra_options_section.py)
- [modules/config_states.py](modules/config_states.py)
- [modules/extensions.py](modules/extensions.py)
- [modules/scripts.py](modules/scripts.py)
- [modules/shared_options.py](modules/shared_options.py)
- [modules/ui_common.py](modules/ui_common.py)
- [modules/ui_extensions.py](modules/ui_extensions.py)
- [modules/ui_settings.py](modules/ui_settings.py)

</details>



This document explains the script architecture in the Stable Diffusion Web UI. Scripts are modular components that can extend the UI and processing pipeline with additional functionality. For information about the general Extension System that contains scripts, see [Extension System](#6).

## Overview

The script architecture provides a plugin system that allows developers to modify the image generation process and add custom UI components. Scripts can hook into various stages of the generation pipeline, from preprocessing prompts to post-processing generated images.

```mermaid
flowchart TB
    subgraph "Script Architecture"
        Script[Script Base Class]
        ScriptRunner[Script Runner]
        ScriptLoading[Script Loading]
        
        Script --> ScriptRunner
        ScriptLoading --> ScriptRunner
    end
    
    subgraph "Web UI Integration"
        UI[UI Components]
        Processing[Processing Pipeline]
        
        ScriptRunner --> UI
        ScriptRunner --> Processing
    end
    
    subgraph "Types of Scripts"
        Regular[Regular Scripts]
        AlwaysOn[Always-On Scripts]
        Processing[Processing Scripts]
        Postprocessing[Postprocessing Scripts]
        
        Script --> Regular
        Script --> AlwaysOn
        Script --> Processing
        Script --> Postprocessing
    end
    
    User[User] --> UI
```

Sources: 
- [modules/scripts.py:1-364]()
- [modules/extensions.py:1-64]()

## Script Classes and Types

### Base Script Class

The `Script` class is the foundation of the script architecture. It defines the interface that all scripts must implement:

```mermaid
classDiagram
    class Script {
        +name: str
        +section: str
        +alwayson: bool
        +is_txt2img: bool
        +is_img2img: bool
        +filename: str
        +title()
        +ui(is_img2img)
        +show(is_img2img)
        +run(p, *args)
        +process(p, *args)
        +before_process(p, *args)
        +postprocess(p, processed, *args)
        +before_component(component, **kwargs)
        +after_component(component, **kwargs)
    }
    
    class ScriptRunner {
        +scripts: list[Script]
        +selectable_scripts: list[Script]
        +alwayson_scripts: list[Script]
        +initialize_scripts(is_img2img)
        +setup_ui()
        +run(p, *args)
    }
    
    Script <|-- ScriptBuiltinUI
    ScriptRunner --> Script
```

The `Script` class includes several key methods:

| Method | Purpose |
|--------|---------|
| `title()` | Returns the display name shown in the UI dropdown |
| `ui(is_img2img)` | Creates gradio UI components for the script |
| `show(is_img2img)` | Determines script visibility in UI |
| `run(p, *args)` | Main execution function for selectable scripts |
| `process(p, *args)` | Processing hook for always-on scripts |
| `before_process(p, *args)` | Early processing hook for always-on scripts |
| `postprocess(p, processed, *args)` | Post-processing hook for always-on scripts |

Scripts can be one of two main types:
1. **Selectable scripts**: Selected from a dropdown in the UI
2. **Always-on scripts**: Automatically run for every generation

Sources:
- [modules/scripts.py:52-348]()

### Script Runner

The `ScriptRunner` class manages the loading, organization, and execution of scripts. It:

1. Initializes scripts based on the current context (txt2img or img2img)
2. Sets up UI components for scripts
3. Handles script execution in the proper order
4. Manages callbacks from scripts into the processing pipeline

Key methods in `ScriptRunner`:

```python
initialize_scripts(is_img2img)  # Loads and categorizes scripts
setup_ui()                     # Creates UI elements for scripts
run(p, *args)                  # Executes the selected script
```

Sources:
- [modules/scripts.py:542-818]()

## Script Loading and Discovery

The script system automatically discovers and loads scripts from several locations:

1. The main `scripts` directory in the web UI
2. The `modules/processing_scripts` directory
3. Scripts within enabled extensions

```mermaid
flowchart TD
    Load[load_scripts Function] --> List[list_scripts Function]
    List --> Dirs[Scan Directories]
    
    Dirs --> MainScripts[scripts/*.py]
    Dirs --> ProcessingScripts[modules/processing_scripts/*.py]
    Dirs --> ExtensionScripts[extensions/*/scripts/*.py]
    
    MainScripts --> ScriptClass[Find Script Classes]
    ProcessingScripts --> ScriptClass
    ExtensionScripts --> ScriptClass
    
    ScriptClass --> Register[Register Scripts]
    Register --> Initialize[Initialize ScriptRunners]
    
    subgraph "Script Dependencies"
        Dependencies[Check Dependencies]
        Ordering[Topological Sort]
        
        Dependencies --> Ordering
    end
    
    List --> Dependencies
```

The loading process involves:

1. Finding script files in the appropriate directories
2. Loading the Python modules
3. Identifying script classes within the modules
4. Registering them with the appropriate runners
5. Sorting scripts based on dependencies

Sources:
- [modules/scripts.py:393-467]()
- [modules/scripts.py:487-530]()

## Script Execution Flow

During generation, scripts are executed at various points in the pipeline:

```mermaid
sequenceDiagram
    participant User
    participant WebUI
    participant Process as Processing
    participant SR as ScriptRunner
    participant Regular as Regular Scripts
    participant AlwaysOn as Always-on Scripts
    
    User->>WebUI: Start generation
    WebUI->>Process: process_images()
    
    Process->>SR: before_process()
    SR->>AlwaysOn: Run before_process hooks
    
    Process->>SR: process()
    SR->>AlwaysOn: Run process hooks
    
    Process->>SR: Run selected script
    SR->>Regular: script.run()
    
    Process->>Process: Generate images
    
    Process->>SR: postprocess_batch()
    SR->>AlwaysOn: Run postprocess_batch hooks
    
    Process->>SR: postprocess_image()
    SR->>AlwaysOn: Run postprocess_image hooks
    
    Process->>SR: postprocess()
    SR->>AlwaysOn: Run postprocess hooks
    
    Process->>WebUI: Return results
    WebUI->>User: Display results
```

The execution flow allows scripts to:
- Modify the processing parameters before generation
- Change the generation process itself
- Modify the generated images after creation
- Add custom UI components and interactions

Sources:
- [modules/scripts.py:786-866]()

## Script UI Integration

Scripts can add UI components that appear in the txt2img and img2img tabs:

```mermaid
flowchart TD
    UI[Web UI] --> Dropdown[Script Dropdown]
    UI --> Tabs[Tabs]
    
    Dropdown --> ScriptUI[Script UI Components]
    
    Tabs --> AlwaysOn[Always-on Script Components]
    
    ScriptUI --> Controls[Script Controls]
    AlwaysOn --> Controls
    
    Controls --> Values[Script Values]
    Values --> Processing[Processing Pipeline]
```

The UI integration works through:

1. The `ui(is_img2img)` method which creates gradio components
2. The `ScriptRunner.setup_ui()` method which assembles the components
3. Component values being passed to script callbacks during processing

Scripts can also register callbacks for when components are created using:
- `before_component()`
- `after_component()`
- `on_before_component()`
- `on_after_component()`

Sources:
- [modules/scripts.py:634-766]()

## Script Callback System

The script system uses a callback mechanism to allow scripts to hook into different stages of the generation process:

| Callback | Purpose | When It's Called |
|-|-|-|
| `before_process` | Early setup | Before any processing starts |
| `process` | Main processing hook | Before generation begins |
| `before_process_batch` | Batch preparation | Before processing each batch |
| `process_batch` | Batch processing | For each batch before generation |
| `postprocess_batch` | Batch post-processing | After each batch is generated |
| `post_sample` | Sample modification | After samples are created before VAE decode |
| `postprocess_image` | Image post-processing | For each generated image |
| `postprocess` | Final post-processing | After all processing is complete |

The callbacks are executed in order based on script definition and any ordering specified in extension metadata.

Sources:
- [modules/scripts.py:143-286]()
- [modules/scripts.py:553-577]()

## Creating A Custom Script

To create a custom script, developers need to:

1. Create a Python file in the `scripts` directory or in an extension's `scripts` directory
2. Define a class that inherits from `Script`
3. Implement the required methods
4. Optionally define callbacks for the processing pipeline

Here's a simplified example structure:

```python
from modules import scripts

class MyCustomScript(scripts.Script):
    def title(self):
        return "My Custom Script"
        
    def ui(self, is_img2img):
        # Return gradio components
        
    def show(self, is_img2img):
        # Return True, False, or scripts.AlwaysVisible
        
    def run(self, p, *args):
        # Main execution for selectable scripts
        
    def process(self, p, *args):
        # Processing hook for always-on scripts
```

## Extension Relationship

Scripts are typically part of extensions, which provide a broader framework for adding functionality to the Web UI:

```mermaid
flowchart TB
    subgraph "Extension System"
        Extension[Extension Class]
        ExtensionMetadata[Extension Metadata]
        ExtensionManager[Extension Management]
        
        Extension --> ExtensionMetadata
        ExtensionManager --> Extension
    end
    
    subgraph "Script System"
        Script[Script Base Class]
        ScriptRunner[Script Runner]
        ScriptLoading[Script Loading]
        
        Script --> ScriptRunner
        ScriptLoading --> ScriptRunner
    end
    
    Extension --> Scripts[Extension Scripts]
    Scripts --> Script
    
    Extension --> Directory[Extension Directory]
    Directory --> ScriptDir[scripts/]
    ScriptDir --> ScriptLoading
```

The relationship includes:

1. Extensions can contain multiple scripts in their `scripts` directory
2. Extension metadata can specify dependencies and load order for scripts
3. Scripts are part of an extension's functionality but operate within the script framework
4. The extension system manages enabling/disabling which affects script availability

Sources:
- [modules/extensions.py:105-226]()
- [modules/ui_extensions.py:544-766]()

## Configuration and Settings

Scripts can interact with the WebUI's settings system to:

1. Access global settings through `shared.opts`
2. Add custom settings sections
3. Use settings in their processing logic

The configuration is defined in `shared_options.py` and can be extended by extensions.

Sources:
- [modules/shared_options.py:1-380]()
- [extensions-builtin/extra-options-section/scripts/extra_options_section.py:1-82]()

---

# Page: Callback System

# Callback System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [modules/script_callbacks.py](modules/script_callbacks.py)
- [modules/sd_samplers_cfg_denoiser.py](modules/sd_samplers_cfg_denoiser.py)
- [modules/sd_samplers_timesteps.py](modules/sd_samplers_timesteps.py)
- [modules/sd_samplers_timesteps_impl.py](modules/sd_samplers_timesteps_impl.py)
- [modules/xpu_specific.py](modules/xpu_specific.py)

</details>



The Callback System in Stable Diffusion Web UI provides a framework for extensions to hook into various stages of the application's lifecycle. It enables extensions to execute custom code in response to specific events, such as when the application starts, when a model is loaded, during image generation, or when saving images. This page documents the architecture, available callbacks, and how to implement them in extensions. For information about the broader Extension System, see [Extension System](#6).

## Callback Architecture

The Callback System is built around a subscription mechanism where extensions can register functions to be executed at specific points in the Web UI's operation. Each callback type has a dedicated registration function and execution pipeline.

```mermaid
flowchart TD
    subgraph "Registration"
        ExtensionCode[Extension Code]
        RegFunctions[Registration Functions]
        CallbackMap[Callback Map]
        ExtensionCode --> |"on_model_loaded(function)"|RegFunctions
        RegFunctions --> |"add_callback()"|CallbackMap
    end

    subgraph "Execution"
        EventTrigger[Event in Web UI]
        CallbackFunction[Callback Function]
        RegisteredHandlers[Registered Handlers]
        EventTrigger --> |"e.g. model_loaded_callback()"|CallbackFunction
        CallbackFunction --> |"ordered_callbacks()"|RegisteredHandlers
        RegisteredHandlers --> |"execute each callback"|Results
    end

    CallbackMap -.-> RegisteredHandlers
```

Sources: [modules/script_callbacks.py:126-153](), [modules/script_callbacks.py:219-243]()

### Core Components

1. **Registration Functions**: Methods like `on_model_loaded()`, `on_ui_tabs()`, etc. that extensions use to register callbacks
2. **Callback Map**: Central registry (`callback_map`) that stores all registered callbacks organized by category
3. **Callback Execution Functions**: Functions that execute registered callbacks when specific events occur
4. **Callback Parameter Classes**: Data structures that pass information to callbacks

```mermaid
classDiagram
    class ScriptCallback {
        script: str
        callback: function
        name: str
    }
    
    class CallbackRegistry {
        callbacks_app_started: ScriptCallback[]
        callbacks_model_loaded: ScriptCallback[]
        callbacks_ui_tabs: ScriptCallback[]
        callbacks_before_image_saved: ScriptCallback[]
        ...
    }
    
    class ParameterClasses {
        ImageSaveParams
        ExtraNoiseParams
        CFGDenoiserParams
        CFGDenoisedParams
        AfterCFGCallbackParams
        ImageGridLoopParams
        BeforeTokenCounterParams
    }
    
    CallbackRegistry "1" -- "many" ScriptCallback
    ScriptCallback ..> ParameterClasses: uses
```

Sources: [modules/script_callbacks.py:17-125](), [modules/script_callbacks.py:219-243]()

## Callback Lifecycle

When a callback is registered:

1. The extension calls a registration function (e.g., `on_model_loaded()`)
2. The function adds the callback to the appropriate list in `callback_map`
3. The callback is assigned a unique name based on the extension and file it comes from

When an event occurs:

1. The corresponding callback function is called (e.g., `model_loaded_callback()`)
2. It retrieves and sorts all registered callbacks for that event
3. Each callback is executed in order, with error handling
4. Errors in one callback do not prevent others from executing

Sources: [modules/script_callbacks.py:126-153](), [modules/script_callbacks.py:253-431]()

## Available Callbacks

The table below lists the main callbacks available to extensions:

| Callback Registration Function | Triggered When | Parameter Passed |
|-------------------------------|----------------|------------------|
| `on_app_started` | Application startup is complete | Demo (Gradio Blocks), App (FastAPI) |
| `on_before_reload` | Just before server reload | None |
| `on_model_loaded` | A Stable Diffusion model is loaded | SD Model |
| `on_ui_tabs` | UI is creating tabs | None |
| `on_ui_train_tabs` | UI is creating training tabs | UiTrainTabParams |
| `on_ui_settings` | Before UI settings are populated | None |
| `on_before_image_saved` | Before an image is saved | ImageSaveParams |
| `on_image_saved` | After an image is saved | ImageSaveParams |
| `on_extra_noise` | Before adding extra noise in img2img | ExtraNoiseParams |
| `on_cfg_denoiser` | During CFG denoising | CFGDenoiserParams |
| `on_cfg_denoised` | After CFG denoising | CFGDenoisedParams |
| `on_cfg_after_cfg` | After CFG calculations | AfterCFGCallbackParams |
| `on_before_component` | Before creating a UI component | Component, **kwargs |
| `on_after_component` | After creating a UI component | Component, **kwargs |
| `on_image_grid` | Before making an image grid | ImageGridLoopParams |
| `on_infotext_pasted` | Before applying infotext | Infotext string, parsed parameters |
| `on_script_unloaded` | Before script is unloaded | None |
| `on_before_ui` | Before UI is created | None |
| `on_list_optimizers` | When listing cross attention optimizations | List to append to |
| `on_list_unets` | When listing alternative UNet options | List to append to |
| `on_before_token_counter` | When counting tokens for a prompt | BeforeTokenCounterParams |

Sources: [modules/script_callbacks.py:456-613]()

## Callback Parameter Classes

Callbacks receive different parameter classes depending on their type. Here are the main parameter classes:

```mermaid
classDiagram
    class ImageSaveParams {
        image: PIL.Image
        p: ProcessingParams
        filename: str
        pnginfo: dict
    }
    
    class ExtraNoiseParams {
        noise: Tensor
        x: Tensor
        xi: Tensor
    }
    
    class CFGDenoiserParams {
        x: Tensor
        image_cond: Tensor
        sigma: Tensor
        sampling_step: int
        total_sampling_steps: int
        text_cond: Tensor
        text_uncond: Tensor
        denoiser: CFGDenoiser
    }
    
    class CFGDenoisedParams {
        x: Tensor
        sampling_step: int
        total_sampling_steps: int
        inner_model: object
    }
    
    class AfterCFGCallbackParams {
        x: Tensor
        sampling_step: int
        total_sampling_steps: int
    }
    
    class ImageGridLoopParams {
        imgs: list
        cols: int
        rows: int
    }
    
    class BeforeTokenCounterParams {
        prompt: str
        steps: int
        styles: list
        is_positive: bool
    }
```

Sources: [modules/script_callbacks.py:18-117]()

## Integration with the Image Generation Pipeline

The callback system is particularly important during image generation, providing multiple hooks into the denoising process. The diagram below shows how callbacks integrate with the CFG denoising process:

```mermaid
sequenceDiagram
    participant Sampler
    participant CFGDenoiser
    participant Callbacks
    participant UNet
    
    Sampler->>CFGDenoiser: forward(x, sigma, uncond, cond, ...)
    CFGDenoiser->>CFGDenoiser: Prepare input tensors
    CFGDenoiser->>Callbacks: cfg_denoiser_callback(CFGDenoiserParams)
    Note over Callbacks: Extensions can modify denoising inputs
    Callbacks-->>CFGDenoiser: Updated parameters
    CFGDenoiser->>UNet: Process through model
    UNet-->>CFGDenoiser: Model output
    CFGDenoiser->>Callbacks: cfg_denoised_callback(CFGDenoisedParams)
    Note over Callbacks: Extensions can post-process results
    Callbacks-->>CFGDenoiser: Updated parameters
    CFGDenoiser->>CFGDenoiser: Combine outputs with CFG formula
    CFGDenoiser->>Callbacks: cfg_after_cfg_callback(AfterCFGCallbackParams)
    Note over Callbacks: Final opportunity to modify output
    Callbacks-->>CFGDenoiser: Final denoised output
    CFGDenoiser-->>Sampler: Return denoised result
```

Sources: [modules/sd_samplers_cfg_denoiser.py:156-311](), [modules/script_callbacks.py:330-351]()

## Callback Execution and Ordering

Callbacks are executed through the `ordered_callbacks()` function, which sorts them based on:

1. **Topological dependencies**: Extensions can specify that their callbacks should run before or after specific other callbacks
2. **User configuration**: Users can prioritize certain callbacks using the UI settings

```mermaid
flowchart TD
    subgraph "Callback Ordering"
        Unordered[Unordered Callbacks]
        Dependencies[Process Dependencies]
        Topological[Topological Sort]
        UserPriorities[Apply User Priorities]
        Ordered[Ordered Callbacks]
        
        Unordered --> Dependencies
        Dependencies --> Topological
        Topological --> UserPriorities
        UserPriorities --> Ordered
    end
    
    subgraph "Callback Execution"
        Ordered --> LoopCallbacks
        LoopCallbacks --> |For each callback|ExecCallback
        ExecCallback --> |Try|Success
        ExecCallback --> |Catch Exception|ReportError
        ReportError --> Continue
        Success --> Continue
        Continue --> |Next callback|LoopCallbacks
    end
```

Sources: [modules/script_callbacks.py:127-208](), [modules/script_callbacks.py:253-431]()

## Registration Example

Here's how an extension would register a callback:

```python
# In your extension script
from modules import script_callbacks

def on_model_loaded_callback(sd_model):
    print(f"Model {sd_model.sd_checkpoint_info.model_name} loaded")
    # Do something with the model

# Register the callback
script_callbacks.on_model_loaded(on_model_loaded_callback)
```

When a model is loaded, the callback will be executed along with all other registered model-loaded callbacks.

Sources: [modules/script_callbacks.py:456-613]()

## Error Handling

The callback system includes error handling to ensure that a failure in one callback doesn't prevent others from executing. When an exception occurs in a callback:

1. The exception is logged with `errors.report()`
2. The system continues to execute the remaining callbacks
3. The error includes the name of the callback and the script it came from

This makes the system resilient to failures in individual extensions.

Sources: [modules/script_callbacks.py:14-15]()

## Callback Removal

Callbacks can also be removed:

- `remove_current_script_callbacks()`: Removes all callbacks from the current script
- `remove_callbacks_for_function()`: Removes all callbacks for a specific function

This is useful for cleanup when scripts are reloaded or unloaded.

Sources: [modules/script_callbacks.py:434-453]()

## Integration Examples

### Image Generation Callbacks

The CFG denoiser invokes three callbacks during the denoising process, allowing extensions to modify the inputs, outputs, and intermediate results.

```python
# Inside CFGDenoiser.forward()
denoiser_params = CFGDenoiserParams(x_in, image_cond_in, sigma_in, 
                                   state.sampling_step, state.sampling_steps, 
                                   tensor, uncond, self)
cfg_denoiser_callback(denoiser_params)
# Parameters can be modified by callbacks
x_in = denoiser_params.x
# ... processing happens ...
denoised_params = CFGDenoisedParams(x_out, state.sampling_step, 
                                   state.sampling_steps, self.inner_model)
cfg_denoised_callback(denoised_params)
# ... more processing ...
after_cfg_callback_params = AfterCFGCallbackParams(denoised, 
                                                 state.sampling_step, 
                                                 state.sampling_steps)
cfg_after_cfg_callback(after_cfg_callback_params)
denoised = after_cfg_callback_params.x
```

Sources: [modules/sd_samplers_cfg_denoiser.py:211-308]()

### Extra Noise Callback

The img2img process invokes the `extra_noise_callback` when applying extra noise:

```python
if opts.img2img_extra_noise > 0:
    p.extra_generation_params["Extra noise"] = opts.img2img_extra_noise
    extra_noise_params = ExtraNoiseParams(noise, x, xi)
    extra_noise_callback(extra_noise_params)
    noise = extra_noise_params.noise
    xi += noise * opts.img2img_extra_noise * sqrt_alpha_cumprod
```

Sources: [modules/sd_samplers_timesteps.py:110-115]()

## Conclusion

The Callback System is a powerful mechanism for extending the functionality of the Stable Diffusion Web UI. It provides numerous integration points that allow extensions to modify the behavior of the application without modifying the core code. By understanding the available callbacks and their parameters, extension developers can create powerful additions to the Web UI.

---

# Page: Extension Management

# Extension Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [extensions-builtin/extra-options-section/scripts/extra_options_section.py](extensions-builtin/extra-options-section/scripts/extra_options_section.py)
- [modules/config_states.py](modules/config_states.py)
- [modules/extensions.py](modules/extensions.py)
- [modules/scripts.py](modules/scripts.py)
- [modules/shared_options.py](modules/shared_options.py)
- [modules/ui_common.py](modules/ui_common.py)
- [modules/ui_extensions.py](modules/ui_extensions.py)
- [modules/ui_settings.py](modules/ui_settings.py)

</details>



This page documents how to manage extensions in Stable Diffusion Web UI, covering installation, configuration, updates, and troubleshooting. For information about creating custom extensions or the extension API, see [Script Architecture](#6.1) and [Callback System](#6.2).

## Extension System Overview

The extension system allows users to add new functionality to the Web UI without modifying its core code. Extensions can add new tabs, features, integrations with other services, or modify existing components. They're typically distributed as Git repositories that are installed into the extensions directory.

```mermaid
flowchart TB
    User -->|Manages| ExtensionUI[Extension Management UI]
    ExtensionUI -->|Installs/Updates| GitRepo[Git Repositories]
    ExtensionUI -->|Configures| Extensions[Extension Components]
    
    subgraph "Extensions Management System"
        Extensions -->|Register| Scripts[Script Classes]
        Extensions -->|Add| UIComponents[UI Components]
        Extensions -->|Provide| Models[Models & Networks]
        
        Scripts -->|Hook into| Pipeline[Image Generation Pipeline]
        UIComponents -->|Enhance| WebUI[Web Interface]
        Models -->|Extend| SDModels[SD Model Processing]
    end
    
    ExtensionUI -->|Saves/Restores| ConfigStates[Config States]
```

Sources: 
- [modules/extensions.py:1-300]()
- [modules/ui_extensions.py:1-20]()
- [modules/scripts.py:1-50]()

## Extension Management UI

The Extension Management interface is accessible from the top menu of the web UI, in the "Extensions" tab. It provides three main sections:

1. **Installed** - View and manage currently installed extensions
2. **Available** - Browse and install extensions from the online index
3. **Config Backups** - Save and restore configuration states

```mermaid
classDiagram
    class ExtensionManagementUI {
        +installed_tab
        +available_tab
        +config_backups_tab
    }
    
    class InstalledTab {
        +extension_table()
        +check_updates()
        +apply_and_restart()
    }
    
    class AvailableTab {
        +refresh_available_extensions()
        +install_extension_from_index()
        +search_extensions()
    }
    
    class ConfigBackupsTab {
        +save_config_state()
        +restore_config_state()
    }
    
    ExtensionManagementUI --> InstalledTab
    ExtensionManagementUI --> AvailableTab
    ExtensionManagementUI --> ConfigBackupsTab
```

Sources:
- [modules/ui_extensions.py:544-724]()

### Installed Extensions Tab

The Installed tab displays a table of all installed extensions with the following information:

- Extension name
- Repository URL
- Branch
- Version (commit hash)
- Update date
- Status (up-to-date, update available, etc.)

This tab provides several actions:

- **Enable/disable** extensions using checkboxes
- **Check for updates** to see if newer versions are available
- **Apply and restart** to apply changes (after enabling/disabling or updating)
- **Disable all extensions** option to quickly disable all non-built-in extensions

The "Apply and restart" button will:
1. Update selected extensions to their latest versions
2. Update the list of disabled extensions in the configuration
3. Restart the Web UI to apply changes

Sources:
- [modules/ui_extensions.py:553-596]()
- [modules/ui_extensions.py:137-191]()

### Available Extensions Tab

The Available tab displays extensions available for installation from the online extension index. By default, it uses the official extension index at https://raw.githubusercontent.com/AUTOMATIC1111/stable-diffusion-webui-extensions/master/index.json.

Features include:
- Search extensions by name or description
- Filter by tags
- Sort by different criteria (newest, oldest, alphabetical, stars)
- Install extensions directly

When installing an extension, the system:
1. Clones the repository to a temporary directory
2. Checks for and updates any submodules
3. Moves the extension to the extensions directory
4. Runs any installation scripts if present

Sources:
- [modules/ui_extensions.py:598-652]()
- [modules/ui_extensions.py:338-422]()
- [modules/ui_extensions.py:452-535]()

### Config Backups Tab

This tab allows saving and restoring the entire configuration state, including:
- Which extensions are installed
- Which git commit each extension is using
- Extension enable/disable status

This functionality is useful for:
- Creating a known-good backup before experimenting with new extensions
- Sharing a working configuration with others
- Rolling back to a previous state if updates cause problems

Config states are saved as JSON files in the `config_states` directory with timestamps.

Sources:
- [modules/ui_extensions.py:653-723]()
- [modules/config_states.py:1-199]()

## Extension Architecture

Extensions in the Stable Diffusion Web UI follow a structured architecture that allows them to integrate with the core system.

```mermaid
flowchart TD
    subgraph "Extension System"
        ExtClass[Extension class]
        ExtMetaClass[ExtensionMetadata class]
        ExtDir[extensions_dir]
        ExtBuiltinDir[extensions_builtin_dir]
        Scripts[Script classes]
        
        ExtDir --> |contains| ExtRepos[Extension repositories]
        ExtBuiltinDir --> |contains| BuiltinExts[Built-in extensions]
        ExtRepos --> |loaded by| ListExt[list_extensions]
        BuiltinExts --> |loaded by| ListExt
        
        ListExt --> |creates| ExtInstances[Extension instances]
        ExtInstances --> |have| ExtMetaClass
        ExtInstances --> |provides| Scripts
        
        Scripts --> |registered via| ScriptRunner[ScriptRunner]
    end
    
    ExtInstances --> |managed by| UI[Extension Management UI]
```

Sources:
- [modules/extensions.py:104-227]()
- [modules/extensions.py:228-299]()
- [modules/scripts.py:52-350]()

### Extension Class

Each extension is represented by an `Extension` object with the following key properties:

| Property | Description |
|----------|-------------|
| `name` | Extension's directory name |
| `path` | Full path to the extension directory |
| `enabled` | Whether the extension is currently enabled |
| `is_builtin` | Whether it's a built-in extension |
| `remote` | Git repository URL |
| `branch` | Git branch name |
| `commit_hash` | Current commit hash |
| `metadata` | ExtensionMetadata object with additional info |

Extensions can be disabled individually or in bulk through the UI or by command-line arguments.

Sources:
- [modules/extensions.py:105-126]()
- [modules/shared_options.py:168-169]()

### Extension Loading Process

When the Web UI starts up, it:

1. Reads the list of disabled extensions from the configuration
2. Scans both built-in extensions directory and user extensions directory
3. Creates `Extension` instances for each extension directory
4. Reads metadata for each extension (from `metadata.ini` if present)
5. Checks if extensions have their requirements satisfied
6. Makes enabled extensions available for use

```mermaid
sequenceDiagram
    participant WebUI as Web UI Startup
    participant ExtLoader as Extensions Loader
    participant ExtDirectories as Extension Directories
    participant GitInfo as Git Info
    
    WebUI->>ExtLoader: Call list_extensions()
    activate ExtLoader
    ExtLoader->>ExtDirectories: Scan built-in and user directories
    ExtDirectories-->>ExtLoader: Extension directories list
    
    loop For each extension directory
        ExtLoader->>ExtLoader: Create ExtensionMetadata
        ExtLoader->>ExtLoader: Create Extension object
        ExtLoader->>ExtLoader: Add to extensions list
    end
    
    loop For each extension
        ExtLoader->>ExtLoader: Check requirements
    end
    
    ExtLoader-->>WebUI: Return active extensions
    deactivate ExtLoader
    
    loop For each active extension
        WebUI->>GitInfo: read_info_from_repo()
    end
```

Sources:
- [modules/extensions.py:228-286]()
- [modules/ui_extensions.py:538-542]()

## Installing and Updating Extensions

### Installing Extensions

Extensions can be installed in several ways:

1. **Through the Available tab**:
   - Browse the extension index
   - Click "Install" on the desired extension

2. **From a URL**:
   - Use the "Install from URL" option on the Available tab
   - Paste a Git repository URL

3. **Manually**:
   - Clone or download the extension repository
   - Place it in the `extensions` directory

The system will automatically create the extension directory if needed and handle all Git operations during installation.

Sources:
- [modules/ui_extensions.py:331-396]()

### Updating Extensions

To update extensions:

1. Go to the Installed tab
2. Click "Check for updates" to see which extensions have updates available
3. Select the extensions you want to update
4. Click "Apply and restart"

Under the hood, the update process:
1. Fetches the latest changes from the remote repository
2. Performs a hard reset to the latest commit on the current branch
3. Updates any submodules

Sources:
- [modules/ui_extensions.py:100-122]()
- [modules/extensions.py:192-216]()

### Enabling and Disabling Extensions

Extensions can be enabled or disabled in several ways:

1. **Individual extensions**:
   - Use the checkboxes in the Installed tab
   - Click "Apply and restart" to apply changes

2. **All extensions**:
   - Use the "Disable all extensions" dropdown to select:
     - "none" - No extensions are disabled
     - "extra" - Only non-built-in extensions are disabled
     - "all" - All extensions are disabled
   - Click "Apply and restart"

3. **Command-line options**:
   - `--disable-all-extensions` - Disable all extensions
   - `--disable-extra-extensions` - Disable non-built-in extensions

Sources:
- [modules/ui_extensions.py:26-56]()
- [modules/extensions.py:21-27]()
- [modules/shared_options.py:168-171]()

## Configuration States

Configuration states provide a way to save and restore the entire state of the Web UI and its extensions, including:

- Web UI repository information (URL, branch, commit)
- List of installed extensions
- Each extension's repository information (URL, branch, commit)
- Each extension's enabled/disabled status

### Saving Configuration States

To save the current configuration state:

1. Go to the "Config Backups" tab
2. Enter a name for the backup
3. Click "Save current config"

The system will create a JSON file in the `config_states` directory with all the necessary information.

### Restoring Configuration States

To restore a previously saved configuration state:

1. Go to the "Config Backups" tab
2. Select the desired state from the dropdown
3. Choose what to restore:
   - Extensions only
   - Web UI only
   - Both
4. Click "Restore selected config"

The restoration process:
1. For the Web UI (if selected):
   - Fetches all remote references
   - Resets to the saved commit hash

2. For extensions (if selected):
   - Updates the list of disabled extensions
   - For each extension, fetches and resets to the saved commit hash

Sources:
- [modules/ui_extensions.py:59-97]()
- [modules/config_states.py:78-199]()

## Extension Requirements and Dependencies

Extensions can specify requirements and loading order through a `metadata.ini` file in their root directory. This file can define:

- Required extensions
- Loading order (before/after specific extensions)
- Callback order for script functions

Example metadata.ini:
```ini
[Extension]
Name = MyExtension
Requires = OtherExtension

[callbacks/script_my_function]
Before = SomeOtherExtension
After = YetAnotherExtension
```

The system checks these requirements during startup and reports errors if required extensions are missing or disabled.

Sources:
- [modules/extensions.py:37-102]()
- [modules/extensions.py:271-285]()
- [modules/scripts.py:393-466]()

## Troubleshooting

### Common Issues

1. **Extension update fails**:
   - Check if you have local changes in the extension directory
   - Try uninstalling and reinstalling the extension

2. **Extension conflicts**:
   - Use the Config Backups to restore to a previous working state
   - Try disabling extensions one by one to identify conflicts

3. **Extensions don't appear**:
   - Check if the extensions directory is correct
   - Verify that you haven't used `--disable-all-extensions` command-line option

### Using Configuration Backups for Recovery

Configuration backups are especially useful for recovering from problematic updates:

1. Before updating extensions, create a configuration backup
2. If issues arise after updates, restore from the backup
3. Selectively update extensions to identify which one causes problems

Sources:
- [modules/ui_extensions.py:59-97]()
- [modules/config_states.py:115-199]()

---

# Page: Training and Fine-tuning

# Training and Fine-tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [modules/deepbooru.py](modules/deepbooru.py)
- [modules/hypernetworks/hypernetwork.py](modules/hypernetworks/hypernetwork.py)
- [modules/hypernetworks/ui.py](modules/hypernetworks/ui.py)
- [modules/textual_inversion/autocrop.py](modules/textual_inversion/autocrop.py)
- [modules/textual_inversion/dataset.py](modules/textual_inversion/dataset.py)
- [modules/textual_inversion/learn_schedule.py](modules/textual_inversion/learn_schedule.py)
- [modules/textual_inversion/textual_inversion.py](modules/textual_inversion/textual_inversion.py)
- [modules/textual_inversion/ui.py](modules/textual_inversion/ui.py)

</details>



This page documents the training and fine-tuning capabilities of the Stable Diffusion Web UI. It covers the implementation of Textual Inversion (embeddings) and Hypernetworks training, including dataset preparation, training workflows, and integration with the model. For information about using LoRA models, see [Extra Networks Panel](#3.3).

## Overview of Training Capabilities

Stable Diffusion Web UI supports two primary methods of fine-tuning:

1. **Textual Inversion (Embeddings)**: Teaches the model new concepts by training special token embeddings. This is generally used for specific subjects, styles, or concepts.

2. **Hypernetworks**: Trains small auxiliary networks that modify the weights of the base model during inference. Hypernetworks can capture more complex styles and attributes than textual inversion.

Both methods allow customizing the base model without changing its weights, making them efficient ways to extend model capabilities with minimal storage requirements.

```mermaid
flowchart TD
    subgraph "Training Methods"
        TextualInversion["Textual Inversion (Embeddings)"]
        Hypernetworks["Hypernetworks"]
    end

    subgraph "Training Components"
        Dataset["Dataset Management"]
        LearnScheduler["Learning Rate Scheduler"]
        Optimizer["Optimizer Configuration"]
        Sampling["Latent Sampling"]
        Preview["Preview Generation"]
    end

    subgraph "Integration"
        EmbeddingDB["Embedding Database"]
        HypernetworkLoader["Hypernetwork Loader"]
        SDModelHijack["SD Model Hijack"]
    end

    TextualInversion --> Dataset
    Hypernetworks --> Dataset
    
    TextualInversion --> LearnScheduler
    Hypernetworks --> LearnScheduler
    
    TextualInversion --> Preview
    Hypernetworks --> Preview
    
    TextualInversion --> EmbeddingDB
    Hypernetworks --> HypernetworkLoader
    
    EmbeddingDB --> SDModelHijack
    HypernetworkLoader --> SDModelHijack
```

Sources:
- [modules/textual_inversion/textual_inversion.py:400-688]()
- [modules/hypernetworks/hypernetwork.py:472-732]()

## Training Workflow

Both training methods share a similar workflow, with differences in network architecture and integration.

```mermaid
sequenceDiagram
    participant User
    participant UI as Training UI
    participant Dataset as Dataset Preparation
    participant Trainer as Training Loop
    participant Model as SD Model
    
    User->>UI: Configure training parameters
    UI->>Dataset: Initialize dataset
    Dataset->>Dataset: Load and process images
    Dataset->>Dataset: Create text conditioning
    
    UI->>Trainer: Start training
    
    loop For each step
        Trainer->>Dataset: Get batch
        Dataset->>Trainer: Return images & conditioning
        Trainer->>Model: Forward pass
        Model->>Trainer: Return loss
        Trainer->>Trainer: Backward pass & update weights
        
        alt Save checkpoint
            Trainer->>Trainer: Save model
        end
        
        alt Generate preview
            Trainer->>Model: Generate preview image
        end
    end
    
    Trainer->>UI: Return final model
    UI->>User: Display results
```

Sources:
- [modules/textual_inversion/textual_inversion.py:400-688]()
- [modules/hypernetworks/hypernetwork.py:472-732]()

## Dataset Preparation

Both training methods use the same dataset preparation pipeline. The system loads images from a directory, processes them to the correct size, and pairs them with text prompts based on templates.

### Dataset Structure and Loading

The `PersonalizedBase` class handles loading and preprocessing of the training data:

```mermaid
flowchart TD
    DataDir["Data Directory"] --> LoadImages["Load Images"]
    LoadImages --> ProcessImages["Process Images"]
    ProcessImages --> CreateLatents["Create Latents"]
    
    TemplateFile["Template File"] --> LoadTemplate["Load Template"]
    LoadTemplate --> CreateText["Create Text Conditioning"]
    
    FilenameText["Filename or Text File"] --> CreateText
    
    CreateLatents --> DatasetEntry["Dataset Entry"]
    CreateText --> DatasetEntry
    
    DatasetEntry --> TrainingBatch["Training Batch"]
```

Key features of the dataset preparation:

- **Image Loading**: Supports various image formats and optional alpha channel support for weighted training
- **Text Conditioning**: Can be loaded from separate text files or extracted from filenames
- **Template System**: Uses templates with placeholders for flexible prompt generation
- **Tag Features**: Supports tag shuffling and dropout for data augmentation
- **Latent Sampling**: Multiple methods to handle latent space encoding

Sources:
- [modules/textual_inversion/dataset.py:32-145]()
- [modules/textual_inversion/textual_inversion.py:465-466]()
- [modules/hypernetworks/hypernetwork.py:529-530]()

### Prompt Templates

The system uses text templates to generate prompts for training. Templates use special placeholders:

- `[name]`: Replaced with the token/concept being trained
- `[filewords]`: Replaced with words from the filename or accompanying text file

For example, a template might be: `a photo of [name], [filewords]`

Sources:
- [modules/textual_inversion/dataset.py:152-161]()

## Textual Inversion (Embeddings)

Textual Inversion teaches the model new concepts by training embeddings for new tokens. These embeddings are small vectors that become part of the model's vocabulary.

### Embedding Structure

```mermaid
classDiagram
    class Embedding {
        vec: torch.Tensor
        name: string
        step: int
        shape: int
        vectors: int
        cached_checksum: string
        sd_checkpoint: string
        sd_checkpoint_name: string
        optimizer_state_dict: dict
        filename: string
        hash: string
        shorthash: string
        save(filename)
        checksum()
    }
    
    class EmbeddingDatabase {
        ids_lookup: dict
        word_embeddings: dict
        skipped_embeddings: dict
        expected_shape: int
        embedding_dirs: dict
        load_textual_inversion_embeddings()
        register_embedding()
        find_embedding_at_position()
        load_from_file()
    }
    
    Embedding --> EmbeddingDatabase
```

Sources:
- [modules/textual_inversion/textual_inversion.py:39-52]()
- [modules/textual_inversion/textual_inversion.py:111-145]()

### Training Process

The `train_embedding` function manages the entire training process:

1. **Initialization**: Loads embedding, prepares directories for logs and outputs
2. **Dataset Setup**: Creates a `PersonalizedBase` dataset with the specified parameters
3. **Optimizer Configuration**: Sets up AdamW optimizer with learning rate scheduler
4. **Training Loop**: Performs gradient steps, updates weights, and logs progress
5. **Checkpointing**: Periodically saves the embedding and generates preview images
6. **Integration**: Automatically registers the embedding with the embedding database

Key parameters include learning rate, batch size, gradient accumulation steps, and training duration.

Sources:
- [modules/textual_inversion/textual_inversion.py:400-688]()
- [modules/textual_inversion/ui.py:17-37]()

## Hypernetworks

Hypernetworks are small auxiliary networks that modify attention layers in the base model. They can capture more complex styles and attributes than textual inversion embeddings.

### Hypernetwork Architecture

```mermaid
classDiagram
    class HypernetworkModule {
        linear: Sequential
        multiplier: float
        forward(x)
        trainables()
    }
    
    class Hypernetwork {
        name: string
        layers: dict
        step: int
        sd_checkpoint: string
        sd_checkpoint_name: string
        layer_structure: list
        activation_func: string
        weight_init: string
        add_layer_norm: bool
        use_dropout: bool
        dropout_structure: list
        optimizer_name: string
        optimizer_state_dict: dict
        weights()
        train()
        eval()
        save(filename)
        load(filename)
    }
    
    HypernetworkModule "2" --* Hypernetwork : per dimension
```

The hypernetwork consists of small MLP networks that process key and value tensors in the attention mechanism. The architecture is configurable with options for:

- **Layer structure**: Controls the width of hidden layers (e.g., [1, 2, 1])
- **Activation functions**: Various activation functions like ReLU, LeakyReLU, etc.
- **Normalization**: Optional layer normalization
- **Dropout**: Optional dropout with configurable structure

Sources:
- [modules/hypernetworks/hypernetwork.py:25-125]()
- [modules/hypernetworks/hypernetwork.py:144-168]()

### Training Process

The `train_hypernetwork` function manages the hypernetwork training process:

1. **Initialization**: Loads or creates a hypernetwork, prepares logging directories
2. **Dataset Setup**: Creates a dataset with the same infrastructure as textual inversion
3. **Optimizer Configuration**: Configurable optimizer (defaults to AdamW)
4. **Training Loop**: Similar to textual inversion but updating hypernetwork weights
5. **Integration**: Dynamically modifies attention layers during inference

The hypernetwork integrates with the model through the `apply_hypernetworks` function which is called during the model's attention mechanism.

Sources:
- [modules/hypernetworks/hypernetwork.py:472-732]()
- [modules/hypernetworks/hypernetwork.py:382-407]()
- [modules/hypernetworks/ui.py:11-37]()

## Learning Rate Scheduling

Both training methods use a learning rate scheduler that supports complex schedules:

```mermaid
flowchart LR
    Initialize["Initialize Schedule"] --> ParseSchedule["Parse Schedule String"]
    ParseSchedule --> ScheduleIterator["Create Schedule Iterator"]
    ScheduleIterator --> Training["Apply to Training Loop"]
    
    Training --> CheckStep["Check Step Number"]
    CheckStep -->|Step reached| UpdateRate["Update Learning Rate"]
    CheckStep -->|Continue| Training
```

The scheduler supports advanced configurations like:
- Comma-separated list of rate:step pairs
- Gradual rate changes at specific steps
- Rate boundaries for different training phases

Example: `0.001:100, 0.0001:1000, 1e-5:10000` sets rates of:
- 0.001 until step 100
- 0.0001 from step 100 to 1000
- 1e-5 from step 1000 to 10000

Sources:
- [modules/textual_inversion/learn_schedule.py:4-81]()
- [modules/textual_inversion/textual_inversion.py:446]()
- [modules/hypernetworks/hypernetwork.py:515]()

## Advanced Features

### Latent Space Sampling Methods

The system supports different approaches to handling latent space during training:

1. **Once**: Encodes images to latent space once at the start
2. **Deterministic**: Uses fixed latent vectors without randomness
3. **Random**: Samples new latent vectors on each epoch

Sources:
- [modules/textual_inversion/dataset.py:97-105]()
- [modules/textual_inversion/dataset.py:170-171]()

### Weight Maps from Alpha Channels

Alpha channels in training images can be used as weight maps, giving more importance to certain parts of the image during training. This is particularly useful for focusing on specific subjects.

Sources:
- [modules/textual_inversion/dataset.py:66-117]()

### Gradient Accumulation

Both training methods support gradient accumulation, allowing effective training with larger batches on limited memory.

Sources:
- [modules/textual_inversion/textual_inversion.py:557-568]()
- [modules/hypernetworks/hypernetwork.py:634-646]()

### Automatic Image Tagging with DeepBooru

The DeepBooru module can be used to automatically generate tags for training images:

```mermaid
flowchart LR
    Image["Training Image"] --> DeepDanbooru["DeepDanbooru Model"]
    DeepDanbooru --> Tags["Generated Tags"]
    Tags --> Templates["Prompt Templates"]
    Templates --> Training["Training Process"]
```

Sources:
- [modules/deepbooru.py:12-95]()

## Tensorboard Integration

Both training methods include Tensorboard integration for tracking metrics:

- Loss values over time
- Learning rates
- Preview images
- Training progress

This provides a visual way to monitor training and identify potential issues.

Sources:
- [modules/textual_inversion/textual_inversion.py:350-374]()
- [modules/hypernetworks/hypernetwork.py:668-673]()

## Best Practices

### Dataset Preparation

- **Image Selection**: 10-20 high-quality images work better than many low-quality ones
- **Image Variety**: Include different angles, lighting conditions, and contexts
- **Text Description**: Provide accurate and consistent descriptions
- **Image Size**: Matching the training resolution to your intended generation resolution improves results

### Training Parameters

- **Learning Rate**: Start with 0.005 for textual inversion, 0.0001 for hypernetworks
- **Steps**: 3000-5000 steps for textual inversion, 10000+ for hypernetworks
- **Batch Size & Gradient Steps**: Increase the effective batch size (batch_size × gradient_steps) for better stability
- **Previews**: Generate previews every 500 steps to track progress
- **Checkpoints**: Save checkpoints regularly to avoid losing progress

### Hardware Considerations

- Training requires more VRAM than inference
- The `--lowvram` option is not compatible with training
- For memory-constrained systems, use smaller batch sizes with gradient accumulation

Sources:
- [modules/textual_inversion/ui.py:19]()
- [modules/hypernetworks/ui.py:20]()

---

# Page: Textual Inversion (Embeddings)

# Textual Inversion (Embeddings)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [modules/deepbooru.py](modules/deepbooru.py)
- [modules/hypernetworks/hypernetwork.py](modules/hypernetworks/hypernetwork.py)
- [modules/hypernetworks/ui.py](modules/hypernetworks/ui.py)
- [modules/textual_inversion/autocrop.py](modules/textual_inversion/autocrop.py)
- [modules/textual_inversion/dataset.py](modules/textual_inversion/dataset.py)
- [modules/textual_inversion/learn_schedule.py](modules/textual_inversion/learn_schedule.py)
- [modules/textual_inversion/textual_inversion.py](modules/textual_inversion/textual_inversion.py)
- [modules/textual_inversion/ui.py](modules/textual_inversion/ui.py)

</details>



Textual Inversion is a technique that allows users to teach new concepts to Stable Diffusion using only a few example images. This creates a personalized text embedding that can be used in prompts to generate new images. This page covers how embeddings are created, trained, saved, loaded, and used in the Stable Diffusion Web UI.

For related techniques like Hypernetworks, see [Hypernetworks](#7.2).

## Overview

Textual Inversion works by creating a new embedding vector that represents a concept and then optimizing this vector to encode the visual information from a set of training images. Once trained, the embedding can be referenced in prompts using a special token (typically surrounded by asterisks, like `*concept*`).

```mermaid
flowchart TD
    subgraph "Textual Inversion Process"
        direction TB
        User[User] -->|Provides images| Dataset[Training Images]
        User -->|Creates embedding| NewEmb[New Embedding]
        
        Dataset --> Training[Training Process]
        NewEmb --> Training
        
        Training -->|Optimizes| TrainedEmb[Trained Embedding]
        
        TrainedEmb -->|Saved as| PT[".pt/.bin file"]
        TrainedEmb -->|Used in| Prompt[Text Prompts]
        
        Prompt --> Generation[Image Generation]
        
        Generation -->|Creates| Output[Output Images]
    end
    
    class Training,TrainedEmb,PT emphasis
```

Sources: [modules/textual_inversion/textual_inversion.py:400-688]()

## Embedding Representation

In the codebase, embeddings are represented by the `Embedding` class. Each embedding contains a tensor vector that gets optimized during training to represent the target concept.

```mermaid
classDiagram
    class Embedding {
        +vec: Tensor
        +name: String
        +step: Integer
        +shape: Integer
        +vectors: Integer
        +cached_checksum: String
        +sd_checkpoint: String
        +sd_checkpoint_name: String
        +optimizer_state_dict: Dict
        +filename: String
        +hash: String
        +shorthash: String
        +save(filename)
        +checksum()
        +set_hash(v)
    }
    
    class EmbeddingDatabase {
        +ids_lookup: Dict
        +word_embeddings: Dict
        +skipped_embeddings: Dict
        +expected_shape: Integer
        +embedding_dirs: Dict
        +register_embedding()
        +load_from_file()
        +load_textual_inversion_embeddings()
        +find_embedding_at_position()
    }
    
    EmbeddingDatabase --o "*" Embedding : contains
```

Sources: [modules/textual_inversion/textual_inversion.py:39-88](), [modules/textual_inversion/textual_inversion.py:111-256]()

### Key Properties of Embeddings

| Property | Description |
|----------|-------------|
| `vec` | The tensor vector that stores the learned representation |
| `name` | The token name used to reference the embedding in prompts |
| `step` | The training step/iteration when last saved |
| `shape` | The shape/dimension of the embedding vector |
| `vectors` | Number of vectors per token |
| `sd_checkpoint` | The stable diffusion checkpoint used during training |
| `filename` | Path to the saved embedding file |

Sources: [modules/textual_inversion/textual_inversion.py:39-53]()

## Embedding Storage Formats

Embeddings can be saved in several formats:

1. `.pt` or `.bin` - PyTorch binary format
2. `.safetensors` - A safer alternative format that prevents arbitrary code execution
3. Image formats with embedding data - `.png`, `.webp`, `.jxl`, `.avif` (with metadata)

When saved to a file, the embedding contains:

```
{
  "string_to_token": {"*": 265},
  "string_to_param": {"*": tensor_data},
  "name": "embedding_name",
  "step": 2000,
  "sd_checkpoint": "abcd1234",
  "sd_checkpoint_name": "model_name"
}
```

Sources: [modules/textual_inversion/textual_inversion.py:54-71](), [modules/textual_inversion/textual_inversion.py:161-180]()

## The Embedding Database

The Web UI maintains an `EmbeddingDatabase` that indexes and manages all available embeddings. This system:

1. Scans embedding directories for embedding files
2. Loads and registers compatible embeddings
3. Indexes embeddings for efficient lookup during text encoding
4. Skips embeddings that don't match the current model's expected dimensions

```mermaid
flowchart TB
    subgraph "Embedding Database System"
        EmbDirs[Embedding Directories] -->|Scan| RawFiles[Embedding Files]
        RawFiles -->|Load| Embeddings[Embeddings]
        
        Embeddings -->|Register| WordEmbeddings[word_embeddings dict]
        Embeddings -->|Index| IDLookup[ids_lookup dict]
        
        IDLookup -->|Used during| Tokenization[Prompt Tokenization]
        
        IncompatEmbeddings[Incompatible Embeddings] -->|Stored in| SkippedEmbeddings[skipped_embeddings dict]
    end
```

Sources: [modules/textual_inversion/textual_inversion.py:111-256]()

## Creating a New Embedding

To create a new embedding, the system:

1. Initializes a zero vector or a vector based on initial text
2. Specifies the number of vectors per token (typically 1)
3. Saves the initial embedding to a file

```python
# Conceptual pseudocode based on create_embedding function
def create_embedding(name, num_vectors_per_token, init_text='*'):
    # Encode initial text to get base dimensions
    embedded = cond_model.encode_embedding_init_text(init_text, num_vectors_per_token)
    
    # Create zero vector with matching dimensions
    vec = torch.zeros((num_vectors_per_token, embedded.shape[1]))
    
    # Optionally initialize with values from the initial text
    if init_text:
        for i in range(num_vectors_per_token):
            vec[i] = embedded[i * int(embedded.shape[0]) // num_vectors_per_token]
    
    # Create and save the embedding
    embedding = Embedding(vec, name)
    embedding.step = 0
    embedding.save(filename)
```

Sources: [modules/textual_inversion/textual_inversion.py:259-284]()

## Training Process

The training process for a textual inversion embedding involves:

1. Setting up a dataset from user-provided images
2. Configuring a learning rate scheduler
3. Setting up an optimizer (typically AdamW)
4. For each training step:
   - Process a batch of images
   - Compute loss by comparing the model's output with the target
   - Update the embedding vector using backpropagation
   - Periodically save the embedding and generate preview images

```mermaid
sequenceDiagram
    participant User
    participant UI as WebUI
    participant Train as TrainEmbedding
    participant DS as Dataset
    participant Optimizer
    participant SDModel as SD Model
    
    User->>UI: Create embedding
    UI->>Train: train_embedding()
    Train->>DS: Load training images
    Train->>Optimizer: Initialize AdamW
    
    loop For each training step
        Train->>DS: Get batch
        DS->>Train: Return latents & conditioning
        Train->>SDModel: Forward pass
        SDModel->>Train: Return loss
        Train->>Optimizer: Backward pass & update
        
        alt Every save_embedding_every steps
            Train->>UI: Save embedding checkpoint
        end
        
        alt Every create_image_every steps
            Train->>UI: Generate preview image
        end
    end
    
    Train->>UI: Save final embedding
    UI->>User: Display results
```

Sources: [modules/textual_inversion/textual_inversion.py:400-688]()

### Training Parameters

Key training parameters include:

| Parameter | Description |
|-----------|-------------|
| `learn_rate` | Learning rate or schedule (e.g., "0.005:1000, 0.001:1500, 0.0005") |
| `batch_size` | Number of images processed in each batch |
| `gradient_step` | Number of steps for gradient accumulation |
| `steps` | Total number of training steps |
| `data_root` | Directory containing training images |
| `template_file` | Prompt template file used during training |
| `save_embedding_every` | Save checkpoint every N steps |
| `create_image_every` | Generate preview image every N steps |

Sources: [modules/textual_inversion/textual_inversion.py:400-400](), [modules/textual_inversion/textual_inversion.py:376-398]()

## Dataset System

The dataset system for textual inversion handles the loading and processing of training images:

```mermaid
classDiagram
    class DatasetEntry {
        +filename: String
        +filename_text: String
        +weight: Tensor
        +latent_dist: Distribution
        +latent_sample: Tensor
        +cond: Tensor
        +cond_text: String
        +pixel_values: Tensor
    }
    
    class PersonalizedBase {
        +placeholder_token: String
        +dataset: List~DatasetEntry~
        +lines: List~String~
        +image_paths: List~String~
        +shuffle_tags: Boolean
        +tag_drop_out: Float
        +create_text(filename_text)
        +__getitem__(i)
    }
    
    class PersonalizedDataLoader {
        +collate_fn
    }
    
    PersonalizedBase --o "*" DatasetEntry : contains
    PersonalizedDataLoader --> PersonalizedBase : uses
```

Sources: [modules/textual_inversion/dataset.py:20-165](), [modules/textual_inversion/dataset.py:209-245]()

The dataset system:

1. Loads images from the specified directory
2. Extracts captions from text files or filenames
3. Converts images to latent representations
4. Creates conditioning tensors from captions
5. Supports tag shuffling and dropout for better generalization
6. Can assign weights to image regions using alpha channels

Sources: [modules/textual_inversion/dataset.py:32-141]()

### Prompt Templates

Prompt templates are used during training to provide context around the placeholder token. They typically look like:

```
a photo of [name], [filewords]
```

Where:
- `[name]` is replaced with the placeholder token (e.g., `*concept*`)
- `[filewords]` is replaced with tags extracted from the image filename or associated text file

Sources: [modules/textual_inversion/dataset.py:152-161]()

## Learning Rate Scheduling

The system supports complex learning rate scheduling using a format like:

```
0.005:1000, 0.001:1500, 0.0005:2000
```

This indicates:
- Use learning rate of 0.005 until step 1000
- Then use 0.001 until step 1500
- Then use 0.0005 until step 2000

The `LearnRateScheduler` class manages this scheduling:

```mermaid
classDiagram
    class LearnScheduleIterator {
        +rates: List~Tuple~
        +it: Integer
        +maxit: Integer
        +__iter__()
        +__next__()
    }
    
    class LearnRateScheduler {
        +schedules: LearnScheduleIterator
        +learn_rate: Float
        +end_step: Integer
        +finished: Boolean
        +step(step_number)
        +apply(optimizer, step_number)
    }
    
    LearnRateScheduler --> LearnScheduleIterator : uses
```

Sources: [modules/textual_inversion/learn_schedule.py:4-81]()

## Using Trained Embeddings

Once trained, embeddings can be used in prompts:

```
A photo of *my-concept* in a garden
```

When processing this prompt, the system:

1. Tokenizes the text prompt
2. Identifies the custom token (`*my-concept*`)
3. Replaces the token's embedding with the trained embedding vector
4. Uses the modified embedding in the conditioning for image generation

This happens through the `find_embedding_at_position` method in the `EmbeddingDatabase` class, which identifies custom tokens during prompt processing.

Sources: [modules/textual_inversion/textual_inversion.py:245-256]()

## Technical Implementation Details

### Embedding Creation

The `create_embedding` function initializes a new embedding:

```python
# Function signature
def create_embedding(name, num_vectors_per_token, overwrite_old, init_text='*')
```

Key steps:
1. Encodes the initialization text to get the proper dimensions
2. Creates a zero tensor with matching dimensions
3. Initializes the tensor with values from the initialization text (if provided)
4. Creates and saves an `Embedding` object

Sources: [modules/textual_inversion/textual_inversion.py:259-284]()

### Embedding Loading

The system can load embeddings from various formats:

1. PyTorch binary formats (`.pt`, `.bin`)
2. SafeTensors format (`.safetensors`)
3. Image formats with embedded data (`.png`, `.webp`, `.jxl`, `.avif`)

For image formats, the embedding data is stored in metadata or in the image itself.

Sources: [modules/textual_inversion/textual_inversion.py:161-180]()

### Training Implementation

The `train_embedding` function handles the training process:

```python
# Simplified function signature
def train_embedding(id_task, embedding_name, learn_rate, batch_size, gradient_step, 
                   data_root, log_directory, training_width, training_height, 
                   steps, create_image_every, save_embedding_every, template_filename, ...)
```

Key components:
1. Dataset creation and loading
2. Learning rate scheduling
3. Optimizer setup (AdamW)
4. Training loop with gradient accumulation
5. Checkpoint saving
6. Preview image generation

Sources: [modules/textual_inversion/textual_inversion.py:400-688]()

### Embedding Database Management

The `EmbeddingDatabase` class manages all loaded embeddings:

```python
# Key methods
def register_embedding(self, embedding, model)
def load_from_file(self, path, filename)
def load_textual_inversion_embeddings(self, force_reload=False)
def find_embedding_at_position(self, tokens, offset)
```

This class:
1. Indexes embeddings by their token IDs for fast lookup
2. Manages the loading and reloading of embeddings
3. Tracks compatible and incompatible embeddings
4. Finds embeddings during prompt processing

Sources: [modules/textual_inversion/textual_inversion.py:111-256]()

## Integration with the Web UI

The textual inversion system integrates with the Web UI through:

1. UI components for creating and training embeddings
2. The embedding database which provides prompt processing functionality
3. The model hijack system that intercepts the normal text encoding process

```mermaid
flowchart TD
    subgraph "Web UI Integration"
        UI[Web UI]
        API[API]
        SDModels[SD Model Management]
        
        UI --> TI_UI[Textual Inversion UI]
        TI_UI --> Create[Create Embedding]
        TI_UI --> Train[Train Embedding]
        
        Create --> EmbDB[Embedding Database]
        Train --> EmbDB
        
        EmbDB --> SDHijack[SD Hijack]
        SDHijack --> CLIP[CLIP Text Encoder]
        
        API --> PromptProc[Prompt Processing]
        PromptProc --> EmbDB
    end
```

Sources: [modules/textual_inversion/ui.py:1-38]()

## Comparison with Hypernetworks

While both textual inversion embeddings and hypernetworks are training techniques for personalizing Stable Diffusion, they work differently:

| Feature | Textual Inversion | Hypernetworks |
|---------|------------------|---------------|
| **What it modifies** | Word embedding vectors | Model weights through layers |
| **Size** | Small (typically < 100KB) | Larger (typically > 1MB) |
| **Training time** | Faster | Slower |
| **Flexibility** | Good for specific concepts | Better for styles/complex features |
| **Integration** | Used as tokens in prompts | Applied as model extension |

Sources: [modules/textual_inversion/textual_inversion.py](), [modules/hypernetworks/hypernetwork.py]()

## Best Practices for Training Embeddings

1. **Dataset preparation**:
   - Use 5-10 high quality, consistent images
   - Remove backgrounds for subject-focused concepts
   - Use descriptive filenames (e.g., `concept_person_smiling.jpg`)

2. **Training settings**:
   - Start with a learning rate around 0.005
   - Use decreasing schedules (e.g., `0.005:1000, 0.001:2000`)
   - Train for 2000-5000 steps initially
   - Save checkpoints frequently

3. **Template selection**:
   - Choose templates that match your intended use case
   - For general concepts: `a photo of [name], [filewords]`
   - For artistic styles: `a [name] style image of [filewords]`

Sources: [modules/textual_inversion/textual_inversion.py:400-688](), [modules/textual_inversion/dataset.py:32-141]()

---

# Page: Hypernetworks

# Hypernetworks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [modules/deepbooru.py](modules/deepbooru.py)
- [modules/hypernetworks/hypernetwork.py](modules/hypernetworks/hypernetwork.py)
- [modules/hypernetworks/ui.py](modules/hypernetworks/ui.py)
- [modules/textual_inversion/autocrop.py](modules/textual_inversion/autocrop.py)
- [modules/textual_inversion/dataset.py](modules/textual_inversion/dataset.py)
- [modules/textual_inversion/learn_schedule.py](modules/textual_inversion/learn_schedule.py)
- [modules/textual_inversion/textual_inversion.py](modules/textual_inversion/textual_inversion.py)
- [modules/textual_inversion/ui.py](modules/textual_inversion/ui.py)

</details>



Hypernetworks are a type of fine-tuning mechanism for Stable Diffusion models that allows users to train small auxiliary neural networks to alter the behavior of the main model's attention layers. Unlike textual inversion embeddings (see [Textual Inversion (Embeddings)](#7.1)), hypernetworks don't just modify a single token's representation but can affect broader stylistic elements and visual concepts by transforming the internal model representations during the generation process.

## 1. Hypernetwork Architecture

Hypernetworks in Stable Diffusion Web UI consist of pairs of small networks that modify the key (K) and value (V) outputs of the attention layers in the Stable Diffusion U-Net architecture. This allows them to influence how attention is distributed and processed throughout the image generation pipeline.

### Structure Diagram

```mermaid
classDiagram
    class Hypernetwork {
        -name: string
        -filename: string
        -layers: dict
        -step: int
        -layer_structure: list
        -activation_func: string
        -weight_init: string
        -add_layer_norm: bool
        -use_dropout: bool
        -activate_output: bool
        +weights()
        +train()
        +eval()
        +save()
        +load()
    }
    
    class HypernetworkModule {
        -linear: Sequential
        -multiplier: float
        +forward(x)
        +trainables()
    }
    
    Hypernetwork *-- HypernetworkModule : contains pairs of
    
    class CrossAttention {
        +to_q()
        +to_k()
        +to_v()
        +forward()
    }
    
    CrossAttention <-- HypernetworkModule : modifies outputs of
```

Each `Hypernetwork` instance contains multiple `HypernetworkModule` pairs, organized by their dimensionality to match different attention layers in the model. The hypernetwork modules are neural networks that transform the key (K) and value (V) tensors in the cross-attention mechanism of the Stable Diffusion U-Net.

Sources: [modules/hypernetworks/hypernetwork.py:25-126](). [modules/hypernetworks/hypernetwork.py:144-190](), [modules/hypernetworks/hypernetwork.py:382-407]()

### How Hypernetworks Work

```mermaid
flowchart TD
    Prompt["Text Prompt"] --> CLIP["CLIP Text Encoder"]
    CLIP --> ContextEmbedding["Context Embedding"]
    
    subgraph "For each attention layer"
        ContextEmbedding --> Context_K["Context K"]
        ContextEmbedding --> Context_V["Context V"]
        
        Context_K --> HN_K["Hypernetwork Module K"]
        Context_V --> HN_V["Hypernetwork Module V"]
        
        HN_K --> Modified_K["Modified Context K"]
        HN_V --> Modified_V["Modified Context V"]
        
        Modified_K --> Attention["Cross-Attention Calculation"]
        Modified_V --> Attention
    end
    
    Attention --> Output["Modified Attention Output"]
```

During the diffusion process, hypernetworks intercept and modify the key (K) and value (V) tensors produced by the cross-attention mechanism. This alters how the attention mechanism relates the conditioning (text prompt) to the generated image, allowing the hypernetwork to impart styles or concepts it was trained on.

Sources: [modules/hypernetworks/hypernetwork.py:358-379]()

## 2. Creating and Training Hypernetworks

Hypernetworks can be created with customizable parameters and then trained on a dataset of images to learn specific styles or concepts.

### Creation Process

To create a hypernetwork, you need to specify:

1. A name for the hypernetwork
2. The dimensions (sizes) to enable
3. Layer structure
4. Activation function
5. Weight initialization method
6. Optional parameters like layer normalization and dropout

The created hypernetwork is saved as a `.pt` file in the hypernetworks directory.

Sources: [modules/hypernetworks/hypernetwork.py:440-469](), [modules/hypernetworks/ui.py:11-14]()

### Training Workflow

```mermaid
flowchart TD
    HN["Hypernetwork Creation"] --> Dataset["Prepare Dataset"]
    Dataset --> TemplateFile["Select Template File"]
    TemplateFile --> TrainingConfig["Configure Training Parameters"]
    
    TrainingConfig --> TrainingLoop["Training Loop"]
    
    subgraph "Training Loop"
        LoadBatch["Load Batch of Images"]
        ComputeLoss["Compute Loss"]
        UpdateParams["Update Hypernetwork Parameters"]
        SaveCheckpoint["Save Checkpoint"]
        GeneratePreview["Generate Preview Image"]
        
        LoadBatch --> ComputeLoss
        ComputeLoss --> UpdateParams
        UpdateParams --> SaveCheckpoint
        SaveCheckpoint --> GeneratePreview
        GeneratePreview --> LoadBatch
    end
    
    TrainingLoop --> TrainedHN["Trained Hypernetwork"]
```

The training process is similar to textual inversion training:

1. A dataset of images is prepared, with optional text descriptions
2. A template file defines how to format prompts for training
3. The hypernetwork's weights are optimized to minimize the loss when the model attempts to predict the training images
4. Checkpoints and preview images can be generated during training
5. The trained hypernetwork is saved for later use

Sources: [modules/hypernetworks/hypernetwork.py:472-733]()

### Hypernetwork Training Parameters

| Parameter | Description |
|-----------|-------------|
| Learning rate | The rate at which the hypernetwork's weights are updated during training |
| Batch size | Number of images processed in one training step |
| Gradient accumulation steps | Number of batches to accumulate gradients for before updating weights |
| Dataset directory | Directory containing training images |
| Log directory | Directory for saving logs, checkpoints, and preview images |
| Training width/height | Dimensions of images used for training |
| Steps | Total number of training steps |
| Save frequency | How often to save the hypernetwork during training |
| Preview generation | How often to generate preview images using the current state of the hypernetwork |

Sources: [modules/hypernetworks/hypernetwork.py:472-516]()

## 3. Technical Implementation

### Hypernetwork Module Structure

The core of a hypernetwork is the `HypernetworkModule` class, which implements a neural network with configurable layers and activation functions.

```mermaid
classDiagram
    class HypernetworkModule {
        +activation_dict: dict
        -linear: torch.nn.Sequential
        -multiplier: float
        +forward(x)
        +trainables()
    }
    
    class Sequential {
        +forward()
    }
    
    HypernetworkModule --> Sequential : contains
    
    class Linear {
        +weight
        +bias
        +forward()
    }
    
    class Activation {
        +forward()
    }
    
    class LayerNorm {
        +weight
        +bias
        +forward()
    }
    
    class Dropout {
        +p: float
        +forward()
    }
    
    Sequential *-- Linear : may contain
    Sequential *-- Activation : may contain
    Sequential *-- LayerNorm : may contain
    Sequential *-- Dropout : may contain
```

The `HypernetworkModule` is a sequence of layers that can include:
- Linear transformations
- Activation functions (ReLU, LeakyReLU, etc.)
- Layer normalization
- Dropout layers

The structure is defined by the `layer_structure` parameter, which specifies the relative size of each layer compared to the input dimension.

Sources: [modules/hypernetworks/hypernetwork.py:25-126]()

### Integration with Stable Diffusion

Hypernetworks integrate with Stable Diffusion by modifying the `attention_CrossAttention_forward` method, which is part of the attention mechanism in the U-Net architecture.

```mermaid
sequenceDiagram
    participant SD as StableDiffusionPipeline
    participant CA as CrossAttention
    participant HN as Hypernetworks
    
    SD->>CA: forward(x, context)
    CA->>CA: Calculate q = to_q(x)
    CA->>HN: Apply hypernetworks to context
    HN->>HN: Find applicable hypernetwork modules
    HN->>HN: Apply hypernetwork modules to context
    HN-->>CA: Return modified context_k, context_v
    CA->>CA: Calculate k = to_k(context_k)
    CA->>CA: Calculate v = to_v(context_v)
    CA->>CA: Calculate attention
    CA-->>SD: Return attention output
```

When a hypernetwork is loaded, it intercepts the cross-attention computation, applying its transformation to the context tensors before they are processed by the key and value projections.

Sources: [modules/hypernetworks/hypernetwork.py:382-407]()

## 4. Using Hypernetworks

### Loading Hypernetworks

Hypernetworks are loaded using the `load_hypernetwork` function, which takes a name parameter and returns a `Hypernetwork` instance. Multiple hypernetworks can be loaded simultaneously and applied with different multipliers.

Sources: [modules/hypernetworks/hypernetwork.py:312-355]()

### Hypernetwork Parameters

| Parameter | Description |
|-----------|-------------|
| Layer Structure | Defines the relative sizes of layers in the hypernetwork (e.g., [1, 2, 1]) |
| Activation Function | The activation function used between layers (e.g., ReLU, LeakyReLU) |
| Weight Initialization | Method used to initialize weights (e.g., Normal, XavierUniform) |
| Add Layer Normalization | Whether to add layer normalization after each layer |
| Use Dropout | Whether to use dropout for regularization during training |
| Activate Output | Whether to apply activation function to the output layer |
| Dropout Structure | Configuration of dropout rates for each layer |

Sources: [modules/hypernetworks/hypernetwork.py:148-164]()

### Hypernetwork Files

Hypernetworks are saved as `.pt` files containing:

- The hypernetwork's state dictionaries for each layer
- Training metadata (step count, checkpoint used)
- Configuration parameters (layer structure, activation function, etc.)
- Optional optimizer state

Sources: [modules/hypernetworks/hypernetwork.py:213-242]()

## 5. Comparison with Other Fine-tuning Methods

### Hypernetworks vs. Textual Inversion

| Feature | Hypernetworks | Textual Inversion |
|---------|--------------|-------------------|
| What it modifies | Attention layer outputs | Token embeddings |
| Scope of influence | Global style/concept modifications | Specific concept tied to a token |
| Size | Larger (multiple layers) | Smaller (just embeddings) |
| Training complexity | More complex | Simpler |
| Training data needs | Usually requires more examples | Can work with fewer examples |
| Integration point | Cross-attention mechanism | CLIP text encoder embeddings |

Sources: [modules/hypernetworks/hypernetwork.py](), [modules/textual_inversion/textual_inversion.py]()

## 6. Advanced Usage

### Layer Structure

The layer structure parameter defines the relative sizes of each layer in the hypernetwork module. For example, a layer structure of `[1, 2, 1]` means:
- First layer: input_dimension × 1
- Second layer: input_dimension × 2
- Third layer: input_dimension × 1

This allows creating wider or deeper hypernetworks depending on the complexity of the style or concept being learned.

Sources: [modules/hypernetworks/hypernetwork.py:47-51]()

### Dropout Structure

The dropout structure parameter allows specifying dropout rates for regularization during training. It should match the length of the layer structure, with each value representing the dropout probability after the corresponding layer.

Sources: [modules/hypernetworks/hypernetwork.py:65-70](), [modules/hypernetworks/hypernetwork.py:129-141]()

### Optimization Methods

Hypernetworks support various optimizers from PyTorch, including:
- AdamW (default)
- Adam
- SGD
- RMSprop

The optimizer state can be saved along with the hypernetwork to resume training later.

Sources: [modules/hypernetworks/hypernetwork.py:23](), [modules/hypernetworks/hypernetwork.py:553-565]()

## 7. Troubleshooting and Best Practices

### Training Tips

1. **Layer Structure**: A simple `[1, 2, 1]` structure is often sufficient for many styles. More complex structures may be needed for detailed concepts.
2. **Activation Functions**: ReLU and LeakyReLU are commonly used and work well in most cases.
3. **Learning Rate**: Start with a moderate learning rate (e.g., 0.0001) and reduce it over time.
4. **Batch Size**: Use the largest batch size your GPU memory can handle for more stable training.
5. **Dataset**: Using 10-20 consistent images of the same style/concept usually yields better results than a larger, more varied dataset.

### Common Issues

- **Overfitting**: If the hypernetwork produces good results on training images but poor results on new prompts, it may be overfitting. Solutions include using dropout, reducing training steps, or expanding the dataset.
- **Underfitting**: If the hypernetwork isn't capturing the desired style, try increasing the model complexity (layer structure) or training for more steps.
- **GPU Memory Issues**: If you encounter CUDA out of memory errors, try reducing batch size or using gradient accumulation.

Sources: [modules/hypernetworks/hypernetwork.py:472-733]()

---

# Page: Dataset Preparation

# Dataset Preparation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [modules/deepbooru.py](modules/deepbooru.py)
- [modules/hypernetworks/hypernetwork.py](modules/hypernetworks/hypernetwork.py)
- [modules/hypernetworks/ui.py](modules/hypernetworks/ui.py)
- [modules/textual_inversion/autocrop.py](modules/textual_inversion/autocrop.py)
- [modules/textual_inversion/dataset.py](modules/textual_inversion/dataset.py)
- [modules/textual_inversion/learn_schedule.py](modules/textual_inversion/learn_schedule.py)
- [modules/textual_inversion/textual_inversion.py](modules/textual_inversion/textual_inversion.py)
- [modules/textual_inversion/ui.py](modules/textual_inversion/ui.py)

</details>



This page documents how to prepare datasets for training custom models in Stable Diffusion Web UI, specifically for [Textual Inversion](#7.1) and [Hypernetworks](#7.2). Proper dataset preparation is critical for successful training of these custom elements.

## Overview of Dataset Requirements

Datasets for training in Stable Diffusion Web UI consist of image files with optional corresponding text caption files. These datasets are processed by the `PersonalizedBase` class, which handles loading, preprocessing, and preparing the data for training.

```mermaid
flowchart TB
    subgraph "Dataset Structure"
        direction LR
        ImgDir["Dataset Directory"]
        Img1["image1.png"]
        Img2["image2.jpg"]
        Txt1["image1.txt"]
        Txt2["image2.txt"]
        
        ImgDir --> Img1
        ImgDir --> Img2
        ImgDir --> Txt1
        ImgDir --> Txt2
        
        Txt1 -.- Img1
        Txt2 -.- Img2
    end
    
    subgraph "Dataset Loading Pipeline"
        direction TB
        DS["PersonalizedBase Dataset"]
        DL["PersonalizedDataLoader"]
        Batch["BatchLoader"]
        
        DS --> DL
        DL --> Batch
    end
    
    ImgDir --> DS
```

Sources: [modules/textual_inversion/dataset.py:32-171]()

## Directory Structure

A dataset directory should contain:

1. Image files (.png, .jpg, etc.)
2. Optional text files with the same base name as the image files

For example:
```
dataset_directory/
├── image1.png
├── image1.txt  # Optional caption for image1.png
├── image2.jpg
└── image2.txt  # Optional caption for image2.jpg
```

If a text file doesn't exist for an image, the filename (minus extension and leading numbers) will be used as the caption, with words extracted based on the `dataset_filename_word_regex` setting.

Sources: [modules/textual_inversion/dataset.py:32-86]()

## Image Processing

### Image Loading and Conversion

When the dataset is loaded, each image undergoes the following processing:

1. The image is loaded and converted to RGB
2. If `varsize` is False (default), the image is resized to the specified training width and height
3. The image is converted to a tensor and encoded into the latent space using the model's encoder

```mermaid
flowchart LR
    subgraph "Image Processing Pipeline"
        Image["Load Image"] --> Convert["Convert to RGB"]
        Convert --> OptionalResize["Resize if varsize=False"]
        OptionalResize --> ToTensor["Convert to Tensor"]
        ToTensor --> Normalize["Normalize to [-1, 1]"]
        Normalize --> LatentEncode["Encode to Latent Space"]
    end
```

Sources: [modules/textual_inversion/dataset.py:59-105]()

### Alpha Channel Handling

If the `use_weight` option is enabled, images with alpha channels will use the alpha channel to create a weight map for training. This can be useful for emphasizing certain parts of the image during training:

1. The alpha channel is extracted
2. It's resized to match the latent dimensions
3. It's normalized to have a minimum of 0 and a mean of 1
4. This weight map is used during training to give different importance to different parts of the image

Sources: [modules/textual_inversion/dataset.py:106-117]()

## Text Processing

### Caption Files

Each image can have an associated text file containing a caption. Text files should have the same name as the image file but with a `.txt` extension.

For example:
- `image1.png` → `image1.txt`

### Prompt Templates

Captions are processed using a template file. Templates use special placeholders:
- `[name]` is replaced with the placeholder token (the name of the embedding/hypernetwork)
- `[filewords]` is replaced with the words from the image caption

Example template:
```
a photo of [name], [filewords]
```

If an image has a caption "white cat, whiskers", and the model name is "kitty", this would become:
```
a photo of kitty, white cat, whiskers
```

Sources: [modules/textual_inversion/dataset.py:152-161]()

### Tag Processing Options

The dataset class supports two options for processing tags from captions:

1. `shuffle_tags`: Randomly reorders the comma-separated tags in captions
2. `tag_drop_out`: Randomly drops some tags with the specified probability

These options can help improve generalization by preventing the model from relying too much on specific tag ordering or individual tags.

Sources: [modules/textual_inversion/dataset.py:154-158]()

## Latent Encoding Methods

There are multiple methods for encoding images into latent space:

1. `once`: Encodes each image once during dataset creation (default)
2. `deterministic`: Similar to `once` but forces the distribution to have zero standard deviation
3. `random`: Samples from the latent distribution each time an image is accessed

```mermaid
flowchart TD
    subgraph "Latent Encoding Options"
        direction LR
        Image["Image Tensor"]
        
        Image --> Once["once: Encode once at dataset creation"]
        Image --> Deterministic["deterministic: Encode once with std=0"]
        Image --> Random["random: New sample on each access"]
        
        Once --> LatentStore["Store latent_sample in DatasetEntry"]
        Deterministic --> LatentStore
        Random --> LatentDistStore["Store latent_dist in DatasetEntry"]
        
        LatentDistStore --> SampleLater["Sample during __getitem__"]
    end
```

Sources: [modules/textual_inversion/dataset.py:97-124](), [modules/textual_inversion/dataset.py:170-171]()

## The DatasetEntry Class

Each item in the dataset is represented by a `DatasetEntry` object, which contains:

| Field | Description |
|-------|-------------|
| `filename` | Path to the image file |
| `filename_text` | Caption text from the file or filename |
| `weight` | Weight map derived from alpha channel (if `use_weight=True`) |
| `latent_dist` | Latent distribution (used when `latent_sampling_method="random"`) |
| `latent_sample` | Encoded latent representation of the image |
| `cond` | Encoded text conditioning (if `include_cond=True`) |
| `cond_text` | Processed caption text with template applied |

Sources: [modules/textual_inversion/dataset.py:20-29]()

## Batch Processing and Data Loading

The dataset uses a specialized batch sampler and data loader to handle batching of images, particularly for variable-sized images:

1. `GroupedBatchSampler` organizes images into groups based on their size
2. `PersonalizedDataLoader` uses the batch sampler and applies the appropriate collation function
3. `BatchLoader` (or `BatchLoaderRandom` for random latent sampling) collates the entries into batches

This ensures that each batch contains images of the same dimensions, which is necessary for efficient processing.

Sources: [modules/textual_inversion/dataset.py:175-244]()

## Additional Tools for Dataset Preparation

### Automatic Image Cropping

The Web UI includes an automatic cropping module that can intelligently crop images to focus on the main subject:

```mermaid
flowchart TB
    subgraph "Autocrop Pipeline"
        Image["Input Image"] --> Scale["Scale Image"]
        Scale --> FocalDetection["Detect Focal Point"]
        
        subgraph "Focal Point Detection"
            FacePoints["Face Detection"] -->|weighted| Centroid
            CornerPoints["Corner Points"] -->|weighted| Centroid
            EntropyPoints["Entropy Points"] -->|weighted| Centroid
        end
        
        FocalDetection --> Crop["Crop Around Focal Point"]
        Crop --> Result["Cropped Image"]
    end
```

The autocrop system uses three methods to find the focal point of an image:
1. Face detection - uses OpenCV's face detection to find faces
2. Corner points - finds visually interesting corners in the image
3. Entropy points - finds areas with high information content

You can configure the weight of each method to customize the behavior.

Sources: [modules/textual_inversion/autocrop.py:14-138]()

### DeepBooru Tagging

For images without captions, you can use the DeepBooru module to automatically generate tags:

1. The image is resized to 512x512
2. The DeepBooru model predicts tag probabilities
3. Tags above the threshold score are collected
4. Tags are filtered and formatted according to user preferences

This can speed up dataset preparation by automating the captioning process.

Sources: [modules/deepbooru.py:42-95]()

## Dataset Configuration Parameters

When setting up dataset training, several key parameters affect how the dataset is processed:

| Parameter | Description |
|-----------|-------------|
| `data_root` | Directory containing training images |
| `width` | Training image width |
| `height` | Training image height |
| `varsize` | If True, don't resize images to width/height |
| `batch_size` | Number of images per batch |
| `gradient_step` | Number of batches per update step |
| `shuffle_tags` | Whether to randomly shuffle tags in captions |
| `tag_drop_out` | Probability of dropping tags during training |
| `latent_sampling_method` | Method for sampling latents: "once", "deterministic", or "random" |
| `use_weight` | Use alpha channel as weight map for training |
| `template_file` | Path to template file for captions |

Sources: [modules/textual_inversion/dataset.py:33-34](), [modules/textual_inversion/textual_inversion.py:400-407](), [modules/hypernetworks/hypernetwork.py:472-479]()

## Dataset Validation

Before training begins, the system validates the dataset and training parameters:

```mermaid
flowchart TD
    subgraph "Dataset Validation Process"
        CheckModel["Check model name is provided"]
        CheckLearnRate["Check learning rate > 0"]
        CheckBatchSize["Check batch size > 0"]
        CheckGradientStep["Check gradient step > 0"]
        CheckDataRoot["Check dataset directory exists and is not empty"]
        CheckTemplate["Check prompt template file exists"]
        CheckSteps["Check max steps > 0"]
        
        CheckModel --> Valid
        CheckLearnRate --> Valid
        CheckBatchSize --> Valid
        CheckGradientStep --> Valid
        CheckDataRoot --> Valid
        CheckTemplate --> Valid
        CheckSteps --> Valid
        
        Valid["All checks pass"] --> CreateDataset["Create dataset"]
    end
```

The validation ensures that:
1. All required parameters are provided
2. The dataset directory exists and contains files
3. The values are within acceptable ranges

Sources: [modules/textual_inversion/textual_inversion.py:376-397]()

## Best Practices for Dataset Preparation

1. **Image Quality**:
   - Use high-quality images free of watermarks
   - Consistent aspect ratio helps training
   - 512x512 or larger images are recommended

2. **Caption Quality**:
   - Use consistent tag ordering for better results
   - Include both specific and general tags
   - Put most important tags first

3. **Dataset Size**:
   - For textual inversion: 15-30 images is often sufficient
   - For hypernetworks: 100+ images generally produces better results
   - Too few images may result in overfitting

4. **Optimization**:
   - Pre-crop images to focus on the subject
   - Use a variety of images that capture different aspects of the concept
   - Consider using alpha channels to emphasize important parts

Sources: [modules/textual_inversion/dataset.py:32-171](), [modules/textual_inversion/textual_inversion.py:400-688](), [modules/hypernetworks/hypernetwork.py:472-732]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [modules/api/api.py](modules/api/api.py)
- [modules/api/models.py](modules/api/models.py)

</details>



This document provides a comprehensive reference for the REST API of Stable Diffusion Web UI. The API allows programmatic access to all major functions of the web interface, enabling integration with external applications, automation of workflows, and headless operation. For information about launching the API, see [Installation and Setup](#2).

## 1. API Overview

The Stable Diffusion Web UI provides a FastAPI-based REST API that mirrors the functionality available in the graphical interface. When enabled, the API allows external applications to perform operations such as:

- Generating images with text-to-image and image-to-image
- Monitoring generation progress
- Managing models, VAEs, and embeddings
- Accessing and modifying configuration settings
- Running scripts (XYZ grid, prompt matrix, etc.)
- Training embeddings and hypernetworks

The API can be used in both authenticated and unauthenticated modes, with comprehensive error handling and progress tracking.

### API Architecture

```mermaid
graph TD
    Client[Client Application] -->|HTTP Requests| APIRouter[API Router]
    
    subgraph "API Layer"
        APIRouter -->|Authentication| Auth[Authentication Middleware]
        APIRouter -->|Handling| Endpoints[API Endpoints]
        APIRouter -->|Responses| Serialization[Response Serialization]
        APIRouter -->|Errors| ErrorHandling[Error Handling]
    end
    
    subgraph "Core Services"
        Endpoints -->|Image Generation| ImageGen[Processing Pipeline]
        Endpoints -->|Configuration| Config[Configuration System]
        Endpoints -->|Models| ModelMgmt[Model Management]
        Endpoints -->|Scripts| ScriptRunner[Script System]
    end
    
    subgraph "Data Models"
        RequestModels[Request Models]
        ResponseModels[Response Models]
    end
    
    Endpoints --> RequestModels
    Endpoints --> ResponseModels
```

Sources: [modules/api/api.py:199-279](). [modules/api/api.py:135-196]().

### Endpoints Overview

```mermaid
graph TD
    subgraph "API Endpoints /sdapi/v1"
        Txt2Img[/txt2img]
        Img2Img[/img2img]
        Progress[/progress]
        ExtraSingle[/extra-single-image]
        ExtraBatch[/extra-batch-images]
        Config[/options]
        Samplers[/samplers]
        Schedulers[/schedulers]
        Models[/sd-models]
        VAEs[/sd-vae]
        Interrupt[/interrupt]
        Interrogate[/interrogate]
        Scripts[/scripts]
        PNGInfo[/png-info]
        Memory[/memory]
        Embeddings[/embeddings]
        CreateEmbed[/create/embedding]
        TrainEmbed[/train/embedding]
        Hypernetworks[/hypernetworks]
        Extensions[/extensions]
    end
    
    Image[Image Generation] --- Txt2Img & Img2Img
    Processing[Image Processing] --- ExtraSingle & ExtraBatch & PNGInfo
    ModelManagement[Model Management] --- Models & VAEs & Hypernetworks & Embeddings
    Control[Control] --- Progress & Interrupt
    Analysis[Analysis] --- Interrogate & Memory
    Training[Training] --- CreateEmbed & TrainEmbed
    Config[Configuration] --- Samplers & Schedulers & Options
    Extension[Extensions] --- Scripts & Extensions
```

Sources: [modules/api/api.py:211-250]().

## 2. Authentication and Security

The API supports HTTP Basic Authentication, which can be enabled by launching the application with the `--api-auth` parameter.

```mermaid
sequenceDiagram
    participant Client
    participant APIRouter
    participant Auth
    participant Endpoints
    
    Client->>APIRouter: HTTP Request
    
    alt Authentication Enabled
        APIRouter->>Auth: Verify Credentials
        Auth->>Auth: Compare username/password
        
        alt Valid Credentials
            Auth->>Endpoints: Allow Request
            Endpoints->>Client: Response
        else Invalid Credentials
            Auth->>Client: 401 Unauthorized
        end
        
    else Authentication Disabled
        APIRouter->>Endpoints: Pass Request
        Endpoints->>Client: Response
    end
```

To enable authentication, use:
```
--api-auth username:password
```

Multiple credentials can be provided by comma separation:
```
--api-auth user1:pass1,user2:pass2
```

Sources: [modules/api/api.py:201-207](). [modules/api/api.py:274-284]().

## 3. Image Generation Endpoints

### 3.1 Text-to-Image (`/sdapi/v1/txt2img`)

Generates images from text prompts, equivalent to the txt2img tab in the Web UI.

**Method**: POST

**Request Body**: StableDiffusionTxt2ImgProcessingAPI object with the following key parameters:

| Parameter | Type | Description |
|-----------|------|-------------|
| prompt | string | The text prompt for generation |
| negative_prompt | string | Text prompt for concepts to avoid |
| width | integer | Output image width |
| height | integer | Output image height |
| steps | integer | Number of sampling steps |
| cfg_scale | float | Guidance scale (how closely to follow prompt) |
| sampler_name | string | Name of the sampler to use |
| seed | integer | Random seed for generation |
| batch_size | integer | Number of images to generate |
| n_iter | integer | Number of iterations |
| script_name | string | (Optional) Script to run |
| script_args | array | (Optional) Arguments for the script |
| save_images | boolean | Whether to save images to disk |

**Response**: JSON object containing:
- `images`: Array of base64-encoded images
- `parameters`: Parameters used for generation
- `info`: Additional information about the generation process

**Example Request**:
```json
{
  "prompt": "a photograph of an astronaut riding a horse",
  "negative_prompt": "blurry, bad quality",
  "steps": 20,
  "sampler_name": "Euler a",
  "cfg_scale": 7,
  "width": 512,
  "height": 512,
  "seed": -1
}
```

Sources: [modules/api/api.py:432-490](). [modules/api/models.py:100-113]().

### 3.2 Image-to-Image (`/sdapi/v1/img2img`)

Generates images based on input images, equivalent to the img2img tab in the Web UI.

**Method**: POST

**Request Body**: StableDiffusionImg2ImgProcessingAPI object with the following key parameters:

| Parameter | Type | Description |
|-----------|------|-------------|
| prompt | string | The text prompt for generation |
| negative_prompt | string | Text prompt for concepts to avoid |
| init_images | array | Base64-encoded input images |
| width | integer | Output image width |
| height | integer | Output image height |
| denoising_strength | float | Strength of denoising (0-1) |
| mask | string | (Optional) Base64-encoded mask image |
| steps | integer | Number of sampling steps |
| cfg_scale | float | Guidance scale |
| sampler_name | string | Name of the sampler to use |
| seed | integer | Random seed for generation |
| script_name | string | (Optional) Script to run |
| script_args | array | (Optional) Arguments for the script |
| save_images | boolean | Whether to save images to disk |

**Response**: JSON object containing:
- `images`: Array of base64-encoded images
- `parameters`: Parameters used for generation
- `info`: Additional information about the generation process

Sources: [modules/api/api.py:492-565](). [modules/api/models.py:115-132]().

### 3.3 Progress Tracking (`/sdapi/v1/progress`)

Provides information about the current generation progress.

**Method**: GET

**Parameters**:
- `skip_current_image` (optional): Boolean, if true doesn't return the current in-progress image

**Response**: ProgressResponse object containing:
- `progress`: Float value between 0-1 showing completion status
- `eta_relative`: Estimated time remaining in seconds
- `state`: Current state information
- `current_image`: Base64 encoded current in-progress image
- `textinfo`: Text information about the current process

Sources: [modules/api/api.py:602-628](). [modules/api/models.py:186-195]().

## 4. Image Processing Endpoints

### 4.1 Single Image Extras (`/sdapi/v1/extra-single-image`)

Performs post-processing operations on a single image (upscaling, face restoration, etc.).

**Method**: POST

**Request Body**: ExtrasSingleImageRequest object with:
- `image`: Base64-encoded image
- Various upscaling/restoration parameters

**Response**: ExtrasSingleImageResponse object containing:
- `image`: Base64-encoded processed image
- `html_info`: HTML string with information about processing

Sources: [modules/api/api.py:567-575](). [modules/api/models.py:144-166]().

### 4.2 Batch Image Extras (`/sdapi/v1/extra-batch-images`)

Performs post-processing operations on multiple images.

**Method**: POST

**Request Body**: ExtrasBatchImagesRequest object with:
- `imageList`: Array of FileData objects (each with base64 image data)
- Various upscaling/restoration parameters

**Response**: ExtrasBatchImagesResponse object containing:
- `images`: Array of base64-encoded processed images
- `html_info`: HTML string with information about processing

Sources: [modules/api/api.py:577-586](). [modules/api/models.py:172-176]().

### 4.3 PNG Info (`/sdapi/v1/png-info`)

Extracts generation parameters and metadata from a PNG image.

**Method**: POST

**Request Body**: PNGInfoRequest object with:
- `image`: Base64-encoded PNG image

**Response**: PNGInfoResponse object containing:
- `info`: Raw generation parameters as string
- `items`: Dictionary of extracted metadata
- `parameters`: Parsed generation parameters as dictionary

Sources: [modules/api/api.py:588-600](). [modules/api/models.py:178-184]().

## 5. Model Management Endpoints

### 5.1 Available Models and Resources

The API provides endpoints to query available models and resources:

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/sdapi/v1/sd-models` | GET | List available Stable Diffusion checkpoints |
| `/sdapi/v1/sd-vae` | GET | List available VAE models |
| `/sdapi/v1/hypernetworks` | GET | List available hypernetworks |
| `/sdapi/v1/face-restorers` | GET | List available face restoration models |
| `/sdapi/v1/realesrgan-models` | GET | List available Real-ESRGAN models |
| `/sdapi/v1/prompt-styles` | GET | List available prompt styles |
| `/sdapi/v1/embeddings` | GET | List loaded and skipped embeddings |
| `/sdapi/v1/samplers` | GET | List available samplers |
| `/sdapi/v1/schedulers` | GET | List available schedulers |
| `/sdapi/v1/upscalers` | GET | List available upscalers |
| `/sdapi/v1/latent-upscale-modes` | GET | List available latent upscale modes |

Sources: [modules/api/api.py:211-247](). [modules/api/api.py:693-769]().

### 5.2 Model Refresh and Management

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/sdapi/v1/refresh-checkpoints` | POST | Refresh the list of available checkpoints |
| `/sdapi/v1/refresh-vae` | POST | Refresh the list of available VAEs |
| `/sdapi/v1/refresh-embeddings` | POST | Reload textual inversion embeddings |
| `/sdapi/v1/unload-checkpoint` | POST | Unload model from GPU memory |
| `/sdapi/v1/reload-checkpoint` | POST | Reload model into GPU memory |

Sources: [modules/api/api.py:235-243](). [modules/api/api.py:654-664](). [modules/api/api.py:771-781]().

## 6. Configuration Management

### 6.1 Options Management (`/sdapi/v1/options`)

The API allows retrieving and setting configuration options.

**GET Method**: Retrieves all current options

**Response**: OptionsModel object containing all configuration options

**POST Method**: Updates configuration options

**Request Body**: Dictionary of option keys and values to update

**Example Request to Change Model**:
```json
{
  "sd_model_checkpoint": "v1-5-pruned-emaonly.safetensors"
}
```

Sources: [modules/api/api.py:667-687](). [modules/api/models.py:209-219]().

### 6.2 Command Flags (`/sdapi/v1/cmd-flags`)

Retrieves the command-line flags the application was started with.

**Method**: GET

**Response**: FlagsModel object containing all command-line parameters

Sources: [modules/api/api.py:689-690](). [modules/api/models.py:221-231]().

## 7. Advanced Features

### 7.1 Interrogate API (`/sdapi/v1/interrogate`)

Analyzes an image to generate a caption or tags.

**Method**: POST

**Request Body**: InterrogateRequest object with:
- `image`: Base64-encoded image
- `model`: Model to use ("clip" or "deepdanbooru")

**Response**: InterrogateResponse object containing:
- `caption`: Generated caption or tags

Sources: [modules/api/api.py:630-647](). [modules/api/models.py:196-201]().

### 7.2 Creating and Training Embeddings/Hypernetworks

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/sdapi/v1/create/embedding` | POST | Create a new textual inversion embedding |
| `/sdapi/v1/train/embedding` | POST | Train a textual inversion embedding |
| `/sdapi/v1/create/hypernetwork` | POST | Create a new hypernetwork |
| `/sdapi/v1/train/hypernetwork` | POST | Train a hypernetwork |

These endpoints accept complex parameter sets for creating and training custom embeddings and hypernetworks.

Sources: [modules/api/api.py:783-849](). [modules/api/models.py:203-207]().

### 7.3 Memory Stats (`/sdapi/v1/memory`)

Provides information about system and CUDA memory usage.

**Method**: GET

**Response**: MemoryResponse object containing:
- `ram`: System memory information (used, free, total)
- `cuda`: CUDA memory information (if available)

Sources: [modules/api/api.py:851-884](). [modules/api/models.py:297-299]().

## 8. Script and Extension System

### 8.1 Available Scripts (`/sdapi/v1/scripts`)

Lists available scripts for txt2img and img2img processing.

**Method**: GET

**Response**: ScriptsList object containing:
- `txt2img`: List of script names for txt2img
- `img2img`: List of script names for img2img

Sources: [modules/api/api.py:294-298](). [modules/api/models.py:302-304]().

### 8.2 Script Information (`/sdapi/v1/script-info`)

Provides detailed information about available scripts.

**Method**: GET

**Response**: List of ScriptInfo objects containing:
- `name`: Script name
- `is_alwayson`: Whether the script is always active
- `is_img2img`: Whether the script is for img2img
- `args`: List of script arguments with metadata

Sources: [modules/api/api.py:300-306](). [modules/api/models.py:307-320]().

### 8.3 Using Scripts in API Requests

To use scripts via the API, include the following in your txt2img or img2img request:

1. **Selectable scripts**: Set `script_name` to the script name and provide `script_args` as an array

2. **Always-on scripts**: Include an `alwayson_scripts` object with script configurations:
   ```json
   {
     "alwayson_scripts": {
       "script_name": {
         "args": [arg1, arg2, ...]
       }
     }
   }
   ```

Sources: [modules/api/api.py:335-361](). [modules/api/api.py:460-461](). [modules/api/api.py:530-531]().

### 8.4 Extensions List (`/sdapi/v1/extensions`)

Lists installed extensions with their information.

**Method**: GET

**Response**: List of ExtensionItem objects containing extension details

Sources: [modules/api/api.py:886-903](). [modules/api/models.py:322-329]().

## 9. Control Endpoints

### 9.1 Interrupting and Skipping (`/sdapi/v1/interrupt`, `/sdapi/v1/skip`)

These endpoints allow controlling ongoing generation processes.

**Method**: POST

**Interrupt**: Stops the current generation process
**Skip**: Skips to the next image in a batch/iteration

Sources: [modules/api/api.py:649-652](). [modules/api/api.py:664-665]().

### 9.2 Server Management

If enabled with `--api-server-stop`, these endpoints allow controlling the server:

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/sdapi/v1/server-kill` | POST | Completely stops the program |
| `/sdapi/v1/server-restart` | POST | Restarts the program if possible |
| `/sdapi/v1/server-stop` | POST | Gracefully stops the server |

Sources: [modules/api/api.py:248-251](). [modules/api/api.py:917-927]().

## 10. Error Handling

The API provides structured error responses using the standard HTTP status codes:

- `400`: Bad Request - Invalid parameters
- `401`: Unauthorized - Authentication required
- `404`: Not Found - Resource not found
- `422`: Unprocessable Entity - Validation error
- `500`: Internal Server Error - Unexpected error

Error responses are returned as JSON objects with:
- `error`: Error type
- `detail`: Error detail
- `body`: Request body (if applicable)
- `errors`: Full error message

```mermaid
flowchart TD
    Request[API Request] --> Validation[Request Validation]
    Validation -->|Valid| Processing[Request Processing]
    Validation -->|Invalid| Error422[422 Unprocessable Entity]
    
    Processing -->|Success| Response[Success Response]
    Processing -->|Resources Not Found| Error404[404 Not Found]
    Processing -->|Server Error| Error500[500 Internal Server Error]
    Processing -->|Authentication Failure| Error401[401 Unauthorized]
    
    Error401 & Error404 & Error422 & Error500 --> ErrorResponse[JSON Error Response]
```

Sources: [modules/api/api.py:167-196]().

## 11. API Security Considerations

### Image URL Requests

By default, the API can download images from URLs in requests. This can be controlled with:

- `--api-enable-requests`: Set to allow URL image loading (default: true)
- `--api-forbid-local-requests`: Set to prevent requests to local resources (default: false)
- `--api-useragent`: Set to specify a User-Agent for outgoing requests

Sources: [modules/api/api.py:58-84]().

---

# Page: API Endpoints

# API Endpoints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [modules/api/api.py](modules/api/api.py)
- [modules/api/models.py](modules/api/models.py)

</details>



This page documents the REST API endpoints available in Stable Diffusion Web UI. The API allows programmatic access to all major functionality, enabling integration with external applications, scripts, and automation tools. For information about request and response formats, see [Request and Response Formats](#8.2), and for authentication details, see [Authentication and Security](#8.3).

## Overview of API System

The Stable Diffusion Web UI provides a comprehensive REST API built on FastAPI. The API endpoints are organized under the `/sdapi/v1/` prefix and support various operations including image generation, model management, training, and configuration.

```mermaid
graph TD
    Client([Client Application]) --> API

    subgraph "API Layer"
        API[API Endpoints] --> Auth[Authentication Middleware]
        Auth --> Handlers[API Request Handlers]
        Handlers --> ModelValidation[Request/Response Models]
    end

    subgraph "Core Systems"
        Handlers --> Processing[Image Processing]
        Handlers --> ModelManagement[Model Management]
        Handlers --> Config[Configuration]
        Handlers --> Training[Training]
    end

    Processing --> SD[SD Model]
    ModelManagement --> SD
    ModelManagement --> ModelStore[(Model Storage)]
    Training --> ModelStore
```

Sources: [modules/api/api.py:199-252](). [modules/api/api.py:434-490](), [modules/api/api.py:492-565]()

## API Endpoint Categories

The API endpoints are organized into the following functional categories:

| Category | Description |
|----------|-------------|
| Image Generation | Generate images from text prompts or modify existing images |
| Image Processing | Post-process images with upscaling, face restoration, etc. |
| Model Management | List, load, and manage models, embeddings, and VAEs |
| Training | Create and train textual embeddings and hypernetworks |
| Configuration | View and update system configuration |
| Server Management | Control the server process |

```mermaid
flowchart LR
    API[API Root: /sdapi/v1]
    
    API --> Gen[Image Generation]
    API --> Proc[Image Processing]
    API --> Model[Model Management]
    API --> Train[Training]
    API --> Config[Configuration]
    API --> Server[Server Management]
    
    Gen --> txt2img[/txt2img]
    Gen --> img2img[/img2img]
    Gen --> progress[/progress]
    Gen --> interrupt[/interrupt]
    Gen --> skip[/skip]
    
    Proc --> pnginfo[/png-info]
    Proc --> extra1[/extra-single-image]
    Proc --> extra2[/extra-batch-images]
    Proc --> interrogate[/interrogate]
    
    Model --> sdmodels[/sd-models]
    Model --> vae[/sd-vae]
    Model --> embeddings[/embeddings]
    Model --> refresh[/refresh-*]
    
    Train --> createembed[/create/embedding]
    Train --> trainhyper[/train/hypernetwork]
    
    Config --> options[/options]
    Config --> flags[/cmd-flags]
    Config --> samplers[/samplers]
    
    Server --> kill[/server-kill]
    Server --> restart[/server-restart]
```

Sources: [modules/api/api.py:211-252]()

## Image Generation Endpoints

### POST /sdapi/v1/txt2img
Generates images from text prompts.

**Request parameters:**
- `prompt`: Text prompt for image generation
- `negative_prompt`: Text to exclude from image generation
- `width`, `height`: Dimensions of the generated image
- `steps`: Number of sampling steps
- `cfg_scale`: Guidance scale (how strongly the image should conform to the prompt)
- `sampler_name`: Name of the sampler to use
- `seed`: Random seed for generation (-1 for random)
- `batch_size`: Number of images to generate in one batch
- `script_name` (optional): Name of a script to run
- `script_args` (optional): Arguments for the script
- `alwayson_scripts` (optional): Parameters for always-on scripts

**Response:**
- `images`: List of base64-encoded images
- `parameters`: Dictionary of the input parameters
- `info`: Additional information about the generation

Sources: [modules/api/api.py:432-490](), [modules/api/models.py:100-113](), [modules/api/models.py:134-138]()

### POST /sdapi/v1/img2img
Generates images based on an input image and text prompts.

**Request parameters:**
- All parameters from `txt2img` plus:
- `init_images`: List of base64-encoded input images
- `denoising_strength`: How much to change the image (0-1)
- `mask` (optional): Base64-encoded mask for inpainting

**Response:**
- Same structure as `txt2img`

Sources: [modules/api/api.py:492-565](), [modules/api/models.py:115-132](), [modules/api/models.py:139-142]()

### GET /sdapi/v1/progress
Returns the progress of the current generation task.

**Response:**
- `progress`: A number between 0-1 indicating progress
- `eta_relative`: Estimated time remaining in seconds
- `state`: Current state of the generation process
- `current_image`: The current in-progress image (if available)
- `textinfo`: Textual information about the current process

Sources: [modules/api/api.py:602-628](), [modules/api/models.py:186-195]()

### POST /sdapi/v1/interrupt
Interrupts the current generation process.

Sources: [modules/api/api.py:649-651]()

### POST /sdapi/v1/skip
Skips the current sampling step in the generation process.

Sources: [modules/api/api.py:664-665]()

## Image Processing Endpoints

### POST /sdapi/v1/extra-single-image
Processes a single image with various post-processing options.

**Request parameters:**
- `image`: Base64-encoded image
- `resize_mode`: How to resize (0 for scale, 1 for specific dimensions)
- `upscaling_resize`: Scale factor when using resize_mode=0
- `upscaling_resize_w`, `upscaling_resize_h`: Target dimensions when using resize_mode=1
- `upscaler_1`: Primary upscaler to use
- `upscaler_2`: Secondary upscaler to use
- `extras_upscaler_2_visibility`: Blend factor between upscalers (0-1)
- `gfpgan_visibility`: Strength of GFPGAN face restoration (0-1)
- `codeformer_visibility`: Strength of CodeFormer face restoration (0-1)
- `codeformer_weight`: Weight parameter for CodeFormer (0-1)

**Response:**
- `image`: Base64-encoded processed image
- `html_info`: HTML-formatted information about the processing

Sources: [modules/api/api.py:567-575](), [modules/api/models.py:144-157](), [modules/api/models.py:162-166]()

### POST /sdapi/v1/extra-batch-images
Processes multiple images with the same parameters as `extra-single-image`.

**Request parameters:**
- Same as `extra-single-image`, but with `imageList` instead of `image`
- `imageList`: Array of objects with `data` (base64 image) and `name` properties

**Response:**
- `images`: List of base64-encoded processed images
- `html_info`: HTML-formatted information about the processing

Sources: [modules/api/api.py:577-586](), [modules/api/models.py:172-176]()

### POST /sdapi/v1/png-info
Extracts generation information stored in PNG metadata.

**Request parameters:**
- `image`: Base64-encoded PNG image

**Response:**
- `info`: The generation parameters as text
- `items`: Dictionary of extracted metadata fields
- `parameters`: Parsed generation parameters

Sources: [modules/api/api.py:588-600](), [modules/api/models.py:178-184]()

### POST /sdapi/v1/interrogate
Analyzes an image and generates a caption or tags.

**Request parameters:**
- `image`: Base64-encoded image
- `model`: Model to use (`clip` or `deepdanbooru`)

**Response:**
- `caption`: Generated caption or tags

Sources: [modules/api/api.py:630-647](), [modules/api/models.py:196-202]()

## Model Management Endpoints

### GET /sdapi/v1/sd-models
Returns a list of available Stable Diffusion models.

**Response:**
- Array of objects with `title`, `model_name`, `hash`, `sha256`, `filename`, and `config`

Sources: [modules/api/api.py:726-728](), [modules/api/models.py:255-262]()

### GET /sdapi/v1/sd-vae
Returns a list of available VAE models.

**Response:**
- Array of objects with `model_name` and `filename`

Sources: [modules/api/api.py:730-732](), [modules/api/models.py:263-265]()

### GET /sdapi/v1/hypernetworks
Returns a list of available hypernetworks.

**Response:**
- Array of objects with `name` and `path`

Sources: [modules/api/api.py:734-735](), [modules/api/models.py:267-269]()

### GET /sdapi/v1/face-restorers
Returns a list of available face restoration models.

**Response:**
- Array of objects with `name` and `cmd_dir`

Sources: [modules/api/api.py:737-738](), [modules/api/models.py:271-273]()

### GET /sdapi/v1/realesrgan-models
Returns a list of available Real-ESRGAN upscaler models.

**Response:**
- Array of objects with `name`, `path`, and `scale`

Sources: [modules/api/api.py:740-741](), [modules/api/models.py:275-278]()

### GET /sdapi/v1/embeddings
Returns a dictionary of loaded and skipped textual inversion embeddings.

**Response:**
- `loaded`: Dictionary of loaded embeddings
- `skipped`: Dictionary of skipped embeddings due to compatibility issues

Sources: [modules/api/api.py:751-769](), [modules/api/models.py:286-295]()

### POST /sdapi/v1/refresh-checkpoints
Refreshes the list of available checkpoints.

Sources: [modules/api/api.py:775-777]()

### POST /sdapi/v1/refresh-vae
Refreshes the list of available VAE models.

Sources: [modules/api/api.py:779-781]()

### POST /sdapi/v1/refresh-embeddings
Refreshes the list of available textual inversion embeddings.

Sources: [modules/api/api.py:771-773]()

### POST /sdapi/v1/unload-checkpoint
Unloads the current model from GPU memory.

Sources: [modules/api/api.py:654-657]()

### POST /sdapi/v1/reload-checkpoint
Reloads the current model into GPU memory.

Sources: [modules/api/api.py:659-662]()

## Training Endpoints

### POST /sdapi/v1/create/embedding
Creates a new textual inversion embedding.

**Response:**
- `info`: Information about the created embedding

Sources: [modules/api/api.py:783-792](), [modules/api/models.py:206-207]()

### POST /sdapi/v1/create/hypernetwork
Creates a new hypernetwork.

**Response:**
- `info`: Information about the created hypernetwork

Sources: [modules/api/api.py:795-803](), [modules/api/models.py:206-207]()

### POST /sdapi/v1/train/embedding
Trains a textual inversion embedding.

**Response:**
- `info`: Training result information

Sources: [modules/api/api.py:805-824](), [modules/api/models.py:203-205]()

### POST /sdapi/v1/train/hypernetwork
Trains a hypernetwork.

**Response:**
- `info`: Training result information

Sources: [modules/api/api.py:826-849](), [modules/api/models.py:203-205]()

## Configuration and Information Endpoints

### GET /sdapi/v1/options
Returns the current configuration options.

**Response:**
- Dictionary of all configuration options and their values

Sources: [modules/api/api.py:667-676](), [modules/api/models.py:209-219]()

### POST /sdapi/v1/options
Updates configuration options.

**Request parameters:**
- Key-value pairs of options to update

Sources: [modules/api/api.py:678-687]()

### GET /sdapi/v1/cmd-flags
Returns the command-line flags used to start the application.

**Response:**
- Dictionary of command-line options and their values

Sources: [modules/api/api.py:689-690](), [modules/api/models.py:221-231]()

### GET /sdapi/v1/samplers
Returns the list of available samplers.

**Response:**
- Array of objects with `name`, `aliases`, and `options`

Sources: [modules/api/api.py:692-694](), [modules/api/models.py:233-236]()

### GET /sdapi/v1/schedulers
Returns the list of available scheduler methods.

**Response:**
- Array of objects with `name`, `label`, `aliases`, `default_rho`, and `need_inner_model`

Sources: [modules/api/api.py:696-704](), [modules/api/models.py:238-244]()

### GET /sdapi/v1/upscalers
Returns the list of available upscalers.

**Response:**
- Array of objects with `name`, `model_name`, `model_path`, `model_url`, and `scale`

Sources: [modules/api/api.py:706-716](), [modules/api/models.py:245-251]()

### GET /sdapi/v1/latent-upscale-modes
Returns the list of available latent upscale modes.

**Response:**
- Array of objects with `name`

Sources: [modules/api/api.py:718-724](), [modules/api/models.py:252-254]()

### GET /sdapi/v1/prompt-styles
Returns the list of available prompt styles.

**Response:**
- Array of objects with `name`, `prompt`, and `negative_prompt`

Sources: [modules/api/api.py:743-749](), [modules/api/models.py:279-284]()

### GET /sdapi/v1/memory
Returns information about memory usage.

**Response:**
- `ram`: System RAM usage information
- `cuda`: CUDA memory usage information (if available)

Sources: [modules/api/api.py:851-884](), [modules/api/models.py:297-299]()

### GET /sdapi/v1/scripts
Returns lists of available scripts for txt2img and img2img.

**Response:**
- `txt2img`: List of txt2img script names
- `img2img`: List of img2img script names

Sources: [modules/api/api.py:294-298](), [modules/api/models.py:302-304]()

### GET /sdapi/v1/script-info
Returns detailed information about available scripts.

**Response:**
- Array of objects with `name`, `is_alwayson`, `is_img2img`, and `args` (list of script arguments)

Sources: [modules/api/api.py:300-306](), [modules/api/models.py:307-320]()

### GET /sdapi/v1/extensions
Returns a list of installed extensions.

**Response:**
- Array of objects with `name`, `remote`, `branch`, `commit_hash`, `version`, `commit_date`, and `enabled`

Sources: [modules/api/api.py:886-903](), [modules/api/models.py:322-329]()

## Server Management Endpoints

These endpoints are only available if the server was started with the `--api-server-stop` flag.

### POST /sdapi/v1/server-kill
Terminates the server process.

Sources: [modules/api/api.py:917-918]()

### POST /sdapi/v1/server-restart
Restarts the server process if the application is configured to allow it.

Sources: [modules/api/api.py:920-923]()

### POST /sdapi/v1/server-stop
Gracefully stops the server.

Sources: [modules/api/api.py:925-927]()

## API Authentication

The API can be optionally secured with HTTP Basic Authentication by starting the server with the `--api-auth` flag followed by `username:password`.

```mermaid
sequenceDiagram
    Client->>API: Request with credentials
    API->>AuthMiddleware: Check credentials
    
    alt Valid credentials
        AuthMiddleware->>API Handler: Process request
        API Handler->>Client: Return response
    else Invalid credentials
        AuthMiddleware->>Client: 401 Unauthorized
    end
```

Sources: [modules/api/api.py:201-206](), [modules/api/api.py:274-284]()

## Common Request/Response Flow

```mermaid
sequenceDiagram
    participant Client
    participant FastAPI
    participant Middleware
    participant API_Class
    participant SD_Processing
    participant SD_Model
    
    Client->>FastAPI: POST /sdapi/v1/txt2img
    FastAPI->>Middleware: Forward request
    Middleware->>API_Class: text2imgapi(request)
    
    API_Class->>API_Class: Validate request
    API_Class->>API_Class: Initialize processing
    API_Class->>SD_Processing: Create StableDiffusionProcessingTxt2Img
    
    SD_Processing->>SD_Model: Generate image
    SD_Model-->>SD_Processing: Return latents
    SD_Processing-->>API_Class: Return processed images
    
    API_Class->>API_Class: Encode images to base64
    API_Class-->>Client: Return TextToImageResponse
```

Sources: [modules/api/api.py:432-490](), [modules/api/api.py:135-195]()

---

# Page: Request and Response Formats

# Request and Response Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [modules/api/api.py](modules/api/api.py)
- [modules/api/models.py](modules/api/models.py)

</details>



This document provides a comprehensive reference for the request and response formats used in the Stable Diffusion Web UI API. It covers the structure of API requests, required parameters, response formats, and how to properly encode and decode data like images. For information about available API endpoints, see [API Endpoints](#8.1).

## Overview of API Communication

The Stable Diffusion Web UI exposes a REST API that allows external applications to interact with the image generation pipeline. All communication happens over HTTP, with requests and responses formatted as JSON. Images are transmitted as Base64-encoded strings.

```mermaid
sequenceDiagram
    participant Client
    participant API as FastAPI Router
    participant Processing as Processing Pipeline
    participant Model as SD Model

    Client->>API: HTTP Request (JSON)
    Note over API: Parse request parameters
    API->>Processing: Initialize processing with parameters
    Processing->>Model: Run inference
    Model->>Processing: Return generated latents
    Processing->>Processing: Decode latents to image
    Processing->>API: Return processed results
    API->>Client: HTTP Response (JSON with Base64 images)
```

Sources: [modules/api/api.py:199-277](), [modules/api/api.py:432-490]()

## Authentication

The API can be configured to require HTTP Basic authentication by using the `--api-auth` command-line argument when starting the Web UI.

```mermaid
sequenceDiagram
    participant Client
    participant Authentication as API Authentication Layer
    participant API as API Routes

    alt Authentication Required
        Client->>Authentication: Request with HTTP Basic header
        Authentication->>Authentication: Validate credentials
        alt Valid Credentials
            Authentication->>API: Forward request
            API->>Client: Return response
        else Invalid Credentials
            Authentication->>Client: Return 401 Unauthorized
        end
    else No Authentication Required
        Client->>API: Direct request
        API->>Client: Return response
    end
```

Sources: [modules/api/api.py:279-284](). [modules/api/api.py:274-277]()

## Common Data Formats

### Image Encoding

Images are passed to and from the API as Base64-encoded strings. The API provides utility functions to handle encoding and decoding.

| Direction | Format | Notes |
|-----------|--------|-------|
| Input to API | Base64 string | Can be raw Base64 or data URL (e.g., `data:image/png;base64,...`) |
| Output from API | Base64 string | Encoded according to the configured format (PNG, JPEG, WEBP) |

When sending images to the API, there are three main ways to provide the image data:

1. Raw Base64-encoded image data
2. Data URL with Base64 encoding (e.g., `data:image/png;base64,...`)
3. URL to an image (requires `api_enable_requests=True`)

```mermaid
flowchart TD
    subgraph "Image Encoding/Decoding"
        Client[Client Application]
        
        subgraph "API Image Input Handling"
            URLImage[URL to Image]
            Base64Image[Base64 String]
            DataURLImage[Data URL]
            
            DecodeFunction[decode_base64_to_image]
            
            URLImage --> |api_enable_requests=True| DecodeFunction
            Base64Image --> DecodeFunction
            DataURLImage --> |Extract Base64 part| DecodeFunction
            
            DecodeFunction --> PIL[PIL Image]
        end
        
        subgraph "API Image Output Handling"
            GeneratedPIL[Generated PIL Image]
            EncodeFunction[encode_pil_to_base64]
            EncodedBase64[Base64 String]
            
            GeneratedPIL --> EncodeFunction
            EncodeFunction --> EncodedBase64
        end
        
        Client --> |Send image| Base64Image
        Client --> |Send image| DataURLImage
        Client --> |Send image URL| URLImage
        
        EncodedBase64 --> |Return image| Client
    end
```

Sources: [modules/api/api.py:77-99](). [modules/api/api.py:102-132]()

### Request Parameters

Most API endpoints accept JSON objects with specific parameters that control the generation process. The API uses Pydantic models to validate incoming requests.

## Text-to-Image API

### Request Format

The `/sdapi/v1/txt2img` endpoint accepts a JSON request with the following structure:

| Parameter | Type | Description |
|-----------|------|-------------|
| `prompt` | string | The text prompt for image generation |
| `negative_prompt` | string | Text that the image should not represent |
| `seed` | integer | Random seed for generation |
| `subseed` | integer | Secondary seed |
| `subseed_strength` | float | Strength of secondary seed |
| `width` | integer | Width of the generated image |
| `height` | integer | Height of the generated image |
| `cfg_scale` | float | CFG scale (influence of prompt) |
| `steps` | integer | Number of sampling steps |
| `sampler_name` | string | Name of the sampler to use |
| `scheduler` | string | Name of the scheduler to use |
| `batch_size` | integer | Number of images to generate in batch |
| `n_iter` | integer | Number of iterations |
| `send_images` | boolean | Whether to return generated images in response |
| `save_images` | boolean | Whether to save generated images |
| `script_name` | string | Script to use for generation |
| `script_args` | array | Arguments for the script |
| `alwayson_scripts` | object | Configuration for always-on scripts |

Example request:

```json
{
  "prompt": "a photo of a cat",
  "negative_prompt": "blurry, low quality",
  "width": 512,
  "height": 512,
  "steps": 20,
  "cfg_scale": 7,
  "sampler_name": "Euler a",
  "batch_size": 1
}
```

Sources: [modules/api/models.py:100-113](). [modules/api/api.py:432-490]()

### Response Format

The response from `/sdapi/v1/txt2img` contains:

| Field | Type | Description |
|-------|------|-------------|
| `images` | array of strings | Base64-encoded images |
| `parameters` | object | Copy of the request parameters |
| `info` | string | Generation info |

Example response structure:

```json
{
  "images": ["<base64-encoded-image>"],
  "parameters": {
    "prompt": "a photo of a cat",
    "negative_prompt": "blurry, low quality",
    "width": 512,
    "height": 512,
    "steps": 20,
    "cfg_scale": 7,
    "sampler_name": "Euler a",
    "batch_size": 1
  },
  "info": "<generation info in string format>"
}
```

Sources: [modules/api/models.py:134-138](). [modules/api/api.py:432-490]()

## Image-to-Image API

### Request Format

The `/sdapi/v1/img2img` endpoint accepts a JSON request with similar parameters to text-to-image, plus the source image(s):

| Parameter | Type | Description |
|-----------|------|-------------|
| `init_images` | array of strings | Base64-encoded input images |
| `mask` | string | Base64-encoded mask (optional) |
| `denoising_strength` | float | Amount of noise to add (0.0-1.0) |
| `prompt` | string | The text prompt for image generation |
| `negative_prompt` | string | Text that the image should not represent |
| `seed` | integer | Random seed for generation |
| `width` | integer | Width of the generated image |
| `height` | integer | Height of the generated image |
| `cfg_scale` | float | CFG scale (influence of prompt) |
| `steps` | integer | Number of sampling steps |
| `sampler_name` | string | Name of the sampler to use |
| `include_init_images` | boolean | Whether to include input images in response |

Example request:

```json
{
  "init_images": ["<base64-encoded-image>"],
  "prompt": "a photo of a cat with a hat",
  "denoising_strength": 0.75,
  "steps": 20,
  "cfg_scale": 7
}
```

Sources: [modules/api/models.py:115-132](). [modules/api/api.py:492-565]()

### Response Format

The response from `/sdapi/v1/img2img` is similar to the text-to-image response:

| Field | Type | Description |
|-------|------|-------------|
| `images` | array of strings | Base64-encoded generated images |
| `parameters` | object | Copy of the request parameters (input images may be omitted) |
| `info` | string | Generation info |

Sources: [modules/api/models.py:139-142](). [modules/api/api.py:492-565]()

## Model Management API Formats

### Get Models List Request/Response

The `/sdapi/v1/sd-models` endpoint returns a list of available Stable Diffusion models:

Response format:
```json
[
  {
    "title": "Model Title",
    "model_name": "model_name",
    "hash": "1234abcd",
    "sha256": "full_sha256_hash",
    "filename": "path/to/model_file.safetensors",
    "config": "path/to/config.yaml"
  },
  ...
]
```

Sources: [modules/api/models.py:255-262](). [modules/api/api.py:726-728]()

### Model Switch Formats

To unload the current model:
- Endpoint: `/sdapi/v1/unload-checkpoint`
- Method: POST
- Empty request body

To reload the current model:
- Endpoint: `/sdapi/v1/reload-checkpoint`
- Method: POST
- Empty request body

Sources: [modules/api/api.py:654-662]()

## Progress Tracking

The `/sdapi/v1/progress` endpoint can be polled to track the progress of ongoing generation tasks.

Request format:
```json
{
  "skip_current_image": false
}
```

Response format:
```json
{
  "progress": 0.5,
  "eta_relative": 10.5,
  "state": {
    "job": "processing",
    "job_count": 1,
    "job_no": 0,
    "sampling_step": 10,
    "sampling_steps": 20
  },
  "current_image": "<base64-encoded-image>",
  "textinfo": "Step 10/20"
}
```

Sources: [modules/api/models.py:186-195](). [modules/api/api.py:602-628]()

## Script Integration

The API supports both selectable scripts (chosen via `script_name`) and always-on scripts (configured via `alwayson_scripts`).

```mermaid
flowchart TD
    subgraph "Script Processing in API"
        Request[Client Request]
        
        SelectableScript[script_name parameter]
        AlwaysonScripts[alwayson_scripts parameter]
        
        ScriptArgs[script_args]
        AlwaysonArgs[script args in alwayson_scripts]
        
        ScriptInit[Initialize script arguments]
        
        ProcessImage[Process Images]
        
        Request --> SelectableScript
        Request --> AlwaysonScripts
        
        SelectableScript --> |if present| ScriptInit
        ScriptArgs --> ScriptInit
        
        AlwaysonScripts --> |foreach script| ScriptInit
        AlwaysonArgs --> ScriptInit
        
        ScriptInit --> ProcessImage
    end
```

### Selectable Script Format

To use a selectable script, specify:

```json
{
  "script_name": "Script Name",
  "script_args": [arg1, arg2, ...]
}
```

### Always-on Script Format

To use always-on scripts:

```json
{
  "alwayson_scripts": {
    "Script Name 1": {
      "args": [arg1, arg2, ...]
    },
    "Script Name 2": {
      "args": [arg1, arg2, ...]
    }
  }
}
```

Sources: [modules/api/api.py:335-361](). [modules/api/api.py:460-482]()

## Error Handling

API errors are returned in a consistent JSON format:

```json
{
  "error": "ErrorTypeName",
  "detail": "Error details",
  "body": "Request body that caused the error",
  "errors": "Full error message"
}
```

HTTP status codes are used to indicate different errors:
- 400: Bad request (invalid parameters)
- 401: Unauthorized (authentication failed)
- 404: Not found
- 422: Unprocessable entity (validation error)
- 500: Server error

Sources: [modules/api/api.py:167-196]()

## Advanced Request Examples

### Text-to-Image with X/Y/Z Plot Script

```json
{
  "prompt": "a photo of a cat",
  "steps": 20,
  "cfg_scale": 7,
  "width": 512,
  "height": 512,
  "script_name": "X/Y/Z plot",
  "script_args": [
    "Prompt S/R",
    "Steps",
    "Nothing",
    "cat, dog, bird",
    "10, 20, 30",
    "",
    "0",
    "0",
    "1"
  ]
}
```

### Image-to-Image with Loopback Script and GFPGAN

```json
{
  "init_images": ["<base64-encoded-image>"],
  "prompt": "a cat wearing sunglasses",
  "denoising_strength": 0.6,
  "steps": 20,
  "script_name": "Loopback",
  "script_args": [
    3,
    0.6
  ],
  "alwayson_scripts": {
    "GFPGAN": {
      "args": [
        true,
        0.8
      ]
    }
  }
}
```

Sources: [modules/api/api.py:335-361](), [modules/api/api.py:460-482](), [modules/api/api.py:530-553]()

## Task ID System

For long-running operations, you can track progress using task IDs:

1. You can optionally provide a `force_task_id` in your request
2. If not provided, the API generates a unique task ID
3. You can track progress using this ID through the `/sdapi/v1/progress` endpoint

```mermaid
sequenceDiagram
    participant Client
    participant API
    participant TaskQueue as Task Queue System
    participant Processing as Processing Pipeline

    Client->>API: Request with optional force_task_id
    API->>API: Generate task_id if not provided
    API->>TaskQueue: add_task_to_queue(task_id)
    API->>Processing: start_task(task_id)
    Processing->>Processing: Process images
    Client->>API: Poll /progress endpoint
    API->>Client: Return progress information
    Processing->>API: finish_task(task_id)
    API->>Client: Return final result
```

Sources: [modules/api/api.py:433-434](), [modules/api/api.py:465-465](), [modules/api/api.py:476-476](), [modules/api/api.py:483-483]()

---

# Page: Authentication and Security

# Authentication and Security

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [modules/api/api.py](modules/api/api.py)
- [modules/api/models.py](modules/api/models.py)

</details>



This document provides a comprehensive guide to the authentication and security features of the Stable Diffusion Web UI's API. It covers the HTTP Basic Authentication mechanism, URL validation, request filtering, TLS/SSL support, and best practices for securing your API deployment.

For information about API endpoints and usage, see [API Reference](#8) and [API Endpoints](#8.1).

## Authentication System

The Stable Diffusion Web UI API supports HTTP Basic Authentication to protect API access from unauthorized users.

### Enabling Authentication

Authentication is disabled by default and must be explicitly enabled using the `--api-auth` command-line argument when launching the application.

```
python launch.py --api --api-auth="username:password"
```

Multiple credentials can be specified by separating them with commas:

```
python launch.py --api --api-auth="user1:pass1,user2:pass2"
```

Sources: [modules/api/api.py:201-205]()

### Authentication Flow

When authentication is enabled, all API endpoints require valid credentials to be provided in the HTTP request header.

```mermaid
sequenceDiagram
    participant Client
    participant APIRouter as API Router
    participant AuthMiddleware as Auth Middleware
    participant Endpoints as API Endpoints
    
    Client->>APIRouter: HTTP Request
    alt Authentication Enabled
        APIRouter->>AuthMiddleware: Validate Credentials
        AuthMiddleware->>AuthMiddleware: Check username/password
        alt Valid Credentials
            AuthMiddleware->>Endpoints: Forward Request
            Endpoints->>Client: Process & Return Response
        else Invalid Credentials
            AuthMiddleware->>Client: 401 Unauthorized
        end
    else Authentication Disabled
        APIRouter->>Endpoints: Forward Request (No Auth Check)
        Endpoints->>Client: Process & Return Response
    end
```

Sources: [modules/api/api.py:274-284]()

### Implementation Details

Authentication is implemented using FastAPI's dependency injection system and HTTPBasic security scheme:

1. During API initialization, a credentials dictionary is created from `--api-auth` parameters
2. When authentication is enabled, API routes are registered with an authentication dependency
3. The `auth()` method validates user credentials using `compare_digest` for secure string comparison
4. Failed authentication attempts return a 401 status code with a `WWW-Authenticate: Basic` header

Sources: [modules/api/api.py:279-284]()

## URL Security

The API implements URL validation to prevent security risks associated with allowing arbitrary URL requests.

### URL Validation

URL validation prevents unauthorized access to local resources through external URL requests.

```mermaid
flowchart TD
    A[Request with URL] --> B{API Requests Enabled?}
    B -- No --> C[Reject Request]
    B -- Yes --> D{Local Requests Forbidden?}
    D -- No --> E[Process URL Request]
    D -- Yes --> F{URL Points to Local Resource?}
    F -- Yes --> G[Reject Request]
    F -- No --> E
    
    E --> H[Continue Processing]
    C --> I[Return 500 Error]
    G --> J[Return 500 Error]
```

Sources: [modules/api/api.py:58-74](), [modules/api/api.py:77-99]()

### URL Security Features

The API implements several security features for handling external URLs:

1. **External Request Control**: The API can disable all external requests via `api_enable_requests` option
2. **Local Request Protection**: When `api_forbid_local_requests` is enabled, requests to local resources are blocked
3. **URL Verification**: The `verify_url` function analyzes URLs to determine if they point to local or global resources
4. **Custom User Agent**: The API can use a specified user agent for external requests via `api_useragent` option

Sources: [modules/api/api.py:58-83]()

## API Request Logging

The API includes a comprehensive logging system that can be enabled to track all API requests.

### Log Format

When enabled, the API logs include:
- Timestamp
- HTTP status code
- Protocol/version
- HTTP method
- Endpoint path
- Client IP address
- Request duration

Example log entry:
```
API 2023-05-01 12:34:56.789 200 http/1.1 POST /sdapi/v1/txt2img 192.168.1.100 0.4567
```

To enable logging, use the `--api-log` command-line argument:

```
python launch.py --api --api-log
```

Sources: [modules/api/api.py:147-165]()

## Error Handling and Reporting

The API implements robust error handling to provide clear feedback when issues occur.

### Error Response Format

API errors are returned in a standard JSON format:

```json
{
  "error": "ErrorTypeName",
  "detail": "Error details message",
  "body": "Error body content",
  "errors": "Full error string"
}
```

The API uses different error handling strategies based on the error type:
- HTTP exceptions return status code with error detail
- Unexpected exceptions include detailed error information when rich printing is available
- All exceptions are logged for troubleshooting

Sources: [modules/api/api.py:167-196]()

## TLS/SSL Support

The API supports TLS/SSL encryption for secure communications.

### Enabling TLS/SSL

To enable TLS/SSL, provide certificate and key files when launching the application:

```
python launch.py --api --tls-keyfile=key.pem --tls-certfile=cert.pem
```

Sources: [modules/api/api.py:905-916]()

## Server Control Security

The API includes endpoints for controlling the server, which are disabled by default for security reasons.

### Server Control Endpoints

The following server control endpoints are only available when explicitly enabled:

| Endpoint | Function | Description |
|----------|----------|-------------|
| `/sdapi/v1/server-kill` | `kill_webui` | Terminates the application completely |
| `/sdapi/v1/server-restart` | `restart_webui` | Restarts the application |
| `/sdapi/v1/server-stop` | `stop_webui` | Gracefully stops the server |

To enable these endpoints, use the `--api-server-stop` command-line flag:

```
python launch.py --api --api-server-stop
```

Sources: [modules/api/api.py:248-252](), [modules/api/api.py:917-927]()

## API Authentication Integration

The following diagram shows how authentication is integrated into the API route registration process:

```mermaid
classDiagram
    class Api {
        +credentials: dict
        +router: APIRouter
        +app: FastAPI
        +queue_lock: Lock
        +add_api_route(path, endpoint, **kwargs)
        +auth(credentials)
        +launch(server_name, port, root_path)
        +other_api_methods()
    }
    
    class FastAPI {
        +add_api_route()
        +include_router()
    }
    
    class HTTPBasic {
        +__call__()
    }
    
    class HTTPBasicCredentials {
        +username: str
        +password: str
    }
    
    Api --> FastAPI: uses
    Api --> HTTPBasic: depends on
    HTTPBasic --> HTTPBasicCredentials: produces
    Api --> HTTPBasicCredentials: validates
```

Sources: [modules/api/api.py:199-210](), [modules/api/api.py:274-284]()

## Security Best Practices

When deploying the Stable Diffusion Web UI API, consider the following security best practices:

1. **Always enable authentication** in production environments:
   ```
   python launch.py --api --api-auth="secure_username:complex_password"
   ```

2. **Use HTTPS** for all API communications:
   ```
   python launch.py --api --tls-keyfile=key.pem --tls-certfile=cert.pem
   ```

3. **Restrict local requests** to prevent potential SSRF attacks:
   ```
   python launch.py --api --api-forbid-local-requests
   ```

4. **Limit server control** functionality by not enabling `--api-server-stop` unless needed

5. **Enable logging** for auditing API usage:
   ```
   python launch.py --api --api-log
   ```

6. **Consider network-level security** such as:
   - Firewall rules to restrict access to the API port
   - Reverse proxy with additional security features
   - VPN or private network for API access

Sources: [modules/api/api.py:201-205](), [modules/api/api.py:905-916](), [modules/api/api.py:147-165]()

## Command Line Reference

The following table summarizes the security-related command-line arguments:

| Argument | Description |
|----------|-------------|
| `--api-auth` | Enables authentication with specified credentials |
| `--api-log` | Enables API request logging |
| `--api-enable-requests` | Controls whether the API can make outgoing HTTP requests |
| `--api-forbid-local-requests` | Prevents the API from making requests to local resources |
| `--api-useragent` | Sets the User-Agent header for API requests |
| `--tls-keyfile` | Path to SSL key file |
| `--tls-certfile` | Path to SSL certificate file |
| `--api-server-stop` | Enables server control endpoints |

Sources: [modules/api/api.py:201-252](), [modules/api/api.py:905-916]()

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [modules/sd_samplers_kdiffusion.py](modules/sd_samplers_kdiffusion.py)
- [scripts/custom_code.py](scripts/custom_code.py)
- [scripts/img2imgalt.py](scripts/img2imgalt.py)
- [scripts/loopback.py](scripts/loopback.py)
- [scripts/outpainting_mk_2.py](scripts/outpainting_mk_2.py)
- [scripts/poor_mans_outpainting.py](scripts/poor_mans_outpainting.py)
- [scripts/prompt_matrix.py](scripts/prompt_matrix.py)
- [scripts/prompts_from_file.py](scripts/prompts_from_file.py)
- [scripts/sd_upscale.py](scripts/sd_upscale.py)
- [scripts/xyz_grid.py](scripts/xyz_grid.py)
- [test/test_img2img.py](test/test_img2img.py)

</details>



This page documents the advanced features and scripts available in the Stable Diffusion Web UI for power users. These features extend the basic functionality of the interface, allowing for parameter exploration, batch processing, and specialized image generation techniques. For basic UI functionality, see [Web UI Guide](#3), and for information about the extension system itself, see [Extension System](#6).

## 1. X/Y/Z Plot

The X/Y/Z Plot script is one of the most powerful tools in the Stable Diffusion Web UI, enabling users to explore parameter spaces systematically by generating grids of images with varying parameters.

### 1.1 Overview

The X/Y/Z Plot creates a grid where each axis can represent different parameters. This allows you to visualize the impact of changing multiple parameters simultaneously, discovering optimal settings without manual trial and error.

```mermaid
flowchart TD
    Input[User Parameter Selection] --> Setup[Parameter Grid Setup]
    Setup --> Iterate[Iterate Through Parameter Combinations]
    Iterate --> Generate[Process Images]
    Generate --> Grid[Construct Grid Display]
    Grid --> Output[Final Grid Image]
    
    subgraph "Parameter Processing"
        Parse[Parse Parameter Values]
        Ranges[Process Range Notations]
        Apply[Apply Parameters to Processing]
        Parse --> Ranges --> Apply
    end
    
    Setup --> Parameter Processing
    Parameter Processing --> Iterate
```

Sources: [scripts/xyz_grid.py:286-396](), [scripts/xyz_grid.py:537-793]()

### 1.2 Available Parameters

The script supports a wide range of parameters for each axis:

| Parameter Category | Examples | Description |
|-------------------|----------|-------------|
| Basic Parameters | Seed, Steps, CFG Scale | Fundamental generation parameters |
| Sampling Methods | Sampler name, Scheduler | Controls the sampling algorithm |
| Model Settings | Checkpoint name, VAE | Switch between different models |
| Advanced Controls | Sigma adjustments, token merging | Fine-tuning of generation process |
| Size Controls | Width/height | Change dimensions of generated images |

The full list of available parameters is defined in the `axis_options` list in the xyz_grid.py file.

Sources: [scripts/xyz_grid.py:238-283]()

### 1.3 Parameter Syntax

The X/Y/Z Plot script supports several special notations for parameter values:

1. **Ranges**: Use `start-end` to generate a range of values
   - Example: `1-5` generates values 1, 2, 3, 4, 5
   - With step: `1-10(2)` generates 1, 3, 5, 7, 9

2. **Range with count**: Use `start-end[count]` to generate a specific number of values in the range
   - Example: `0.5-1.5[5]` generates 0.5, 0.75, 1.0, 1.25, 1.5

3. **Comma-separated values**: List individual values separated by commas
   - Example: `DPM++ 2M Karras, Euler a, LMS`

```mermaid
flowchart LR
    Input[Raw Input String] --> Parse[Parse Input Format]
    Parse --> Ranges{Contains Range?}
    Parse --> CSV{Contains Comma?}
    Parse --> Value{Single Value}
    
    Ranges --> RangeProc[Process Range]
    RangeProc --> RangeWithStep{Has Step?}
    RangeProc --> RangeWithCount{Has Count?}
    
    RangeWithStep --> GenStep[Generate with Step]
    RangeWithCount --> GenCount[Generate N Values]
    
    CSV --> SplitCSV[Split by Comma]
    Value --> SingleVal[Use as-is]
    
    GenStep --> ConvertType[Convert to Target Type]
    GenCount --> ConvertType
    SplitCSV --> ConvertType
    SingleVal --> ConvertType
    
    ConvertType --> ValidateValues[Validate Values]
    ValidateValues --> ParameterList[Final Parameter List]
```

Sources: [scripts/xyz_grid.py:408-615]()

### 1.4 Usage Examples

**Example 1: Exploring Samplers and CFG Scale**
- X axis: Sampler name
- X values: `Euler a, DPM++ 2M Karras, DPM++ SDE Karras`
- Y axis: CFG Scale
- Y values: `5-9(1)` (generates 5, 6, 7, 8, 9)

**Example 2: Comparing Models and Steps**
- X axis: Checkpoint name
- X values: Select from dropdown or enter names manually
- Y axis: Steps
- Y values: `10-30[5]` (generates 5 evenly spaced values)

**Example 3: Three-dimensional exploration**
- X axis: Sampler name
- Y axis: CFG Scale
- Z axis: Steps
- This will generate separate grids for each Z value

Sources: [scripts/xyz_grid.py:767-777]()

### 1.5 Performance Considerations

The script automatically optimizes the generation order based on resource costs. Parameters that are expensive to change (like switching models) are placed on axes that change less frequently to minimize the overhead.

```mermaid
flowchart TD
    Setup[Process Setup] --> CostCheck{Check Parameter Costs}
    CostCheck --> OrderAxes[Determine Processing Order]
    OrderAxes --> Checkpoint{Contains Checkpoint Change?}
    
    Checkpoint -->|Yes| PlaceOuter[Place as Outermost Loop]
    Checkpoint -->|No| CheckNext[Check Next Expensive Param]
    
    PlaceOuter --> ProcessSamples[Process Images]
    CheckNext --> ProcessSamples
    
    ProcessSamples --> CreateGrid[Assemble Grid]
```

Sources: [scripts/xyz_grid.py:680-704]()

## 2. Prompt-based Scripts

Several advanced scripts focus on manipulating prompts to generate variations systematically.

### 2.1 Prompt Matrix

The Prompt Matrix script allows you to explore combinations of prompt elements by using the `|` delimiter in your prompt.

```mermaid
flowchart TD
    InputPrompt[Prompt with | Delimiters] --> Parse[Parse Prompt Parts]
    Parse --> GenerateCombinations[Generate All Combinations]
    GenerateCombinations --> CreateBatch[Create Processing Batch]
    CreateBatch --> ProcessImages[Process Images]
    ProcessImages --> CreateGrid[Arrange Results in Grid]
    
    subgraph "Example"
        example["a cat | sitting | striped | in garden"]
        combinations["a cat
                      a cat sitting
                      a cat striped
                      a cat in garden
                      a cat sitting striped
                      etc..."]
    end
```

Key features:
- Allows testing multiple prompt elements in combination
- Can place variables at start or end of prompt
- Supports both positive and negative prompts
- Can use different seeds for each variation

Sources: [scripts/prompt_matrix.py:40-108]()

### 2.2 Prompts from File

This script allows batch processing of multiple prompts from a text file or input box.

Key capabilities:
- Process a list of prompts in sequence
- Optionally iterate seed for each prompt
- Support for command-line style arguments within prompts
- Can insert prompt at beginning or end of base prompt

```mermaid
flowchart TD
    Input[File or Textbox Input] --> Parse[Parse Lines]
    Parse --> CommandArgs{Contains --args?}
    
    CommandArgs -->|Yes| ParseArgs[Parse Command Arguments]
    CommandArgs -->|No| UseAsPrompt[Use Line as Prompt]
    
    ParseArgs --> MergeWithBase[Merge with Base Settings]
    UseAsPrompt --> MergeWithBase
    
    MergeWithBase --> ProcessImage[Process Image]
    ProcessImage --> CollectResults[Collect Results]
```

Example file format:
```
a beautiful landscape with mountains
a futuristic city --steps 30 --cfg_scale 8
--prompt "a cat" --negative_prompt "ugly, deformed" --seed 123456
```

Sources: [scripts/prompts_from_file.py:102-191]()

## 3. Image Manipulation Scripts

These scripts provide advanced ways to process and manipulate images.

### 3.1 Loopback

The Loopback script iteratively processes an image through img2img multiple times, feeding each output back as input for the next iteration.

```mermaid
flowchart TD
    InitialImage[Initial Image] --> SetParams[Set Initial Parameters]
    SetParams --> Loop[Process Loop]
    Loop --> Generate[Generate Image]
    Generate --> AdjustStrength[Adjust Denoising Strength]
    AdjustStrength --> NextIteration{More Iterations?}
    
    NextIteration -->|Yes| UpdateInput[Use Output as New Input]
    UpdateInput --> Loop
    
    NextIteration -->|No| FinalResult[Final Result]
```

Key features:
- Control number of iterations
- Adjustable denoising strength curve (Aggressive, Linear, Lazy)
- Option to use different seeds for each iteration
- Can append interrogated prompts at each step (CLIP or DeepBooru)

This is particularly useful for gradually transforming an image while maintaining its overall structure.

Sources: [scripts/loopback.py:10-140]()

### 3.2 SD Upscale

SD Upscale provides an intelligent way to upscale images while maintaining fine detail using Stable Diffusion.

```mermaid
flowchart TD
    InputImage[Input Image] --> InitialUpscale[Initial Upscale]
    InitialUpscale --> SplitTiles[Split Into Tiles]
    SplitTiles --> ProcessTiles[Process Each Tile]
    ProcessTiles --> CombineTiles[Recombine Tiles]
    CombineTiles --> FinalImage[Final Upscaled Image]
```

Key features:
- Initial upscaling with traditional methods (Lanczos, etc.)
- Processes image in overlapping tiles
- Reprocesses each tile through Stable Diffusion
- Seamlessly recombines tiles for final result

This produces higher quality upscales than traditional methods alone, especially for artistic images.

Sources: [scripts/sd_upscale.py:12-101]()

### 3.3 Outpainting

Two implementations of outpainting are available:

1. **Outpainting mk2**: Advanced implementation with noise matching for seamless expansion
   - Analyzes existing image to match noise statistics
   - Controls for color variation and noise detail
   - Multiple expansion directions simultaneously

2. **Poor Man's Outpainting**: Simpler implementation
   - Expands canvas in selected directions
   - Uses standard inpainting to fill new areas
   - Various options for masked content filling

```mermaid
flowchart TD
    InputImage[Input Image] --> ExpandCanvas[Expand Canvas]
    ExpandCanvas --> CreateMask[Create Mask for New Areas]
    CreateMask --> PrepareNoise{Implementation Type}
    
    PrepareNoise -->|Outpainting mk2| MatchNoise[Match Noise to Original]
    PrepareNoise -->|Poor Man's| SimpleMask[Simple Masked Inpainting]
    
    MatchNoise --> ProcessOutpaint[Process Through SD]
    SimpleMask --> ProcessOutpaint
    
    ProcessOutpaint --> CombineResults[Combine with Original]
```

Both methods allow expansion of images beyond their original boundaries, useful for extending backgrounds or adding content around existing images.

Sources: [scripts/outpainting_mk_2.py:15-295](), [scripts/poor_mans_outpainting.py:12-146]()

### 3.4 Img2img Alternative

This script provides an alternative approach to img2img that offers more control over the noise used in the denoising process.

Key features:
- Attempts to find the "correct" noise for an image
- Allows blending between matched noise and random noise
- Controls for CFG scale during noise matching
- Option for sigma adjustment in noise finding

This can produce more predictable results when trying to maintain specific aspects of the original image.

Sources: [scripts/img2imgalt.py:14-218]()

## 4. Custom Scripting

### 4.1 Custom Code Script

For the ultimate flexibility, the Custom Code script allows running Python code directly within the web UI.

```mermaid
flowchart TD
    Code[Custom Python Code] --> Parse[Parse Code]
    Parse --> Wrap[Wrap in Function]
    Wrap --> Execute[Execute Code]
    Execute --> ReturnResults[Return Results]
    
    subgraph "Safety"
        note["Requires --allow-code flag
              to be enabled"]
    end
```

Example usage:
```python
from modules.processing import process_images

p.width = 768
p.height = 768
p.batch_size = 2
p.steps = 10

return process_images(p)
```

The script has access to the processing object `p` and can modify any parameters before processing.

Sources: [scripts/custom_code.py:10-90]()

### 4.2 Creating Custom Scripts

Users can create their own scripts by extending the `Script` class from `modules.scripts`.

A minimal script requires:
1. A `title()` method that returns the script name
2. A `ui()` method that defines the user interface
3. A `run()` method that executes the script logic

```mermaid
flowchart TD
    Create[Create Script Class] --> Implement[Implement Required Methods]
    Implement --> Title[title(): Return Script Name]
    Implement --> UI[ui(): Define Interface Components]
    Implement --> Run[run(): Implement Logic]
    Implement --> Show[show(): Control Visibility]
    
    UI --> Components[Create Gradio Components]
    Run --> Process[Process Images with Modified Parameters]
    Show --> Context{Show in txt2img, img2img, or both}
```

Scripts are automatically detected and loaded from the `scripts` directory when the web UI starts.

Sources: [scripts/xyz_grid.py:415-536](), [scripts/prompt_matrix.py:40-59]()

## 5. Advanced Sampler Settings

Many advanced scripts allow fine-tuning of the sampling process through specialized parameters.

```mermaid
flowchart TD
    Samplers[Available Samplers] --> Standard[Standard Parameters]
    Samplers --> Advanced[Advanced Parameters]
    
    Standard --> Steps[Steps]
    Standard --> CFG[CFG Scale]
    Standard --> Seed[Seed]
    
    Advanced --> SigmaMin[Sigma Min/Max]
    Advanced --> SChurn[S Churn]
    Advanced --> SNoise[S Noise]
    Advanced --> Scheduler[Scheduler Type]
    Advanced --> ETA[ETA Value]
```

Key advanced parameters:
- **Sigma parameters**: Control noise schedule
- **S Churn, S Noise**: Fine-tune noise behavior in certain samplers
- **Scheduler type**: Different noise scheduling algorithms
- **CLIP skip**: Controls how many layers of CLIP to skip

These parameters are particularly accessible through the X/Y/Z plot script, allowing systematic exploration of their effects.

Sources: [scripts/xyz_grid.py:238-283](), [modules/sd_samplers_kdiffusion.py:36-46]()

## Conclusion

The advanced features in Stable Diffusion Web UI provide powerful tools for experienced users to push the capabilities of image generation beyond basic usage. By combining these scripts with an understanding of the underlying parameters, users can achieve highly specific and controlled results.

---

# Page: X/Y/Z Plot

# X/Y/Z Plot

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [modules/sd_samplers_kdiffusion.py](modules/sd_samplers_kdiffusion.py)
- [scripts/xyz_grid.py](scripts/xyz_grid.py)

</details>



The X/Y/Z Plot is an advanced script in Stable Diffusion Web UI that enables systematic parameter exploration by generating grids of images with controlled variations. This powerful feature allows users to compare how different parameter values affect image generation outcomes, making it invaluable for finding optimal settings and understanding parameter relationships.

## Overview

The X/Y/Z Plot creates a structured visualization where:
- X-axis: Horizontal variation of a chosen parameter
- Y-axis: Vertical variation of a different parameter
- Z-axis: Multiple grids, each representing a different value of a third parameter

This method allows for efficient experimentation with up to three different parameters simultaneously, showing their combined effects on image generation outcomes.

```mermaid
flowchart TD
    subgraph "X/Y/Z Plot Structure"
        Z1[Z Axis Value 1] --- XY1[X/Y Grid 1]
        Z2[Z Axis Value 2] --- XY2[X/Y Grid 2]
        Z3[Z Axis Value 3] --- XY3[X/Y Grid 3]
        
        subgraph "X/Y Grid"
            x1y1[X1,Y1] --- x2y1[X2,Y1] --- x3y1[X3,Y1]
            x1y2[X1,Y2] --- x2y2[X2,Y2] --- x3y2[X3,Y2]
            x1y3[X1,Y3] --- x2y3[X2,Y3] --- x3y3[X3,Y3]
            
            x1y1 --- x1y2 --- x1y3
            x2y1 --- x2y2 --- x2y3
            x3y1 --- x3y2 --- x3y3
        end
    end
```

Sources: [scripts/xyz_grid.py:287-396]()

## Available Parameters

The X/Y/Z Plot script supports a wide range of parameters that can be varied along each axis:

| Category | Parameters |
|----------|------------|
| Seed Control | Seed, Variation seed, Variation strength |
| Steps & Sampling | Steps, Samplers, CFG Scale, Scheduler type |
| Model Control | Checkpoint name, VAE, Clip skip |
| Prompt Manipulation | Prompt S/R (search/replace), Prompt order |
| Denoising Parameters | Denoising strength, Sigma values, Eta |
| Refinement | Refiner checkpoint, Refiner switch at |
| Size & Scaling | Size, Upscalers (hires) |
| Additional Features | Face restore, Token merging ratio |

Sources: [scripts/xyz_grid.py:238-284]()

## System Architecture

The X/Y/Z Plot is implemented as a Script class that integrates with the main Web UI's script system. Here's how it connects to the larger system:

```mermaid
flowchart TD
    WebUI[Web UI Interface] --> ScriptSystem[Script System]
    ScriptSystem --> XYZPlot[X/Y/Z Plot Script]
    
    XYZPlot --> AxisOptions[AxisOption Classes]
    XYZPlot --> GridGeneration[Grid Generation Function]
    
    AxisOptions --> Parameters[Parameter Definitions]
    
    GridGeneration --> Processing[Image Processing]
    GridGeneration --> ImageGrid[Image Grid Assembly]
    
    Processing --> Sampler[SD Samplers]
    Processing --> Models[SD Models]
    
    subgraph "Processing Workflow"
        ParameterParsing[Parameter Parsing]
        ProcessOptimization[Processing Order Optimization]
        CellProcessing[Cell-by-Cell Processing]
        GridAssembly[Grid Assembly]
        
        ParameterParsing --> ProcessOptimization --> CellProcessing --> GridAssembly
    end
    
    XYZPlot --> ProcessingWorkflow
```

Sources: [scripts/xyz_grid.py:415-448](), [scripts/xyz_grid.py:287-396]()

## Usage

### Setting Up an X/Y/Z Plot

1. **Select Axis Types**: Choose which parameter to vary for each axis (X, Y, Z)
2. **Specify Values**: Enter the values to use for each parameter:
   - Comma-separated lists: `1, 2, 3, 4`
   - Ranges with step size: `1-10(1)` (from 1 to 10 with step size 1)
   - Ranges with count: `1-10[5]` (5 evenly spaced values between 1 and 10)
3. **Configure Options**:
   - Draw legend: Add parameter labels to the grid
   - Keep/vary seeds: Control seed behavior across the grid
   - Include sub-images/grids: Control which output images are kept

Sources: [scripts/xyz_grid.py:419-457]()

### Value Format Examples

| Format Type | Example | Result |
|-------------|---------|--------|
| Simple list | `1, 2, 3` | Three values: 1, 2, 3 |
| Range with step | `1-5(1)` | Five values: 1, 2, 3, 4, 5 |
| Range with count | `1-10[5]` | Five values: 1, 3.25, 5.5, 7.75, 10 |
| Checkpoint list | `model1, model2` | Two checkpoint models |
| Prompt S/R | `cat, dog` | Replace "cat" with "dog" in prompt |

Sources: [scripts/xyz_grid.py:547-615]()

## Internal Workings

### 1. Grid Generation Process

The X/Y/Z Plot system follows this process to create image grids:

```mermaid
sequenceDiagram
    participant User
    participant UI as X/Y/Z Plot UI
    participant Script as Script Class
    participant Process as Processing
    participant Grid as Grid Generator
    
    User->>UI: Select axis parameters
    User->>UI: Input axis values
    User->>UI: Configure options
    User->>UI: Start generation
    
    UI->>Script: Pass inputs to run()
    Script->>Script: Parse axis values
    Script->>Script: Optimize processing order
    
    loop For each Z value
        loop For each Y value
            loop For each X value
                Script->>Process: Process cell with parameters
                Process-->>Script: Return processed image
            end
        end
        Script->>Grid: Create X/Y grid for this Z
    end
    
    Script->>Grid: Create final Z grid
    Grid-->>UI: Return composite grid image
    UI-->>User: Display result
```

Sources: [scripts/xyz_grid.py:538-817](), [scripts/xyz_grid.py:287-396]()

### 2. Parameter Application System

The script uses a flexible system for applying parameter values:

```mermaid
flowchart LR
    AxisInfo[AxisInfo Object] --> |contains| ParamType[Parameter Type]
    AxisInfo --> |contains| Values[Parameter Values]
    
    ParamType --> |has| ApplyFunc[Apply Function]
    ApplyFunc --> |modifies| ProcessingObj[Processing Object]
    
    subgraph "Processing Cell"
        CopyProcess[Copy Processing Obj]
        ApplyX[Apply X Parameter]
        ApplyY[Apply Y Parameter]
        ApplyZ[Apply Z Parameter]
        RunProcess[Run Processing]
        
        CopyProcess --> ApplyX --> ApplyY --> ApplyZ --> RunProcess
    end
```

Sources: [scripts/xyz_grid.py:30-197](), [scripts/xyz_grid.py:707-728]()

### 3. Processing Optimization

The system optimizes processing order based on parameter "cost" (computational expense):

- High-cost parameters (like changing model checkpoints) are placed in outer loops
- Low-cost parameters are placed in inner loops
- This minimizes expensive operations (like loading models) during generation

For example, when varying checkpoint (high cost), CFG scale (low cost), and steps (medium cost), the system will process in this order:
1. Loop through checkpoint values (outer loop)
2. For each checkpoint, loop through step values
3. For each step, loop through CFG scale values (inner loop)

Sources: [scripts/xyz_grid.py:683-703]()

## Examples of Parameter Usage

### Sampler Comparison

Setting up a grid to compare different samplers:
- X-axis: `Sampler` with values `Euler a, DPM++ 2M, DPM++ SDE`
- Y-axis: `Steps` with values `20, 30, 40`
- Z-axis: `CFG Scale` with values `7, 10, 13`

This creates a visualization showing how different samplers perform at different step counts and CFG scales.

### Prompt Exploration

For exploring variations in prompt:
- X-axis: `Prompt S/R` with values `cat, dog, bird`
- Y-axis: `CFG Scale` with values `5-11(2)` (5, 7, 9, 11)
- Z-axis: `Nothing` (single grid)

This setup will replace "cat" in the prompt with each animal and show the results at different CFG scales.

### Model Comparison

For comparing different models and VAEs:
- X-axis: `Checkpoint name` with values for different models
- Y-axis: `VAE` with values `Automatic, None, vae1`
- Z-axis: `Steps` with values `20, 40`

This creates multiple grids showing how different model+VAE combinations perform at different step counts.

Sources: [scripts/xyz_grid.py:238-284]()

## Technical Implementation Details

### AxisOption Class

The `AxisOption` class is the foundation of the X/Y/Z Plot system, defining how parameters can be varied and applied:

```
AxisOption(
    label,            # Display name 
    type,             # Data type (int, float, str)
    apply,            # Function to apply value to processing
    format_value,     # How to format for display
    confirm,          # Validation function
    cost,             # Computational cost (for optimization)
    choices,          # Available choices function
    prepare           # Value preparation function
)
```

Sources: [scripts/xyz_grid.py:214-223]()

### Cell Processing

Each cell in the grid undergoes these steps:
1. Copy the original processing object
2. Apply X, Y, Z parameter values using their respective apply functions
3. Adjust seed if seed variation is enabled
4. Process the image with the modified parameters
5. Store the result in the appropriate position in the grid

Sources: [scripts/xyz_grid.py:707-728]()

### Grid Assembly

The final output consists of:
1. Individual X/Y grids for each Z value
2. A main grid containing all Z-value grids
3. Optional legends showing parameter values
4. Optional individual images for each cell

The system automatically handles grid margins, annotations, and the assembly of sub-grids into the final output.

Sources: [scripts/xyz_grid.py:287-396]()

## Advanced Features

### Value Range Syntax

The script supports advanced syntax for specifying parameter ranges:

- Integer ranges with step: `1-10(2)` (1, 3, 5, 7, 9)
- Float ranges with step: `0.1-0.5(0.1)` (0.1, 0.2, 0.3, 0.4, 0.5)
- Ranges with count: `1-100[5]` (evenly divides into 5 values)
- Permutations: For `Prompt order`, it generates all permutations of the provided values

Sources: [scripts/xyz_grid.py:408-413](), [scripts/xyz_grid.py:560-605]()

### Seed Behavior Control

The script offers fine-grained control over seeds:
- `Keep -1 for seeds`: Maintains -1 seed value (random each generation)
- `Vary seeds for X/Y/Z`: Changes seeds along specific axes
- Fixed seeds: Automatically assigns reproducible seeds to all grid cells

These options allow balancing between consistency and diversity in the grid.

Sources: [scripts/xyz_grid.py:642-646](), [scripts/xyz_grid.py:719-725]()

### Processing Optimization

The system analyzes parameter costs to optimize processing order, particularly important for:
- Model checkpoints (highest cost - requires loading new model)
- VAE changes (high cost)
- Sampler changes (medium cost)
- Simple numerical parameters (low cost)

This optimization can dramatically reduce generation time for grids with expensive parameters.

Sources: [scripts/xyz_grid.py:683-703]()

## Summary

The X/Y/Z Plot system is a powerful tool for exploring Stable Diffusion parameters through systematic visualization. It allows for:

1. Comparing up to three different parameters simultaneously
2. Visualizing parameter interactions and their effects on outputs
3. Efficiently finding optimal settings for specific generation goals
4. Understanding how different models, samplers, and settings interact

The flexible implementation supports a wide range of parameters and value formats, making it one of the most versatile tools for systematic image generation experimentation.

---

# Page: Other Advanced Scripts

# Other Advanced Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/custom_code.py](scripts/custom_code.py)
- [scripts/img2imgalt.py](scripts/img2imgalt.py)
- [scripts/loopback.py](scripts/loopback.py)
- [scripts/outpainting_mk_2.py](scripts/outpainting_mk_2.py)
- [scripts/poor_mans_outpainting.py](scripts/poor_mans_outpainting.py)
- [scripts/prompt_matrix.py](scripts/prompt_matrix.py)
- [scripts/prompts_from_file.py](scripts/prompts_from_file.py)
- [scripts/sd_upscale.py](scripts/sd_upscale.py)
- [test/test_img2img.py](test/test_img2img.py)

</details>



This page documents the specialized scripts available in the Stable Diffusion Web UI that provide advanced functionality beyond basic image generation. These scripts extend the core functionality to enable specialized workflows such as prompt matrices, outpainting, loopback processing, and more. For information about the X/Y/Z Plot script, see [X/Y/Z Plot](#9.1).

## Script Architecture Overview

Advanced scripts in the WebUI are based on the script system described in [Script Architecture](#6.1). Each script inherits from the `Script` base class and implements specific methods to integrate with the UI and process images.

```mermaid
flowchart TB
    subgraph "Advanced Scripts System"
        direction TB
        ScriptBase[scripts.py: Script]
        ScriptRunner[scripts.py: ScriptRunner]
        
        subgraph "Prompt Manipulation"
            PromptMatrix[prompt_matrix.py: Script]
            PromptsFromFile[prompts_from_file.py: Script]
        end
        
        subgraph "Iterative Processing"
            Loopback[loopback.py: Script]
            SDUpscale[sd_upscale.py: Script]
        end
        
        subgraph "Canvas Expansion"
            OutpaintingMk2[outpainting_mk_2.py: Script]
            PoorMansOutpainting[poor_mans_outpainting.py: Script]
        end
        
        subgraph "Alternative Processing"
            Img2ImgAlt[img2imgalt.py: Script]
            CustomCode[custom_code.py: Script]
        end
    end

    ScriptBase --> PromptMatrix
    ScriptBase --> PromptsFromFile
    ScriptBase --> Loopback
    ScriptBase --> SDUpscale
    ScriptBase --> OutpaintingMk2
    ScriptBase --> PoorMansOutpainting
    ScriptBase --> Img2ImgAlt
    ScriptBase --> CustomCode
    
    ScriptRunner -- runs --> PromptMatrix
    ScriptRunner -- runs --> PromptsFromFile
    ScriptRunner -- runs --> Loopback
    ScriptRunner -- runs --> SDUpscale
    ScriptRunner -- runs --> OutpaintingMk2
    ScriptRunner -- runs --> PoorMansOutpainting
    ScriptRunner -- runs --> Img2ImgAlt
    ScriptRunner -- runs --> CustomCode

    WebUI[Web UI] --> ScriptRunner
    Processing[processing.py] <--> ScriptRunner
```

Sources: [scripts/prompt_matrix.py:40-108](), [scripts/prompts_from_file.py:110-191](), [scripts/loopback.py:10-140](), [scripts/sd_upscale.py:12-101](), [scripts/outpainting_mk_2.py:121-295](), [scripts/poor_mans_outpainting.py:12-146](), [scripts/img2imgalt.py:121-218](), [scripts/custom_code.py:38-90]()

## Prompt Manipulation Scripts

### Prompt Matrix

The Prompt Matrix script generates multiple images by combining different parts of a prompt separated by the pipe (`|`) character. It creates a grid of images showing all possible combinations.

#### Parameters

| Parameter | Description |
|-----------|-------------|
| Put variable parts at start of prompt | When enabled, places variations at the beginning of the prompt rather than after the base prompt |
| Use different seed for each picture | When enabled, uses a different seed for each generated image |
| Select prompt | Choose whether to apply the matrix to the positive or negative prompt |
| Select joining char | Choose between comma or space as the delimiter for joining prompt parts |
| Grid margins | Sets the margin size in pixels between images in the resulting grid |

#### Usage Example

With the prompt `a cat | on a beach | wearing sunglasses`, the script will generate:
- a cat
- a cat on a beach
- a cat wearing sunglasses
- a cat on a beach wearing sunglasses

```mermaid
flowchart TD
    Input["Prompt: 'a cat | on a beach | wearing sunglasses'"]
    Split["Split by '|' into parts"]
    Combine["Generate all combinations"]
    Process["Process images"]
    Grid["Create grid of results"]
    
    Input --> Split
    Split --> |"Base: 'a cat'\nPart 1: 'on a beach'\nPart 2: 'wearing sunglasses'"| Combine
    Combine --> |"4 prompts"| Process
    Process --> |"4 images"| Grid
    
    subgraph "Generated Prompts"
        P1["a cat"]
        P2["a cat, on a beach"]
        P3["a cat, wearing sunglasses"]
        P4["a cat, on a beach, wearing sunglasses"]
    end
    
    Combine --> P1
    Combine --> P2
    Combine --> P3
    Combine --> P4
```

Sources: [scripts/prompt_matrix.py:40-108]()

### Prompts from File

This script allows generating images from a list of prompts provided in a file or textbox, with optional command-line style parameters for each prompt.

#### Parameters

| Parameter | Description |
|-----------|-------------|
| Iterate seed every line | When enabled, incrementally changes the seed for each line |
| Use same random seed for all lines | When enabled, uses the same random seed across all prompts |
| Insert prompts at the | Choose whether to insert file prompts at the start or end of the base prompt |
| List of prompt inputs | Text area for entering multiple prompts, one per line |

#### Command-line Style Parameters

The script supports command-line style parameters in each prompt line using `--parameter value` syntax:

```
a cat --steps 20 --cfg_scale 7
a dog --width 768 --height 512
```

Supported parameters include:
- `--prompt`, `--negative_prompt`
- `--steps`, `--cfg_scale`, `--seed`
- `--width`, `--height`, `--batch_size`
- `--sampler_name`, `--tiling`
- And many others (see [scripts/prompts_from_file.py:35-59]())

```mermaid
flowchart TD
    Input["Prompt file/textbox with\nmultiple lines"]
    Parse["Parse each line\nfor prompts and parameters"]
    Process["Process each prompt line\nas separate job"]
    Output["Combined output\nwith all images"]
    
    Input --> Parse
    Parse --> Process
    Process --> Output
    
    subgraph "Parameter Processing"
        CmdArgs["cmdargs() function\nparses --parameter syntax"]
        TagFunction["Process specific tags\nwith appropriate functions"]
        CmdArgs --> TagFunction
        TagFunction --> |"Setup processing parameters"| Process
    end
    
    subgraph "Prompt Integration"
        BasePrompt["Base prompt from UI"]
        FilePrompt["Prompt from file"]
        Position["Insertion position\n(start/end)"]
        
        BasePrompt --> Combine
        FilePrompt --> Combine
        Position --> Combine
        Combine --> |"Final prompt"| Process
    end
```

Sources: [scripts/prompts_from_file.py:35-191]()

## Iterative Processing Scripts

### Loopback

The Loopback script uses an img2img iterative approach, feeding the output of each generation back into the next as the input image. This allows for progressive refinement of an image over multiple iterations.

#### Parameters

| Parameter | Description |
|-----------|-------------|
| Loops | Number of iterations to perform |
| Final denoising strength | Target denoising strength for the final iteration |
| Denoising strength curve | Controls how the denoising strength changes over iterations |
| Append interrogated prompt | Optionally append AI-generated tags at each iteration |

```mermaid
flowchart LR
    InitialImage["Initial Image"]
    Process1["Process with\nInitial Strength"]
    Process2["Process with\nNew Strength"]
    ProcessN["Process with\nFinal Strength"]
    FinalImage["Final Image"]
    
    InitialImage --> Process1
    Process1 --> |"Output becomes\nnew input"| Process2
    Process2 --> |"..."| ProcessN
    ProcessN --> FinalImage
    
    subgraph "Denoising Strength Calculation"
        InitialStrength["Initial Denoising Strength"]
        ProgressCalculation["Progress = loop / (loops-1)"]
        CurveApplication["Apply selected curve\n(Linear/Aggressive/Lazy)"]
        FinalStrength["Calculated Strength\nfor Current Loop"]
        
        InitialStrength --> ProgressCalculation
        ProgressCalculation --> CurveApplication
        CurveApplication --> FinalStrength
        FinalStrength --> |"Used in"| Process2
    end
```

Sources: [scripts/loopback.py:10-140]()

### SD Upscale

This script upscales images by dividing them into tiles, processing each tile with img2img, and then combining them back into a single high-resolution image.

#### Parameters

| Parameter | Description |
|-----------|-------------|
| Tile overlap | Overlap between tiles in pixels (higher values reduce seams) |
| Scale Factor | How much to upscale the image (1.0-4.0) |
| Upscaler | Which upscaler to use for the initial upscaling |

```mermaid
flowchart TD
    InitialImage["Initial Image"]
    UpscaleImage["Upscale with selected upscaler"]
    SplitTiles["Split into overlapping tiles"]
    ProcessTiles["Process each tile with img2img"]
    CombineTiles["Combine processed tiles"]
    FinalImage["Final Upscaled Image"]
    
    InitialImage --> UpscaleImage
    UpscaleImage --> SplitTiles
    SplitTiles --> ProcessTiles
    ProcessTiles --> CombineTiles
    CombineTiles --> FinalImage
    
    subgraph "Tile Processing System"
        CreateGrid["images.split_grid()\nSplits image into tiles with overlap"]
        BatchProcess["Process tiles in batches"]
        ReplaceWithResult["Replace tiles with processed results"]
        CombineGrid["images.combine_grid()\nReassembles tiles into final image"]
        
        CreateGrid --> BatchProcess
        BatchProcess --> ReplaceWithResult
        ReplaceWithResult --> CombineGrid
    end
```

Sources: [scripts/sd_upscale.py:12-101]()

## Canvas Expansion Scripts

### Outpainting Mk 2

A sophisticated outpainting script that expands an image beyond its original boundaries by generating content in the extended areas. This version uses advanced noise matching techniques to create seamless extensions.

#### Parameters

| Parameter | Description |
|-----------|-------------|
| Pixels to expand | Number of pixels to add in selected directions |
| Mask blur | Amount of blur to apply to the mask (affecting the transition) |
| Outpainting direction | Which sides to expand (left, right, up, down) |
| Fall-off exponent | Controls detail preservation (lower values = higher detail) |
| Color variation | Amount of color randomness in the generated areas |

```mermaid
flowchart TD
    InitialImage["Initial Image"]
    ExpandCanvas["Expand canvas in selected directions"]
    CreateMask["Create mask for expanded areas"]
    MatchNoise["Generate matched noise\nfor masked areas"]
    ProcessImage["Process with img2img"]
    FinalImage["Expanded Image"]
    
    InitialImage --> ExpandCanvas
    ExpandCanvas --> CreateMask
    CreateMask --> MatchNoise
    MatchNoise --> ProcessImage
    ProcessImage --> FinalImage
    
    subgraph "Noise Matching Process"
        FFTOriginal["Apply FFT to windowed image"]
        GetStats["Extract feature statistics"]
        CreateNoisePattern["Create noise with matched statistics"]
        HistogramMatching["Match histogram with original"]
        CombineWithMask["Combine original + noise based on mask"]
        
        FFTOriginal --> GetStats
        GetStats --> CreateNoisePattern
        CreateNoisePattern --> HistogramMatching
        HistogramMatching --> CombineWithMask
    end
```

Sources: [scripts/outpainting_mk_2.py:16-117](), [scripts/outpainting_mk_2.py:121-295]()

### Poor Man's Outpainting

A simpler outpainting implementation that expands the canvas and uses standard inpainting to fill the new areas.

#### Parameters

| Parameter | Description |
|-----------|-------------|
| Pixels to expand | Number of pixels to add in selected directions |
| Mask blur | Amount of blur to apply to the mask |
| Masked content | How to fill the masked area initially |
| Outpainting direction | Which sides to expand (left, right, up, down) |

The key difference between this and Outpainting Mk 2 is that this script doesn't use specialized noise matching techniques, making it simpler but potentially less seamless.

```mermaid
flowchart TD
    InitialImage["Initial Image"]
    ExpandCanvas["Expand canvas in selected directions"]
    CreateMask["Create mask for expanded areas"]
    SplitGrid["Split into grid tiles"]
    ProcessTiles["Process only tiles that contain new areas"]
    CombineTiles["Combine processed tiles"]
    FinalImage["Expanded Image"]
    
    InitialImage --> ExpandCanvas
    ExpandCanvas --> CreateMask
    CreateMask --> SplitGrid
    SplitGrid --> ProcessTiles
    ProcessTiles --> CombineTiles
    CombineTiles --> FinalImage
```

Sources: [scripts/poor_mans_outpainting.py:12-146]()

## Alternative Processing Scripts

### img2img Alternative Test

This script provides an alternative approach to img2img processing, attempting to find the noise that would generate the input image and then adjusting it to create variations.

#### Parameters

| Parameter | Description |
|-----------|-------------|
| Override Sampling method | Force using Euler sampler |
| Original prompt/negative prompt | Prompts used for finding the noise of the input image |
| Decode steps | Number of steps for the noise finding process |
| Decode CFG scale | CFG scale for the noise finding process |
| Randomness | Blend between found noise and random noise |
| Sigma adjustment | Alternative approach for finding noise |

```mermaid
flowchart TD
    InputImage["Input Image"]
    FindNoise["Find noise that would generate this image"]
    BlendNoise["Blend with random noise based on randomness parameter"]
    Process["Process with regular sampler"]
    OutputImage["Output Image"]
    
    InputImage --> FindNoise
    FindNoise --> BlendNoise
    BlendNoise --> Process
    Process --> OutputImage
    
    subgraph "Noise Finding Methods"
        StandardMethod["find_noise_for_image()"]
        SigmaAdjustment["find_noise_for_image_sigma_adjustment()"]
        
        SigmaAdjustmentCheckbox["Sigma adjustment checkbox"]
        SigmaAdjustmentCheckbox --> |"If checked"| SigmaAdjustment
        SigmaAdjustmentCheckbox --> |"If unchecked"| StandardMethod
        StandardMethod --> BlendNoise
        SigmaAdjustment --> BlendNoise
    end
    
    subgraph "Cache System"
        NoiseCache["Store noise in cache"]
        CheckCache["Check if parameters match cached values"]
        
        FindNoise --> NoiseCache
        CheckCache --> |"If match found"| BlendNoise
        CheckCache --> |"If no match"| FindNoise
    end
```

Sources: [scripts/img2imgalt.py:14-118](), [scripts/img2imgalt.py:121-218]()

### Custom Code

This script allows executing custom Python code to create custom workflows. This is only available if the `--allow-code` option is enabled when launching the WebUI.

#### Parameters

| Parameter | Description |
|-----------|-------------|
| Python code | Text area for entering custom Python code |
| Indent level | Number of spaces to use for indentation |

#### Example Code

```python
from modules.processing import process_images

p.width = 768
p.height = 768
p.batch_size = 2
p.steps = 10

return process_images(p)
```

```mermaid
flowchart TD
    CodeInput["Python Code Input"]
    ModuleCreation["Create Module Context"]
    IndentCode["Apply Indentation"]
    ExecuteCode["Execute Code with Return Value"]
    HandleResult["Handle Result"]
    
    CodeInput --> IndentCode
    IndentCode --> ModuleCreation
    ModuleCreation --> ExecuteCode
    ExecuteCode --> HandleResult
    
    subgraph "Execution Environment"
        CreateModule["Create ModuleType('testmodule')"]
        InjectGlobals["Inject globals() into module dict"]
        AddProcessingObj["Add 'p' parameter to module"]
        AddDisplayFunction["Add display() function"]
        
        CreateModule --> InjectGlobals
        InjectGlobals --> AddProcessingObj
        AddProcessingObj --> AddDisplayFunction
    end
    
    HandleResult --> |"Return Processed result"| End["Return to UI"]
```

Sources: [scripts/custom_code.py:38-90]()

## Advanced Script Usage Tips

1. **Combining Scripts**: Most advanced scripts cannot be used simultaneously, as they each take control of the processing pipeline.

2. **Best Practices**:
   - For Outpainting: Higher overlap values and more steps generally produce better results.
   - For SD Upscale: Match tile size to your source image aspect ratio for best results.
   - For Loopback: Start with a low denoising strength and use the "Linear" curve for most predictable results.
   - For Prompt Matrix: Use short variations to keep the grid manageable.

3. **Performance Considerations**:
   - Scripts like SD Upscale and Outpainting process multiple tiles/areas, increasing processing time.
   - Loopback multiplies generation time by the number of loops.
   - Prompt Matrix exponentially increases generation time based on the number of variations.

4. **API Compatibility**: Most of these scripts can also be used through the API, as shown in the test file for SD Upscale:

Sources: [test/test_img2img.py:65-68]()

---

# Page: Custom Scripting

# Custom Scripting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [extensions-builtin/extra-options-section/scripts/extra_options_section.py](extensions-builtin/extra-options-section/scripts/extra_options_section.py)
- [modules/config_states.py](modules/config_states.py)
- [modules/extensions.py](modules/extensions.py)
- [modules/scripts.py](modules/scripts.py)
- [modules/sd_samplers_kdiffusion.py](modules/sd_samplers_kdiffusion.py)
- [modules/shared_options.py](modules/shared_options.py)
- [modules/ui_common.py](modules/ui_common.py)
- [modules/ui_extensions.py](modules/ui_extensions.py)
- [modules/ui_settings.py](modules/ui_settings.py)
- [scripts/xyz_grid.py](scripts/xyz_grid.py)

</details>



This page explains how to create custom scripts to extend the functionality of Stable Diffusion Web UI. Custom scripts allow you to add new features to the interface without modifying core code, making your additions maintainable across updates.

For information about using the built-in scripts like X/Y/Z Plot, see [Advanced Features](#9) and [X/Y/Z Plot](#9.1). If you want to learn about extension development, refer to [Extension System](#6).

## 1. Script System Overview

The Stable Diffusion Web UI includes a flexible scripting system that allows developers to add custom functionality. Scripts can either be standalone or part of an extension. There are two main types of scripts:

1. **Selectable Scripts**: These appear in the Scripts dropdown in the txt2img and img2img interfaces, allowing users to select them when needed
2. **AlwaysOn Scripts**: These run for every generation, providing background functionality without requiring user selection

```mermaid
flowchart TD
    A[Script System]
    A --> B[Selectable Scripts]
    A --> C[AlwaysOn Scripts]
    A --> D[Processing Scripts]
    A --> E[Script Callbacks]
    
    B --> F[Custom UI Elements]
    B --> G[Custom Processing Logic]
    
    C --> H[Background Processing]
    C --> I[Automated Modifications]
    
    E --> J[Hook into Generation Pipeline]
    E --> K[Modify Images]
    E --> L[Alter Parameters]
```

Sources: [modules/scripts.py:52-364](). [scripts/xyz_grid.py:415-538]()

## 2. Script Architecture

Scripts in the Web UI are based on the `Script` class defined in `modules/scripts.py`. This class provides the structure for creating scripts and defines how they integrate with the UI and processing pipeline.

```mermaid
classDiagram
    class Script {
        +name: str
        +section: str
        +filename: str
        +alwayson: bool
        +is_txt2img: bool
        +is_img2img: bool
        +title()
        +ui(is_img2img)
        +show(is_img2img)
        +run(p, *args)
        +setup(p, *args)
        +before_process(p, *args)
        +process(p, *args)
        +before_process_batch(p, *args)
        +process_batch(p, *args)
        +postprocess_batch(p, *args)
        +postprocess(p, *args)
    }
    
    class ScriptRunner {
        +scripts: list
        +selectable_scripts: list
        +alwayson_scripts: list
        +titles: list
        +initialize_scripts(is_img2img)
        +setup_args(args)
        +run(p, *args)
    }
    
    Script <-- ScriptRunner : manages
```

Sources: [modules/scripts.py:52-348](), [modules/scripts.py:542-577]()

### 2.1 Script Loading Process

Scripts are loaded by the WebUI at startup from two main locations:
- Built-in scripts: Located in `scripts/` directory
- Extension scripts: Located in `extensions/*/scripts/` directories

```mermaid
sequenceDiagram
    participant Launcher as launch.py
    participant WebUI as webui.py
    participant Scripts as scripts.py
    participant Extensions as extensions.py
    
    Launcher->>WebUI: Start application
    WebUI->>Scripts: load_scripts()
    Scripts->>Scripts: list_scripts("scripts", ".py")
    Scripts->>Extensions: list_files("scripts", ".py")
    Extensions-->>Scripts: Return script files
    Scripts->>Scripts: Sort scripts by dependencies
    Scripts->>Scripts: Load each script module
    Scripts->>Scripts: Create ScriptRunners
    Scripts-->>WebUI: Scripts loaded
```

Sources: [modules/scripts.py:487-530](), [modules/extensions.py:179-190]()

## 3. Creating Custom Scripts

To create a custom script, you need to extend the `Script` class and implement at least the required methods.

### 3.1 Required Methods

Every script must implement these methods:

| Method | Description |
|--------|-------------|
| `title()` | Returns the name displayed in the script dropdown |
| `ui(is_img2img)` | Creates the UI elements for the script |
| `run(p, *args)` | Main processing function for selectable scripts |
| `show(is_img2img)` | Determines whether to show the script in txt2img or img2img interfaces |

### 3.2 Optional Methods

These methods allow deeper integration with the processing pipeline:

| Method | Description |
|--------|-------------|
| `setup(p, *args)` | Called for AlwaysOn scripts before processing begins |
| `before_process(p, *args)` | Called early in processing for AlwaysOn scripts |
| `process(p, *args)` | Called immediately before processing for AlwaysOn scripts |
| `process_batch(p, *args, **kwargs)` | Called for each batch of images |
| `postprocess_batch(p, *args, **kwargs)` | Called after each batch is generated |
| `postprocess_image(p, pp, *args)` | Called for each generated image |
| `postprocess(p, processed, *args)` | Called after all processing is done |

Sources: [modules/scripts.py:99-289]()

### 3.3 Creating Script UI

The `ui(is_img2img)` method is where you define UI elements for your script. You use Gradio components to create the interface:

```python
def ui(self, is_img2img):
    with gr.Row():
        my_slider = gr.Slider(minimum=1, maximum=10, step=1, label="My Parameter")
        my_checkbox = gr.Checkbox(label="Enable Feature")
    
    return [my_slider, my_checkbox]  # Return components that will be passed to run()
```

Any components returned by the `ui()` method will be passed as arguments to the `run()` method and other processing methods.

Sources: [scripts/xyz_grid.py:419-536]()

## 4. The Script Lifecycle

When the WebUI processes an image generation request, scripts are involved at multiple stages:

```mermaid
flowchart TD
    Start([Generation Start]) --> InitScripts[Initialize Scripts]
    InitScripts --> SelectableRun{Is script selected?}
    SelectableRun -->|Yes| RunScript[Run Script]
    SelectableRun -->|No| Skip[Skip Script]
    
    InitScripts --> SetupAlwaysOn[Setup AlwaysOn Scripts]
    SetupAlwaysOn --> BeforeProcess[Before Process]
    BeforeProcess --> Process[Process]
    
    subgraph "For Each Batch"
        Process --> BeforeProcessBatch[Before Process Batch]
        BeforeProcessBatch --> ProcessBatch[Process Batch]
        ProcessBatch --> ActualGeneration[Image Generation]
        ActualGeneration --> PostprocessBatch[Postprocess Batch]
    end
    
    PostprocessBatch --> Postprocess[Postprocess]
    Postprocess --> End([Generation Complete])
```

Sources: [modules/scripts.py:124-288](), [modules/scripts.py:542-577]()

## 5. Script Integration Points

Scripts can integrate with the UI and generation pipeline at various points:

### 5.1 UI Integration

Scripts can:
- Add their own UI components to the interface
- Register callbacks for before/after UI components are created
- Respond to UI events

```python
def before_component(self, component, **kwargs):
    """Called before a component is created in the UI"""
    pass

def after_component(self, component, **kwargs):
    """Called after a component is created in the UI"""
    pass
```

Sources: [modules/scripts.py:290-306]()

### 5.2 Image Generation Pipeline Integration

Scripts can intervene at multiple points in the generation pipeline:

```mermaid
flowchart TB
    P([Processing Start]) --> BP[before_process]
    BP --> PR[process]
    PR --> BPB[before_process_batch]
    BPB --> AENA[after_extra_networks_activate]
    AENA --> PBE[process_before_every_sampling]
    PBE --> PB[process_batch]
    
    subgraph "For Each Image"
        PB --> SD[Sample Diffusion]
        SD --> PSA[post_sample]
        PSA --> OMB[on_mask_blend]
        OMB --> PI[postprocess_image]
    end
    
    PI --> PPB[postprocess_batch]
    PPB --> PPBL[postprocess_batch_list]
    PPBL --> PP[postprocess]
    PP --> END([Processing Complete])
```

Sources: [modules/scripts.py:142-288]()

## 6. Example: Anatomy of the XYZ Plot Script

The XYZ Plot script (`scripts/xyz_grid.py`) is a good example of a complex script that:
1. Creates an elaborate UI
2. Integrates with the image generation pipeline 
3. Provides useful functionality for exploring the parameter space

```mermaid
flowchart TD
    XYZPlot[XYZ Plot Script]
    XYZPlot --> UI[UI Creation]
    XYZPlot --> AxisHandling[Axis Handling]
    XYZPlot --> ImageGeneration[Image Generation]
    XYZPlot --> GridComposition[Grid Composition]
    
    UI --> TypesDropdowns[Axis Type Dropdowns]
    UI --> ValuesInputs[Axis Values Inputs]
    UI --> ControlButtons[Control Buttons]
    
    AxisHandling --> AxisOption[AxisOption Class]
    AxisHandling --> AxisInfo[AxisInfo Class]
    AxisHandling --> ValueParsing[Value Parsing]
    
    ImageGeneration --> Processing[Process Cell Images]
    ImageGeneration --> ParamManipulation[Parameter Manipulation]
    
    GridComposition --> RowColLayout[Row/Column Layout]
    GridComposition --> Annotations[Grid Annotations]
```

The XYZ Plot script allows users to:
1. Select three parameters to vary (X, Y, and Z axes)
2. Input values for each parameter
3. Generate a grid of images with different parameter combinations
4. View the results as an annotated grid

Sources: [scripts/xyz_grid.py:214-283](), [scripts/xyz_grid.py:415-536](), [scripts/xyz_grid.py:287-397]()

## 7. Creating a Simple Custom Script

Here's a step-by-step guide to creating a basic custom script:

1. Create a new Python file in the `scripts` directory, e.g., `my_script.py`
2. Import the required modules:
   ```python
   import gradio as gr
   from modules import scripts, processing
   ```
3. Create a class that extends `Script`:
   ```python
   class MyScript(scripts.Script):
       # Implement required methods
   ```
4. Implement the required methods:
   - `title()`: Return the name of your script
   - `show(is_img2img)`: Return when to show your script
   - `ui(is_img2img)`: Create UI components
   - `run(p, *args)`: Implement the main functionality

5. Place the script in the `scripts` directory

### 7.1 Basic Script Template

Here's a template for a basic script:

```python
import gradio as gr
from modules import scripts, processing

class ExampleScript(scripts.Script):
    def title(self):
        return "My Example Script"
        
    def show(self, is_img2img):
        # Show in both txt2img and img2img tabs
        return True
        
    def ui(self, is_img2img):
        with gr.Row():
            my_slider = gr.Slider(minimum=1, maximum=10, step=1, label="Parameter")
            
        return [my_slider]
        
    def run(self, p, my_slider_value):
        # Modify the processing object
        p.width = int(p.width * my_slider_value)
        p.height = int(p.height * my_slider_value)
        
        # Process images with the modified parameters
        proc = processing.process_images(p)
        return proc
```

## 8. AlwaysOn Scripts

AlwaysOn scripts run automatically for every generation. They're useful for implementing background functionality that should be applied consistently.

### 8.1 Creating an AlwaysOn Script

To create an AlwaysOn script, override the `show()` method to return `scripts.AlwaysVisible`:

```python
def show(self, is_img2img):
    return scripts.AlwaysVisible
```

AlwaysOn scripts use different methods than selectable scripts:
- `setup(p, *args)`: Initial setup
- `before_process(p, *args)`: Early processing
- `process(p, *args)`: Main processing
- `postprocess(p, processed, *args)`: Final processing

Sources: [modules/scripts.py:113-120](), [modules/scripts.py:137-158]()

## 9. Script Callbacks

The Web UI provides a callback system that allows scripts to hook into various events during the image generation process:

```mermaid
flowchart TD
    CB[Script Callbacks]
    CB --> UI[UI Callbacks]
    CB --> Proc[Processing Callbacks]
    CB --> Img[Image Callbacks]
    
    UI --> BC[before_component]
    UI --> AC[after_component]
    
    Proc --> BP[before_process]
    Proc --> P[process]
    Proc --> BPB[before_process_batch]
    Proc --> PB[process_batch]
    Proc --> PPB[postprocess_batch]
    
    Img --> PS[post_sample]
    Img --> OMB[on_mask_blend]
    Img --> PPI[postprocess_image]
    Img --> PPIAC[postprocess_image_after_composite]
```

Sources: [modules/scripts.py:553-576]()

## 10. Advanced Features and Best Practices

### 10.1 Accessing Script Element IDs

Use the `elem_id()` helper method to generate consistent element IDs:

```python
def ui(self, is_img2img):
    with gr.Row(elem_id=self.elem_id("my_row")):
        slider = gr.Slider(elem_id=self.elem_id("my_slider"))
```

Sources: [modules/scripts.py:334-342]()

### 10.2 Script Settings

Scripts can save and load settings by using the global `shared.opts` object or by integrating with the extension system for more complex settings.

### 10.3 Error Handling

Always include proper error handling in your scripts to avoid crashing the WebUI:

```python
try:
    # Your code here
except Exception as e:
    print(f"Error in script: {e}")
    # Provide a fallback or graceful failure
```

### 10.4 Script Dependencies

Scripts can specify dependencies on other scripts or extensions using the metadata system. This ensures your script loads in the correct order.

Sources: [modules/extensions.py:43-102]()

## 11. Conclusion

Custom scripts provide a powerful way to extend the functionality of Stable Diffusion Web UI without modifying core code. By understanding the script architecture and lifecycle, you can create custom scripts that integrate seamlessly with the UI and image generation pipeline.

For more examples, look at the built-in scripts in the `scripts` directory, particularly `xyz_grid.py` which demonstrates many of the concepts discussed in this page.

---

# Page: Troubleshooting

# Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [launch.py](launch.py)
- [modules/cmd_args.py](modules/cmd_args.py)
- [modules/devices.py](modules/devices.py)
- [requirements.txt](requirements.txt)
- [requirements_versions.txt](requirements_versions.txt)

</details>



This page provides solutions for common issues encountered when running Stable Diffusion Web UI. For information about installation and setup, see [Installation and Setup](#2). For configuration options, see [Launch Options](#2.1).

## General Troubleshooting Approach

When encountering issues with Stable Diffusion Web UI, follow this general troubleshooting flow:

```mermaid
flowchart TD
    start[Issue Detected] --> log[Check Console Output for Errors]
    log --> identify[Identify Error Category]
    identify --> hardware[Hardware/VRAM Issues]
    identify --> model[Model Loading Issues]
    identify --> dependency[Dependency Issues]
    identify --> misc[Miscellaneous Issues]
    hardware --> hardware_sol[Apply Hardware Solutions]
    model --> model_sol[Apply Model Solutions]
    dependency --> dependency_sol[Apply Dependency Solutions]
    misc --> misc_sol[Check Documentation]
    hardware_sol --> resolved{Issue Resolved?}
    model_sol --> resolved
    dependency_sol --> resolved
    misc_sol --> resolved
    resolved -->|Yes| end[Continue Using Web UI]
    resolved -->|No| community[Seek Help in Community]
```

Sources: [launch.py]()

## VRAM-Related Issues

VRAM issues are among the most common problems encountered in Stable Diffusion Web UI.

### Symptoms of VRAM Issues
- "CUDA out of memory" errors
- System crashes during image generation
- Unexpected behaviors when generating large images
- Performance degradation

### VRAM Optimization Options

The following command-line arguments can be used to reduce VRAM usage:

| Argument | Effect | Use When |
|----------|--------|----------|
| `--lowvram` | Moves model parts to CPU when not in use | Very limited VRAM (≤4GB) |
| `--medvram` | Offloads only some model parts | Limited VRAM (4-8GB) |
| `--medvram-sdxl` | Applies medvram only to SDXL models | When using SDXL models |
| `--no-half` | Keeps model in full precision | Encountering precision errors |
| `--no-half-vae` | Keeps VAE in full precision | VAE-specific issues |
| `--precision full` | Use full precision for operations | Precision-related artifacts |

```mermaid
flowchart LR
    VRAM[VRAM Available] --> High["High VRAM (>12GB)"]
    VRAM --> Medium["Medium VRAM (8-12GB)"]
    VRAM --> Low["Low VRAM (4-8GB)"]
    VRAM --> VeryLow["Very Low VRAM (<4GB)"]
    
    High --> Default["Default Settings\nNo special args"]
    Medium --> MedOpt["--medvram or\n--xformers"]
    Low --> LowOpt["--lowvram and\n--xformers"]
    VeryLow --> VeryLowOpt["--lowvram and\n--xformers and\nsmaller models"]
```

Sources: [modules/devices.py:39-43](), [modules/cmd_args.py:30-43]()

### Cross-Attention Optimization Methods

Several optimization methods are available for cross-attention, which can greatly impact VRAM usage and performance:

| Optimization | Argument | Effect |
|--------------|----------|--------|
| xFormers | `--xformers` | Efficient attention mechanism (best option when available) |
| Split Attention | `--opt-split-attention` | Memory-efficient attention |
| Sub-Quadratic | `--opt-sub-quad-attention` | Memory-efficient for very large images |
| SDP Attention | `--opt-sdp-attention` | PyTorch 2.0+ scaled dot product attention |

Sources: [modules/cmd_args.py:59-72]()

## Precision and NaN Issues

### NaN Value Detection

The Web UI checks for NaN (Not a Number) values which often indicate numerical instability. When detected, you'll see errors like:

- "A tensor with NaNs was produced in Unet."
- "A tensor with NaNs was produced in VAE."

```mermaid
flowchart TD
    NaNDetected[NaN Values Detected] --> UNetNaN{In UNet?}
    UNetNaN -->|Yes| UNetSol["Try: --no-half\nor\n--upcast-sampling"]
    UNetNaN -->|No| VAENaN{In VAE?}
    VAENaN -->|Yes| VAESol["Try: --no-half-vae"]
    VAENaN -->|No| OtherNaN["Try: --disable-nan-check\nor\nCheck model integrity"]
```

Sources: [modules/devices.py:238-265]()

### Fixing Precision Issues

| Issue | Solution | Command |
|-------|----------|---------|
| NaNs in UNet | Use full precision | `--no-half` |
| NaNs in VAE | Use full precision for VAE | `--no-half-vae` |
| Performance hit from full precision | Try upcast sampling | `--upcast-sampling` |
| For testing or if issues persist | Disable NaN checking | `--disable-nan-check` |

Sources: [modules/devices.py:242-265](), [modules/cmd_args.py:30-32]()

## Model Loading Issues

### Common Model Problems

- Model fails to load
- VAE issues (blurry or distorted images)
- Model compatibility problems

### Troubleshooting Model Loading

```mermaid
flowchart TD
    ModelIssue[Model Loading Issue] --> CheckExists{File Exists?}
    CheckExists -->|No| FixPath["Check paths in --ckpt-dir\nor --vae-dir"]
    CheckExists -->|Yes| CheckFormat{Correct Format?}
    CheckFormat -->|No| FormatIssue["Ensure file is .ckpt or .safetensors"]
    CheckFormat -->|Yes| MemIssue{Memory Issue?}
    MemIssue -->|Yes| MemSol["Try --lowram or\n--disable-model-loading-ram-optimization"]
    MemIssue -->|No| CorruptionIssue["Possible model corruption\nTry redownloading"]
```

Sources: [modules/cmd_args.py:24-29](), [modules/cmd_args.py:76]()

### Model Loading Solutions

| Issue | Solution |
|-------|----------|
| Checkpoint not found | Verify paths with `--ckpt-dir` or specify model with `--ckpt` |
| VAE issues | Specify VAE with `--vae-path` or `--vae-dir` |
| Model RAM loading issues | Use `--lowram` or `--disable-model-loading-ram-optimization` |
| CLIP loading issues | Use `--do-not-download-clip` if needed |
| Slow model loading | Use `--no-hashing` to skip integrity verification |

Sources: [modules/cmd_args.py:22-29](), [modules/cmd_args.py:118]()

## Installation and Dependency Issues

### Python Environment Problems

Dependency issues often manifest as import errors or version conflicts.

```mermaid
flowchart TD
    DependIssue[Dependency Issue] --> ImportErr{Import Error?}
    ImportErr -->|Yes| MissingDep["Install missing package:\npip install -r requirements.txt"]
    ImportErr -->|No| VersionErr{Version Conflict?}
    VersionErr -->|Yes| VersionFix["Install specific versions:\npip install -r requirements_versions.txt"]
    VersionErr -->|No| EnvIssue["Try recreating virtual environment"]
```

Sources: [requirements.txt](), [requirements_versions.txt]()

### Key Dependencies for Troubleshooting

These dependencies most commonly cause issues:

| Dependency | Required For | Common Issue |
|------------|--------------|--------------|
| `torch` | Core functionality | CUDA/GPU compatibility |
| `xformers` | Memory optimization | Installation failures |
| `safetensors` | Model loading | Version compatibility |
| `gradio` | Web interface | Networking/display issues |
| `transformers` | CLIP/text encoding | Version compatibility |

Sources: [requirements_versions.txt:3-36]()

### Installation Solutions

| Issue | Solution | Command |
|-------|----------|---------|
| Dependency installation failing | Skip environment preparation | `--skip-prepare-environment` |
| Need specific versions | Use versions file | `pip install -r requirements_versions.txt` |
| xFormers issues | Force reinstall | `--reinstall-xformers` |
| Torch CUDA issues | Force reinstall | `--reinstall-torch` |

Sources: [launch.py:17-24](), [modules/cmd_args.py:12-13](), [modules/cmd_args.py:17-18]()

## GPU and Hardware Compatibility Issues

### CUDA/GPU Issues

```mermaid
flowchart TD
    GPUIssue[GPU/CUDA Issue] --> CUDAAvail{CUDA Available?}
    CUDAAvail -->|No| CPUSol["Run with --use-cpu all\nor force CPU device"]
    CUDAAvail -->|Yes| VersionIssue{Version Compatible?}
    VersionIssue -->|No| VersionSol["Update/reinstall drivers\nor try --reinstall-torch"]
    VersionIssue -->|Yes| DeviceIssue{Multiple GPUs?}
    DeviceIssue -->|Yes| SelectGPU["Specify with --device-id"]
    DeviceIssue -->|No| OptIssue["Try optimization flags:\n--xformers, --opt-split-attention"]
```

Sources: [modules/devices.py:15-43](), [modules/cmd_args.py:106]()

### Platform-Specific Issues

| Platform | Common Issues | Solutions |
|----------|---------------|-----------|
| Windows | CUDA initialization, path issues | Check PATH, update drivers |
| Mac (Apple Silicon) | MPS acceleration | Ensure proper MPS setup, use `--use-cpu` if unstable |
| Linux | Library dependencies | Install system libs, check CUDA installation |
| Intel XPU | Compatibility | Use `--use-ipex` flag |

Sources: [modules/devices.py:8-13](), [modules/cmd_args.py:74-75]()

## Generating System Information for Help

If you need to seek help from the community, generate a system information file:

```
python launch.py --dump-sysinfo
```

This creates a JSON file with detailed system information that can help diagnose issues.

Sources: [launch.py:28-33]()

## Common Error Messages and Solutions

| Error Message | Likely Cause | Solution |
|---------------|--------------|----------|
| "CUDA out of memory" | Insufficient VRAM | Use `--lowvram` or `--medvram` |
| "A tensor with NaNs was produced" | Precision issues | Use `--no-half` or `--no-half-vae` |
| "RuntimeError: CUDA error" | GPU/driver issue | Update drivers or use `--use-cpu` |
| "ModuleNotFoundError" | Missing dependency | Install with `pip install -r requirements.txt` |
| "Unable to load checkpoint" | Model path or corruption | Check paths or redownload model |
| "TypeError: ... got an unexpected keyword argument" | Version mismatch | Use `requirements_versions.txt` |

Sources: [modules/devices.py:242-265]()

## Advanced Troubleshooting

For persistent issues that aren't solved by the above solutions:

1. **Check the console output**: Full error traces appear in the terminal window running the server
2. **Test with minimal configuration**: Try running with `--ui-debug-mode` to quickly launch UI without loading models
3. **Safe mode launch**: Use `--disable-all-extensions` to rule out extension-related issues
4. **Check file permissions**: Ensure write access to output directories
5. **Version check**: Use `--skip-version-check` to bypass version compatibility checks

Sources: [modules/cmd_args.py:105](), [modules/cmd_args.py:116](), [modules/cmd_args.py:123]()

## Cleaning Up and Starting Fresh

If all else fails, you may need to start with a clean installation:

1. Back up your models and important outputs
2. Delete or rename the `config.json` and `ui-config.json` files
3. Remove the cache directory
4. Relaunch the Web UI with minimal arguments

The `.gitignore` file shows which directories are safe to delete for a clean start:

- `/cache` and `/cache.json*`
- `/config.json`
- `/ui-config.json`
- `/config_states/`

Sources: [.gitignore:11-37]()

---

# Page: Common Errors

# Common Errors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [modules/errors.py](modules/errors.py)
- [modules/launch_utils.py](modules/launch_utils.py)
- [modules/paths.py](modules/paths.py)
- [modules/sysinfo.py](modules/sysinfo.py)

</details>



This page documents common errors that users may encounter when using Stable Diffusion Web UI, along with their explanations and solutions. For performance optimization advice, see [Performance Optimization](#10.2).

## Error Handling System

The Stable Diffusion Web UI has a built-in error recording and reporting system that captures exceptions and displays them to users.

```mermaid
flowchart TD
    A[Exception Occurs] --> B[record_exception]
    B --> C[Format exception and traceback]
    C --> D[Add to exception_records]
    
    A --> E{Reporting Method}
    E -->|report| F[Print to stderr with optional traceback]
    E -->|print_error_explanation| G[Print formatted error message]
    E -->|display| H[Print exception type and traceback]
    E -->|display_once| I[Print error once per task]
    
    J[User Interface] -.-> K[get_exceptions]
    K -.-> L[Return recorded exceptions]
</flowchart>
```

Sources: [modules/errors.py:1-103]()

## Startup and Installation Errors

### Python Version Compatibility

The Web UI requires specific Python versions depending on your operating system:

| OS | Supported Python Versions |
|----|--------------------------|
| Windows | 3.10 |
| Other | 3.7, 3.8, 3.9, 3.10, 3.11 |

Using an unsupported Python version will display an error message with instructions to download Python 3.10.6.

```mermaid
sequenceDiagram
    User->>launch.py: Start application
    launch.py->>check_python_version: Verify Python version
    
    alt Incompatible Python Version
        check_python_version->>errors.py: print_error_explanation
        errors.py->>User: Display INCOMPATIBLE PYTHON VERSION error
    else Compatible Python Version
        check_python_version->>prepare_environment: Continue startup
    end
```

Sources: [modules/launch_utils.py:34-62](), [modules/errors.py:52-61]()

### Torch and CUDA Errors

During startup, the application checks if PyTorch can access your GPU:

1. **No CUDA available**: If your GPU is not detected or drivers are missing, you'll see:
   ```
   Torch is not able to use GPU; add --skip-torch-cuda-test to COMMANDLINE_ARGS variable to disable this check
   ```

2. **Incompatible Torch Version**: If you're using a different version than the expected one (currently 2.1.2):
   ```
   You are running torch X.X.X.
   The program is tested to work with torch 2.1.2.
   To reinstall the desired version, run with commandline flag --reinstall-torch.
   ```

Sources: [modules/launch_utils.py:384-391](), [modules/errors.py:104-124]()

### Dependency Installation Failures

When the Web UI attempts to install required packages, you might encounter:

1. **Torch Installation Failure**:
   ```
   Installing torch and torchvision
   Couldn't install torch
   ```

2. **Requirements Installation Failure**:
   ```
   Installing requirements
   Couldn't install requirements
   ```

These errors often appear when there are network issues, incompatible Python versions, or conflicts with existing packages.

Sources: [modules/launch_utils.py:380-382](), [modules/launch_utils.py:422-424]()

## Model Loading Errors

### Stable Diffusion 2.0 Incompatibility

When loading SD 2.0 models without specifying the config file:

```
copying a param with shape torch.Size([640, 1024]) from checkpoint, the shape in current model is torch.Size([640, 768])
```

**Solution**: Specify the correct config file for the model.

### Missing Model Paths

If the required repositories for models can't be found:

```
Couldn't find Stable Diffusion in any of: [list of paths]
```

**Solution**: Ensure all required repositories are properly cloned during installation.

Sources: [modules/errors.py:74-79](), [modules/paths.py:26-34]()

## Error Collection and Diagnosis

The Web UI provides a system information utility to help diagnose issues:

```mermaid
flowchart TD
    A[User requests system info] --> B[sysinfo.get]
    B --> C[Collect system details]
    C --> D[JSON formatted diagnostic info]
    
    C --> E[Platform info]
    C --> F[Python version]
    C --> G[Git status]
    C --> H[Torch environment]
    C --> I[Exceptions list]
    C --> J[CPU/RAM info]
    C --> K[Extensions info]
    C --> L[Environment variables]
    C --> M[Config]
    C --> N[Startup timing]
    C --> O[Installed packages]
```

You can generate a system report by adding `--dump-sysinfo` to your launch command, which creates a JSON file with comprehensive diagnostic information.

Sources: [modules/sysinfo.py:45-53](), [modules/sysinfo.py:102-127](), [modules/launch_utils.py:472-482]()

## Version Compatibility Errors

The Web UI performs version checks on critical dependencies and warns about incompatibilities:

| Component | Expected Version | Error If Mismatched |
|-----------|------------------|---------------------|
| PyTorch   | 2.1.2            | Warning with reinstall instructions |
| xformers  | 0.0.23.post1     | Warning with reinstall instructions |
| gradio    | 3.41.2           | Strong warning about breakage |

Incompatible gradio versions are particularly problematic and can cause numerous UI errors.

Sources: [modules/errors.py:103-149]()

## Extension-Related Errors

Extensions can cause errors during:
1. **Installation**: When `install.py` fails to execute
2. **Loading**: When extensions are incompatible with the current Web UI version
3. **Execution**: When extensions conflict with each other

Extension errors are captured in the exception record system and can be viewed in the system info report.

```mermaid
sequenceDiagram
    User->>launch.py: Start with extensions
    launch.py->>prepare_environment: Prepare environment
    prepare_environment->>run_extensions_installers: Run extensions' installers
    
    loop For each extension
        run_extensions_installers->>run_extension_installer: Install extension
        
        alt Installation Success
            run_extension_installer-->>run_extensions_installers: Continue
        else Installation Failure
            run_extension_installer->>errors.report: Report error
            errors.report->>exception_records: Record exception
        end
    end
```

Sources: [modules/launch_utils.py:228-242](), [modules/launch_utils.py:265-277]()

## Troubleshooting Steps

When encountering errors, follow these steps:

1. **Check Logs**: Examine the console output for error messages
2. **Generate System Info**: Use `--dump-sysinfo` to create a diagnostic report
3. **Check Version Compatibility**: Ensure you're using supported versions of Python, PyTorch, and other dependencies
4. **Disable Extensions**: Use `--disable-all-extensions` to determine if an extension is causing the issue
5. **Update Repository**: Run `git pull` to ensure you have the latest version
6. **Reinstall Dependencies**: Use `--reinstall-torch` or `--reinstall-xformers` for dependency issues

For persistent problems, provide your system info report when seeking help in the project's GitHub issues or community forums.

Sources: [modules/launch_utils.py:472-482](), [modules/errors.py:103-149]()

## Common Error Messages and Solutions

| Error Message | Likely Cause | Solution |
|---------------|--------------|----------|
| "CUDA out of memory" | Not enough VRAM for the operation | Reduce batch size, image dimensions, or use `--medvram`/`--lowvram` options |
| "RuntimeError: Couldn't install torch" | Network issues or incompatible environment | Check internet connection, try `--reinstall-torch` option |
| "INCOMPATIBLE PYTHON VERSION" | Using unsupported Python version | Install Python 3.10.6 as recommended |
| "Torch is not able to use GPU" | GPU drivers issues or CUDA incompatibility | Update GPU drivers, check CUDA installation |
| "ModuleNotFoundError" | Missing dependency | Run installation again without `--skip-install` |
| "copying a param with shape" error for SD 2.0 | Config file mismatch | Specify correct config file for SD 2.0 models |
| "You are running gradio X.X.X" | Incompatible gradio version | Avoid using `--skip-install`, check for interfering extensions |

Sources: [modules/errors.py:74-149](), [modules/launch_utils.py:380-391]()

---

# Page: Performance Optimization

# Performance Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [modules/devices.py](modules/devices.py)

</details>



This page provides technical documentation on optimizing the performance of Stable Diffusion Web UI across different hardware configurations. It covers device management, memory optimization, precision settings, and techniques to improve generation speed and efficiency. For troubleshooting common errors, see [Common Errors](#10.1).

## Device Selection and Management

The Stable Diffusion Web UI automatically selects the optimal hardware device for running inference based on availability. The system supports CUDA (NVIDIA GPUs), MPS (Apple Silicon), Intel XPU, HUAWEI NPU, and CPU fallback.

### Device Selection Flow

```mermaid
flowchart TD
    Start[Start] --> CheckCUDA{CUDA\navailable?}
    CheckCUDA -->|Yes| UseCUDA[Use CUDA device]
    CheckCUDA -->|No| CheckMPS{MPS\navailable?}
    CheckMPS -->|Yes| UseMPS[Use MPS device]
    CheckMPS -->|No| CheckXPU{XPU\navailable?}
    CheckXPU -->|Yes| UseXPU[Use XPU device]
    CheckXPU -->|No| CheckNPU{NPU\navailable?}
    CheckNPU -->|Yes| UseNPU[Use NPU device]
    CheckNPU -->|No| UseCPU[Use CPU device]
    
    UseCUDA --> OptimalDevice[Return optimal device]
    UseMPS --> OptimalDevice
    UseXPU --> OptimalDevice
    UseNPU --> OptimalDevice
    UseCPU --> OptimalDevice
```

Sources: [modules/devices.py:50-67]()

The `get_optimal_device_name()` and `get_optimal_device()` functions implement this logic, checking for available hardware in order of performance priority.

## Precision Settings

Stable Diffusion Web UI supports various precision modes to balance quality and memory usage. The primary options are:

| Precision Mode | Description | Command Line Option |
|----------------|-------------|---------------------|
| Full Precision (FP32) | Uses 32-bit floating point, highest quality but slower and uses more VRAM | `--no-half` |
| Half Precision (FP16) | Uses 16-bit floating point, good balance of quality and speed | Default |
| Force FP16 | Forces all models to use half precision | `--precision half` |
| Mixed Precision | Uses autocast for optimal precision mix | Automatic behavior |

### Memory and Precision Control Flow

```mermaid
flowchart TD
    Start[Image Generation Request] --> ForceFP16{force_fp16\nenabled?}
    ForceFP16 -->|Yes| ConvertFP16[Convert all tensors to FP16]
    ForceFP16 -->|No| FP8Check{fp8\nenabled?}
    
    FP8Check -->|Yes| CPUCheck{On CPU?}
    CPUCheck -->|Yes| UseBF16[Use BFloat16 autocast]
    CPUCheck -->|No| CheckDType{dtype_inference\n== float32?}
    CheckDType -->|Yes| ManualCast[Manual cast to target dtype]
    CheckDType -->|No| DTypeCheck{dtype ==\nfloat32?}
    
    FP8Check -->|No| DTypeCheck
    
    DTypeCheck -->|Yes| NullContext[Use null context\n(no casting)]
    DTypeCheck -->|No| DeviceCheck{Using XPU, MPS\nor no autocast GPU?}
    
    DeviceCheck -->|Yes| ManualCastDType[Manual cast to dtype]
    DeviceCheck -->|No| UseAutocast[Use CUDA autocast]
    
    ConvertFP16 --> Result[Run inference]
    UseBF16 --> Result
    ManualCast --> Result
    NullContext --> Result
    ManualCastDType --> Result
    UseAutocast --> Result
```

Sources: [modules/devices.py:186-231]()

## Memory Optimization Techniques

### Garbage Collection

The Web UI implements specialized garbage collection for each supported hardware platform:

```mermaid
flowchart TD
    TorchGC[torch_gc\nFunction] --> CUDACheck{CUDA\navailable?}
    CUDACheck -->|Yes| CUDACleanup[Empty cache and\nIPC collect]
    CUDACheck -->|No| MPSCheck{MPS\navailable?}
    
    MPSCheck -->|Yes| MPSGC[Run MPS-specific\ngarbage collection]
    MPSCheck -->|No| XPUCheck{XPU\navailable?}
    
    XPUCheck -->|Yes| XPUGC[Run XPU-specific\ngarbage collection]
    XPUCheck -->|No| NPUCheck{NPU\navailable?}
    
    NPUCheck -->|Yes| NPUSetup[Set NPU device] --> NPUGC[Run NPU-specific\ngarbage collection]
    NPUCheck -->|No| Done[Done]
    
    CUDACleanup --> Done
    MPSGC --> Done
    XPUGC --> Done
    NPUGC --> Done
```

Sources: [modules/devices.py:77-98]()

### TF32 Acceleration

For NVIDIA GPUs with Tensor Cores (Ampere architecture and newer), TF32 mode can significantly improve performance with minimal precision loss. This is automatically enabled unless explicitly disabled.

Sources: [modules/devices.py:101-113]()

## Command-Line Performance Arguments

The following command-line arguments can be used to optimize performance:

| Argument | Description | Impact |
|----------|-------------|--------|
| `--precision half` | Forces FP16 for all models during inference | Reduces VRAM usage, may impact quality |
| `--no-half` | Disables half-precision (FP16) | Improves stability on some hardware, increases VRAM usage |
| `--no-half-vae` | Keeps VAE in full precision while using half for other models | Fixes NaN issues in VAE while conserving memory elsewhere |
| `--use-cpu {component}` | Forces specific component to run on CPU | Useful for offloading parts to CPU when VRAM is limited |
| `--disable-nan-check` | Disables NaN value checking | May improve performance but could lead to corrupted outputs |

Sources: [modules/devices.py:242-265]()

## Hardware-Specific Optimizations

### NVIDIA GPUs

1. **TF32 Mode**: Automatically enabled for compatible cards
2. **CUDNN Benchmark**: Enabled for GTX 16-series cards to improve FP16 support
3. **Autocast**: Used for optimal mixed precision on supported cards

Sources: [modules/devices.py:101-113](), [modules/devices.py:26-32]()

### Apple Silicon (MPS)

1. **Custom memory management**: Special garbage collection for MPS
2. **Manual casting**: For optimal performance on Apple Silicon

Sources: [modules/devices.py:19-23](), [modules/devices.py:84-85]()

### Intel XPU

Supported with specialized memory management when the `--use-ipex` flag is provided.

Sources: [modules/devices.py:11-16](), [modules/devices.py:87-88]()

## Precision and Type Management System

The Web UI implements a sophisticated system for handling different precision requirements across the model components:

```mermaid
flowchart TD
    Processing[StableDiffusionProcessing] --> DTypeSettings[Global dtype settings]
    DTypeSettings --> DTypeVAE[dtype_vae]
    DTypeSettings --> DTypeUNet[dtype_unet]
    DTypeSettings --> DTypeInference[dtype_inference]
    
    Processing --> Upcast{unet_needs_upcast?}
    Upcast -->|Yes| UNetFP32[Upcast UNet\nto FP32]
    Upcast -->|No| KeepPrecision[Maintain current\nprecision]
    
    Processing --> AutocastCheck{Is autocast\nappropriate?}
    AutocastCheck -->|Yes| EnableAutocast[Enable CUDA\nautocast]
    AutocastCheck -->|No| ManualCasting[Use manual\nprecision casting]
    
    NaNCheck[NaN checking] --> ErrorHandling[Error with\nprecision suggestions]
```

Sources: [modules/devices.py:126-130](), [modules/devices.py:210-231](), [modules/devices.py:242-265]()

## First-Time Calculation Optimization

The system performs an initial calculation to pre-allocate GPU memory, which prevents stuttering during the first actual generation:

```python
# This function is called to initialize GPU memory
first_time_calculation()
```

This pre-allocates approximately 700MB of memory and takes around 2.7 seconds on NVIDIA GPUs, but makes subsequent operations smoother.

Sources: [modules/devices.py:268-281]()

## Troubleshooting Performance Issues

### NaN Value Detection

The system can detect NaN (Not a Number) values in tensors, which often indicate precision-related problems:

1. For UNet NaN issues: Try enabling "Upcast cross attention layer to float32" in Settings or use `--no-half`
2. For VAE NaN issues: Try using `--no-half-vae` command-line argument

Sources: [modules/devices.py:238-265]()

### GroupNorm32 Handling

When force_fp16 is enabled, the system replaces GroupNorm32 implementations in both ldm and sgm modules with standard torch.nn.GroupNorm to prevent unwanted conversion to float32.

Sources: [modules/devices.py:284-295]()

## Summary

Optimizing Stable Diffusion Web UI performance involves balancing precision settings, hardware selection, and memory management. The system provides extensive options to tune performance based on your specific hardware capabilities and requirements.