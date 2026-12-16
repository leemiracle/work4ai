<!-- source: DeepWiki mcp.deepwiki.com · repo black-forest-labs/flux · page 2 User Interfaces · fetched 2026-11-19 -->

# User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [demo_st.py](demo_st.py)
- [src/flux/__main__.py](src/flux/__main__.py)

</details>



This page provides a comprehensive overview of the different interfaces available for interacting with the FLUX image generation system. FLUX offers multiple ways to access its image generation capabilities, ranging from programmatic APIs to graphical user interfaces, catering to different user needs and technical expertise levels.

For information about the specific model capabilities accessible through these interfaces, see [Models and Capabilities](#3). For details on installation, see [Installation Guide](#1.2).

## Interface Overview

FLUX provides four main interfaces for interacting with the system:

1. **Command Line Interface (CLI)** - For direct command-line generation and scripting with multiple specialized commands
2. **Gradio Web Interface** - A web-based graphical interface using Gradio framework
3. **Streamlit Web Interface** - An alternative web-based graphical interface using Streamlit framework
4. **Python API Integration** - For programmatic access through diffusers library and external APIs

The choice of interface depends on your specific needs, technical expertise, and deployment scenario.

### FLUX Interface Architecture

```mermaid
graph TD
    subgraph "User Types"
        Developer["Developer/Scripter"]
        EndUser["End User"]
        Integrator["Integration Developer"]
    end
    
    subgraph "User Interfaces"
        CLI["Command Line Interface<br>python -m flux"]
        GradioUI["Gradio Web Interface<br>demo_gr.py"]
        StreamlitUI["Streamlit Web Interface<br>demo_st.py"]
        PyAPI["Python API<br>diffusers integration"]
    end
    
    subgraph "CLI Commands"
        T2ICmd["t2i<br>flux.cli"]
        ControlCmd["control<br>flux.cli_control"]
        FillCmd["fill<br>flux.cli_fill"]
        KontextCmd["kontext<br>flux.cli_kontext"]
        ReduxCmd["redux<br>flux.cli_redux"]
    end
    
    subgraph "Core Generation"
        FluxGenerator["FluxGenerator<br>demo_gr.py"]
        SamplingPipeline["Sampling Pipeline<br>flux.sampling"]
        ModelUtils["Model Utilities<br>flux.util"]
    end
    
    Developer --> CLI
    EndUser --> GradioUI
    EndUser --> StreamlitUI
    Integrator --> PyAPI
    
    CLI --> T2ICmd
    CLI --> ControlCmd
    CLI --> FillCmd
    CLI --> KontextCmd
    CLI --> ReduxCmd
    
    GradioUI --> FluxGenerator
    StreamlitUI --> SamplingPipeline
    
    T2ICmd --> ModelUtils
    ControlCmd --> ModelUtils
    FillCmd --> ModelUtils
    KontextCmd --> ModelUtils
    ReduxCmd --> ModelUtils
    
    FluxGenerator --> SamplingPipeline
    SamplingPipeline --> ModelUtils
```

Sources: [src/flux/__main__.py](), [demo_gr.py](), [demo_st.py]()

## Interface Capabilities Comparison

The following table compares the key capabilities of each interface:

| Feature | CLI | Gradio UI | Streamlit UI | Python API |
|---------|-----|-----------|--------------|------------|
| Text-to-Image | ✓ | ✓ | ✓ | ✓ |
| Image-to-Image | ✓ | ✓ | ✓ | ✓ |
| Interactive Mode | ✓ | ✓ | ✓ | ✗ |
| Batch Processing | ✓ | ✗ | ✗ | ✓ |
| Custom Dimensions | ✓ | ✓ | ✓ | ✓ |
| NSFW Detection | ✓ | ✓ | ✓ | ✓ |
| Model Offloading | ✓ | ✓ | ✓ | ✓ |
| Usage Tracking | ✓ | ✓ | ✓ | ✓ |
| Multiple Model Types | ✓ | ✗ | ✗ | ✓ |
| Specialized Commands | ✓ | ✗ | ✗ | ✗ |
| Real-time Preview | ✗ | ✓ | ✓ | ✗ |
| File Upload | ✗ | ✓ | ✓ | ✗ |

Sources: [src/flux/__main__.py](), [demo_gr.py](), [demo_st.py]()

## Command Line Interface

The Command Line Interface (CLI) provides a direct way to generate images using FLUX models from the terminal. It's designed for developers, advanced users, and automation tasks. The CLI is modular with specialized commands for different FLUX model variants.

### CLI Command Structure

The CLI provides multiple specialized commands accessed through `python -m flux`:

```bash
python -m flux t2i --prompt="Your prompt here" --name="flux-schnell"
python -m flux control --image=input.jpg --prompt="Your prompt here"
python -m flux fill --image=input.jpg --mask=mask.jpg --prompt="Your prompt here"
python -m flux kontext --image=input.jpg --prompt="Your prompt here"
python -m flux redux --image=input.jpg --prompt="Your prompt here"
```

### CLI Architecture

```mermaid
graph TD
    subgraph "CLI Entry Point"
        MainEntry["__main__.py<br>python -m flux"]
        FireRouter["Fire Router<br>Command Dispatcher"]
    end
    
    subgraph "CLI Commands"
        T2ICommand["t2i<br>cli_main"]
        ControlCommand["control<br>control_main"]
        FillCommand["fill<br>fill_main"]
        KontextCommand["kontext<br>kontext_main"]
        ReduxCommand["redux<br>redux_main"]
    end
    
    subgraph "Core Components"
        SamplingOptions["SamplingOptions<br>flux.cli"]
        ModelLoading["Model Loading<br>flux.util"]
        SamplingPipeline["Sampling Pipeline<br>flux.sampling"]
        ImageProcessing["Image Processing<br>embed_watermark"]
    end
    
    MainEntry --> FireRouter
    FireRouter --> T2ICommand
    FireRouter --> ControlCommand
    FireRouter --> FillCommand
    FireRouter --> KontextCommand
    FireRouter --> ReduxCommand
    
    T2ICommand --> SamplingOptions
    ControlCommand --> SamplingOptions
    FillCommand --> SamplingOptions
    KontextCommand --> SamplingOptions
    ReduxCommand --> SamplingOptions
    
    SamplingOptions --> ModelLoading
    ModelLoading --> SamplingPipeline
    SamplingPipeline --> ImageProcessing
```

Sources: [src/flux/__main__.py]()

### Available Commands

| Command | Purpose | Model Support |
|---------|---------|---------------|
| `t2i` | Text-to-image generation | flux-schnell, flux-dev |
| `control` | Structural conditioning (Canny, Depth) | flux-dev variants |
| `fill` | Inpainting and outpainting | flux-fill-dev |
| `kontext` | Context-aware image editing | flux-kontext-dev |
| `redux` | Image variation generation | flux-redux-dev |

Each command has its own specialized parameters and requirements. For example, `control` requires an input image, while `t2i` works with text prompts alone.

Sources: [src/flux/__main__.py:10-17]()

## Python API Integration

The Python API provides programmatic access to FLUX models through direct integration with the core sampling pipeline and utilities. This allows for deep integration into Python applications, notebooks, or custom workflows.

### Core Integration Components

```mermaid
graph TD
    subgraph "Python Integration"
        DirectImport["Direct Import<br>from flux.sampling import *"]
        UtilFunctions["Utility Functions<br>flux.util"]
        SamplingAPI["Sampling API<br>flux.sampling"]
        CLIOptions["CLI Options<br>flux.cli.SamplingOptions"]
    end
    
    subgraph "Core Functions"
        LoadModels["load_flow_model()<br>load_t5(), load_clip(), load_ae()"]
        GetNoise["get_noise()<br>Initial noise generation"]
        Prepare["prepare()<br>Text encoding preparation"]
        Denoise["denoise()<br>Denoising process"]
        Unpack["unpack()<br>Latent unpacking"]
        Decode["ae.decode()<br>Image decoding"]
    end
    
    subgraph "Model Management"
        ModelConfig["configs<br>flux.util"]
        TrackUsage["track_usage_via_api()<br>flux.util"]
        EmbedWatermark["embed_watermark()<br>flux.util"]
    end
    
    DirectImport --> SamplingAPI
    SamplingAPI --> GetNoise
    SamplingAPI --> Prepare
    SamplingAPI --> Denoise
    SamplingAPI --> Unpack
    
    UtilFunctions --> LoadModels
    UtilFunctions --> ModelConfig
    UtilFunctions --> TrackUsage
    UtilFunctions --> EmbedWatermark
    
    LoadModels --> Prepare
    GetNoise --> Denoise
    Prepare --> Denoise
    Denoise --> Unpack
    Unpack --> Decode
    Decode --> EmbedWatermark
```

### Direct Model Usage

For direct model usage in Python:

```python
import torch
from flux.sampling import denoise, get_noise, get_schedule, prepare, unpack
from flux.util import load_ae, load_clip, load_flow_model, load_t5
from flux.cli import SamplingOptions

# Initialize models
device = torch.device("cuda")
model = load_flow_model("flux-schnell", device=device)
ae = load_ae("flux-schnell", device=device)
t5 = load_t5(device, max_length=256)
clip = load_clip(device)

# Create sampling options
opts = SamplingOptions(
    prompt="A beautiful beach",
    width=1360,
    height=768,
    num_steps=4,
    guidance=3.5,
    seed=42
)

# Generate image
x = get_noise(1, opts.height, opts.width, device=device, dtype=torch.bfloat16, seed=opts.seed)
inp = prepare(t5=t5, clip=clip, img=x, prompt=opts.prompt)
timesteps = get_schedule(opts.num_steps, x.shape[-1] * x.shape[-2] // 4)
x = denoise(model, **inp, timesteps=timesteps, guidance=opts.guidance)
x = unpack(x.float(), opts.height, opts.width)
image = ae.decode(x)
```

### External API Integration

FLUX integrates with external APIs through the HuggingFace diffusers library and BFL's commercial API service. This allows access to commercial models and cloud-based inference.

Sources: [demo_gr.py:12-26](), [demo_st.py:16-26]()

## Gradio Web Interface

The Gradio web interface provides a clean, modern web UI for interactive image generation. It's built around the `FluxGenerator` class and offers both text-to-image and image-to-image generation capabilities.

### Running the Gradio Interface

```bash
python demo_gr.py --name=flux-schnell --device=cuda --share
```

Command-line options:
- `--name`: Model name from available configurations
- `--device`: Compute device (cuda/cpu)
- `--offload`: Enable CPU offloading for memory management
- `--share`: Create public sharing link
- `--track_usage`: Enable usage tracking for commercial licensing

### Gradio Architecture

```mermaid
graph TD
    subgraph "Gradio Demo Structure"
        CreateDemo["create_demo()<br>demo_gr.py:175"]
        FluxGenerator["FluxGenerator<br>demo_gr.py:36"]
        GetModels["get_models()<br>demo_gr.py:27"]
        GenerateImage["generate_image()<br>demo_gr.py:51"]
    end
    
    subgraph "UI Components"
        GradioBlocks["gr.Blocks<br>Main Container"]
        PromptTextbox["gr.Textbox<br>Prompt Input"]
        Img2ImgCheckbox["gr.Checkbox<br>Image-to-Image Toggle"]
        InitImage["gr.Image<br>Input Image"]
        AdvancedAccordion["gr.Accordion<br>Advanced Options"]
        GenerateButton["gr.Button<br>Generate"]
        OutputImage["gr.Image<br>Generated Image"]
        DownloadFile["gr.File<br>Download"]
    end
    
    subgraph "Model Management"
        LoadT5["load_t5()<br>flux.util"]
        LoadClip["load_clip()<br>flux.util"]
        LoadFlowModel["load_flow_model()<br>flux.util"]
        LoadAE["load_ae()<br>flux.util"]
        NSFWClassifier["pipeline()<br>nsfw_image_detection"]
    end
    
    CreateDemo --> FluxGenerator
    FluxGenerator --> GetModels
    GetModels --> LoadT5
    GetModels --> LoadClip
    GetModels --> LoadFlowModel
    GetModels --> LoadAE
    GetModels --> NSFWClassifier
    
    GradioBlocks --> PromptTextbox
    GradioBlocks --> Img2ImgCheckbox
    GradioBlocks --> InitImage
    GradioBlocks --> AdvancedAccordion
    GradioBlocks --> GenerateButton
    GradioBlocks --> OutputImage
    GradioBlocks --> DownloadFile
    
    GenerateButton --> GenerateImage
    GenerateImage --> OutputImage
    GenerateImage --> DownloadFile
```

### FluxGenerator Class

The `FluxGenerator` class encapsulates the entire generation pipeline:

```python
class FluxGenerator:
    def __init__(self, model_name: str, device: str, offload: bool, track_usage: bool):
        # Initialize models and components
        self.model, self.ae, self.t5, self.clip, self.nsfw_classifier = get_models(...)
        
    def generate_image(self, width, height, num_steps, guidance, seed, prompt, 
                      init_image=None, image2image_strength=0.0, add_sampling_metadata=True):
        # Main generation pipeline
```

Key features:
- Automatic model management with offloading support
- NSFW content detection with configurable threshold (0.85)
- EXIF metadata embedding for generated images
- Support for both text-to-image and image-to-image generation
- Usage tracking integration for commercial licensing

Sources: [demo_gr.py:36-173](), [demo_gr.py:175-243]()

### Advanced Options

The Gradio interface includes an accordion with advanced options:

- Width/Height sliders (128-8192, step 16)
- Number of steps slider (1-50, default 4 for schnell, 50 for dev)
- Guidance slider (1.0-10.0, disabled for schnell)
- Seed input (-1 for random)
- Metadata inclusion toggle

Sources: [demo_gr.py:199-209]()

## Streamlit Web Interface

The Streamlit interface offers a more interactive experience with real-time updates and dynamic UI elements. It uses Streamlit's caching system for efficient model loading.

### Running the Streamlit Interface

```bash
streamlit run demo_st.py
```

Or with Fire integration:

```bash
python demo_st.py --device=cuda --offload --track_usage
```

### Streamlit Architecture

```mermaid
graph TD
    subgraph "Streamlit App Structure"
        MainFunc["main()<br>demo_st.py:58"]
        GetModels["get_models()<br>@st.cache_resource"]
        GetImage["get_image()<br>demo_st.py:41"]
        SamplingOptions["SamplingOptions<br>flux.cli"]
    end
    
    subgraph "UI Components"
        ModelSelectbox["st.selectbox<br>Model Selection"]
        LoadModelCheckbox["st.checkbox<br>Load Model"]
        Img2ImgCheckbox["st.checkbox<br>Image-to-Image"]
        FileUploader["st.file_uploader<br>Input Image"]
        KeyupPrompt["st_keyup<br>Interactive Prompt"]
        NumberInputs["st.number_input<br>Width/Height/Steps"]
        SampleButton["st.button<br>Sample"]
        DisplayImage["st.image<br>Generated Image"]
        DownloadButton["st.download_button<br>Download"]
    end
    
    subgraph "Session State"
        SessionState["st.session_state<br>samples, seed"]
        SeedCounter["Seed Counter<br>Increment/Decrement"]
    end
    
    subgraph "Generation Pipeline"
        PrepareInput["prepare()<br>flux.sampling"]
        DenoiseStep["denoise()<br>flux.sampling"]
        UnpackStep["unpack()<br>flux.sampling"]
        DecodeStep["ae.decode()"]
        NSFWCheck["nsfw_classifier"]
    end
    
    MainFunc --> GetModels
    MainFunc --> SamplingOptions
    
    ModelSelectbox --> LoadModelCheckbox
    LoadModelCheckbox --> GetModels
    Img2ImgCheckbox --> FileUploader
    FileUploader --> GetImage
    
    KeyupPrompt --> SamplingOptions
    NumberInputs --> SamplingOptions
    SampleButton --> PrepareInput
    
    PrepareInput --> DenoiseStep
    DenoiseStep --> UnpackStep
    UnpackStep --> DecodeStep
    DecodeStep --> NSFWCheck
    NSFWCheck --> SessionState
    
    SessionState --> DisplayImage
    SessionState --> DownloadButton
    
    SeedCounter --> SessionState
```

### Interactive Features

The Streamlit interface includes several unique interactive features:

- **Real-time prompt updates**: Uses `st_keyup` with 300ms debounce for responsive prompt editing
- **Seed increment/decrement**: For flux-schnell, provides buttons to quickly iterate through seeds
- **Dynamic UI**: Controls visibility changes based on model selection (e.g., guidance disabled for schnell)
- **Session state management**: Maintains generation results across interactions
- **Cached model loading**: Uses `@st.cache_resource()` to persist loaded models

```python
# Dynamic seed controls for flux-schnell
if name == "flux-schnell":
    cols = st.columns([5, 1, 1, 5])
    with cols[1]:
        st.button("↩", on_click=increment_counter)
    with cols[2]:
        st.button("↪", on_click=decrement_counter)
```

Sources: [demo_st.py:31-38](), [demo_st.py:123](), [demo_st.py:157-162]()

### Image Processing

The Streamlit interface includes sophisticated image processing:

- **Automatic image preprocessing**: Converts uploaded images to tensors with proper normalization
- **Dynamic resizing**: Option to resize images or use original dimensions for img2img
- **Format handling**: Supports JPG, JPEG, PNG upload formats
- **Memory management**: Automatic cleanup and offloading for efficient resource usage

Sources: [demo_st.py:41-54](), [demo_st.py:171-184]()

## Usage Tracking and Commercial Integration

FLUX interfaces include built-in support for usage tracking and commercial licensing through the BFL API. This enables compliance with commercial licensing terms and access to premium model features.

### Usage Tracking Implementation

```mermaid
graph TD
    subgraph "Usage Tracking Flow"
        GenerateRequest["Image Generation Request"]
        CheckTracking["track_usage parameter"]
        TrackUsageAPI["track_usage_via_api()<br>flux.util"]
        BFLEndpoint["BFL API Endpoint"]
        UsageLogging["Usage Logging"]
    end
    
    subgraph "Interface Integration"
        CLITracking["CLI --track_usage"]
        GradioTracking["Gradio track_usage"]
        StreamlitTracking["Streamlit track_usage"]
    end
    
    GenerateRequest --> CheckTracking
    CheckTracking -- "if enabled" --> TrackUsageAPI
    TrackUsageAPI --> BFLEndpoint
    BFLEndpoint --> UsageLogging
    
    CLITracking --> CheckTracking
    GradioTracking --> CheckTracking
    StreamlitTracking --> CheckTracking
```

### Integration Points

All main interfaces support usage tracking:

- **CLI**: `--track_usage` flag enables tracking for command-line usage
- **Gradio**: `track_usage` parameter in `FluxGenerator` constructor
- **Streamlit**: `track_usage` parameter in `main()` function

When enabled, each successful image generation triggers a call to `track_usage_via_api()` with the model name and generation count.

Sources: [demo_gr.py:167-168](), [demo_st.py:266-267]()

## Common Interface Components

Despite their differences, all FLUX interfaces share common underlying components and utilities:

### Shared Component Architecture

```mermaid
graph TD
    subgraph "User Interfaces"
        CLI["CLI Commands<br>flux.__main__"]
        GradioUI["Gradio UI<br>demo_gr.py"]
        StreamlitUI["Streamlit UI<br>demo_st.py"]
        PythonAPI["Python API<br>Direct Integration"]
    end
    
    subgraph "Shared Core Components"
        SamplingOptions["SamplingOptions<br>flux.cli"]
        ModelUtils["Model Utilities<br>flux.util"]
        SamplingPipeline["Sampling Pipeline<br>flux.sampling"]
        NSFWDetection["NSFW Detection<br>Falconsai/nsfw_image_detection"]
        UsageTracking["Usage Tracking<br>track_usage_via_api()"]
    end
    
    subgraph "Model Management"
        LoadFlowModel["load_flow_model()<br>flux.util"]
        LoadT5["load_t5()<br>flux.util"]
        LoadClip["load_clip()<br>flux.util"]
        LoadAE["load_ae()<br>flux.util"]
        EmbedWatermark["embed_watermark()<br>flux.util"]
    end
    
    subgraph "Sampling Functions"
        GetNoise["get_noise()<br>flux.sampling"]
        Prepare["prepare()<br>flux.sampling"]
        Denoise["denoise()<br>flux.sampling"]
        Unpack["unpack()<br>flux.sampling"]
        GetSchedule["get_schedule()<br>flux.sampling"]
    end
    
    CLI --> SamplingOptions
    CLI --> ModelUtils
    CLI --> SamplingPipeline
    CLI --> UsageTracking
    
    GradioUI --> SamplingOptions
    GradioUI --> ModelUtils
    GradioUI --> SamplingPipeline
    GradioUI --> NSFWDetection
    GradioUI --> UsageTracking
    
    StreamlitUI --> SamplingOptions
    StreamlitUI --> ModelUtils
    StreamlitUI --> SamplingPipeline
    StreamlitUI --> NSFWDetection
    StreamlitUI --> UsageTracking
    
    PythonAPI --> SamplingPipeline
    PythonAPI --> ModelUtils
    
    ModelUtils --> LoadFlowModel
    ModelUtils --> LoadT5
    ModelUtils --> LoadClip
    ModelUtils --> LoadAE
    ModelUtils --> EmbedWatermark
    
    SamplingPipeline --> GetNoise
    SamplingPipeline --> Prepare
    SamplingPipeline --> Denoise
    SamplingPipeline --> Unpack
    SamplingPipeline --> GetSchedule
```

### Core Shared Functions

| Component | Function | Purpose |
|-----------|----------|---------|
| `flux.util` | `load_flow_model()` | Loads main FLUX model |
| `flux.util` | `load_t5()` | Loads T5 text encoder |
| `flux.util` | `load_clip()` | Loads CLIP text encoder |
| `flux.util` | `load_ae()` | Loads autoencoder |
| `flux.util` | `embed_watermark()` | Embeds watermark in images |
| `flux.util` | `track_usage_via_api()` | Tracks usage for licensing |
| `flux.sampling` | `get_noise()` | Generates initial noise |
| `flux.sampling` | `prepare()` | Prepares text embeddings |
| `flux.sampling` | `denoise()` | Performs denoising |
| `flux.sampling` | `unpack()` | Unpacks latents |
| `flux.sampling` | `get_schedule()` | Gets sampling schedule |

Sources: [demo_gr.py:12-26](), [demo_st.py:16-26]()

## Choosing an Interface

Each interface is designed for specific use cases:

- **Command Line Interface**: Best for scripting, batch processing, and technical users who prefer terminal-based tools.
- **Python API**: Ideal for integrating FLUX capabilities into Python applications, notebooks, or custom workflows.
- **Gradio UI**: Good for users who want a simple, clean interface with all options visible at once.
- **Streamlit UI**: Suited for users who prefer a more interactive and dynamic interface with real-time updates.
- **External API**: Best for production applications that need access to premium models or don't want to manage local model deployments.

For more details on specific interface usage, refer to their respective documentation pages:
- [Command Line Interface](#2.1)
- [Python API](#2.2)
- [Gradio UI](#2.3)
- [Streamlit UI](#2.4)

---

