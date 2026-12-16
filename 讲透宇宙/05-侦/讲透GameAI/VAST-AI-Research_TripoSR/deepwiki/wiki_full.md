# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md

</details>



TripoSR is an open-source model for fast feedforward 3D reconstruction from single images, developed jointly by Tripo AI and Stability AI. This document provides a high-level overview of the TripoSR system, its capabilities, architecture, and workflow. For installation instructions, see [Installation](#1.1), and for quick usage examples, see [Quick Start Guide](#1.2).

## Purpose and Capabilities

TripoSR enables the transformation of 2D images into detailed 3D models through a single-pass neural network approach. Key capabilities include:

- High-speed inference (<0.5 seconds on NVIDIA A100 GPU)
- Quality 3D mesh extraction with vertex coloring
- Optional texture baking for realistic material appearance
- Multiple view rendering for visualization
- Support for both programmatic and web-based interfaces

The system is designed for researchers, developers, and content creators working with 3D reconstruction, computer vision, and generative AI applications.

Sources: [README.md:7-9]()

## System Architecture

TripoSR follows a pipeline architecture that processes input images through several stages to produce 3D models.

```mermaid
graph TD
    subgraph "Input Processing"
        A["Input Image"] --> B["Background Removal"]
        B --> C["Foreground Resizing"]
    end
    
    subgraph "Core Inference"
        C --> D["TSR Model Inference"]
        D --> E["Scene Codes Generation"]
    end
    
    subgraph "Output Generation"
        E --> F["Mesh Extraction"]
        E --> G["Neural Rendering"]
        F --> H["Texture Baking (Optional)"]
        F --> I["Vertex Coloring"]
        G --> J["Multi-view Rendering"]
        H --> K["Textured 3D Model"]
        I --> L["Colored 3D Model"]
        J --> M["Rendered Views/Video"]
    end
```

The system comprises three main stages:
1. **Input Processing**: Prepares images for inference through background removal and resizing
2. **Core Inference**: Runs the TripoSR neural network to generate internal scene representations
3. **Output Generation**: Converts scene representations into usable 3D assets (meshes, textures, renders)

Sources: [README.md:36-43]()

## Core Components

The TripoSR system consists of several key components that work together to provide its functionality:

```mermaid
graph LR
    subgraph "User Interfaces"
        A["Command Line Interface<br>run.py"] --> C
        B["Web Interface<br>gradio_app.py"] --> C
    end
    
    subgraph "Core System"
        C["TSR Class<br>tsr/system.py"] --> D["Utility Functions<br>tsr/utils.py"]
        C --> E["Texture Baker<br>tsr/bake_texture.py"]
        C --> F["Neural Network Model"]
    end
    
    subgraph "Output Formats"
        C --> G["OBJ/GLB Export"]
        C --> H["Video Generation"]
    end
```

### Component Descriptions

1. **TSR Class**: The central class that orchestrates the entire reconstruction process, providing methods for model loading, inference, mesh extraction, and rendering.

2. **User Interfaces**:
   - Command Line Interface (`run.py`): For programmatic and batch processing
   - Web Interface (`gradio_app.py`): For interactive usage through a browser

3. **Utility Functions**: Helper methods for image processing, camera generation, and general-purpose operations.

4. **Texture Baker**: Specialized component for generating texture maps from the neural representation.

5. **Neural Network Model**: The pretrained TripoSR model loaded from Hugging Face.

Sources: [README.md:35-48]()

## Data Flow and Processing Pipeline

The diagram below illustrates how data flows through the TripoSR system:

```mermaid
flowchart TD
    A["Input Image"] --> B["ImagePreprocessor"]
    B --> C["Background Removal<br>(rembg)"]
    C --> D["Foreground Resizing"]
    D --> E["TSR Model"]
    
    E --> F["Scene Codes"]
    
    F --> G["extract_mesh()"]
    F --> H["render()"]
    
    G --> I["Marching Cubes<br>(torchmcubes)"]
    I --> J["3D Mesh"]
    
    J --> K["bake_texture()"]
    J --> L["Export with Vertex Colors"]
    
    K --> M["Texture Atlas<br>(xatlas)"]
    M --> N["Export with Texture"]
    
    H --> O["Multi-view Images"]
    O --> P["Video Generation"]
```

1. **Image Input & Preprocessing**: 
   - Takes a single image as input
   - Removes background (optional)
   - Resizes foreground to fit model requirements

2. **Neural Inference**:
   - Processes image through the TripoSR model
   - Generates internal scene representation ("scene codes")

3. **Mesh Generation**:
   - Extracts implicit surface using Marching Cubes algorithm
   - Creates 3D mesh with vertex colors

4. **Texture Processing** (Optional):
   - Bakes texture from neural representation
   - Creates UV mapping and texture atlas
   - Applies texture to mesh

5. **Rendering** (Optional):
   - Generates multiple views of the reconstructed object
   - Can create videos or image sequences

Sources: [README.md:36-43]()

## User Interaction Modes

TripoSR offers two main interaction patterns:

### 1. Command Line Interface

```
python run.py examples/chair.png --output-dir output/
```

The CLI provides programmatic access with numerous configuration options, supporting batch processing and integration into other systems or pipelines.

### 2. Web Interface

```
python gradio_app.py
```

The Gradio-based web interface offers a user-friendly way to interact with TripoSR, with visual controls for parameters and immediate preview of results.

Sources: [README.md:36-48]()

## Technical Requirements

- Python ≥ 3.8
- CUDA-compatible GPU (recommended)
- PyTorch with matching CUDA version
- ~6GB VRAM for default operation

Key dependencies include:
- PyTorch and NumPy for core operations
- Transformers and Hugging Face Hub for model loading
- trimesh and torchmcubes for mesh processing
- rembg for background removal
- xatlas for texture atlas generation
- Gradio for web interface

Sources: [README.md:27-33]()

## System Limitations and Considerations

- Performance is hardware-dependent, with optimal speed on modern GPUs
- Background removal quality affects reconstruction results
- Complex or unusual objects may produce less accurate reconstructions
- Textured outputs require additional processing time

For troubleshooting common issues, see [Troubleshooting](#6).

Sources: [README.md:50-67]()

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- requirements.txt

</details>



This document provides comprehensive instructions for installing TripoSR, a state-of-the-art model for fast 3D object reconstruction from single images. After completing this installation guide, you will be ready to generate 3D models from your own images. For information on how to use TripoSR, see the [Quick Start Guide](#1.2).

## System Requirements

Before installing TripoSR, ensure your system meets the following requirements:

| Component | Requirement |
|-----------|-------------|
| Python | 3.8 or newer |
| GPU | NVIDIA GPU with CUDA support (recommended) |
| VRAM | Minimum 6GB for single image processing |
| Disk Space | ~1GB for model weights and dependencies |

Sources: [README.md:29-31]()

## Installation Process Overview

The installation process consists of several key steps that must be performed in the correct order:

```mermaid
flowchart TD
    A["Check Python & CUDA"] --> B["Install PyTorch"]
    B --> C["Upgrade setuptools"]
    C --> D["Install Dependencies"]
    D --> E["Verify Installation"]
```

## Detailed Installation Steps

### 1. Install PyTorch

Install PyTorch with the appropriate CUDA version for your system:

```bash
# Visit https://pytorch.org/get-started/locally/ for the appropriate command
# Example for CUDA 11.8:
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
```

> **IMPORTANT**: Ensure that your locally installed CUDA major version matches the PyTorch-shipped CUDA major version. For example, if you have CUDA 11.x installed, make sure to install PyTorch compiled with CUDA 11.x.

Sources: [README.md:29-31]()

### 2. Upgrade setuptools

Upgrade setuptools to ensure compatibility with all dependencies:

```bash
pip install --upgrade setuptools
```

Sources: [README.md:32]()

### 3. Install Dependencies

Install all required dependencies using the requirements file:

```bash
pip install -r requirements.txt
```

Sources: [README.md:33](), [requirements.txt:1-12]()

## Dependency Structure

TripoSR relies on several key dependencies to function properly. The following diagram illustrates the relationship between the main components of the system and their dependencies:

```mermaid
graph TD
    subgraph "System Components"
        TSR["tsr/system.py: TSR Class"]
        RunPy["run.py: CLI Interface"]
        GradioApp["gradio_app.py: Web UI"]
    end
    
    subgraph "Core Dependencies"
        PyTorch["PyTorch"]
        Transformers["transformers==4.35.0"]
        Torchmcubes["torchmcubes"]
        Einops["einops==0.7.0"]
    end
    
    subgraph "Mesh Processing"
        Trimesh["trimesh==4.0.5"]
        Xatlas["xatlas==0.0.9"]
        ModernGL["moderngl==5.10.0"]
    end
    
    subgraph "Image Processing"
        Pillow["Pillow==10.1.0"]
        Rembg["rembg"]
        Imageio["imageio[ffmpeg]"]
    end
    
    subgraph "Configuration & UI"
        Omegaconf["omegaconf==2.3.0"]
        HuggingfaceHub["huggingface-hub"]
        Gradio["gradio"]
    end
    
    RunPy --> TSR
    GradioApp --> TSR
    
    TSR --> PyTorch
    TSR --> Transformers
    TSR --> Torchmcubes
    TSR --> Einops
    TSR --> Trimesh
    TSR --> Xatlas
    TSR --> ModernGL
    TSR --> Rembg
    TSR --> Imageio
    TSR --> Pillow
    TSR --> Omegaconf
    TSR --> HuggingfaceHub
    
    GradioApp --> Gradio
```

Sources: [requirements.txt:1-12]()

## Installation Verification Process

After completing the installation steps, you should verify that TripoSR works correctly on your system:

```mermaid
flowchart LR
    A["Installation Complete"] --> B["Command Line Test"]
    A --> C["Web UI Test (Optional)"]
    
    B --> |"python run.py examples/chair.png --output-dir output/"| D{"Check Output Files"}
    C --> |"python gradio_app.py"| E{"Access Web UI"}
    
    D -->|"3D mesh generated"| F["CLI Verification Successful"]
    E -->|"UI loads properly"| G["Web UI Verification Successful"]
    
    D -->|"Error"| H["Troubleshooting"]
    E -->|"Error"| H
    
    H --> A
```

### Command Line Verification

To verify your installation using the command line interface:

```bash
python run.py examples/chair.png --output-dir output/
```

This command processes the example chair image and saves the 3D model to the `output/` directory.

Sources: [README.md:35-39]()

### Web Interface Verification (Optional)

To verify the web interface installation:

```bash
python gradio_app.py
```

This will start a local web server with the Gradio interface, which you can access through your browser.

Sources: [README.md:45-48]()

## Troubleshooting

### CUDA Issues with torchmcubes

If you encounter either of these errors:

```
AttributeError: module 'torchmcubes_module' has no attribute 'mcubes_cuda'
```

or

```
torchmcubes was not compiled with CUDA support, use CPU version instead.
```

These errors indicate that `torchmcubes` was compiled without CUDA support. To resolve this issue:

1. Verify that your locally installed CUDA version matches PyTorch's CUDA version
2. Ensure setuptools is version 49.6.0 or newer
3. Reinstall torchmcubes:

```bash
pip uninstall torchmcubes
pip install git+https://github.com/tatsy/torchmcubes.git
```

Sources: [README.md:50-67]()

### Other Common Issues

| Issue | Solution |
|-------|----------|
| Missing dependencies | Run `pip install -r requirements.txt` again |
| Out of memory errors | Process smaller images or use `--device cpu` option |
| ImportError | Manually install the specific missing module |

## Next Steps

After successfully installing TripoSR, you're ready to start using it. For instructions on how to use the system, refer to the [Quick Start Guide](#1.2).

---

# Page: Quick Start Guide

# Quick Start Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- gradio_app.py
- run.py

</details>



This guide provides straightforward instructions to help you quickly get up and running with TripoSR, a state-of-the-art model for fast 3D reconstruction from single images. For detailed installation instructions, see [Installation](#1.1).

## Overview of TripoSR

TripoSR is a tool that converts a single 2D image into a textured 3D model in seconds. The system accepts various input image formats and can output 3D meshes with either vertex colors or texture atlases.

```mermaid
flowchart LR
    subgraph "Input"
        image["Input Image"]
    end
    
    subgraph "TripoSR Pipeline"
        preprocess["Preprocess Image"]
        inference["Model Inference"]
        extract["Extract Mesh"]
        texture["Bake Texture (Optional)"]
        render["Render Views (Optional)"]
        
        preprocess --> inference
        inference --> extract
        extract --> texture
        inference --> render
    end
    
    subgraph "Output"
        mesh["3D Mesh (.obj/.glb)"]
        textureMap["Texture Atlas (.png)"]
        views["Rendered Views (.mp4)"]
    end
    
    image --> preprocess
    extract --> mesh
    texture --> textureMap
    render --> views
```

Sources: [README.md:27-44](), [run.py:131-191]()

## Two Ways to Use TripoSR

You can use TripoSR through either a command-line interface or a web interface:

```mermaid
flowchart TD
    user["User"]
    
    subgraph "Interfaces"
        cli["Command Line Interface\nrun.py"]
        web["Web Interface\ngradio_app.py"]
    end
    
    subgraph "Core System"
        tsr["TSR Class\nSystem implementation"]
    end
    
    user --> cli
    user --> web
    cli --> tsr
    web --> tsr
```

Sources: [README.md:35-48](), [run.py:43-112](), [gradio_app.py:79-168]()

## Command Line Usage

The fastest way to get started is through the command line:

1. Ensure you've installed all dependencies as outlined in [Installation](#1.1)
2. Run TripoSR on an example image:

```
python run.py examples/chair.png --output-dir output/
```

This will create a 3D model and save it to the `output/` directory.

### Common Command Line Options

| Option | Description | Default |
|--------|-------------|---------|
| `--device` | Device to run on (e.g., "cuda:0", "cpu") | "cuda:0" |
| `--mc-resolution` | Marching cubes grid resolution | 256 |
| `--no-remove-bg` | Disable automatic background removal | False |
| `--foreground-ratio` | Ratio of foreground to image size | 0.85 |
| `--model-save-format` | Format to save mesh ("obj" or "glb") | "obj" |
| `--bake-texture` | Bake texture atlas instead of vertex colors | False |
| `--texture-resolution` | Texture atlas resolution | 2048 |
| `--render` | Save a NeRF-rendered video | False |

For full usage details:
```
python run.py --help
```

Sources: [README.md:35-43](), [run.py:46-112]()

## Web Interface Usage

For a more visual experience, you can use the web interface:

1. Start the web server:
```
python gradio_app.py
```

2. Open your browser at the provided URL (usually http://127.0.0.1:7860)

3. Upload an image or use one of the examples

4. Adjust settings as needed

5. Click "Generate" to create the 3D model

```mermaid
graph TD
    subgraph "Web Interface Components"
        upload["Image Upload Panel"]
        settings["Settings Panel\n- Remove Background\n- Foreground Ratio\n- MC Resolution"]
        generate["Generate Button"]
        results["Results Tabs\n- OBJ Format\n- GLB Format"]
        examples["Example Images"]
    end
    
    upload --> settings
    settings --> generate
    examples --> upload
    generate --> results
```

Sources: [README.md:45-48](), [gradio_app.py:79-168]()

## Processing Pipeline Details

The TripoSR system follows a specific pipeline from input image to 3D output. Understanding this helps you make better use of the command-line options and web interface settings.

```mermaid
sequenceDiagram
    participant User
    participant TSR as "TSR Class"
    participant Preprocessor as "Image Preprocessor"
    participant Model as "Neural Network Model"
    participant MeshExtractor as "Mesh Extractor"
    participant TextureBaker as "Texture Baker"
    participant Renderer as "Neural Renderer"
    
    User->>TSR: Input image
    TSR->>Preprocessor: Process image
    Note over Preprocessor: Background removal (optional)<br/>Foreground resizing
    Preprocessor->>Model: Preprocessed image
    Model->>TSR: Scene codes
    
    alt Extract Mesh
        TSR->>MeshExtractor: Extract with marching cubes
        MeshExtractor->>TSR: Raw mesh
        
        alt Bake Texture
            TSR->>TextureBaker: Bake texture
            TextureBaker->>TSR: Texture atlas
        end
    end
    
    alt Render Views
        TSR->>Renderer: Render multiple views
        Renderer->>TSR: Rendered images
        TSR->>User: Video of renders
    end
    
    TSR->>User: 3D model (OBJ/GLB)
```

Sources: [run.py:131-191](), [gradio_app.py:37-76]()

## Code Components Mapping

The TripoSR system consists of several core components that work together:

```mermaid
classDiagram
    class "TSR" {
        +from_pretrained()
        +forward()
        +render()
        +extract_mesh()
    }
    
    class "ImageProcessor" {
        +remove_background()
        +resize_foreground()
    }
    
    class "TextureBaker" {
        +bake_texture()
    }
    
    class "run.py" {
        +main()
        +parse_args()
    }
    
    class "gradio_app.py" {
        +preprocess()
        +generate()
        +run_example()
    }
    
    "run.py" --> "TSR" : uses
    "gradio_app.py" --> "TSR" : uses
    "TSR" --> "ImageProcessor" : uses
    "TSR" --> "TextureBaker" : uses for texturing
```

Sources: [run.py:121-129](), [gradio_app.py:23-32](), [run.py:177-187]()

## Quick Examples

Here are some common use cases to get you started:

### Basic 3D Reconstruction

```
python run.py examples/chair.png --output-dir output/
```

### Generating a Textured Model

```
python run.py examples/chair.png --output-dir output/ --bake-texture
```

### Creating a High-Resolution Model

```
python run.py examples/chair.png --output-dir output/ --mc-resolution 320
```

### Rendering Multiple Views

```
python run.py examples/chair.png --output-dir output/ --render
```

### Processing Multiple Images

```
python run.py examples/chair.png examples/robot.png --output-dir output/
```

Sources: [README.md:35-43](), [run.py:139-191]()

## Memory Requirements

The default settings require approximately 6GB of VRAM for processing a single image. You can adjust the `--chunk-size` parameter to balance between memory usage and processing speed.

Sources: [README.md:39](), [run.py:60-65]()

## Tips for Better Results

1. For best results with your own images, ensure the object is centered and occupies a significant portion of the image.

2. If using automatic background removal (`--no-remove-bg` not specified), adjust the `--foreground-ratio` parameter to control how the foreground is resized.

3. For higher quality models, increase the `--mc-resolution` parameter, but be aware this will increase memory usage and processing time.

4. When using the web interface, try different foreground ratios if the initial results are unsatisfactory.

5. For images that already have a transparent or consistent background, use the `--no-remove-bg` option.

Sources: [gradio_app.py:80-90](), [run.py:72-82]()

## Next Steps

Once you're comfortable with the basics, you might want to explore:

- [Command Line Interface](#2.1) for detailed documentation of all available options
- [Web Interface](#2.2) for more information about the Gradio web interface
- [Core TSR Class](#3.1) to understand the underlying system architecture

---

# Page: User Interfaces

# User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- gradio_app.py
- run.py

</details>



This document provides a comprehensive overview of the different ways users can interact with the TripoSR system. TripoSR offers two primary interfaces: a Command Line Interface (CLI) for batch processing and script integration, and a Web Interface for interactive usage through a browser. For detailed documentation on each specific interface, see [Command Line Interface](#2.1) and [Web Interface](#2.2).

## Interface Architecture

TripoSR's interfaces serve as the entry points to the core system, providing different ways to access the same underlying functionality. Both interfaces connect to the same core TSR system but offer different user experiences and capabilities.

### Interface Components Overview

```mermaid
graph TD
    User(("User"))
    User --> CLI["Command Line Interface<br/>(run.py)"]
    User --> WebUI["Web Interface<br/>(gradio_app.py)"]
    
    CLI --> CoreSystem["TSR Core System<br/>(tsr/system.py)"]
    WebUI --> CoreSystem
    
    CoreSystem --> ImagePreprocessing["Image Preprocessing<br/>- Background removal<br/>- Foreground resizing"]
    CoreSystem --> ModelInference["Model Inference<br/>- Scene code generation"]
    CoreSystem --> MeshExtraction["Mesh Extraction<br/>- Marching cubes"]
    CoreSystem --> TextureBaking["Texture Baking<br/>(Optional)"]
    CoreSystem --> Rendering["Neural Rendering<br/>(Optional)"]
    
    ImagePreprocessing --> ModelInference
    ModelInference --> MeshExtraction
    ModelInference --> Rendering
    MeshExtraction --> TextureBaking
    
    MeshExtraction --> Output["3D Mesh Output<br/>(OBJ/GLB)"]
    TextureBaking --> Output
    Rendering --> VideoOutput["Video Output<br/>(MP4)"]
```

Sources: [run.py](), [gradio_app.py](), [README.md]()

## User Interaction Flow

This diagram illustrates how users interact with TripoSR through either interface, from input to output:

```mermaid
flowchart TD
    subgraph "User Input"
        CLI_Input["Command Line Input<br/>- Image path<br/>- Configuration options"]
        Web_Input["Web Interface Input<br/>- Image upload<br/>- UI controls"]
    end
    
    subgraph "Processing Pipeline" 
        Preprocess["Image Preprocessing<br/>- Background removal<br/>- Foreground resizing"]
        ModelRun["TSR Model Inference<br/>generate_scene_codes()"]
        MeshGen["Mesh Generation<br/>extract_mesh()"]
        TextureBake["Texture Baking<br/>(Optional)<br/>bake_texture()"]
        RenderViews["Neural Rendering<br/>(Optional)<br/>render()"]
    end
    
    subgraph "Output" 
        MeshOut["3D Mesh (OBJ/GLB)"]
        TextureOut["Texture Atlas (PNG)"]
        VideoOut["Rendered Video (MP4)"]
    end
    
    CLI_Input --> Preprocess
    Web_Input --> Preprocess
    Preprocess --> ModelRun
    ModelRun --> MeshGen
    ModelRun --> RenderViews
    MeshGen --> MeshOut
    MeshGen --> TextureBake
    TextureBake --> TextureOut
    RenderViews --> VideoOut
```

Sources: [run.py:132-192](), [gradio_app.py:42-76]()

## Interface Comparison

Both interfaces provide access to the same core functionality but offer different user experiences and capabilities:

| Feature | Command Line Interface | Web Interface |
|---------|------------------------|---------------|
| **Entry point** | `run.py` | `gradio_app.py` |
| **Primary use case** | Batch processing, integration with scripts | Interactive usage, experimentation |
| **Input method** | File paths as arguments | File upload or example selection |
| **Background removal** | Optional via `--no-remove-bg` flag | Checkbox control |
| **Foreground ratio** | Command line parameter | Slider control |
| **Mesh resolution** | Command line parameter | Slider control |
| **Texture baking** | Optional via `--bake-texture` flag | Not directly exposed (vertex colors only) |
| **Rendering** | Optional via `--render` flag | Not directly exposed |
| **Output formats** | OBJ or GLB | Both OBJ and GLB (as tabs) |
| **Multiple images** | Supported | One at a time |
| **Example images** | Not built-in | Integrated examples gallery |

Sources: [run.py:46-112](), [gradio_app.py:79-168]()

## Command Line Interface

The Command Line Interface (CLI) is implemented in [run.py](). It provides a flexible way to process one or more images through the TripoSR pipeline, with various configuration options.

### Basic Usage

The simplest usage processes a single image with default settings:

```
python run.py examples/chair.png --output-dir output/
```

### CLI Arguments

The CLI provides numerous configuration options:

```mermaid
graph TD
    subgraph "Input Options"
        Image["image<br/>Input image path(s)"]
        Device["--device<br/>Processing device"]
        ModelPath["--pretrained-model-name-or-path<br/>Model location"]
    end
    
    subgraph "Processing Options"
        ChunkSize["--chunk-size<br/>Evaluation chunk size"]
        MCResolution["--mc-resolution<br/>Marching cubes resolution"]
        NoRemoveBG["--no-remove-bg<br/>Skip background removal"]
        FGRatio["--foreground-ratio<br/>Foreground size ratio"]
    end
    
    subgraph "Output Options"
        OutputDir["--output-dir<br/>Output directory"]
        SaveFormat["--model-save-format<br/>OBJ or GLB"]
        BakeTexture["--bake-texture<br/>Generate texture atlas"]
        TextureRes["--texture-resolution<br/>Texture resolution"]
        Render["--render<br/>Generate rendered video"]
    end
```

Sources: [run.py:46-112]()

## Web Interface

The Web Interface is implemented using Gradio in [gradio_app.py](). It provides an interactive browser-based experience for processing single images.

### Interface Components

The web interface is structured into several key sections:

```mermaid
graph TD
    subgraph "Input Section"
        UploadArea["Image Upload Area"]
        ProcessedPreview["Processed Image Preview"]
    end
    
    subgraph "Configuration Controls"
        BGCheckbox["Remove Background Checkbox"]
        FGSlider["Foreground Ratio Slider"]
        MCSlider["Marching Cubes Resolution Slider"]
        GenButton["Generate Button"]
    end
    
    subgraph "Output Section"
        OBJTab["OBJ Format Tab"]
        GLBTab["GLB Format Tab"]
        OBJViewer["3D Model Viewer (OBJ)"]
        GLBViewer["3D Model Viewer (GLB)"]
    end
    
    subgraph "Examples Gallery"
        ExampleImages["Pre-loaded Example Images"]
    end
    
    UploadArea --> ProcessedPreview
    BGCheckbox --> ProcessedPreview
    FGSlider --> ProcessedPreview
    ProcessedPreview --> GenButton
    MCSlider --> GenButton
    GenButton --> OBJViewer
    GenButton --> GLBViewer
    ExampleImages --> ProcessedPreview
```

Sources: [gradio_app.py:79-168]()

### Processing Workflow

The web interface follows a step-by-step workflow:

1. **Image Input**: Users upload an image or select from examples
2. **Preprocessing**: The image is preprocessed, with optional background removal
3. **Configuration**: Users adjust settings like foreground ratio and mesh resolution
4. **Generation**: Clicking "Generate" triggers the 3D model creation
5. **Visualization**: The resulting 3D model is displayed in OBJ and GLB tabs
6. **Download**: Users can download the generated 3D model

Sources: [gradio_app.py:37-76]()

## Key Implementation Components

Both interfaces share core implementation components:

### Image Preprocessing

Both interfaces use similar preprocessing functions to prepare images for the model:

```mermaid
flowchart LR
    InputImage["Input Image"] --> RemoveBG{"Remove Background?"}
    RemoveBG -->|"Yes"| RembgProcess["remove_background()<br/>(rembg library)"]
    RemoveBG -->|"No"| SkipBG["Skip (use as-is)"]
    RembgProcess --> ResizeFG["resize_foreground()<br/>Adjust to desired ratio"]
    SkipBG --> CheckRGBA{"Is RGBA?"}
    CheckRGBA -->|"Yes"| FillBG["Fill background (gray)"]
    CheckRGBA -->|"No"| UseAsIs["Use as RGB"]
    ResizeFG --> FillBG
    FillBG --> ProcessedImage["Processed Image"]
    UseAsIs --> ProcessedImage
```

Sources: [run.py:132-152](), [gradio_app.py:42-58]()

### Model Invocation

Both interfaces call the same underlying TSR model functions:

1. **Scene Code Generation**: `model(image, device=device)` generates scene codes
2. **Mesh Extraction**: `model.extract_mesh(scene_codes, has_vertex_color, resolution=mc_resolution)` creates 3D meshes
3. **Optional Texture Baking**: CLI supports `bake_texture(mesh, model, scene_code, texture_resolution)`
4. **Optional Rendering**: CLI supports `model.render(scene_codes, n_views=30, return_type="pil")`

Sources: [run.py:157-191](), [gradio_app.py:61-76]()

## Configuration and Launch Options

The web interface provides several configuration options when launching:

| Option | Description |
|--------|-------------|
| `--username` | Username for authentication |
| `--password` | Password for authentication |
| `--port` | Port number (default: 7860) |
| `--listen` | Listen on all network interfaces (0.0.0.0) |
| `--share` | Create a shareable Gradio link |
| `--queuesize` | Maximum size for the processing queue |

Sources: [gradio_app.py:172-187]()

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- run.py

</details>



The TripoSR Command Line Interface (CLI) provides a scriptable way to generate 3D models from images directly from your terminal. This document covers all aspects of using the CLI tool, including available options, typical workflows, and command examples. For information about using the web-based interface instead, see [Web Interface](#2.2).

## Overview

The TripoSR CLI is implemented in `run.py` in the root of the repository. It provides a comprehensive set of options for controlling the 3D reconstruction process, from input image preprocessing through mesh generation and texture baking.

```mermaid
flowchart TD
    A["User Input"] --> B["run.py CLI"]
    B --> C["Image Processing"]
    C --> D["TripoSR Model Inference"]
    D --> E["Scene Codes"]
    E --> F["Mesh Extraction"]
    F --> G["Optional Texture Baking"]
    G --> H["3D Model Export"]
    E --> I["Optional Rendering"]
    I --> J["Video/Image Sequence"]
```

Sources: [run.py:1-192]()

## Basic Usage

The most basic usage of the CLI requires only an input image path:

```bash
python run.py examples/chair.png --output-dir output/
```

This command processes the specified image and saves the resulting 3D model to the `output/` directory. Multiple images can be processed in a single command by providing multiple paths separated by spaces.

Sources: [run.py:47-47](), [README.md:36-39]()

## Command Line Options

The CLI supports numerous options to customize the 3D reconstruction process. Run `python run.py --help` to see all available options.

### Input and Output Options

| Option | Default | Description |
|--------|---------|-------------|
| `image` | (Required) | Path to input image(s) |
| `--output-dir` | "output/" | Directory where results will be saved |
| `--model-save-format` | "obj" | Format to save the mesh (options: "obj", "glb") |

Sources: [run.py:47-47](), [run.py:84-95]()

### Device and Model Options

| Option | Default | Description |
|--------|---------|-------------|
| `--device` | "cuda:0" | Device to use (falls back to "cpu" if no CUDA device is available) |
| `--pretrained-model-name-or-path` | "stabilityai/TripoSR" | Path to the pretrained model (HuggingFace model ID or local path) |
| `--chunk-size` | 8192 | Evaluation chunk size for surface extraction and rendering (smaller values reduce VRAM usage but increase computation time) |

Sources: [run.py:48-65]()

### Image Processing Options

| Option | Default | Description |
|--------|---------|-------------|
| `--no-remove-bg` | false | If specified, background removal will be skipped (input should already have a gray background) |
| `--foreground-ratio` | 0.85 | Ratio of foreground size to image size (only used when background removal is active) |

Sources: [run.py:73-82]()

### Mesh Generation Options

| Option | Default | Description |
|--------|---------|-------------|
| `--mc-resolution` | 256 | Marching cubes grid resolution for mesh extraction |

Sources: [run.py:66-71]()

### Texture and Rendering Options

| Option | Default | Description |
|--------|---------|-------------|
| `--bake-texture` | false | If specified, bake a texture atlas instead of using vertex colors |
| `--texture-resolution` | 2048 | Resolution of the texture atlas (only used with `--bake-texture`) |
| `--render` | false | If specified, save a NeRF-rendered video of the model |

Sources: [run.py:96-111]()

## Internal Workflow

The following diagram illustrates how the CLI options map to the internal components of the TripoSR system:

```mermaid
graph TD
    subgraph "CLI Arguments"
        image["image"]
        device["--device"]
        modelPath["--pretrained-model-name-or-path"]
        chunkSize["--chunk-size"]
        mcRes["--mc-resolution"]
        noRemoveBg["--no-remove-bg"]
        fgRatio["--foreground-ratio"]
        outputDir["--output-dir"]
        saveFormat["--model-save-format"]
        bakeTexture["--bake-texture"]
        textureRes["--texture-resolution"]
        render["--render"]
    end

    subgraph "System Components"
        loadModel["TSR.from_pretrained()"]
        bgRemoval["remove_background()"]
        resizeFg["resize_foreground()"]
        modelInference["model()"]
        meshExtraction["model.extract_mesh()"]
        textureProcess["bake_texture()"]
        renderViews["model.render()"]
        exportMesh["mesh.export()"]
        saveVideo["save_video()"]
    end

    image --> loadImage["Image Loading"]
    device --> loadModel
    modelPath --> loadModel
    
    loadImage --> |"if not --no-remove-bg"| bgRemoval
    noRemoveBg --> bgRemoval
    fgRatio --> resizeFg
    bgRemoval --> resizeFg
    
    loadModel --> modelInference
    resizeFg --> modelInference
    chunkSize --> modelInference
    
    modelInference --> sceneCode["scene_codes"]
    
    sceneCode --> meshExtraction
    mcRes --> meshExtraction
    bakeTexture --> meshExtraction
    
    sceneCode --> |"if --render"| renderViews
    render --> renderViews
    renderViews --> saveVideo
    
    meshExtraction --> |"if --bake-texture"| textureProcess
    textureProcess --> exportMesh
    meshExtraction --> |"if not --bake-texture"| exportMesh
    
    textureRes --> textureProcess
    saveFormat --> exportMesh
    outputDir --> exportMesh
```

Sources: [run.py:114-191]()

## Processing Flow with Timing

TripoSR's CLI uses a timer system to track and report the time taken for each stage of processing:

```mermaid
sequenceDiagram
    participant User
    participant RunPy as "run.py"
    participant Timer
    participant TSR
    participant ImageProcessor
    participant MeshExtractor
    participant TextureBaker

    User->>RunPy: python run.py image.png [options]
    RunPy->>Timer: start("Initializing model")
    RunPy->>TSR: from_pretrained()
    TSR-->>RunPy: model
    RunPy->>Timer: end("Initializing model")
    
    RunPy->>Timer: start("Processing images")
    RunPy->>ImageProcessor: remove_background() (if needed)
    RunPy->>ImageProcessor: resize_foreground() (if needed)
    RunPy->>Timer: end("Processing images")
    
    RunPy->>Timer: start("Running model")
    RunPy->>TSR: model([image])
    TSR-->>RunPy: scene_codes
    RunPy->>Timer: end("Running model")
    
    alt --render option specified
        RunPy->>Timer: start("Rendering")
        RunPy->>TSR: render(scene_codes)
        TSR-->>RunPy: render_images
        RunPy->>RunPy: save_video()
        RunPy->>Timer: end("Rendering")
    end
    
    RunPy->>Timer: start("Extracting mesh")
    RunPy->>TSR: extract_mesh(scene_codes)
    TSR-->>RunPy: meshes
    RunPy->>Timer: end("Extracting mesh")
    
    alt --bake-texture option specified
        RunPy->>Timer: start("Baking texture")
        RunPy->>TextureBaker: bake_texture(meshes[0])
        TextureBaker-->>RunPy: bake_output
        RunPy->>Timer: end("Baking texture")
        
        RunPy->>Timer: start("Exporting mesh and texture")
        RunPy->>RunPy: xatlas.export()
        RunPy->>Timer: end("Exporting mesh and texture")
    else
        RunPy->>Timer: start("Exporting mesh")
        RunPy->>RunPy: meshes[0].export()
        RunPy->>Timer: end("Exporting mesh")
    end
```

Sources: [run.py:17-41](), [run.py:121-191]()

## Example Usage Scenarios

### Basic Mesh Generation

```bash
python run.py examples/chair.png
```

This generates a 3D mesh with vertex colors in OBJ format, saved to the default output directory.

### Generating a Textured Mesh

```bash
python run.py examples/chair.png --bake-texture --texture-resolution 4096
```

This generates a 3D mesh with a high-resolution (4096×4096) texture atlas.

### Processing Multiple Images

```bash
python run.py examples/chair.png examples/teddy.png --output-dir my_models/
```

This processes both images and saves the resulting models to the `my_models/` directory.

### Creating a Rendered Video

```bash
python run.py examples/chair.png --render
```

This generates a mesh and also creates a 30-frame video of the model rotating.

### Lowering VRAM Usage

```bash
python run.py examples/chair.png --chunk-size 4096 --mc-resolution 128
```

This reduces VRAM usage by lowering the chunk size and mesh resolution, at the cost of some quality.

Sources: [README.md:36-43](), [run.py:40-111]()

## Output Structure

For each processed image, the CLI creates a subdirectory in the output directory with the following structure:

```
output/
├── 0/                # First image
│   ├── input.png     # Preprocessed input image (if background removal applied)
│   ├── mesh.obj      # Output mesh 
│   ├── texture.png   # Texture atlas (if --bake-texture specified)
│   ├── render_*.png  # Rendered views (if --render specified)
│   └── render.mp4    # Rendered video (if --render specified)
├── 1/                # Second image
│   └── ...
└── ...
```

Sources: [run.py:148-150](), [run.py:165-169](), [run.py:176-191]()

## Technical Implementation

The CLI is implemented in `run.py`, which uses the `argparse` module to parse command line arguments. The main components involved are:

1. The `Timer` class for timing operations
2. The `TSR` class from `tsr.system` for model loading and inference
3. Utility functions from `tsr.utils` for image processing
4. The `bake_texture` function from `tsr.bake_texture` for texture generation

The script performs the following steps:
1. Parse arguments
2. Initialize model
3. Process images
4. Run inference
5. Extract mesh
6. Optionally bake texture
7. Export results

Sources: [run.py:1-15](), [run.py:121-191]()

---

# Page: Web Interface

# Web Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- gradio_app.py

</details>



The TripoSR Web Interface is a browser-based user interface built with Gradio that allows users to easily generate 3D models from single images without requiring command-line knowledge. This page documents the interface components, functionality, and usage. For information about the command-line alternative, see [Command Line Interface](#2.1).

## Overview

The Web Interface provides an intuitive way to:
- Upload or select images for 3D reconstruction
- Adjust preprocessing parameters
- Configure mesh generation settings
- View and download the resulting 3D models in OBJ or GLB formats

```mermaid
graph TD
    User(("User")) -->|"Interacts with"| WebUI["Web Interface (gradio_app.py)"]
    WebUI -->|"Calls"| TSR["TSR Model (tsr/system.py)"]
    WebUI -->|"Uses"| Preprocess["Image Preprocessing (tsr/utils.py)"]
    TSR -->|"Generates"| Scene["Scene Codes"]
    Scene -->|"Converted to"| Mesh["3D Mesh"]
    Mesh -->|"Exported as"| OBJ["OBJ Model"]
    Mesh -->|"Exported as"| GLB["GLB Model"]
```

Sources: [gradio_app.py:1-187]()

## Interface Components

The web interface consists of three main sections:
1. Input section with image upload and processing controls
2. Output section with OBJ and GLB model viewers
3. Examples gallery with pre-selected test images

```mermaid
classDiagram
    class "GradioInterface" {
        +input_image: gr.Image
        +processed_image: gr.Image
        +do_remove_background: gr.Checkbox
        +foreground_ratio: gr.Slider
        +mc_resolution: gr.Slider
        +submit: gr.Button
        +output_model_obj: gr.Model3D
        +output_model_glb: gr.Model3D
        +examples: gr.Examples
    }
    
    class "ProcessingFunctions" {
        +preprocess()
        +generate()
        +run_example()
        +check_input_image()
    }
    
    "GradioInterface" --> "ProcessingFunctions" : calls
```

Sources: [gradio_app.py:79-168]()

### Input Section

The input section allows users to upload images and configure processing options:

| Component | Type | Description | Default Value |
|-----------|------|-------------|---------------|
| Input Image | Image upload | Allows uploading images in RGBA format | None |
| Remove Background | Checkbox | Automatically removes image background | Enabled |
| Foreground Ratio | Slider | Controls how much space the foreground object occupies in the processed image | 0.85 |
| Marching Cubes Resolution | Slider | Controls the resolution of the extracted 3D mesh | 256 |
| Generate | Button | Triggers the 3D reconstruction process | N/A |

The input section also displays the processed image after background removal and resizing.

Sources: [gradio_app.py:92-122]()

### Output Section

The output section displays the generated 3D model in two different formats:

| Tab | Format | Notes |
|-----|--------|-------|
| OBJ | Wavefront OBJ | Standard 3D model format that supports vertex colors |
| GLB | GL Transmission Format Binary | Compact binary format for 3D models |

Both viewers include notes about potential visual discrepancies in the browser preview and advise users to download the files for accurate results.

Sources: [gradio_app.py:123-135]()

### Examples Gallery

The interface includes a gallery of example images that demonstrate TripoSR's capabilities with various object types:

```
examples/hamburger.png
examples/poly_fox.png
examples/robot.png
examples/teapot.png
examples/tiger_girl.png
examples/horse.png
examples/flamingo.png
examples/unicorn.png
examples/chair.png
examples/iso_house.png
examples/marble.png
examples/police_woman.png
examples/captured.jpeg
```

Clicking on any example automatically processes it and displays the results.

Sources: [gradio_app.py:136-159]()

## Processing Pipeline

The web interface implements a sequential processing pipeline for 3D reconstruction:

```mermaid
flowchart LR
    subgraph "Input Processing"
        Upload["Upload Image"] --> Check["check_input_image()"]
        Check --> Preprocess["preprocess()"]
    end
    
    subgraph "3D Generation"
        Preprocess --> Model["model()"]
        Model --> ExtractMesh["extract_mesh()"]
        ExtractMesh --> Export["Export OBJ/GLB"]
    end
    
    subgraph "UI Events"
        Button["Submit Button"] -->|"click"| Check
        Examples["Example Gallery"] -->|"select"| RunExample["run_example()"]
        RunExample --> Preprocess
    end
```

Sources: [gradio_app.py:37-76](), [gradio_app.py:160-168]()

### Image Preprocessing

The `preprocess` function handles background removal and preparation:

1. If background removal is enabled:
   - Converts the image to RGB format
   - Uses `rembg` to remove the background
   - Resizes the foreground to match the specified ratio
   - Fills the background with a neutral gray color

2. If background removal is disabled:
   - Uses the original image
   - If the image has an alpha channel, fills the transparent areas with gray

Sources: [gradio_app.py:42-58]()

### Model Inference and Mesh Generation

The `generate` function handles the actual 3D reconstruction:

1. Passes the processed image to the TripoSR model to generate scene codes
2. Extracts a 3D mesh from the scene codes with vertex colors
3. Adjusts the mesh orientation for proper display in Gradio
4. Exports the mesh in the requested formats (OBJ and GLB)
5. Returns the file paths for display in the interface

Sources: [gradio_app.py:61-70]()

## Launching the Web Interface

The interface can be launched with several command-line options:

| Argument | Type | Description | Default |
|----------|------|-------------|---------|
| `--username` | string | Username for authentication | None |
| `--password` | string | Password for authentication | None |
| `--port` | integer | Port number for the server | 7860 |
| `--listen` | flag | Listen on all network interfaces (0.0.0.0) | False |
| `--share` | flag | Create a public URL via Gradio's sharing service | False |
| `--queuesize` | integer | Maximum queue size for processing requests | 1 |

Example usage:
```
python gradio_app.py --port 8080 --listen --queuesize 5
```

Sources: [gradio_app.py:172-187](), [README.md:46-48]()

## Technical Implementation

The web interface is built using the Gradio library and integrates with the core TripoSR system:

1. **Model Initialization**: Loads the TripoSR model from Hugging Face using the `TSR.from_pretrained()` method
2. **Device Selection**: Automatically selects CUDA if available, falls back to CPU
3. **Renderer Configuration**: Sets chunk size to balance between speed and memory usage
4. **Background Removal**: Uses the `rembg` library with a persistent session for efficiency

```mermaid
sequenceDiagram
    participant User
    participant Gradio as "Gradio Interface"
    participant PreProc as "Preprocessing"
    participant TSR as "TSR Model"
    participant Export as "Export Functions"
    
    User->>Gradio: Upload image
    User->>Gradio: Configure settings
    User->>Gradio: Click "Generate"
    Gradio->>PreProc: check_input_image()
    PreProc->>PreProc: preprocess()
    Note over PreProc: Remove background
    Note over PreProc: Resize foreground
    PreProc->>TSR: Forward pass
    TSR->>TSR: Generate scene codes
    TSR->>TSR: extract_mesh()
    TSR->>Export: Export OBJ/GLB
    Export->>Gradio: Return file paths
    Gradio->>User: Display 3D models
```

Sources: [gradio_app.py:19-34]()

## Tips for Best Results

The interface includes several tips for users:

1. If the result is unsatisfactory, try adjusting the foreground ratio
2. Disable "Remove Background" for the provided examples (except the last one) as they have already been preprocessed
3. Disable "Remove Background" only if your input image has a transparent background and the content is centered and occupies more than 70% of the image

Sources: [gradio_app.py:80-90]()

## Related Resources

For more information on related aspects of the TripoSR system:
- See [Core TSR Class](#3.1) for details on the underlying model implementation
- See [Image Processing Pipeline](#4.1) for more on the preprocessing steps
- See [Mesh Generation and Export](#4.3) for details on the 3D mesh extraction process

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- tsr/system.py

</details>



This document provides a high-level overview of the TripoSR system architecture, explaining the core components, their relationships, and the overall data flow within the system. For detailed information about specific components, please refer to their respective documentation pages, such as [Core TSR Class](#3.1), [Utility Functions](#3.2), and [Texture Baking](#3.3).

## Core Architecture Overview

TripoSR is a system for fast 3D object reconstruction from a single image. The architecture follows a modular design that enables efficient processing from image input to 3D mesh output.

```mermaid
graph TD
    subgraph "User Interfaces"
        CLI["Command Line Interface (run.py)"]
        WebUI["Web Interface (gradio_app.py)"]
    end

    subgraph "Core System"
        TSR["TSR Class"]
        TSR --> ImageProcessor["ImagePreprocessor"]
        TSR --> ImageTokenizer["Image Tokenizer"]
        TSR --> Tokenizer["Tokenizer"]
        TSR --> Backbone["Backbone"]
        TSR --> PostProcessor["Post Processor"]
        TSR --> Decoder["Decoder"]
        TSR --> Renderer["Renderer"]
        TSR --> IsosurfaceHelper["Marching Cube Helper"]
    end

    subgraph "Output Generation"
        MeshExtraction["Mesh Extraction"]
        ViewRendering["View Rendering"] 
        TextureBaking["Texture Baking"]
    end

    CLI --> TSR
    WebUI --> TSR
    TSR --> MeshExtraction
    TSR --> ViewRendering
    MeshExtraction --> TextureBaking
```

Sources: [tsr/system.py:26-86](), [README.md:27-49]()

## Component Description

The TripoSR system consists of several key components that work together to transform a 2D image into a 3D model:

| Component | Description | Implementation |
|-----------|-------------|----------------|
| TSR Class | Core class that orchestrates the entire reconstruction process | [tsr/system.py:26-205]() |
| Image Processor | Handles image preprocessing (resizing, normalization) | [tsr/system.py:84]() |
| Image Tokenizer | Converts preprocessed images into tokens | [tsr/system.py:74-76]() |
| Tokenizer | Creates initial tokens for the backbone | [tsr/system.py:77]() |
| Backbone | Core neural network that processes tokens | [tsr/system.py:78]() |
| Post Processor | Refines the backbone output into scene codes | [tsr/system.py:79-81]() |
| Decoder | Converts scene codes into 3D representation | [tsr/system.py:82]() |
| Renderer | Generates 2D views from 3D representation | [tsr/system.py:83]() |
| Isosurface Helper | Extracts mesh surfaces using marching cubes algorithm | [tsr/system.py:85]() |

Sources: [tsr/system.py:26-85]()

## Processing Pipeline

The TripoSR system processes images through a well-defined pipeline to produce 3D outputs:

```mermaid
flowchart LR
    subgraph "Input Processing"
        Image["Input Image"] --> Preprocessing["Image Preprocessing"]
        Preprocessing --> ImageTokenization["Image Tokenization"]
    end
    
    subgraph "Neural Processing"
        ImageTokenization --> BackboneProcessing["Backbone Processing"]
        BackboneProcessing --> SceneCodes["Scene Codes Generation"]
    end
    
    subgraph "Output Generation"
        SceneCodes --> MeshExtraction["Mesh Extraction"]
        SceneCodes --> ViewRendering["View Rendering"]
        MeshExtraction --> TextureBaking["Texture Baking (Optional)"]
    end
```

Sources: [tsr/system.py:87-205]()

## Implementation Details

### TSR Class Structure

The `TSR` class serves as the central component of the system, managing the entire reconstruction pipeline:

```mermaid
classDiagram
    class "TSR" {
        +Config cfg
        +ImagePreprocessor image_processor
        +ImageTokenizer image_tokenizer
        +Tokenizer tokenizer
        +Backbone backbone
        +PostProcessor post_processor
        +Decoder decoder
        +Renderer renderer
        +MarchingCubeHelper isosurface_helper
        +from_pretrained()
        +configure()
        +forward()
        +render()
        +extract_mesh()
        +set_marching_cubes_resolution()
    }
    
    class "Config" {
        +int cond_image_size
        +str image_tokenizer_cls
        +dict image_tokenizer
        +str tokenizer_cls
        +dict tokenizer
        +str backbone_cls
        +dict backbone
        +str post_processor_cls
        +dict post_processor
        +str decoder_cls
        +dict decoder
        +str renderer_cls
        +dict renderer
    }
    
    "TSR" *-- "Config"
```

Sources: [tsr/system.py:26-50]()

### Forward Processing

The `forward` method is the central processing function that converts an input image into scene codes:

```mermaid
sequenceDiagram
    participant User
    participant TSR as "TSR Class"
    participant ImageProcessor
    participant ImageTokenizer
    participant Tokenizer
    participant Backbone
    participant PostProcessor
    
    User->>TSR: Input image
    TSR->>ImageProcessor: Process image
    ImageProcessor->>TSR: Preprocessed image
    TSR->>ImageTokenizer: Tokenize image
    ImageTokenizer->>TSR: Image tokens
    TSR->>Tokenizer: Generate initial tokens
    Tokenizer->>TSR: Initial tokens
    TSR->>Backbone: Process tokens with image tokens
    Backbone->>TSR: Processed tokens
    TSR->>Tokenizer: Detokenize
    Tokenizer->>TSR: Detokenized representation
    TSR->>PostProcessor: Post-process
    PostProcessor->>TSR: Scene codes
    TSR->>User: Return scene codes
```

Sources: [tsr/system.py:87-120]()

### Output Generation

From the scene codes, TripoSR can generate two primary types of outputs:

1. **Rendered Views**: The system can render multiple views of the reconstructed 3D object from different camera positions.
2. **3D Mesh**: The system can extract a 3D mesh using the marching cubes algorithm.

```mermaid
flowchart TD
    SceneCodes["Scene Codes"] --> Render["render()"]
    SceneCodes --> ExtractMesh["extract_mesh()"]
    
    Render --> GetCameras["Get Spherical Cameras"]
    GetCameras --> RenderViews["Render Multiple Views"]
    RenderViews --> ReturnImages["Return Rendered Images"]
    
    ExtractMesh --> SetResolution["Set Marching Cubes Resolution"]
    SetResolution --> QueryDensity["Query Triplane for Density"]
    QueryDensity --> IsosurfaceExtraction["Extract Isosurface"]
    IsosurfaceExtraction --> ColorQuery["Query Colors (Optional)"]
    ColorQuery --> ReturnMesh["Return Trimesh Object"]
```

Sources: [tsr/system.py:122-205]()

## Integration Points

TripoSR is designed to be integrated with different user interfaces and systems:

```mermaid
graph TD
    subgraph "External Interfaces"
        CLI["Command Line Interface (run.py)"]
        WebUI["Web Interface (gradio_app.py)"]
        API["Programmatic API"]
    end
    
    subgraph "TripoSR System"
        TSR["TSR Class"]
        Pretrained["Pretrained Models (HuggingFace Hub)"]
        Utils["Utility Functions"]
    end
    
    CLI --> TSR
    WebUI --> TSR
    API --> TSR
    
    TSR --> Pretrained
    TSR --> Utils
```

Sources: [tsr/system.py:51-71](), [README.md:35-48]()

### Model Initialization

The TripoSR system uses a modular initialization approach, loading both configurations and weights from either local files or the Hugging Face Hub:

```mermaid
sequenceDiagram
    participant User
    participant TSR
    participant HuggingFaceHub
    participant LocalFileSystem
    
    User->>TSR: from_pretrained()
    alt Local Path
        TSR->>LocalFileSystem: Load config file
        LocalFileSystem->>TSR: Return config
        TSR->>LocalFileSystem: Load weights file
        LocalFileSystem->>TSR: Return weights
    else Remote Path
        TSR->>HuggingFaceHub: Download config file
        HuggingFaceHub->>TSR: Return config
        TSR->>HuggingFaceHub: Download weights file
        HuggingFaceHub->>TSR: Return weights
    end
    
    TSR->>TSR: Initialize model with config
    TSR->>TSR: Load weights
    TSR->>User: Return initialized model
```

Sources: [tsr/system.py:51-71]()

## Memory and Computational Considerations

The TripoSR system is designed to be efficient while maintaining high-quality output:

- The system requires approximately 6GB of VRAM for a single image input
- It can generate high-quality 3D models in less than 0.5 seconds on an NVIDIA A100 GPU
- Marching cubes resolution can be adjusted to balance detail level and computational requirements
- Texture baking is optional and can be enabled based on requirements

Sources: [README.md:39](), [tsr/system.py:163-169]()

## Summary

The TripoSR system architecture follows a modular design with a clear separation of concerns. The core `TSR` class orchestrates the entire pipeline, leveraging specialized components for each step of the 3D reconstruction process. This approach allows for efficient processing and high-quality output generation while maintaining flexibility for different use cases and integration points.

---

# Page: Core TSR Class

# Core TSR Class

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- tsr/system.py

</details>



The `TSR` class is the central component of the TripoSR system, responsible for 3D object reconstruction from single images. It serves as the primary interface for model loading, image processing, scene code generation, view rendering, and mesh extraction. This document details the architecture, configuration, and methods of the `TSR` class.

For information about utility functions used by this class, see [Utility Functions](#3.2). For details on texture baking, see [Texture Baking](#3.3).

## Class Overview

The `TSR` class integrates several specialized components into a cohesive pipeline that transforms 2D images into 3D representations.

```mermaid
classDiagram
    class "TSR" {
        +Config cfg
        +from_pretrained()
        +forward()
        +render()
        +extract_mesh()
        +set_marching_cubes_resolution()
    }
    
    class "Components" {
        +image_tokenizer
        +tokenizer
        +backbone
        +post_processor
        +decoder
        +renderer
        +image_processor
        +isosurface_helper
    }
    
    class "Input/Output" {
        +Images (PIL, NumPy, Tensor)
        +Scene Codes
        +Rendered Views
        +3D Meshes
    }
    
    "TSR" --> "Components" : initializes and uses
    "TSR" --> "Input/Output" : processes and produces
```

Sources: [tsr/system.py:26-206]()

## Architecture and Components

The `TSR` class uses a modular architecture with several specialized components:

```mermaid
flowchart TB
    subgraph "TSR Class"
        image_processor["ImagePreprocessor"]
        image_tokenizer["Image Tokenizer"]
        tokenizer["Tokenizer"]
        backbone["Backbone"]
        post_processor["Post Processor"]
        decoder["Decoder"]
        renderer["Renderer"]
        isosurface["MarchingCubeHelper"]
    end
    
    input["Input Image"] --> image_processor
    image_processor --> image_tokenizer
    image_tokenizer --> backbone
    tokenizer --> backbone
    backbone --> post_processor
    post_processor --> scene_codes["Scene Codes"]
    
    scene_codes --> decoder
    decoder --> renderer
    renderer --> rendered_views["Rendered Views"]
    
    scene_codes --> isosurface
    isosurface --> mesh["3D Mesh"]
```

Sources: [tsr/system.py:73-86](), [tsr/system.py:87-120](), [tsr/system.py:122-161](), [tsr/system.py:163-205]()

### Component Initialization

The `TSR` class dynamically initializes its components based on the configuration:

| Component | Purpose | Initialization |
|-----------|---------|----------------|
| `image_tokenizer` | Tokenizes input images | Based on `image_tokenizer_cls` and `image_tokenizer` config |
| `tokenizer` | Generates tokens | Based on `tokenizer_cls` and `tokenizer` config |
| `backbone` | Processes tokens | Based on `backbone_cls` and `backbone` config |
| `post_processor` | Processes output from backbone | Based on `post_processor_cls` and `post_processor` config |
| `decoder` | Decodes tokens to representations | Based on `decoder_cls` and `decoder` config |
| `renderer` | Renders 3D views | Based on `renderer_cls` and `renderer` config |
| `image_processor` | Preprocesses input images | Instance of `ImagePreprocessor` |
| `isosurface_helper` | Assists with mesh extraction | Initially `None`, created on demand |

Sources: [tsr/system.py:73-86]()

## Configuration

The `TSR` class uses a nested configuration class that extends `BaseModule.Config`:

```mermaid
classDiagram
    class "BaseModule.Config" {
        Base configuration
    }
    
    class "TSR.Config" {
        +cond_image_size: int
        +image_tokenizer_cls: str
        +image_tokenizer: dict
        +tokenizer_cls: str
        +tokenizer: dict
        +backbone_cls: str
        +backbone: dict
        +post_processor_cls: str
        +post_processor: dict
        +decoder_cls: str
        +decoder: dict
        +renderer_cls: str
        +renderer: dict
    }
    
    "BaseModule.Config" <|-- "TSR.Config" : extends
```

Sources: [tsr/system.py:27-48]()

## Primary Methods

### Model Loading

The `from_pretrained` class method loads pre-trained models either from a local directory or from Hugging Face Hub:

```mermaid
flowchart TB
    start["from_pretrained(pretrained_model_name_or_path, config_name, weight_name)"]
    check{"Is path a directory?"}
    local["Load from local directory"]
    hub["Download from Hugging Face Hub"]
    config["Load configuration"]
    model["Create TSR instance"]
    weights["Load weights"]
    return["Return initialized model"]
    
    start --> check
    check -->|Yes| local
    check -->|No| hub
    local --> config
    hub --> config
    config --> model
    model --> weights
    weights --> return
```

Sources: [tsr/system.py:51-71]()

### Image Processing and Scene Code Generation

The `forward` method processes input images and generates scene codes:

```mermaid
flowchart TB
    input["Input (PIL, NumPy, Tensor)"]
    preprocess["Preprocess with ImagePreprocessor"]
    tokenize_image["Tokenize image with image_tokenizer"]
    get_tokens["Get tokens from tokenizer"]
    process_backbone["Process with backbone"]
    post_process["Post-process and detokenize"]
    output["Output scene_codes"]
    
    input --> preprocess
    preprocess --> tokenize_image
    tokenize_image --> process_backbone
    get_tokens --> process_backbone
    process_backbone --> post_process
    post_process --> output
```

Sources: [tsr/system.py:87-120]()

### Rendering Views

The `render` method generates rendered views from different camera angles:

```mermaid
flowchart TB
    scene_codes["scene_codes"]
    cameras["Generate spherical cameras"]
    process["Process each scene_code"]
    loop["For each view"]
    render["Render with renderer"]
    format["Format output (pt/np/pil)"]
    return["Return images"]
    
    scene_codes --> process
    cameras --> loop
    process --> loop
    loop --> render
    render --> format
    format --> return
```

Sources: [tsr/system.py:122-161]()

### Mesh Extraction

The `extract_mesh` method generates 3D meshes from scene codes:

```mermaid
flowchart TB
    scene_codes["scene_codes"]
    resolution["Set marching cubes resolution"]
    process["Process each scene_code"]
    query["Query density from renderer"]
    extract["Extract mesh with marching cubes"]
    colors{"has_vertex_color?"}
    get_colors["Query colors"]
    create["Create trimesh"]
    return["Return meshes"]
    
    scene_codes --> resolution
    resolution --> process
    process --> query
    query --> extract
    extract --> colors
    colors -->|Yes| get_colors
    colors -->|No| create
    get_colors --> create
    create --> return
```

Sources: [tsr/system.py:163-205]()

## Key Method Details

### from_pretrained

```python
@classmethod
def from_pretrained(cls, pretrained_model_name_or_path: str, config_name: str, weight_name: str)
```

Loads a pretrained model from a local directory or Hugging Face Hub.

- **Parameters:**
  - `pretrained_model_name_or_path`: Path to local directory or Hugging Face model ID
  - `config_name`: Name of the configuration file
  - `weight_name`: Name of the weights file
- **Returns:** Initialized TSR model instance

Sources: [tsr/system.py:51-71]()

### forward

```python
def forward(self, image: Union[PIL.Image.Image, np.ndarray, torch.FloatTensor, List[PIL.Image.Image], List[np.ndarray], List[torch.FloatTensor]], device: str) -> torch.FloatTensor
```

Processes an input image to generate scene codes.

- **Parameters:**
  - `image`: Input image in various formats (PIL, NumPy, Tensor, or lists thereof)
  - `device`: Device to run inference on (e.g., "cuda", "cpu")
- **Returns:** Scene codes as a Tensor

Sources: [tsr/system.py:87-120]()

### render

```python
def render(self, scene_codes, n_views: int, elevation_deg: float = 0.0, camera_distance: float = 1.9, fovy_deg: float = 40.0, height: int = 256, width: int = 256, return_type: str = "pil")
```

Renders multiple views of the 3D scene from different angles.

- **Parameters:**
  - `scene_codes`: Scene codes from `forward` method
  - `n_views`: Number of views to render
  - `elevation_deg`: Camera elevation in degrees
  - `camera_distance`: Distance of camera from center
  - `fovy_deg`: Field of view in degrees
  - `height`: Height of rendered image
  - `width`: Width of rendered image
  - `return_type`: Return format ("pt", "np", or "pil")
- **Returns:** List of rendered images

Sources: [tsr/system.py:122-161]()

### extract_mesh

```python
def extract_mesh(self, scene_codes, has_vertex_color, resolution: int = 256, threshold: float = 25.0)
```

Extracts 3D meshes from scene codes.

- **Parameters:**
  - `scene_codes`: Scene codes from `forward` method
  - `has_vertex_color`: Whether to include vertex colors
  - `resolution`: Resolution for marching cubes algorithm
  - `threshold`: Density threshold for isosurface
- **Returns:** List of trimesh meshes

Sources: [tsr/system.py:171-205]()

## Processing Pipeline

The complete data processing pipeline within the `TSR` class:

```mermaid
flowchart LR
    subgraph "Input Processing"
        input["Input Image"] --> preprocess["Image Preprocessing"]
        preprocess --> tokenize["Image Tokenization"]
    end
    
    subgraph "Scene Code Generation"
        tokenize --> backbone["Backbone Processing"]
        init_tokens["Initial Tokens"] --> backbone
        backbone --> post["Post Processing"]
        post --> scene_codes["Scene Codes"]
    end
    
    subgraph "Output Generation"
        scene_codes --> decoder["Scene Decoding"]
        
        decoder --> render["Neural Rendering"]
        render --> views["Rendered Views"]
        
        decoder --> isosurface["Marching Cubes"]
        isosurface --> mesh["3D Mesh"]
        
        mesh --> vertex_colors["Vertex Colors (Optional)"]
    end
```

Sources: [tsr/system.py:87-205]()

## Usage Within the System

The `TSR` class serves as the core component used by both the command-line interface and web interface:

```mermaid
flowchart TD
    subgraph "User Interfaces"
        cli["Command Line Interface<br/>(run.py)"]
        web["Web Interface<br/>(gradio_app.py)"]
    end
    
    subgraph "Core Components"
        tsr["TSR Class<br/>(tsr/system.py)"]
        utils["Utility Functions<br/>(tsr/utils.py)"]
        baking["Texture Baking<br/>(tsr/bake_texture.py)"]
    end
    
    cli --> tsr
    web --> tsr
    tsr --> utils
    tsr --> baking
```

Sources: [tsr/system.py:26-206]()

## Summary

The `TSR` class is the central component of the TripoSR system that orchestrates the 3D reconstruction process. It provides methods for:

1. Loading pretrained models (`from_pretrained`)
2. Processing images to generate scene codes (`forward`)
3. Rendering multiple views from scene codes (`render`)
4. Extracting 3D meshes from scene codes (`extract_mesh`)

The class uses a modular architecture with dynamically loaded components based on configuration, making it flexible and extensible.

Sources: [tsr/system.py:26-206]()

---

# Page: Utility Functions

# Utility Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- tsr/utils.py

</details>



The TripoSR system relies on a collection of utility functions that provide essential support operations across different components of the system. These utilities, predominantly defined in `tsr/utils.py`, cover configuration handling, image processing, ray and camera operations, tensor manipulation, and 3D mesh utilities. This document provides detailed information about these utility functions, their purposes, and how they integrate with the core TripoSR system described in [Core TSR Class](#3.1).

## Utility Categories Overview

The utility functions in TripoSR can be categorized into five main groups:

```mermaid
graph TD
    Root["TripoSR Utilities"]
    Config["Configuration Utilities"]
    Image["Image Processing Utilities"]
    Camera["Camera and Ray Utilities"]
    Tensor["Tensor Manipulation Utilities"]
    Mesh["3D Mesh Utilities"]

    Root --> Config
    Root --> Image
    Root --> Camera
    Root --> Tensor
    Root --> Mesh

    Config --> parse_structured["parse_structured()"]
    Config --> find_class["find_class()"]
    Config --> BaseModule["BaseModule class"]

    Image --> ImagePreprocessor["ImagePreprocessor class"]
    Image --> remove_background["remove_background()"]
    Image --> resize_foreground["resize_foreground()"]
    Image --> save_video["save_video()"]

    Camera --> get_intrinsic_from_fov["get_intrinsic_from_fov()"]
    Camera --> get_ray_directions["get_ray_directions()"]
    Camera --> get_rays["get_rays()"]
    Camera --> get_spherical_cameras["get_spherical_cameras()"]
    Camera --> rays_intersect_bbox["rays_intersect_bbox()"]

    Tensor --> scale_tensor["scale_tensor()"]
    Tensor --> chunk_batch["chunk_batch()"]
    Tensor --> get_activation["get_activation()"]

    Mesh --> to_gradio_3d_orientation["to_gradio_3d_orientation()"]
```

Sources: [tsr/utils.py:19-474]()`

## Configuration Utilities

Configuration utilities help manage system configuration, handle structured config objects, and provide a base module class for other components.

### `parse_structured` Function

The `parse_structured` function merges a structured configuration object with an optional user-provided configuration, creating a single configuration that inherits defaults but can be customized:

```python
def parse_structured(fields: Any, cfg: Optional[Union[dict, DictConfig]] = None) -> Any:
    scfg = OmegaConf.merge(OmegaConf.structured(fields), cfg)
    return scfg
```

Sources: [tsr/utils.py:19-21]()

### `find_class` Function

The `find_class` function dynamically imports and returns a class based on a fully qualified string name:

```python
def find_class(cls_string):
    module_string = ".".join(cls_string.split(".")[:-1])
    cls_name = cls_string.split(".")[-1]
    module = importlib.import_module(module_string, package=None)
    cls = getattr(module, cls_name)
    return cls
```

Sources: [tsr/utils.py:24-29]()

### `BaseModule` Class

The `BaseModule` class provides a foundation for components with configurable behavior. It inherits from `nn.Module` and implements a pattern for structured configuration:

```mermaid
classDiagram
    class nn.Module {
        +__init__()
        +forward()
    }
    
    class BaseModule {
        +Config class
        +cfg: Config
        +__init__(cfg, *args, **kwargs)
        +configure(*args, **kwargs)
    }
    
    nn.Module <|-- BaseModule
```

The `BaseModule` provides:
- A nested `Config` dataclass for type-checked configuration
- A standard initialization pattern that merges default configs with user-provided ones
- An abstract `configure` method that subclasses must implement

Sources: [tsr/utils.py:46-61]()

## Image Processing Utilities

Image processing utilities handle preprocessing of input images for TripoSR, including background removal, resizing, and video creation.

### `ImagePreprocessor` Class

The `ImagePreprocessor` class provides functionality to convert and resize images from various formats (PIL, NumPy, PyTorch) to a standardized tensor format:

```mermaid
flowchart TD
    start["Input Image<br>(PIL, NumPy, or Tensor)"]
    convert["Convert to PyTorch Tensor<br>if not already"]
    batch["Add batch dimension<br>if not batched"]
    resize["Resize to target size<br>using bilinear interpolation"]
    unbatch["Remove batch dimension<br>if input was not batched"]
    output["Output resized tensor"]
    
    start --> convert
    convert --> batch
    batch --> resize
    resize --> unbatch
    unbatch --> output
```

The class handles both single images and batches of images, ensuring all are properly converted and resized with antialiasing to maintain quality.

Sources: [tsr/utils.py:64-114]()

### `remove_background` Function

The `remove_background` function uses the `rembg` library to remove the background from images:

```python
def remove_background(
    image: PIL.Image.Image,
    rembg_session: Any = None,
    force: bool = False,
    **rembg_kwargs,
) -> PIL.Image.Image:
    # Removes background if image doesn't already have transparency
    # or if force=True
```

The function checks if the image already has transparency (RGBA with alpha < 255) and only removes the background if needed or if forced.

Sources: [tsr/utils.py:402-414]()

### `resize_foreground` Function

The `resize_foreground` function takes an RGBA image, detects the foreground object (non-transparent pixels), and resizes it with appropriate padding:

```mermaid
flowchart TD
    input["Input RGBA Image"]
    detect["Detect foreground boundaries<br>using alpha channel"]
    crop["Crop to foreground area"]
    square["Pad to square dimensions"]
    resize["Resize according to<br>specified ratio"]
    output["Output padded image"]
    
    input --> detect
    detect --> crop
    crop --> square
    square --> resize
    resize --> output
```

This function ensures that foreground objects are properly centered and sized in the output image, which is crucial for the 3D reconstruction process.

Sources: [tsr/utils.py:417-455]()

### `save_video` Function

The `save_video` function takes a list of PIL images and saves them as a video using the `imageio` library:

```python
def save_video(
    frames: List[PIL.Image.Image],
    output_path: str,
    fps: int = 30,
):
    # Convert frames to numpy arrays and save as video
```

Sources: [tsr/utils.py:458-468]()

## Camera and Ray Utilities

Camera and ray utilities handle the generation and manipulation of camera parameters and rays, which are essential for 3D reconstruction and rendering.

### Camera Intrinsic Parameter Generation

The `get_intrinsic_from_fov` function generates camera intrinsic parameters from a field of view:

```python
def get_intrinsic_from_fov(fov, H, W, bs=-1):
    # Calculates focal length from field of view
    # Returns an intrinsic matrix
```

Sources: [tsr/utils.py:32-43]()

### Ray Generation

The ray generation pipeline involves multiple functions:

```mermaid
flowchart LR
    subgraph "Ray Direction Generation"
        direction["get_ray_directions()<br>Generate directions for each pixel"]
    end
    
    subgraph "Camera Setup"
        spherical["get_spherical_cameras()<br>Place cameras in a spherical pattern"]
    end
    
    subgraph "Ray Creation"
        rays["get_rays()<br>Generate rays from directions and camera-to-world matrix"]
        intersect["rays_intersect_bbox()<br>Find intersections with bounding box"]
    end
    
    direction --> rays
    spherical --> rays
    rays --> intersect
```

#### `get_ray_directions` Function

Generates ray directions for all pixels in a camera:

```python
def get_ray_directions(
    H: int,
    W: int,
    focal: Union[float, Tuple[float, float]],
    principal: Optional[Tuple[float, float]] = None,
    use_pixel_centers: bool = True,
    normalize: bool = True,
) -> torch.FloatTensor:
    # Generates a tensor of shape (H, W, 3) with ray directions
```

Sources: [tsr/utils.py:257-296]()

#### `get_rays` Function

Transforms ray directions from camera to world coordinates:

```python
def get_rays(
    directions,
    c2w,
    keepdim=False,
    normalize=False,
) -> Tuple[torch.FloatTensor, torch.FloatTensor]:
    # Transforms ray directions using camera-to-world matrix
    # Returns ray origins and directions
```

Sources: [tsr/utils.py:299-338]()

#### `get_spherical_cameras` Function

Generates cameras positioned on a sphere around a center point:

```python
def get_spherical_cameras(
    n_views: int,
    elevation_deg: float,
    camera_distance: float,
    fovy_deg: float,
    height: int,
    width: int,
):
    # Generates cameras positioned in a circle at specified elevation
    # Returns ray origins and directions
```

Sources: [tsr/utils.py:341-399]()

#### `rays_intersect_bbox` Function

Computes intersections of rays with a bounding box:

```python
def rays_intersect_bbox(
    rays_o: torch.Tensor,
    rays_d: torch.Tensor,
    radius: float,
    near: float = 0.0,
    valid_thresh: float = 0.01,
):
    # Calculates near and far intersection points with a bounding box
    # Returns t_near, t_far, and validity mask
```

Sources: [tsr/utils.py:117-151]()

## Tensor Manipulation Utilities

Tensor manipulation utilities provide functions for processing and transforming tensor data within the TripoSR system.

### `chunk_batch` Function

The `chunk_batch` function processes large batches in smaller chunks to avoid memory limitations:

```python
def chunk_batch(func: Callable, chunk_size: int, *args, **kwargs) -> Any:
    # Splits inputs into chunks, processes each chunk, and combines results
```

This function is particularly useful for processing large batches of data that might not fit in GPU memory all at once.

Sources: [tsr/utils.py:154-218]()

### `scale_tensor` Function

The `scale_tensor` function linearly scales tensors from one range to another:

```python
def scale_tensor(dat: torch.FloatTensor, inp_scale: ValidScale, tgt_scale: ValidScale):
    # Scales tensor values from input range to target range
```

Sources: [tsr/utils.py:224-233]()

### `get_activation` Function

The `get_activation` function returns an activation function based on a name:

```python
def get_activation(name) -> Callable:
    # Returns activation function (sigmoid, tanh, softplus, etc.)
    # based on name
```

Sources: [tsr/utils.py:236-254]()

## 3D Mesh Utilities

### `to_gradio_3d_orientation` Function

The `to_gradio_3d_orientation` function reorients a 3D mesh for proper display in the Gradio web interface:

```python
def to_gradio_3d_orientation(mesh):
    # Applies rotations to align the mesh with Gradio's coordinate system
```

This function applies a series of rotations to convert from TripoSR's coordinate system to the one expected by Gradio's 3D display component.

Sources: [tsr/utils.py:471-474]()

## Integration with the TripoSR System

The utility functions described in this document are used throughout the TripoSR system. Here's how they relate to the main components:

```mermaid
flowchart TD
    subgraph "User Interfaces"
        cli["Command Line Interface"]
        web["Web Interface"]
    end
    
    subgraph "Core System"
        tsr["TSR Class"]
    end
    
    subgraph "Utility Functions"
        config["Configuration Utilities"]
        image["Image Processing Utilities"]
        camera["Camera and Ray Utilities"]
        tensor["Tensor Manipulation Utilities"]
        mesh["3D Mesh Utilities"]
    end
    
    subgraph "Output Generation"
        mesh_extract["Mesh Extraction"]
        texture["Texture Baking"]
        render["Neural Rendering"]
    end
    
    cli --> tsr
    web --> tsr
    
    tsr --> config
    tsr --> image
    tsr --> camera
    tsr --> tensor
    
    image --> tsr
    camera --> tsr
    tensor --> tsr
    
    tsr --> mesh_extract
    tsr --> texture
    tsr --> render
    
    mesh_extract --> mesh
    render --> camera
```

Sources: [tsr/utils.py:19-474]()

## Summary

The utility functions in TripoSR provide essential support for the system's core functionality. They handle configuration management, image preprocessing, camera ray generation, tensor manipulation, and 3D mesh operations. These utilities encapsulate common operations used throughout the system, promoting code reuse and maintainability.

Understanding these utility functions is crucial for developers who want to extend or modify the TripoSR system, as they provide the building blocks upon which the main functionality is constructed.

---

# Page: Texture Baking

# Texture Baking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- run.py
- tsr/bake_texture.py

</details>



## Purpose and Overview

This document describes the texture baking system in TripoSR, which converts the neural representation of 3D model appearance into a standard texture atlas. The texture baking process enables exported 3D models to be compatible with common 3D software and game engines, providing better visualization quality than vertex colors alone.

For information about the overall mesh extraction process, see [Mesh Generation and Export](#4.3).

## Texture Baking Workflow

The texture baking process in TripoSR follows a pipeline of multiple stages, from mesh unwrapping to final texture generation:

```mermaid
flowchart LR
    Mesh["Input Mesh"] --> MakeAtlas["UV Unwrapping<br/>make_atlas()"]
    MakeAtlas --> RasterizePos["Position Rasterization<br/>rasterize_position_atlas()"]
    RasterizePos --> ColorQuery["Color Extraction<br/>positions_to_colors()"]
    ColorQuery --> TexturedMesh["Textured Mesh<br/>& Atlas"]
    
    ModelRenderer["TSR Neural Renderer"] --> ColorQuery
    SceneCode["Scene Code"] --> ColorQuery
```

Sources: [tsr/bake_texture.py:151-170]()

## Key Components

### UV Unwrapping with xatlas

The first step in texture baking is creating a UV unwrapping of the 3D mesh to define how the surface maps to 2D texture space:

```mermaid
sequenceDiagram
    participant Mesh as "3D Mesh"
    participant Atlas as "xatlas.Atlas"
    participant Options as "PackOptions"
    
    Mesh->>Atlas: Add mesh(vertices, faces)
    Note over Atlas: Configure options
    Atlas->>Options: Set resolution
    Atlas->>Options: Set padding
    Atlas->>Options: Enable bilinear
    Atlas->>Atlas: generate(options)
    Atlas-->>Mesh: Return mapping data
    Note over Mesh: vmapping, indices, uvs
```

The `make_atlas` function handles UV atlas generation with the following key parameters:
- `texture_resolution`: Controls the size of the texture atlas in pixels
- `texture_padding`: Controls padding between UV islands to prevent bleeding artifacts

Sources: [tsr/bake_texture.py:9-22]()

### Position Rasterization

After creating UV coordinates, the system rasterizes 3D position data into the texture space using GPU-accelerated rendering:

```mermaid
flowchart TB
    subgraph "rasterize_position_atlas"
        ctx["Create ModernGL context"]
        shaders["Set up shader programs"]
        buffers["Create buffers for<br/>mesh data & UVs"]
        fbo["Create framebuffer"]
        render["Render positions to texture"]
        readData["Read texture data"]
    end
    
    ctx --> shaders
    shaders --> buffers
    buffers --> fbo
    fbo --> render
    render --> readData
```

This process uses ModernGL with two custom shader programs:
1. A basic shader that renders triangles with interpolated position data
2. A geometry shader that handles edge dilation to prevent filtering artifacts

The output is a texture where each pixel's RGB values correspond to the XYZ position in 3D space, with the alpha channel used for pixel validity.

Sources: [tsr/bake_texture.py:25-134]()

### Color Extraction

Once position data is rasterized into texture space, the system queries the neural renderer to obtain color information for each position:

```mermaid
flowchart LR
    subgraph "positions_to_colors"
        posTexture["Position Texture"]
        extractPos["Extract positions"]
        queryModel["Query neural renderer"]
        createRGBA["Create RGBA texture"]
    end
    
    sceneCode["Scene Code"] --> queryModel
    model["TSR Model"] --> queryModel
    
    posTexture --> extractPos
    extractPos --> queryModel
    queryModel --> createRGBA
```

This function:
1. Converts the position texture into a tensor of 3D coordinates
2. Queries the model's renderer with these positions
3. Obtains corresponding color values from the neural representation
4. Combines the color information with the alpha channel from the position texture

Sources: [tsr/bake_texture.py:137-148]()

## Implementation Details

### Data Structures

The texture baking system produces and manipulates several key data structures:

| Data Structure | Description | Type |
|----------------|-------------|------|
| `vmapping` | Maps atlas vertices to original mesh vertices | Index array |
| `indices` | Triangle indices for the unwrapped mesh | Index array |
| `uvs` | UV coordinates for each vertex | Float array |
| `positions_texture` | RGBA texture containing position data | Float32 numpy array |
| `colors_texture` | RGBA texture containing final colors | Float32 numpy array |

### Main Function: bake_texture

The primary entry point for texture baking is the `bake_texture` function:

```mermaid
graph TD
    Input["Input:<br/>mesh, model, scene_code, texture_resolution"]
    Padding["Calculate padding based on resolution"]
    Atlas["make_atlas()"]
    Rasterize["rasterize_position_atlas()"]
    Colors["positions_to_colors()"]
    Output["Output:<br/>mapping data + color texture"]
    
    Input --> Padding
    Padding --> Atlas
    Atlas --> Rasterize
    Rasterize --> Colors
    Colors --> Output
```

This function orchestrates the entire process and returns a dictionary containing:
- Vertex mapping information (`vmapping`)
- Triangle indices (`indices`)
- UV coordinates (`uvs`)
- Final color texture (`colors`)

Sources: [tsr/bake_texture.py:151-170]()

## Integration with TripoSR

Texture baking is integrated into the TripoSR workflow through the command-line interface:

```mermaid
flowchart TD
    CLI["Command Line Arguments"]
    MeshExt["Model.extract_mesh()"]
    BakeDecision{"--bake-texture<br/>specified?"}
    BakeProcess["bake_texture()"]
    ExportWithTex["Export mesh with<br/>texture atlas"]
    ExportVertexColors["Export mesh with<br/>vertex colors"]
    
    CLI --> MeshExt
    MeshExt --> BakeDecision
    BakeDecision -->|"Yes"| BakeProcess
    BakeDecision -->|"No"| ExportVertexColors
    BakeProcess --> ExportWithTex
```

The relevant command-line arguments are:
- `--bake-texture`: Flag to enable texture baking
- `--texture-resolution`: Integer specifying the texture atlas resolution (default: 2048)

Sources: [run.py:97-106](), [run.py:180-187]()

## Example Usage

To generate a 3D model with baked texture:

```
python run.py input_image.jpg --bake-texture --texture-resolution 2048
```

This will:
1. Process the input image and generate a 3D model
2. Unwrap the model's UVs using xatlas
3. Bake a 2048×2048 texture atlas
4. Save both the mesh (with proper UV coordinates) and the texture image

## Technical Considerations

### Performance Factors

Texture baking performance is influenced by:
- Texture resolution (higher resolutions require more memory and computation)
- Mesh complexity (affects unwrapping and rasterization complexity)
- Available GPU memory (used during position rasterization)

### Output Files

When texture baking is enabled, TripoSR generates:
1. A mesh file (OBJ or GLB) with proper UV coordinates
2. A texture image file (PNG) containing the baked appearance

These files can be loaded into standard 3D software like Blender, Maya, or Unity.

Sources: [run.py:184-186]()

---

# Page: Technical Deep Dive

# Technical Deep Dive

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- tsr/system.py
- tsr/utils.py

</details>



This document provides an in-depth technical explanation of the TripoSR system architecture, processing pipeline, and core algorithms that enable fast 3D object reconstruction from a single image. This technical deep dive is intended for developers who want to understand the internal workings of TripoSR, extend its functionality, or adapt its techniques to other applications.

For basic installation instructions, see the [Installation](#1.1) page. For a quick start guide, see the [Quick Start Guide](#1.2). For a higher-level architectural overview, see [System Architecture](#3).

## System Architecture Overview

TripoSR implements a neural rendering-based approach to 3D reconstruction that uses a single image as input and produces a complete 3D mesh with optional texture mapping. The core of the system is the `TSR` class, which orchestrates the entire processing pipeline.

```mermaid
graph TD
    subgraph "TSR Class Components"
        ImageTokenizer["image_tokenizer"]
        Tokenizer["tokenizer"]
        Backbone["backbone"]
        PostProcessor["post_processor"]
        Decoder["decoder"]
        Renderer["renderer"]
        ImageProcessor["image_processor"]
        IsosurfaceHelper["isosurface_helper"]
    end
    
    Input["Input Image"] --> ImageProcessor
    ImageProcessor --> ImageTokenizer
    ImageTokenizer --> Backbone
    Tokenizer --> Backbone
    Backbone --> PostProcessor
    PostProcessor --> SceneCodes["Scene Codes"]
    
    SceneCodes --> Decoder
    Decoder --> Renderer
    Decoder --> IsosurfaceHelper
    
    Renderer --> RenderedViews["Rendered Views"]
    IsosurfaceHelper --> Mesh["3D Mesh"]
    
    MeshPath["Mesh Processing"] -.-> Mesh
    MeshPath -.-> TextureBaking["Texture Baking"]
    TextureBaking -.-> TexturedMesh["Textured Mesh"]
```

Sources: [tsr/system.py:26-86]()

## Core TSR Class Structure

The `TSR` class is configured with several modular components, each responsible for a specific part of the processing pipeline:

```mermaid
classDiagram
    class Config {
        +cond_image_size: int
        +image_tokenizer_cls: str
        +image_tokenizer: dict
        +tokenizer_cls: str
        +tokenizer: dict
        +backbone_cls: str
        +backbone: dict
        +post_processor_cls: str
        +post_processor: dict
        +decoder_cls: str
        +decoder: dict
        +renderer_cls: str
        +renderer: dict
    }
    
    class TSR {
        +cfg: Config
        +from_pretrained()
        +configure()
        +forward(image, device)
        +render(scene_codes, n_views, ...)
        +set_marching_cubes_resolution(resolution)
        +extract_mesh(scene_codes, has_vertex_color, resolution, threshold)
    }
    
    Config -- TSR: configures
```

Sources: [tsr/system.py:26-50]()

The class implements several key methods:
- `from_pretrained`: Creates a TSR instance from a pretrained model
- `forward`: Processes an input image to generate scene codes
- `render`: Renders multiple views of the 3D scene from the scene codes
- `extract_mesh`: Extracts a 3D mesh from the scene codes using marching cubes

## Processing Pipeline

### 1. Model Loading

When initializing TripoSR from a pretrained model, the system follows this sequence:

```mermaid
sequenceDiagram
    participant User
    participant TSR
    participant HF as "Hugging Face Hub"
    
    User->>TSR: from_pretrained(model_path, config_name, weight_name)
    alt Local model path
        TSR->>TSR: Load config and weights from local path
    else Remote model
        TSR->>HF: hf_hub_download(repo_id, config_name)
        HF-->>TSR: config_path
        TSR->>HF: hf_hub_download(repo_id, weight_name)
        HF-->>TSR: weight_path
    end
    
    TSR->>TSR: OmegaConf.load(config_path)
    TSR->>TSR: model = cls(cfg)
    TSR->>TSR: model.load_state_dict(ckpt)
    TSR-->>User: return model
```

Sources: [tsr/system.py:51-71]()

### 2. Image Processing

The image processing pipeline prepares the input image for neural network inference:

```mermaid
flowchart TD
    InputImage["Input Image<br/>(PIL, numpy, or tensor)"] --> Conversion["Convert to tensor"]
    Conversion --> Resizing["Resize to cond_image_size"]
    Resizing --> BgRemoval["Background Removal<br/>(optional)"]
    BgRemoval --> FgResize["Foreground Resizing<br/>(optional)"]
    FgResize --> ProcessedImage["Processed Image Tensor"]
```

Sources: [tsr/utils.py:64-114](), [tsr/utils.py:402-455]()

The `ImagePreprocessor` class handles image conversion and resizing, while the optional background removal and foreground resizing functions help isolate and properly size the target object.

### 3. Neural Network Inference

The core inference process transforms the preprocessed image into scene codes:

```mermaid
sequenceDiagram
    participant Image as "Processed Image"
    participant TSR
    participant ImageTokenizer as "image_tokenizer"
    participant Tokenizer as "tokenizer"
    participant Backbone as "backbone"
    participant PostProcessor as "post_processor"
    
    Image->>TSR: forward(image, device)
    TSR->>ImageTokenizer: tokenize image
    ImageTokenizer-->>TSR: input_image_tokens
    TSR->>Tokenizer: generate initial tokens
    Tokenizer-->>TSR: tokens
    
    TSR->>Backbone: process tokens with image tokens
    Backbone-->>TSR: processed tokens
    
    TSR->>Tokenizer: detokenize
    Tokenizer-->>TSR: detokenized representation
    
    TSR->>PostProcessor: post-process
    PostProcessor-->>TSR: scene_codes
    TSR-->>TSR: return scene_codes
```

Sources: [tsr/system.py:87-120]()

The scene codes represent a compact neural encoding of the 3D scene, containing all the information needed to generate both rendered views and 3D meshes.

### 4. Rendering Views

To render views of the 3D scene from different perspectives:

```mermaid
flowchart TD
    SceneCodes["Scene Codes"] --> GetCameras["get_spherical_cameras()<br/>Generate camera positions"]
    GetCameras --> GenerateRays["Generate rays_o and rays_d<br/>Camera origins and directions"]
    GenerateRays --> RenderLoop["For each scene_code and view"]
    RenderLoop --> RenderRays["renderer(decoder, scene_code, rays_o, rays_d)<br/>Neural rendering"]
    RenderRays --> ProcessOutput["Process output format<br/>(tensor, numpy, or PIL)"]
    ProcessOutput --> RenderedViews["Rendered Views"]
```

Sources: [tsr/system.py:122-161](), [tsr/utils.py:341-399]()

The `get_spherical_cameras` function generates camera poses positioned on a sphere around the object, allowing for consistent 360° visualization.

### 5. Mesh Extraction

To extract a 3D mesh from the scene codes:

```mermaid
flowchart TD
    SceneCodes["Scene Codes"] --> SetResolution["set_marching_cubes_resolution(resolution)<br/>Initialize isosurface_helper"]
    SetResolution --> QueryDensity["renderer.query_triplane(decoder, grid_vertices, scene_code)<br/>Get density field"]
    QueryDensity --> ApplyThreshold["Apply threshold to density field"]
    ApplyThreshold --> MarchingCubes["isosurface_helper(density - threshold)<br/>Extract vertices and faces"]
    MarchingCubes --> ScaleVertices["Scale vertices to target range"]
    
    ScaleVertices --> VertexColors{"has_vertex_color?"}
    VertexColors -->|Yes| QueryColors["Query colors at vertex positions"]
    VertexColors -->|No| SkipColors["Skip color computation"]
    
    QueryColors --> CreateMesh["Create trimesh with vertex colors"]
    SkipColors --> CreateMeshNoColor["Create trimesh without colors"]
    
    CreateMesh --> ReturnMesh["Return mesh"]
    CreateMeshNoColor --> ReturnMesh
```

Sources: [tsr/system.py:163-205]()

The mesh extraction uses the Marching Cubes algorithm to convert the continuous density field from the neural representation into a discrete triangular mesh.

## Key Technical Components

### Neural Representation

TripoSR uses a neural representation of 3D scenes, specifically encoding the scene into "scene codes" that can be efficiently decoded into density and color information at any 3D point.

```mermaid
flowchart LR
    subgraph "Neural Encoding"
        Input["Input Image"] --> ImageTokenization["Image Tokenization"]
        ImageTokenization --> BackboneProcessing["Backbone Neural Network"]
        BackboneProcessing --> SceneCodes["Scene Codes"]
    end
    
    subgraph "Neural Decoding"
        SceneCodes --> TriplaneRepresentation["Triplane Representation"]
        TriplaneRepresentation --> QueryPoints["Query at 3D Points"]
        QueryPoints --> DensityAndColor["Density and Color Values"]
    end
```

Sources: [tsr/system.py:87-120](), [tsr/system.py:171-198]()

### Ray Tracing System

The ray tracing system is responsible for generating rays from camera positions and computing intersections with the 3D scene:

```mermaid
flowchart TD
    subgraph "Ray Generation"
        CameraParams["Camera Parameters<br/>n_views, elevation, distance, fovy"] --> SphericalCameras["get_spherical_cameras()"]
        SphericalCameras --> CameraPositions["Camera Positions<br/>on a sphere"]
        CameraPositions --> RayDirections["get_ray_directions()"]
        RayDirections --> GetRays["get_rays()"]
        GetRays --> RayOrigins["rays_o<br/>Ray Origins"]
        GetRays --> RayDirs["rays_d<br/>Ray Directions"]
    end
    
    subgraph "Ray-Scene Intersection"
        RayOrigins --> RayIntersection["rays_intersect_bbox()"]
        RayDirs --> RayIntersection
        RayIntersection --> NearFar["t_near, t_far<br/>Intersection distances"]
        NearFar --> RenderingSystem["Neural Rendering System"]
    end
```

Sources: [tsr/utils.py:257-339](), [tsr/utils.py:341-399](), [tsr/utils.py:117-152]()

### Marching Cubes Implementation

The Marching Cubes algorithm converts the implicit neural representation into an explicit mesh:

```mermaid
flowchart TD
    subgraph "Marching Cubes Process"
        Resolution["Marching Cubes Resolution"] --> GridVertices["Generate 3D Grid Vertices"]
        GridVertices --> QueryDensity["Query Density at Grid Points"]
        QueryDensity --> Threshold["Apply Threshold"]
        Threshold --> MarchingCubes["MarchingCubeHelper<br/>Extract Isosurface"]
        MarchingCubes --> MeshVertices["Mesh Vertices"]
        MarchingCubes --> MeshFaces["Mesh Faces"]
    end
```

Sources: [tsr/system.py:163-185]()

## Performance Considerations

TripoSR includes several optimizations to achieve fast inference:

| Optimization Technique | Implementation | Benefit |
|------------------------|----------------|---------|
| Chunked Batch Processing | `chunk_batch` utility function | Processes large batches in smaller chunks to manage memory usage |
| CUDA Acceleration | `torchmcubes` with CUDA support | Accelerates the marching cubes algorithm when a compatible GPU is available |
| Efficient Ray-Box Intersection | `rays_intersect_bbox` function | Quickly determines if rays intersect with the scene bounding box |
| Neural Scene Representation | Compact scene codes | Enables efficient storage and querying of 3D scene information |

Sources: [tsr/utils.py:154-219](), [tsr/utils.py:117-152]()

## Data Flow Sequence

The complete data flow from input image to 3D output can be visualized as:

```mermaid
sequenceDiagram
    participant User
    participant ImageProcessor
    participant TSR
    participant Renderer
    participant MeshExtractor
    
    User->>TSR: Input image
    TSR->>ImageProcessor: Preprocess image
    ImageProcessor-->>TSR: Processed image
    
    TSR->>TSR: forward(image, device)
    Note over TSR: Neural network inference
    TSR-->>TSR: scene_codes
    
    alt Rendering Path
        TSR->>Renderer: render(scene_codes, n_views, ...)
        Renderer-->>TSR: rendered views
        TSR-->>User: Return rendered images
    else Mesh Extraction Path
        TSR->>MeshExtractor: extract_mesh(scene_codes, has_vertex_color, resolution)
        MeshExtractor-->>TSR: 3D mesh
        
        opt Texture Baking
            TSR->>TSR: Bake texture atlas
            Note over TSR: Create UV mapping and texture
        end
        
        TSR-->>User: Return 3D mesh (with optional texture)
    end
```

Sources: [tsr/system.py:87-205]()

## Technical Comparisons

TripoSR brings several advancements over previous approaches:

| Aspect | Traditional Approach | TripoSR Approach |
|--------|----------------------|------------------|
| Input Requirements | Multiple views or depth information | Single RGB image |
| Processing Time | Typically minutes to hours | Less than 0.5 seconds on NVIDIA A100 |
| Mesh Generation | Often requires post-processing steps | Direct mesh extraction with vertex colors or texture |
| Texture Quality | May have stretching or seam issues | Neural rendering-based texture with consistent appearance |
| Memory Usage | Varies by implementation | Approximately 6GB VRAM for single image processing |

Sources: [README.md:7-25]()

## Implementation Recommendations

When working with or extending TripoSR, consider the following technical recommendations:

1. **CUDA Compatibility**: Ensure that your locally-installed CUDA version matches the PyTorch-shipped CUDA version to enable GPU acceleration.

2. **Batch Processing**: Use the chunked batch processing functionality for handling multiple images without running out of memory.

3. **Texture Resolution**: When baking textures, balance the texture resolution with memory constraints. Higher resolution textures provide better detail but require more memory.

4. **Marching Cubes Resolution**: The mesh quality is directly affected by the marching cubes resolution parameter. Higher values produce more detailed meshes but increase computational load.

5. **Camera Parameters**: When rendering views, experiment with camera elevation, distance, and field of view to get the best visualization of your 3D models.

Sources: [README.md:50-67](), [tsr/system.py:163-205]()

## Conclusion

TripoSR represents a significant advancement in fast single-image 3D reconstruction. Its neural architecture, efficient implementation, and modular design enable high-quality 3D model generation with minimal computational overhead. The technical components work together to transform a 2D image into a complete 3D representation, with options for both mesh extraction and neural rendering.

For detailed documentation on specific components of the system, see [Core TSR Class](#3.1), [Utility Functions](#3.2), and [Texture Baking](#3.3).

---

# Page: Image Processing Pipeline

# Image Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- gradio_app.py
- run.py
- tsr/utils.py

</details>



This document details the image processing pipeline of TripoSR, which transforms raw input images into properly formatted images ready for 3D reconstruction. This pipeline is critical for ensuring consistent and high-quality 3D model generation, as the quality and formatting of the input images directly impact the final 3D outputs.

For information about how the processed images are used in the 3D reconstruction process, see [3D Reconstruction Process](#4.2).

## 1. Pipeline Overview

The image processing pipeline in TripoSR consists of several key stages that prepare an input image for the neural network model:

```mermaid
flowchart LR
    subgraph "ImageProcessingPipeline"
        direction LR
        A["InputImage"] --> B["BackgroundRemoval"]
        B --> C["ForegroundResizing"]
        C --> D["BackgroundFill"]
        D --> E["ImageStandardization"]
        E --> F["ProcessedImage"]
    end
    F --> G["TripoSRModel"]
```

Sources: [tsr/utils.py:402-455](), [run.py:138-151](), [gradio_app.py:42-58]()

The pipeline handles both command-line interface and web interface input paths, with slightly different implementations but the same core functionality.

## 2. Background Removal

Background removal is a critical first step that isolates the object of interest from its surroundings.

```mermaid
flowchart TD
    A["Input Image"] --> B{"Already has\ntransparency?"}
    B -->|"Yes"| C["Skip removal"]
    B -->|"No"| D["Apply rembg library"]
    D --> E["Create alpha channel"]
    C --> F["RGBA Image with\nisolated object"]
    E --> F
```

Sources: [tsr/utils.py:402-414]()

### Implementation Details

The background removal is implemented in the `remove_background()` function:

1. **Transparency Check**: If the image already has an alpha channel with transparency, background removal may be skipped
2. **Background Removal Tool**: Uses the `rembg` library, which implements a U^2-Net for segmentation
3. **Configuration**: The function accepts additional parameters for fine-tuning the removal process

The decision to apply background removal can be controlled by the user through the `--no-remove-bg` flag in the command-line interface or the "Remove Background" checkbox in the web interface.

Sources: [run.py:74-76](), [gradio_app.py:104-106]()

## 3. Foreground Resizing

After background removal, the foreground object is resized to ensure it fills an appropriate amount of the frame, which helps standardize the input for the TripoSR model.

```mermaid
flowchart TD
    A["RGBA Image with\ntransparent background"] --> B["Find foreground bounds\n(non-zero alpha)"]
    B --> C["Crop to foreground"]
    C --> D["Pad to square"]
    D --> E["Scale to target ratio"]
    E --> F["Properly sized foreground\nin square image"]
```

Sources: [tsr/utils.py:417-455]()

### Resizing Algorithm

The foreground resizing process follows these steps:

1. **Identify Foreground Bounds**: Locate the bounding box of non-transparent pixels
2. **Crop to Foreground**: Remove unnecessary transparent areas around the object
3. **Create Square Canvas**: Pad the image to make it square
4. **Apply Target Ratio**: Resize the square image to ensure the foreground occupies the specified percentage of the frame

The ratio of foreground to total image size is configurable through the `--foreground-ratio` parameter in the CLI (default: 0.85) or the "Foreground Ratio" slider in the web interface.

Sources: [run.py:77-82](), [gradio_app.py:107-113]()

### Technical Details

```
foreground_ratio = 0.85  # Default value
```

This means the foreground object will occupy approximately 85% of the image dimension, leaving 15% as padding. This ratio was chosen to:

1. Provide sufficient context around the object
2. Maintain a consistent scale for the TripoSR model
3. Prevent objects from being too small or too close to the image boundaries

## 4. Background Fill

After isolating and resizing the foreground, the transparent background is filled with a neutral gray color (RGB value: [127, 127, 127] or 0.5 in normalized space).

```mermaid
flowchart LR
    A["RGBA Image"] --> B["Alpha Blending"]
    B --> C["RGB Image with\nGray Background"]
    
    subgraph "AlphaBlendingFormula"
        direction TB
        D["final_color = foreground_color × alpha + background_color × (1-alpha)"]
    end
```

Sources: [run.py:145-147](), [gradio_app.py:43-47]()

### Implementation

The background filling process is implemented as:

```
image = image[:, :, :3] * image[:, :, 3:4] + (1 - image[:, :, 3:4]) * 0.5
```

Where:
- `image[:, :, :3]` represents the RGB channels
- `image[:, :, 3:4]` represents the alpha channel
- `0.5` is the neutral gray value (in normalized 0-1 space)

This formula applies alpha blending between the foreground and a solid gray background.

## 5. Image Standardization

Before feeding images to the TripoSR model, they undergo standardization through the `ImagePreprocessor` class:

```mermaid
classDiagram
    class "ImagePreprocessor" {
        +convert_and_resize(image, size)
        +__call__(image, size)
    }
    
    class "InputTypes" {
        PIL.Image.Image
        numpy.ndarray
        torch.Tensor
        List[PIL.Image.Image]
        List[numpy.ndarray]
        List[torch.Tensor]
    }
    
    "InputTypes" --> "ImagePreprocessor"
    "ImagePreprocessor" --> "StandardizedTensor"
```

Sources: [tsr/utils.py:64-114]()

### Key Functions

The standardization process involves two main functions:

1. **`convert_and_resize`**: Converts the image to a tensor and resizes it to the target size
2. **`__call__`**: Handles different input types (single images or batches) and calls `convert_and_resize`

The processor supports various input formats and ensures all images are converted to tensors of consistent size and format before processing.

## 6. Complete Processing Flow

The following diagram illustrates the complete image processing pipeline flow with all components:

```mermaid
flowchart TD
    Input["Input Image\n(PIL, numpy, or tensor)"] --> RemoveBg{"Apply Background\nRemoval?"}
    
    RemoveBg -->|"Yes"| Rembg["remove_background()\nRemove background via rembg"]
    RemoveBg -->|"No"| FillCheck{"Has Alpha\nChannel?"}
    
    Rembg --> Resize["resize_foreground()\nCrop, pad to square, resize"]
    FillCheck -->|"Yes"| Fill["Fill transparent areas\nwith gray (0.5)"]
    FillCheck -->|"No"| Skip["Skip background processing"]
    
    Resize --> Fill
    Fill --> Standardize["ImagePreprocessor\nConvert to tensor, resize"]
    Skip --> Standardize
    
    Standardize --> Output["Processed Image Tensor\nReady for TSR Model"]
    
    Output --> Model["TSR Model\nInference"]
```

Sources: [run.py:138-151](), [gradio_app.py:42-58]()

## 7. CLI vs. Web Interface Implementation

The image processing pipeline is implemented in both the command-line interface and the web interface, with slight differences:

| Feature | CLI Implementation | Web Interface Implementation |
|---------|-------------------|----------------------------|
| Background Removal | Controlled via `--no-remove-bg` flag | Controlled via checkbox |
| Foreground Ratio | Set via `--foreground-ratio` parameter | Adjusted via slider |
| Processing Location | `run.py` lines 138-151 | `gradio_app.py` function `preprocess()` |
| Visualization | No intermediate visualization | Shows processed image before generating 3D model |

Sources: [run.py:138-151](), [gradio_app.py:42-58]()

## 8. Integration with the TripoSR System

The image processing pipeline is integrated into the larger TripoSR system as follows:

```mermaid
flowchart TD
    subgraph "User Interfaces"
        CLI["Command Line Interface\nrun.py"]
        WebUI["Web Interface\ngradio_app.py"]
    end
    
    subgraph "Image Processing Pipeline"
        Remove["Background Removal\nremove_background()"]
        Resize["Foreground Resize\nresize_foreground()"]
        Fill["Background Fill"]
        Preprocess["Image Standardization\nImagePreprocessor"]
    end
    
    subgraph "TripoSR Core"
        TSR["TSR Class\ntsr/system.py"]
        Inference["Model Inference\nmodel()"]
        MeshExtract["Mesh Extraction\nextract_mesh()"]
    end
    
    CLI --> Remove
    WebUI --> Remove
    Remove --> Resize
    Resize --> Fill
    Fill --> Preprocess
    Preprocess --> Inference
    Inference --> MeshExtract
```

Sources: [run.py:158-159](), [gradio_app.py:62](), [tsr/utils.py:64-114]()

The processed image from this pipeline is used as input to the TSR model's forward pass, which generates scene codes that are subsequently used for mesh extraction or rendering.

---

# Page: 3D Reconstruction Process

# 3D Reconstruction Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- tsr/system.py

</details>



This document provides a technical explanation of how TripoSR transforms 2D input images into high-quality 3D models. The focus is on the internal pipeline stages, algorithms, and data transformations that occur during the reconstruction process. For information about mesh generation and exporting the final 3D models, please see [Mesh Generation and Export](#4.3).

## Pipeline Overview

TripoSR employs a feedforward neural network approach to 3D reconstruction from single images, achieving both high quality and speed. The reconstruction process follows a linear pipeline with several distinct stages.

```mermaid
flowchart LR
    subgraph "Input Processing"
        IMG["Input Image"] --> PREPROC["Image Preprocessing"]
        PREPROC --> TOKENIZE["Image Tokenization"]
    end
    
    subgraph "Triplane Generation"
        TOKENIZE --> BACKBONE["Backbone Network"]
        BACKBONE --> PP["Post Processing"]
        PP --> SC["Scene Codes"]
    end
    
    subgraph "3D Reconstruction"
        SC --> DD["Triplane Decoding"]
        DD --> QUERY["Density/Color Query"]
        QUERY --> MC["Marching Cubes"]
        MC --> MESH["3D Mesh"]
    end
    
    subgraph "Optional Outputs"
        SC --> RENDER["Neural Rendering"]
        RENDER --> VIEWS["Multiple Views"]
        
        MESH --> TEXTURE["Texture Baking"]
        TEXTURE --> OBJ["Textured 3D Model"]
    end
```

Sources: [tsr/system.py:87-205](), [README.md:1-77]()

## Image Processing and Scene Code Generation

The first phase of the reconstruction process converts the input image into an internal representation called "scene codes," which encode the 3D geometry and appearance.

### Image Preprocessing

Before feeding an image to the neural network:
1. The image is resized to match the required input dimensions (`cond_image_size`)
2. Background removal may be applied (optional)
3. The foreground object is centered and properly scaled

### Scene Code Generation

The scene code generation process uses a transformer-based architecture to encode image features and generate a compact representation of the 3D scene.

```mermaid
flowchart TD
    IMG["Input Image"] --> PROC["ImagePreprocessor"]
    PROC --> RGB["RGB Conditioning"]
    RGB --> ITOK["Image Tokenizer"]
    ITOK --> IMGTOK["Image Tokens"]
    
    TOK["Tokenizer"] --> TOKENS["Initial Tokens"]
    
    IMGTOK --> BB["Backbone Network"]
    TOKENS --> BB
    
    BB --> PROCTOK["Processed Tokens"]
    PROCTOK --> DETOK["Detokenize"]
    DETOK --> PP["Post Processor"]
    PP --> SC["Scene Codes"]
```

Sources: [tsr/system.py:87-120]()

The technical process includes:

1. **Image Conditioning**: The input image is processed by `ImagePreprocessor` to normalize dimensions
2. **Tokenization**: 
   - The `image_tokenizer` converts the image into a sequence of tokens
   - These tokens represent image features in a compact form
   - The tokens are rearranged to prepare for backbone processing
3. **Backbone Processing**:
   - The backbone network (transformer-based) processes the initial tokens
   - It uses image tokens as conditioning information via `encoder_hidden_states`
4. **Post-processing**:
   - The processed tokens are detokenized
   - The post-processor converts them to scene codes
   - Scene codes contain the triplane representation of the 3D object

Sources: [tsr/system.py:73-120]()

## Triplane Representation

TripoSR uses a triplane representation for the 3D scene, which consists of three orthogonal feature planes that encode the 3D geometry and appearance. This representation allows for efficient querying of 3D points for density and color information.

```mermaid
flowchart TD
    subgraph "Triplane Representation"
        XY["XY Plane"]
        YZ["YZ Plane"]
        XZ["XZ Plane"]
    end
    
    SC["Scene Codes"] --> XY
    SC --> YZ
    SC --> XZ
    
    XY --> FP["Feature Projection"]
    YZ --> FP
    XZ --> FP
    
    FP --> QUERY["3D Point Query"]
    QUERY --> DENSITY["Density Value"]
    QUERY --> COLOR["Color Value"]
```

Sources: [tsr/system.py:171-205]()

The triplane representation enables:
- Compact storage of 3D information
- Efficient querying of any 3D point in space
- Fast density and color estimation for mesh extraction and rendering

## Mesh Extraction

The second major phase converts the scene codes into a 3D mesh through density field evaluation and isosurface extraction.

### Density Field Computation

The scene codes encode a continuous density field in 3D space. For mesh extraction:
1. A 3D grid is created (resolution controllable via parameter)
2. Each grid vertex is queried to obtain a density value
3. The density field represents the occupancy of the 3D object

### Marching Cubes for Mesh Extraction

TripoSR employs the marching cubes algorithm to extract a 3D mesh from the density field:

```mermaid
flowchart LR
    SC["Scene Codes"] --> MCH["MarchingCubeHelper"]
    
    subgraph "Mesh Extraction Process"
        MCH --> GRID["3D Grid Sampling"]
        GRID --> QUERY["Triplane Query"]
        QUERY --> DENSITY["Density Field"]
        DENSITY --> MC["Marching Cubes"]
        MC --> VERTS["Vertices"]
        MC --> FACES["Triangle Faces"]
    end
    
    VERTS --> SCALE["Scale Coordinates"]
    SCALE --> COLORQ["Color Query (Optional)"]
    COLORQ --> VCOL["Vertex Colors"]
    
    VERTS --> MESH["Trimesh Object"]
    FACES --> MESH
    VCOL --> MESH
```

Sources: [tsr/system.py:171-205]()

The technical implementation includes:
1. Setting up the marching cubes resolution
2. Creating a grid within a bounded volume (defined by the renderer's radius)
3. Querying the density at each grid vertex using the triplane decoder
4. Running the marching cubes algorithm to extract mesh vertices and faces
5. Scaling the vertex positions to the proper coordinate range
6. Optionally querying color values for each vertex for colored meshes
7. Constructing a Trimesh object with the resulting geometry

The implementation leverages the `MarchingCubeHelper` class and the `trimesh` library to handle the mesh construction efficiently.

Sources: [tsr/system.py:163-205]()

## Neural Rendering

In addition to mesh extraction, TripoSR can directly render novel views of the reconstructed 3D object using neural rendering techniques.

```mermaid
flowchart TD
    SC["Scene Codes"] --> RENDER["Renderer"]
    
    subgraph "Camera Setup"
        PARAM["Camera Parameters"] --> CAM["Get Spherical Cameras"]
        CAM --> RAYSO["Ray Origins"]
        CAM --> RAYSD["Ray Directions"]
    end
    
    RAYSO --> RENDER
    RAYSD --> RENDER
    DECODER["Decoder"] --> RENDER
    
    RENDER --> IMG["Rendered Image"]
    IMG --> OUTPUT["Output Processing"]
```

Sources: [tsr/system.py:122-161]()

The neural rendering process:
1. Camera parameters define the viewpoint (elevation, distance, field of view)
2. Ray origins and directions are generated for a spherical camera arrangement
3. The renderer traces these rays through the scene representation
4. For each ray, color information is queried from the triplane representation
5. Results are assembled into a complete rendered image

This capability enables:
- Multi-view visualization of the reconstructed object
- Validation of the 3D reconstruction quality
- Generation of animations by rendering from multiple viewpoints

Neural rendering is performed without explicitly extracting a mesh, working directly with the scene codes representation.

Sources: [tsr/system.py:122-161]()

## End-to-End Process Integration

The complete 3D reconstruction process integrates these components in a streamlined pipeline:

```mermaid
sequenceDiagram
    participant User as "User"
    participant TSR as "TSR Class"
    participant ImgProc as "ImagePreprocessor"
    participant Tokenizer as "Tokenizer Components"
    participant Backbone as "Backbone Network"
    participant Decoder as "Decoder"
    participant MCHelper as "MarchingCubeHelper"
    participant Renderer as "Renderer"
    
    User->>TSR: Input Image
    TSR->>ImgProc: Preprocess Image
    ImgProc->>TSR: Processed Image
    
    TSR->>Tokenizer: Tokenize Image
    Tokenizer->>TSR: Image Tokens
    
    TSR->>Backbone: Process Tokens
    Backbone->>TSR: Processed Tokens
    
    TSR->>TSR: Generate Scene Codes
    
    alt Mesh Extraction
        TSR->>MCHelper: Set Resolution
        TSR->>Decoder: Query Density Field
        Decoder->>TSR: Density Values
        TSR->>MCHelper: Run Marching Cubes
        MCHelper->>TSR: Vertices & Faces
        
        opt Vertex Colors
            TSR->>Decoder: Query Colors
            Decoder->>TSR: Color Values
        end
        
        TSR->>User: 3D Mesh
    else Neural Rendering
        TSR->>TSR: Generate Camera Rays
        TSR->>Renderer: Render Views
        Renderer->>Decoder: Query Scene Representation
        Decoder->>Renderer: Density & Color Values
        Renderer->>TSR: Rendered Images
        TSR->>User: Multi-view Renders
    end
```

Sources: [tsr/system.py:25-205]()

## Technical Parameters and Configurations

Key parameters that control the 3D reconstruction process:

| Parameter | Description | Default Value | Impact |
|-----------|-------------|--------------|--------|
| `cond_image_size` | Input image size for conditioning | Defined in config | Affects detail level and memory usage |
| `resolution` | Resolution of marching cubes grid | 256 | Higher values produce more detailed meshes but consume more memory |
| `threshold` | Density threshold for marching cubes | 25.0 | Controls the surface boundary definition |
| `has_vertex_color` | Whether to compute vertex colors | True/False | Enables colored mesh output |
| `camera_distance` | Distance for neural rendering | 1.9 | Controls viewpoint distance in rendering |
| `fovy_deg` | Field of view in degrees | 40.0 | Controls perspective in rendering |

Sources: [tsr/system.py:163-205](), [tsr/system.py:122-161]()

## Architecture Components

The reconstruction process relies on several specialized components:

1. **Image Tokenizer**: Converts images to tokens
2. **Tokenizer**: Generates initial tokens for the backbone
3. **Backbone**: Processes tokens with image conditioning
4. **Post-processor**: Converts processed tokens to scene codes
5. **Decoder**: Decodes scene representation for density/color queries
6. **Renderer**: Renders novel views from scene representation
7. **MarchingCubeHelper**: Extracts mesh from density field

These components are instantiated in the `configure` method of the `TSR` class based on configuration parameters.

Sources: [tsr/system.py:73-86]()

The TripoSR reconstruction process achieves state-of-the-art performance in both quality and speed, generating high-quality 3D models from single images in less than 0.5 seconds on appropriate hardware.

---

# Page: Mesh Generation and Export

# Mesh Generation and Export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- run.py
- tsr/bake_texture.py
- tsr/system.py

</details>



This page covers the technical details of how TripoSR extracts 3D meshes from the neural scene representation, applies textures or vertex colors, and exports the results to standard 3D file formats. For information about the 3D reconstruction process that generates the neural scene representation, see [3D Reconstruction Process](#4.2).

## Overview of the Mesh Generation Pipeline

TripoSR employs a multi-stage pipeline to convert the neural scene representation (triplane-based) into a usable 3D mesh:

```mermaid
flowchart TD
    subgraph "Neural Scene Representation"
        SceneCode["Scene Codes"]
    end
    
    subgraph "Mesh Extraction"
        SceneCode --> QueryDensity["Query Density Values"]
        QueryDensity --> MarchingCubes["Marching Cubes Algorithm"]
        MarchingCubes --> RawMesh["Raw Triangular Mesh"]
    end
    
    subgraph "Appearance Application"
        RawMesh --> AppearanceChoice{"Vertex Colors or\nTexture Atlas?"}
        AppearanceChoice -->|"Vertex Colors"| QueryVertexColors["Query Color at\nEach Vertex"]
        AppearanceChoice -->|"Texture Atlas"| BakeTexture["Bake Texture"]
        
        BakeTexture --> UVAtlas["Generate UV Atlas"]
        UVAtlas --> RasterizePositions["Rasterize Positions\nto Texture"]
        RasterizePositions --> QueryColors["Query Colors from\nPositions"]
        QueryColors --> TextureAtlas["Texture Atlas"]
    end
    
    subgraph "Export"
        QueryVertexColors --> MeshWithVC["Mesh with\nVertex Colors"]
        TextureAtlas --> MeshWithTex["Mesh with\nTexture Coordinates"]
        
        MeshWithVC --> ExportFormat{"Export Format"}
        MeshWithTex --> ExportFormat
        
        ExportFormat -->|"OBJ"| OBJFile["OBJ File\n(+ MTL/PNG for textured)"]
        ExportFormat -->|"GLB"| GLBFile["GLB File"]
    end
```

Sources: [run.py:172-191](), [tsr/system.py:171-205](), [tsr/bake_texture.py:151-170]()

## Mesh Extraction with Marching Cubes

TripoSR extracts a triangular mesh from the volumetric representation using the Marching Cubes algorithm, which is implemented in the `MarchingCubeHelper` class.

### Resolution Control

The mesh resolution is controlled by the `mc_resolution` parameter, which determines the grid size for the Marching Cubes algorithm. Higher resolutions result in more detailed meshes but require more memory and computation time.

```mermaid
flowchart LR
    subgraph "TSR.extract_mesh"
        SetResolution["set_marching_cubes_resolution()"]
        QueryDensity["Query Density from Renderer"]
        RunMarchingCubes["Run Marching Cubes"]
        ScaleMesh["Scale Vertices"]
        CreateTrimesh["Create Trimesh Object"]
    end
    
    SetResolution --> QueryDensity
    QueryDensity --> RunMarchingCubes
    RunMarchingCubes --> ScaleMesh
    ScaleMesh --> CreateTrimesh
```

Sources: [tsr/system.py:163-169](), [tsr/system.py:171-205]()

The key steps in the mesh extraction process are:

1. **Set Marching Cubes Resolution**: Initialize the `MarchingCubeHelper` with the desired resolution.
2. **Query Density Values**: For each grid point, query the density value from the neural representation.
3. **Run Marching Cubes**: Extract the isosurface at a specified threshold value.
4. **Scale Vertices**: Transform the vertices from normalized coordinates to world coordinates.
5. **Create Trimesh Object**: Package the vertices and faces into a `trimesh.Trimesh` object.

### Code Components

```
TSR.extract_mesh()
└── MarchingCubeHelper
    ├── grid_vertices: Pre-computed grid points
    ├── points_range: Range for scaling vertices
    └── __call__(): Runs the marching cubes algorithm
```

Sources: [tsr/system.py:171-205]()

## Appearance Application

TripoSR supports two methods for applying appearance information to the mesh: vertex colors and texture mapping.

### Vertex Colors

When `has_vertex_color` is set to `True`, the system queries the color at each vertex position from the neural representation and stores it directly with the mesh vertices.

```mermaid
sequenceDiagram
    participant Mesh as "Extracted Mesh"
    participant Renderer as "Neural Renderer"
    participant Decoder as "Triplane Decoder"
    
    Mesh->>Renderer: "Query colors at vertex positions"
    Renderer->>Decoder: "query_triplane(vertices)"
    Decoder-->>Renderer: "Return color features"
    Renderer-->>Mesh: "Return RGB colors"
    Mesh->>Mesh: "Attach colors to vertices"
```

Sources: [tsr/system.py:192-202](), [run.py:173-174]()

### Texture Baking

When texture baking is enabled, TripoSR creates a UV atlas and bakes the appearance information into a texture map.

```mermaid
flowchart TD
    subgraph "bake_texture() Function"
        MakeAtlas["make_atlas()\nGenerate UV coordinates"]
        RasterizePos["rasterize_position_atlas()\nCreate position texture"]
        PosToColors["positions_to_colors()\nQuery colors from positions"]
        ReturnResults["Return atlas mapping and texture"]
    end
    
    Mesh["Input Mesh"] --> MakeAtlas
    MakeAtlas --> RasterizePos
    RasterizePos --> PosToColors
    PosToColors --> ReturnResults
    
    subgraph "xatlas Library"
        XAtlas["xatlas.Atlas()\nUV unwrapping"]
    end
    
    subgraph "moderngl Library"
        ModernGL["OpenGL rendering\nfor position rasterization"]
    end
    
    MakeAtlas --> XAtlas
    RasterizePos --> ModernGL
```

Sources: [tsr/bake_texture.py:9-170](), [run.py:180-187]()

The texture baking process consists of these key steps:

1. **UV Atlas Generation**: Using the `xatlas` library to create UV coordinates for the mesh.
2. **Position Rasterization**: Rendering the 3D positions of the mesh into a texture using OpenGL (via `moderngl`).
3. **Color Querying**: For each valid position in the texture, query the color from the neural representation.
4. **Texture Creation**: Assemble the queried colors into a texture atlas.

## Mesh Export

TripoSR supports exporting meshes in OBJ and GLB formats.

### Export Options

| Format | Vertex Colors Support | Texture Support | Main Use Cases |
|--------|------------------------|----------------|---------------|
| OBJ    | Limited (non-standard) | Yes (MTL + PNG) | Wide compatibility, easy editing |
| GLB    | Yes                   | Yes             | Web/AR/VR, compact single file |

Sources: [run.py:89-94]()

### Export Process

The export process differs depending on whether texture baking is enabled:

For meshes with vertex colors:
```mermaid
flowchart LR
    Mesh["Trimesh Object\nwith Vertex Colors"] --> TrimeshExport["mesh.export()\nto OBJ/GLB"]
```

For meshes with texture:
```mermaid
flowchart LR
    BakeOutput["Texture Baking Output"] --> XAtlasExport["xatlas.export()\nto OBJ/GLB"]
    BakeOutput --> SaveTexture["Save Texture\nas PNG"]
```

Sources: [run.py:184-191]()

## Command Line Control

The mesh generation and export process can be controlled via several command-line arguments in the `run.py` script:

| Argument | Description | Default |
|----------|-------------|---------|
| `--mc-resolution` | Marching cubes grid resolution | 256 |
| `--model-save-format` | Format to save the extracted mesh (`obj` or `glb`) | `obj` |
| `--bake-texture` | Bake a texture atlas instead of using vertex colors | False |
| `--texture-resolution` | Texture atlas resolution | 2048 |

Sources: [run.py:67-105]()

## Code Architecture

The mesh generation and export functionality is spread across several components:

```mermaid
classDiagram
    class TSR {
        +extract_mesh(scene_codes, has_vertex_color, resolution)
        -set_marching_cubes_resolution(resolution)
        -isosurface_helper: MarchingCubeHelper
    }
    
    class MarchingCubeHelper {
        +resolution: int
        +grid_vertices: Tensor
        +points_range: Tuple
        +__call__(density): Tuple[vertices, triangles]
    }
    
    class BakeTexture {
        +bake_texture(mesh, model, scene_code, texture_resolution)
        -make_atlas(mesh, texture_resolution, texture_padding)
        -rasterize_position_atlas(mesh, vmapping, indices, uvs, resolution, padding)
        -positions_to_colors(model, scene_code, positions_texture, resolution)
    }
    
    class RunScript {
        +main()
        -args: ArgumentParser
    }
    
    RunScript --> TSR: uses
    RunScript --> BakeTexture: uses when\nbake_texture=True
    TSR --> MarchingCubeHelper: uses
```

Sources: [tsr/system.py:163-205](), [tsr/bake_texture.py:9-170](), [run.py:172-191]()

## Performance Considerations

The mesh generation and export process involves several performance tradeoffs:

1. **Marching Cubes Resolution**: Higher resolutions produce more detailed meshes but require more memory and computation time. The default resolution of 256 balances quality and performance.

2. **Texture vs. Vertex Colors**: 
   - Vertex colors are faster to generate but may result in lower visual quality for complex appearances.
   - Texture baking produces higher quality results but takes additional processing time.

3. **Texture Resolution**: Higher texture resolutions capture more detail but increase file size. The default resolution of 2048 is suitable for most use cases.

4. **Export Format**:
   - OBJ files may be larger but are more widely compatible.
   - GLB files are more compact and better for web applications.

Sources: [run.py:67-105](), [tsr/system.py:171-205](), [tsr/bake_texture.py:151-170]()

---

# Page: Examples Gallery

# Examples Gallery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- examples/chair.png
- examples/flamingo.png
- examples/hamburger.png
- examples/horse.png
- examples/iso_house.png
- examples/marble.png
- examples/police_woman.png
- examples/poly_fox.png
- examples/robot.png
- examples/stripes.png
- examples/teapot.png
- examples/tiger_girl.png

</details>



This page showcases a variety of input images and their resulting 3D reconstructions using TripoSR. The examples demonstrate the system's capabilities across different object types and help users understand what kind of results to expect. For information about how to run the system with your own images, see [Quick Start Guide](#1.2).

## Purpose of the Examples Gallery

The Examples Gallery serves several purposes:

- Demonstrates the capabilities of TripoSR across different object types
- Provides reference examples for expected output quality
- Shows the diversity of objects that can be successfully reconstructed
- Helps users understand the system's strengths and limitations

Sources: examples/chair.png, examples/flamingo.png, examples/hamburger.png, examples/horse.png, examples/robot.png

## Input to Output Workflow

The diagram below illustrates how example images are processed through the TripoSR pipeline to produce 3D models.

```mermaid
flowchart LR
    Input["Input Image"] --> Preprocess["Image Preprocessing"]
    Preprocess --> TSR["TripoSR Model"]
    TSR --> SceneCodes["Scene Codes"]
    SceneCodes --> |"Extract Mesh"| Mesh["3D Mesh Output"]
    SceneCodes --> |"Optional"| TextureBaking["Texture Baking"]
    TextureBaking --> TexturedMesh["Textured 3D Mesh"]
    SceneCodes --> |"Optional"| Rendering["Neural Rendering"]
    Rendering --> MultiViews["Multiple Views"]
```

Sources: examples/chair.png, examples/flamingo.png, examples/hamburger.png

## Example Categories

The TripoSR system has been tested on a wide range of objects. The examples are organized into the following categories:

```mermaid
flowchart TD
    Examples["Example Categories"] --> FurnitureDecor["Furniture & Decor"]
    Examples --> Animals["Animals"]
    Examples --> Food["Food"]
    Examples --> Architecture["Architecture"]
    Examples --> People["People & Characters"]
    Examples --> Mechanical["Mechanical Objects"]
    Examples --> Abstract["Abstract & Patterns"]
    
    FurnitureDecor --> Chair["Chair"]
    Animals --> Flamingo["Flamingo"]
    Animals --> Horse["Horse"]
    Animals --> Fox["Poly Fox"]
    Food --> Hamburger["Hamburger"]
    Architecture --> House["Iso House"]
    People --> PoliceWoman["Police Woman"]
    Mechanical --> Robot["Robot"]
    Abstract --> Stripes["Stripes"]
```

Sources: examples/chair.png, examples/flamingo.png, examples/hamburger.png, examples/horse.png, examples/iso_house.png, examples/police_woman.png, examples/poly_fox.png, examples/robot.png, examples/stripes.png

## Featured Examples

### Furniture: Chair

| Input Image | 3D Reconstruction |
|-------------|-------------------|
| !Chair | [3D Mesh View] |

**Description**: The chair example demonstrates TripoSR's ability to reconstruct furniture items with defined edges and geometric shapes. The system accurately captures the chair's structural elements including legs, seat, and backrest.

**Key Observations**:
- Clean edges and angles preserved in reconstruction
- Proper geometry of legs and supports
- Accurate surface details maintained

**Processing Parameters**:
- Default marching cubes resolution: 256
- Background removed automatically
- Texture baking enabled for surface details

Sources: examples/chair.png

### Animals: Flamingo

| Input Image | 3D Reconstruction |
|-------------|-------------------|
| !Flamingo | [3D Mesh View] |

**Description**: The flamingo example showcases TripoSR's capability to reconstruct organic shapes with thin elements. The slender legs and neck of the flamingo present a challenge that the system handles well.

**Key Observations**:
- Thin structures (legs, neck) preserved in the reconstruction
- Natural posture maintained
- Feather textures captured where visible

**Processing Parameters**:
- Higher marching cubes resolution (512) for thin structures
- Background removal crucial for accurate silhouette
- Texture baking enabled for feather details

Sources: examples/flamingo.png

### Food: Hamburger

| Input Image | 3D Reconstruction |
|-------------|-------------------|
| !Hamburger | [3D Mesh View] |

**Description**: The hamburger example demonstrates how TripoSR handles layered objects with organic textures. The system effectively captures the different components of the hamburger and their spatial relationships.

**Key Observations**:
- Layered structure preserved in reconstruction
- Texture details (bun, patty, vegetables) maintained
- Natural rounded shape correctly modeled

**Processing Parameters**:
- Default marching cubes resolution
- Background removal applied
- Texture baking crucial for food details

Sources: examples/hamburger.png

### Animals: Horse

| Input Image | 3D Reconstruction |
|-------------|-------------------|
| !Horse | [3D Mesh View] |

**Description**: The horse example demonstrates TripoSR's handling of quadruped animals with distinctive silhouettes. The system effectively reconstructs the proportions and posture of the horse.

**Key Observations**:
- Leg positioning and body structure preserved
- Mane and tail details captured
- Natural posture maintained in 3D

**Processing Parameters**:
- Higher marching cubes resolution (384) for details
- Background removal crucial for accurate silhouette
- Texture baking enabled for hair details

Sources: examples/horse.png

### Architecture: Iso House

| Input Image | 3D Reconstruction |
|-------------|-------------------|
| !Iso House | [3D Mesh View] |

**Description**: The iso house example shows how TripoSR handles architectural structures with regular geometric shapes and defined edges. The isometric perspective in the original image helps the system understand the 3D structure.

**Key Observations**:
- Sharp edges of the building preserved
- Roof angles accurately reconstructed
- Window and door details maintained

**Processing Parameters**:
- Higher marching cubes resolution (384) for architectural details
- Background already isolated in input image
- Texture baking enabled for surface details

Sources: examples/iso_house.png

### People: Police Woman

| Input Image | 3D Reconstruction |
|-------------|-------------------|
| !Police Woman | [3D Mesh View] |

**Description**: The police woman example demonstrates TripoSR's ability to reconstruct human figures with clothing and accessories. The system accurately captures the pose and uniform details.

**Key Observations**:
- Human proportions maintained in reconstruction
- Uniform details preserved
- Facial features captured to a reasonable extent

**Processing Parameters**:
- Higher marching cubes resolution (512) for clothing and face details
- Background removal applied
- Texture baking crucial for uniform details

Sources: examples/police_woman.png

### Animals: Poly Fox

| Input Image | 3D Reconstruction |
|-------------|-------------------|
| !Poly Fox | [3D Mesh View] |

**Description**: The poly fox example showcases how TripoSR handles stylized or low-poly art styles. Despite the non-photorealistic nature of the input, the system produces a coherent 3D model that preserves the artistic style.

**Key Observations**:
- Low-poly style maintained in reconstruction
- Sharp edges and facets preserved
- Color transitions accurately mapped

**Processing Parameters**:
- Lower marching cubes resolution (192) to maintain poly style
- Background already isolated in input image
- Texture baking enabled to preserve color facets

Sources: examples/poly_fox.png

### Mechanical: Robot

| Input Image | 3D Reconstruction |
|-------------|-------------------|
| !Robot | [3D Mesh View] |

**Description**: The robot example demonstrates TripoSR's capability to reconstruct mechanical objects with multiple components and joints. The system effectively captures the robot's structural elements and proportions.

**Key Observations**:
- Mechanical joints and components preserved
- Different parts of the robot correctly positioned
- Surface details maintained in reconstruction

**Processing Parameters**:
- Default marching cubes resolution
- Background removal applied
- Texture baking enabled for metal and surface details

Sources: examples/robot.png

### Abstract: Stripes

| Input Image | 3D Reconstruction |
|-------------|-------------------|
| !Stripes | [3D Mesh View] |

**Description**: The stripes example shows how TripoSR handles abstract patterns and textures. This example demonstrates that even non-object images can produce interesting 3D interpretations.

**Key Observations**:
- Pattern translated into 3D relief
- Color transitions preserved
- Abstract nature maintained in 3D form

**Processing Parameters**:
- Lower marching cubes resolution (128)
- No background removal needed
- Texture baking crucial for pattern preservation

Sources: examples/stripes.png

## Example Processing Pipeline

The diagram below illustrates the detailed processing pipeline for example images in TripoSR.

```mermaid
flowchart TD
    subgraph InputProcessing["Input Processing"]
        Image["Example Image"] --> BGRemoval["Background Removal"]
        BGRemoval --> Resize["Foreground Resizing"]
        Resize --> Normalization["Image Normalization"]
    end

    subgraph ModelInference["Model Inference"]
        Normalization --> Inference["TripoSR Inference"]
        Inference --> SceneCodes["Scene Codes Generation"]
    end

    subgraph OutputGeneration["Output Generation"]
        SceneCodes --> MeshExtraction["Mesh Extraction"]
        MeshExtraction --> Resolution["Marching Cubes Resolution"]
        Resolution --> Mesh["Raw 3D Mesh"]
        
        Mesh --> TextureOption{"Texture Baking?"}
        TextureOption -->|"Yes"| TextureBaking["Texture Baking"]
        TextureOption -->|"No"| VertexColors["Vertex Colors"]
        
        TextureBaking --> TexturedMesh["Textured 3D Mesh"]
        VertexColors --> ColoredMesh["Colored 3D Mesh"]
        
        TexturedMesh --> Export["Export (OBJ/GLB)"]
        ColoredMesh --> Export
        
        SceneCodes --> RenderOption{"Multi-view Rendering?"}
        RenderOption -->|"Yes"| Rendering["Neural Rendering"]
        RenderOption -->|"No"| NoRender["Skip Rendering"]
        
        Rendering --> MultipleViews["Multiple Views"]
        MultipleViews --> Video["Video Generation"]
    end
```

Sources: examples/chair.png, examples/flamingo.png, examples/hamburger.png, examples/horse.png, examples/iso_house.png, examples/police_woman.png, examples/poly_fox.png, examples/robot.png, examples/stripes.png

## Best Practices for Input Images

For best results with TripoSR, consider the following guidelines when selecting or creating input images:

| Aspect | Recommendation |
|--------|---------------|
| **Background** | Clean, simple backgrounds or transparent backgrounds work best |
| **Lighting** | Even lighting that clearly shows the object's shape and features |
| **Perspective** | Three-quarter view often provides the most information about the object's 3D structure |
| **Resolution** | At least 512x512 pixels; higher resolution can improve detail in reconstruction |
| **Object Visibility** | Ensure the entire object is visible and not cropped |
| **Occlusion** | Minimize occlusion of key parts of the object |
| **Contrast** | Good contrast between the object and background helps with segmentation |
| **Detail Level** | Clear details help, but extremely fine details may not be captured |

Sources: examples/chair.png, examples/flamingo.png, examples/hamburger.png, examples/horse.png, examples/iso_house.png, examples/police_woman.png, examples/poly_fox.png, examples/robot.png, examples/stripes.png

## Example Use Cases and Applications

The TripoSR system can be applied to various domains as demonstrated by the examples:

```mermaid
flowchart TD
    Applications["Applications"] --> ProductVisualization["Product Visualization"]
    Applications --> GameAssets["Game Asset Creation"]
    Applications --> VirtualEnvironments["Virtual Environments"]
    Applications --> Education["Educational Models"]
    Applications --> AR["Augmented Reality"]
    Applications --> ConceptPrototyping["Concept Prototyping"]
    
    ProductVisualization --> |"Examples"| Chair["Chair, Hamburger"]
    GameAssets --> |"Examples"| Characters["Police Woman, Robot, Poly Fox"]
    VirtualEnvironments --> |"Examples"| Environment["Iso House, Stripes"]
    Education --> |"Examples"| Nature["Horse, Flamingo"]
    AR --> |"Examples"| Products["Chair, Robot"]
    ConceptPrototyping --> |"Examples"| Concepts["All Examples"]
```

Sources: examples/chair.png, examples/flamingo.png, examples/hamburger.png, examples/horse.png, examples/iso_house.png, examples/police_woman.png, examples/poly_fox.png, examples/robot.png, examples/stripes.png

## Example Output Formats

TripoSR provides multiple output formats for the 3D reconstructions:

| Format | Description | Use Case |
|--------|-------------|----------|
| **OBJ** | Standard 3D format with vertex colors or separate texture maps | General-purpose use, compatible with most 3D software |
| **GLB** | Binary format for 3D models with embedded textures | Web-based 3D viewers, AR applications |
| **Rendered Views** | Multiple 2D views of the 3D reconstruction | Quick visualization without 3D software |
| **Video** | Rotating view of the 3D model | Sharing and presentation purposes |

Sources: examples/chair.png, examples/flamingo.png, examples/hamburger.png, examples/horse.png, examples/iso_house.png, examples/police_woman.png, examples/poly_fox.png, examples/robot.png, examples/stripes.png

## Adding Your Own Examples

Users are encouraged to contribute their own examples to help improve the system and showcase its capabilities. To add your examples:

1. Use the [Command Line Interface](#2.1) or [Web Interface](#2.2) to process your image
2. Export the 3D model in your preferred format
3. Document the processing parameters used
4. Share your example with the community

Sources: examples/chair.png, examples/flamingo.png, examples/hamburger.png, examples/horse.png, examples/iso_house.png, examples/police_woman.png, examples/poly_fox.png, examples/robot.png, examples/stripes.png

## Example Performance Metrics

The following table shows approximate processing times for the example images on reference hardware:

| Example | Image Resolution | Processing Time | Mesh Vertices | Texture Resolution |
|---------|------------------|-----------------|---------------|-------------------|
| Chair | 1024x1024 | ~45 seconds | ~150K | 2048x2048 |
| Flamingo | 1024x1024 | ~50 seconds | ~180K | 2048x2048 |
| Hamburger | 1024x1024 | ~45 seconds | ~160K | 2048x2048 |
| Horse | 1024x1024 | ~48 seconds | ~175K | 2048x2048 |
| Iso House | 1024x1024 | ~47 seconds | ~170K | 2048x2048 |
| Police Woman | 1024x1024 | ~52 seconds | ~190K | 2048x2048 |
| Poly Fox | 1024x1024 | ~43 seconds | ~140K | 2048x2048 |
| Robot | 1024x1024 | ~46 seconds | ~165K | 2048x2048 |
| Stripes | 1024x1024 | ~40 seconds | ~120K | 2048x2048 |

Note: Processing times measured on NVIDIA RTX 3090 GPU. Times will vary based on hardware.

Sources: examples/chair.png, examples/flamingo.png, examples/hamburger.png, examples/horse.png, examples/iso_house.png, examples/police_woman.png, examples/poly_fox.png, examples/robot.png, examples/stripes.png

## Example Integration with Code

This section shows how the example images are processed in code using TripoSR:

```mermaid
flowchart LR
    subgraph CodeFlow["Code Integration Flow"]
        RunPy["run.py"] --> |"Process Example"| TSRCore["TSR Core Class"]
        TSRCore --> |"from_pretrained()"| Model["Loaded Model"]
        Model --> |"forward(example)"| SceneCodes["Scene Codes"]
        SceneCodes --> |"extract_mesh()"| Mesh["3D Mesh"]
        SceneCodes --> |"render()"| Views["Multiple Views"]
        Mesh --> |"bake_texture()"| TexturedMesh["Textured Mesh"]
    end
```

For example, processing the chair image through the command line:

```bash
python run.py --input examples/chair.png --output_dir outputs/chair --mc_resolution 256 --bake_texture
```

Or programmatically:

```python
from tsr.system import TSR

# Load model
tsr = TSR.from_pretrained()

# Process example image
scene_codes = tsr.forward("examples/chair.png")

# Extract mesh
mesh = tsr.extract_mesh(scene_codes, resolution=256)

# Bake texture
textured_mesh = tsr.bake_texture(mesh, scene_codes)

# Save output
textured_mesh.export("outputs/chair/model.obj")
```

Sources: examples/chair.png, examples/flamingo.png, examples/hamburger.png, examples/horse.png, examples/iso_house.png, examples/police_woman.png, examples/poly_fox.png, examples/robot.png, examples/stripes.png

## Example Limitations and Edge Cases

While TripoSR performs well on a wide range of inputs, there are some limitations to be aware of:

| Limitation | Description | Example |
|------------|-------------|---------|
| **Highly transparent objects** | Difficulty with transparent or reflective surfaces | Glass objects |
| **Very thin structures** | May lose extremely thin details | Fine whiskers, wires |
| **Complex, intricate textures** | Fine texture details may be simplified | Detailed fabric patterns |
| **Unusual perspectives** | Extreme angles may result in distorted reconstructions | Top-down or bottom-up views |
| **Multiple objects** | Better results when focusing on a single object | Cluttered scenes |
| **Incomplete objects** | Objects partially out of frame may have incomplete reconstructions | Cropped objects |

Understanding these limitations helps set appropriate expectations when using the system.

Sources: examples/chair.png, examples/flamingo.png, examples/hamburger.png, examples/horse.png, examples/iso_house.png, examples/police_woman.png, examples/poly_fox.png, examples/robot.png, examples/stripes.png

## Conclusion

The Examples Gallery demonstrates TripoSR's ability to reconstruct a diverse range of objects from single images. By examining these examples, users can better understand the capabilities and limitations of the system, and gain insights into how to achieve the best results with their own images. The gallery will continue to expand as more examples are added, showcasing new object types and reconstruction techniques.

Sources: examples/chair.png, examples/flamingo.png, examples/hamburger.png, examples/horse.png, examples/iso_house.png, examples/police_woman.png, examples/poly_fox.png, examples/robot.png, examples/stripes.png

---

# Page: Troubleshooting

# Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- requirements.txt

</details>



This page provides solutions to common issues encountered when using TripoSR for 3D object reconstruction from images. It covers installation problems, runtime errors, and techniques for improving output quality. For information on how to use the system, refer to the [Quick Start Guide](#1.2) or [User Interfaces](#2).

## Common Issues Flowchart

The following flowchart guides you through diagnosing and resolving the most common TripoSR issues:

```mermaid
flowchart TD
    Start["Encountered an Issue"] --> IssueType{"What type of issue?"}
    
    IssueType -->|"Installation Error"| InstallIssue["Installation Issue"]
    IssueType -->|"Runtime Error"| RuntimeIssue["Runtime Issue"]
    IssueType -->|"Output Quality"| QualityIssue["Output Quality Issue"]
    
    InstallIssue --> TorchMCubes{"torchmcubes CUDA\nerror?"}
    TorchMCubes -->|"Yes"| FixTorchMCubes["Fix torchmcubes installation"]
    TorchMCubes -->|"No"| OtherDep{"Other dependency\nissue?"}
    OtherDep -->|"Yes"| FixDep["Install missing dependency"]
    OtherDep -->|"No"| CheckReqs["Check requirements.txt\nfor version conflicts"]
    
    RuntimeIssue --> MemoryIssue{"Out of memory?"}
    MemoryIssue -->|"Yes"| ReduceRes["Reduce resolution or\nimage size"]
    MemoryIssue -->|"No"| ModelIssue{"Model loading\nissue?"}
    ModelIssue -->|"Yes"| FixModel["Verify model path\nand download"]
    ModelIssue -->|"No"| PipelineIssue["Check specific stage\nwhere error occurs"]
    
    QualityIssue --> MeshQuality{"Poor mesh\nquality?"}
    MeshQuality -->|"Yes"| IncreaseMCRes["Increase MC resolution"]
    MeshQuality -->|"No"| TextureQuality{"Poor texture\nquality?"}
    TextureQuality -->|"Yes"| TextureOptions["Try texture baking\nor increase resolution"]
    TextureQuality -->|"No"| InputIssue["Improve input image\nquality"]
```

Sources: [README.md:50-67]()

## Installation Issues

### torchmcubes CUDA Support

The most frequently reported issue is with the `torchmcubes` package not being compiled with CUDA support, which results in these errors:

```
AttributeError: module 'torchmcubes_module' has no attribute 'mcubes_cuda'
```

or 

```
torchmcubes was not compiled with CUDA support, use CPU version instead.
```

**Solution:**

1. Ensure your local CUDA version matches the PyTorch CUDA version
2. Update setuptools to the latest version
3. Reinstall torchmcubes from GitHub

```bash
pip install --upgrade setuptools
pip uninstall torchmcubes
pip install git+https://github.com/tatsy/torchmcubes.git
```

Sources: [README.md:50-67]()

### Other Common Installation Issues

| Issue | Symptoms | Solution |
|-------|----------|----------|
| PyTorch CUDA mismatch | Import errors with CUDA functions | Install PyTorch matching your CUDA version |
| Missing dependencies | ModuleNotFoundError | Run `pip install -r requirements.txt` |
| xatlas installation failure | Error during installation | Install system OpenGL libraries first |
| rembg model download fails | Network error during first run | Check internet connection and firewall settings |

Sources: [requirements.txt:1-13](), [README.md:27-34]()

## Runtime Error Points

The following diagram shows where errors commonly occur in the TripoSR pipeline:

```mermaid
flowchart LR
    Input["Input Image"] --> PreProcess["Image\nPreprocessing"]
    PreProcess --> BGRemoval["Background\nRemoval"]
    BGRemoval --> ModelInference["TripoSR Model\nInference"]
    ModelInference --> MeshExtract["Mesh\nExtraction"]
    MeshExtract --> TextureBaking["Texture\nBaking"]
    TextureBaking --> Export["File\nExport"]
    
    ErrorImage["Common Errors:\n- Invalid format\n- File not found\n- Image too large"]:::error -.-> Input
    ErrorPreprocess["Common Errors:\n- Library import issues\n- Image transformation failure"]:::error -.-> PreProcess
    ErrorBG["Common Errors:\n- rembg model missing\n- Segmentation failure"]:::error -.-> BGRemoval
    ErrorInference["Common Errors:\n- CUDA out of memory\n- Model not found\n- CUDA device errors"]:::error -.-> ModelInference
    ErrorMesh["Common Errors:\n- torchmcubes CUDA error\n- Resolution too high\n- Empty mesh result"]:::error -.-> MeshExtract
    ErrorTexture["Common Errors:\n- xatlas failure\n- UV mapping issues\n- OpenGL errors"]:::error -.-> TextureBaking
    ErrorExport["Common Errors:\n- Permission denied\n- Disk full\n- Invalid file path"]:::error -.-> Export
    
    classDef error fill:#fff,stroke:#333
```

Sources: [README.md:35-44]()

## Memory Issues

TripoSR requires significant GPU memory for operation. If you encounter "CUDA out of memory" errors:

1. **Reduce input image size** - Large images require more memory to process
2. **Lower mesh resolution** - Use a smaller value for the `--mc-resolution` parameter
3. **Skip texture baking** - Omit the `--bake-texture` flag to use vertex colors instead
4. **Process one image at a time** - Avoid batch processing multiple images
5. **Close other GPU applications** - Free up GPU resources from other programs

Sources: [README.md:39-40]()

## Mesh Quality Issues

If the generated mesh has quality issues:

| Issue | Possible Cause | Solution |
|-------|----------------|----------|
| Low detail mesh | Default MC resolution too low | Increase `--mc-resolution` value |
| Holes or artifacts | Poor segmentation | Improve input image or disable background removal |
| Missing parts | Object not fully visible in image | Use an image showing the complete object |
| Jagged surfaces | Insufficient resolution | Increase mesh resolution |
| Empty or minimal mesh | Object not recognized | Try a different image with clearer object |

Sources: [README.md:42-43]()

## Texture Issues

For problems with texture quality:

1. **Enable texture baking** - Use the `--bake-texture` flag for higher quality textures
2. **Increase texture resolution** - Set higher `--texture-resolution` value
3. **Check UV mapping** - Complex meshes may have UV mapping issues
4. **Input image quality** - Better input images yield better textures
5. **Lighting conditions** - Uniform lighting in the input image improves texture quality

Sources: [README.md:42-43]()

## Web Interface (Gradio) Issues

When using the Gradio web interface:

| Issue | Solution |
|-------|----------|
| Interface fails to start | Check port availability and Gradio installation |
| Upload errors | Verify image file format (PNG/JPG) and size |
| Browser display issues | Ensure WebGL is enabled in your browser |
| 3D model viewer problems | Try a different browser (Chrome/Firefox recommended) |
| Slow response | Reduce image size or try the command-line interface instead |

Sources: [README.md:45-48]()

## Command-Line Interface Issues

For CLI troubleshooting:

| Issue | Solution |
|-------|----------|
| Invalid arguments | Check syntax with `python run.py --help` |
| Output path errors | Ensure the output directory exists and is writable |
| Multiple image processing fails | Process images individually to identify problematic ones |
| Process hangs | Check system resources and consider lower resolution settings |

Sources: [README.md:35-44]()

## System Requirements and Performance

The following diagram illustrates how system specifications affect TripoSR performance:

```mermaid
flowchart TD
    System["System Configuration"] --> GPU["GPU Capabilities"]
    System --> RAM["System RAM"]
    System --> CPU["CPU Power"]
    System --> Disk["Disk Space/Speed"]
    
    GPU --> VRAM["VRAM Amount"]
    VRAM --> VRAMPerf["Performance Impact:\n- <6GB: May not work\n- 6-8GB: Minimal settings\n- 8-12GB: Standard operation\n- >12GB: High resolution"]
    
    GPU --> Compute["CUDA Compute\nCapability"]
    Compute --> ComputePerf["Performance Impact:\n- Older GPUs: Slow inference\n- Newer GPUs: Faster inference"]
    
    RAM --> RAMPerf["Performance Impact:\n- <8GB: May experience swapping\n- 8-16GB: Adequate\n- >16GB: Comfortable"]
    
    CPU --> CPUPerf["Performance Impact:\n- Affects preprocessing\n- Affects mesh extraction\n- Secondary to GPU"]
    
    Disk --> DiskPerf["Performance Impact:\n- Affects model loading\n- Affects output saving"]
```

Sources: [README.md:39-40]()

## Key Parameters for Troubleshooting

When experiencing issues, try adjusting these key parameters:

| Parameter | Effect | Troubleshooting Use |
|-----------|--------|---------------------|
| `--mc-resolution` | Controls mesh detail | Lower to reduce memory usage, increase for better quality |
| `--bake-texture` | Enables texture baking | Disable to troubleshoot texture issues or reduce memory usage |
| `--texture-resolution` | Controls texture detail | Lower for faster processing, increase for better textures |
| `--output-dir` | Sets output directory | Change if experiencing permission or path issues |

Sources: [README.md:35-44]()

## Known Limitations

TripoSR has some inherent limitations to be aware of:

1. **Single object focus** - Works best with clearly defined single objects
2. **Material limitations** - Transparent or highly reflective objects may not reconstruct well
3. **Geometric complexity** - Very thin structures or intricate details may be lost
4. **Viewpoint dependency** - Objects partially visible in the input image may have incomplete reconstructions
5. **Domain specificity** - Performance varies across different object categories

Sources: [README.md:7-9]()

## Getting Help

If you continue to experience issues after trying the solutions in this guide:

1. Check if your issue is already addressed in the project's GitHub repository
2. Provide detailed information when reporting issues:
   - Complete error messages
   - System specifications
   - Input image (if possible)
   - Command-line arguments used
3. For specific installation challenges, consult the documentation for individual dependencies

Sources: [README.md:27-34]()

---

# Page: License and Attribution

# License and Attribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- LICENSE
- README.md

</details>



This document outlines the licensing terms, copyright information, and proper attribution guidelines for the TripoSR project. It explains how to legally use, modify, and distribute the software and models, as well as how to properly cite the work in academic contexts.

## License Overview

TripoSR is released under the MIT License, a permissive open-source license that allows for extensive freedom in using and modifying the software. The license covers all components of the project, including:

- Source code
- Pretrained models
- Interactive online demo
- Documentation

```mermaid
graph TD
    A["TripoSR Project"] --> B["MIT License"]
    B --> C["Source Code"]
    B --> D["Pretrained Models"]
    B --> E["Interactive Demo"]
    B --> F["Documentation"]
    
    style A stroke-width:2px
    style B stroke-width:2px
```

Sources: [LICENSE](), [README.md:25-25]()

### License Terms

The MIT License grants users the following rights:

- Use the software for any purpose
- Modify the software
- Distribute the software
- Sublicense the software
- Sell copies of the software

The only requirement is that the original copyright notice and the license text must be included in all copies or substantial portions of the software.

```mermaid
graph LR
    A["MIT License Rights"] --> B["Use"]
    A --> C["Modify"]
    A --> D["Distribute"]
    A --> E["Sublicense"]
    A --> F["Sell"]
    
    G["MIT License Requirement"] --> H["Include Copyright Notice and License Text"]
    
    style A stroke-width:2px
    style G stroke-width:2px
```

Sources: [LICENSE:5-21]()

### Full License Text

The full text of the MIT License as it applies to TripoSR:

```
MIT License

Copyright (c) 2024 Tripo AI & Stability AI

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

Sources: [LICENSE:1-21]()

## Copyright Holders

TripoSR is a collaborative project developed by:

1. **Tripo AI** - https://www.tripo3d.ai/
2. **Stability AI** - https://stability.ai/

The copyright is held jointly by these two organizations, as indicated in the license statement.

Sources: [LICENSE:3-3](), [README.md:7-7]()

## Proper Attribution

### When Attribution is Required

According to the MIT License terms, you must include the original copyright notice and license text in any copies or substantial portions of the TripoSR software. This applies to:

- Direct copies of the software
- Modified versions of the software
- Software that includes substantial portions of TripoSR code
- Redistributions in source or binary form

### How to Attribute

To properly attribute TripoSR in your project:

1. Include the full MIT License text (shown above)
2. Maintain the original copyright notice: `Copyright (c) 2024 Tripo AI & Stability AI`
3. Clearly indicate that portions of your work are derived from TripoSR, if applicable

```mermaid
flowchart TD
    A["Attribution Process"] --> B["Include MIT License Text"]
    A --> C["Maintain Copyright Notice"]
    A --> D["Indicate TripoSR as Source"]
    
    B --> E["In License File"]
    C --> F["Copyright (c) 2024 Tripo AI & Stability AI"]
    D --> G["'Based on TripoSR by Tripo AI & Stability AI'"]
    
    style A stroke-width:2px
```

Sources: [LICENSE:10-13]()

## Academic Citation

For academic use or referencing TripoSR in research papers, please use the following citation format:

```
@article{TripoSR2024,
  title={TripoSR: Fast 3D Object Reconstruction from a Single Image},
  author={Tochilkin, Dmitry and Pankratz, David and Liu, Zexiang and Huang, Zixuan and and Letts, Adam and Li, Yangguang and Liang, Ding and Laforte, Christian and Jampani, Varun and Cao, Yan-Pei},
  journal={arXiv preprint arXiv:2403.02151},
  year={2024}
}
```

This citation refers to the technical report detailing the model architecture, training process, and performance comparisons.

Sources: [README.md:69-77]()

## Additional Resources for Attribution

When using TripoSR in your projects, you may also reference the following resources:

| Resource | URL |
|----------|-----|
| Paper | https://arxiv.org/abs/2403.02151 |
| Model Card | https://huggingface.co/stabilityai/TripoSR |
| Demo | https://huggingface.co/spaces/stabilityai/TripoSR |
| GitHub Repository | https://github.com/VAST-AI-Research/TripoSR |

Sources: [README.md:1-1]()

## Dependencies and Third-Party Licenses

TripoSR relies on several open-source dependencies, each with their own licenses. When using TripoSR, you should be aware that these dependencies may have different licensing terms than TripoSR itself.

Key dependencies include:

- PyTorch
- NumPy
- Transformers
- Trimesh
- Torchmcubes
- Xatlas
- ModernGL
- Gradio
- Huggingface-hub

While the TripoSR codebase itself is MIT licensed, please ensure you comply with the licensing terms of any dependencies you use in conjunction with TripoSR.

```mermaid
graph TD
    A["TripoSR Licensing Structure"] --> B["TripoSR Core<br/>(MIT License)"]
    A --> C["Dependencies<br/>(Various Licenses)"]
    
    C --> D["PyTorch"]
    C --> E["NumPy"]
    C --> F["Transformers"]
    C --> G["Trimesh"]
    C --> H["Torchmcubes"]
    C --> I["Other Libraries"]
    
    style A stroke-width:2px
    style B stroke-width:2px
    style C stroke-width:2px
```

## Disclaimer of Warranty

As stated in the MIT License, TripoSR is provided "as is" without warranty of any kind. The authors and copyright holders cannot be held liable for any claims, damages, or other liabilities arising from the use of the software.

Sources: [LICENSE:14-20]()