<!-- source: DeepWiki mcp.deepwiki.com · repo VAST-AI-Research/TripoSR · page 2 User Interfaces · fetched 2026-11-12 -->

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

