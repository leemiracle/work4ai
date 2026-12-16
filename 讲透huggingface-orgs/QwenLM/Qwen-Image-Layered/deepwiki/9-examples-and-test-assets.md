<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen-Image-Layered · page 9 Examples and Test Assets · fetched 2026-11-18 -->

# Examples and Test Assets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [assets/test_images/1.png](assets/test_images/1.png)
- [assets/test_images/2.png](assets/test_images/2.png)

</details>



This page documents the test images and example assets included with the Qwen-Image-Layered repository, and demonstrates how to use them for decomposition and editing workflows. These assets serve as sample data for testing the system's capabilities and as reference examples for users getting started with the pipelines.

For information about the decomposition pipeline parameters and configuration, see [Input Parameters Reference](#5.2). For details on the complete editing workflow, see [Complete Editing Workflow](#6.3).

---

## Test Asset Organization

The repository includes test images organized in the file system to support both decomposition and editing workflows. These assets demonstrate the system's capability to handle various image types and compositions.

```mermaid
graph TB
    subgraph "Test Asset Structure"
        AssetsDir["assets/ or asserts/"]
        TestImagesDir["test_images/"]
        ImageFiles["*.png files<br/>(13 test images)"]
    end
    
    subgraph "Usage in Code"
        READMEExample["README.md:43<br/>Quick Start Example"]
        AppPy["src/app.py<br/>Decomposition Interface"]
        Examples["Example Workflows"]
    end
    
    subgraph "Pipelines"
        DecompPipeline["QwenImageLayeredPipeline"]
        EditPipeline["QwenImageEditPlusPipeline"]
    end
    
    AssetsDir --> TestImagesDir
    TestImagesDir --> ImageFiles
    
    ImageFiles -.->|"loaded by"| READMEExample
    ImageFiles -.->|"processed by"| DecompPipeline
    ImageFiles -.->|"uploaded to"| AppPy
    
    DecompPipeline --> Examples
    EditPipeline --> Examples
    
    READMEExample -.->|"demonstrates"| DecompPipeline
```

**Sources:** [README.md:43]()

### File System Location

The test images are located in the `assets/test_images/` directory (note: the README.md example at line 43 references `asserts/test_images/`, which may be a path variation). The repository contains 13 sample PNG images that demonstrate various scenarios the decomposition system can handle.

**Sources:** [README.md:43](), Diagram 1 from system architecture

---

## Test Image Gallery

The repository includes 13 test images in `assets/test_images/*.png` format. These images represent diverse compositions suitable for layer decomposition:

| Image File | Description | Use Case |
|------------|-------------|----------|
| `1.png` | Reference image used in README quick start | Basic decomposition example |
| `2.png` through `13.png` | Various test images | Testing different image compositions |

All test images are in PNG format and should be converted to RGBA format before processing, as demonstrated in the quick start example:

```python
from PIL import Image
image = Image.open("asserts/test_images/1.png").convert("RGBA")
```

**Sources:** [README.md:43](), [README.md:66-74]()

### Image Format Requirements

| Property | Requirement | Notes |
|----------|-------------|-------|
| Format | PNG | Loaded via PIL.Image |
| Color Mode | RGBA | Use `.convert("RGBA")` |
| Resolution | Variable | System supports 640 or 1024 buckets |
| Content | Various | Real-world images with decomposable elements |

**Sources:** [README.md:43-44](), [README.md:52]()

---

## Usage Examples and Demos

This section provides concrete examples of how to use the test images with the decomposition and editing pipelines. Each example includes code snippets and describes the expected workflow.

```mermaid
flowchart TB
    subgraph "Example Workflow Pipeline"
        LoadImage["Load Test Image<br/>Image.open('assets/test_images/1.png')"]
        ConvertRGBA["Convert to RGBA<br/>image.convert('RGBA')"]
        SetupPipeline["Initialize Pipeline<br/>QwenImageLayeredPipeline.from_pretrained()"]
        ConfigParams["Configure Parameters<br/>layers, resolution, steps"]
        RunDecomp["Run Decomposition<br/>pipeline(**inputs)"]
        SaveLayers["Save Layers<br/>image.save(f'{i}.png')"]
    end
    
    subgraph "Optional Editing"
        EditLayer["Edit Individual Layer<br/>edit_rgba_image.py"]
        Composite["View Composite Result"]
    end
    
    LoadImage --> ConvertRGBA
    ConvertRGBA --> SetupPipeline
    SetupPipeline --> ConfigParams
    ConfigParams --> RunDecomp
    RunDecomp --> SaveLayers
    SaveLayers -.->|"optional"| EditLayer
    EditLayer --> Composite
```

**Sources:** [README.md:34-63](), [README.md:66-74]()

### Basic Decomposition Example

The primary example demonstrates decomposing a test image into 4 RGBA layers:

```python
from diffusers import QwenImageLayeredPipeline
import torch
from PIL import Image

# Initialize pipeline
pipeline = QwenImageLayeredPipeline.from_pretrained("Qwen/Qwen-Image-Layered")
pipeline = pipeline.to("cuda", torch.bfloat16)
pipeline.set_progress_bar_config(disable=None)

# Load test image
image = Image.open("asserts/test_images/1.png").convert("RGBA")

# Configure decomposition parameters
inputs = {
    "image": image,
    "generator": torch.Generator(device='cuda').manual_seed(777),
    "true_cfg_scale": 4.0,
    "negative_prompt": " ",
    "num_inference_steps": 50,
    "num_images_per_prompt": 1,
    "layers": 4,
    "resolution": 640,      # Using different bucket (640, 1024)
    "cfg_normalize": True,  # Whether enable cfg normalization
    "use_en_prompt": True,  # Automatic caption language
}

# Run decomposition
with torch.inference_mode():
    output = pipeline(**inputs)
    output_image = output.images[0]

# Save individual layers
for i, image in enumerate(output_image):
    image.save(f"{i}.png")
```

**Sources:** [README.md:34-63]()

### Parameter Configuration for Test Images

The example above uses recommended parameter values for test images:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `layers` | `4` | Number of RGBA layers to generate |
| `resolution` | `640` | Recommended bucket size for this version |
| `num_inference_steps` | `50` | Inference steps for quality |
| `true_cfg_scale` | `4.0` | Guidance scale |
| `cfg_normalize` | `True` | Enable CFG normalization |
| `generator` | `manual_seed(777)` | Reproducible results |

**Sources:** [README.md:44-55]()

---

## Showcase Examples

The README demonstrates several real-world applications using test images. While the specific test images used are not explicitly identified, the showcase illustrates the system's capabilities.

### Decomposition and Editing Scenarios

```mermaid
graph LR
    subgraph "Showcase Applications"
        Original["Original Image<br/>(from test assets)"]
        Decomposed["Decomposed Layers<br/>(N RGBA layers)"]
        
        Recolor["Recolor Operation<br/>Modify layer color"]
        Replace["Replace Operation<br/>Change subject"]
        TextEdit["Text Revision<br/>Edit text content"]
        Delete["Delete Operation<br/>Remove object"]
        Resize["Resize Operation<br/>Scale object"]
        Move["Reposition Operation<br/>Move object"]
    end
    
    Original --> Decomposed
    Decomposed --> Recolor
    Decomposed --> Replace
    Decomposed --> TextEdit
    Decomposed --> Delete
    Decomposed --> Resize
    Decomposed --> Move
```

**Sources:** [README.md:76-99]()

### Example 1: Layer Recoloring

The showcase demonstrates recoloring a specific layer while keeping all other content untouched. This exemplifies the inherent editability enabled by layer separation.

**Process:**
1. Decompose image into layers
2. Select target layer (e.g., first layer)
3. Apply recolor operation to isolated layer
4. Composite layers to view result

**Sources:** [README.md:82-83]()

### Example 2: Subject Replacement

Replacing a subject (e.g., "girl to boy") using the editing pipeline:

**Process:**
1. Decompose image into layers
2. Isolate layer containing subject
3. Use `QwenImageEditPlusPipeline` with text prompt
4. Apply RMBG-2.0 for background removal
5. Replace original layer with edited version

**Relevant Code Reference:**
- Editing interface: [src/tool/edit_rgba_image.py]()
- Edit pipeline: `QwenImageEditPlusPipeline`
- Background removal: RMBG-2.0

**Sources:** [README.md:85-86](), [README.md:71-74]()

### Example 3: Text Content Revision

Revising text within an image (e.g., changing to "Qwen-Image"):

**Process:**
1. Decompose to isolate text layer
2. Edit text layer using `QwenImageEditPlusPipeline`
3. Maintain transparency with RMBG-2.0
4. Composite updated layers

**Sources:** [README.md:88-89]()

### Example 4: Elementary Operations

The layer structure naturally supports high-fidelity elementary operations:

| Operation | Description | Benefit |
|-----------|-------------|---------|
| **Delete** | Remove unwanted objects cleanly | Physical isolation prevents artifacts |
| **Resize** | Scale objects without distortion | Independent layer transformation |
| **Reposition** | Move objects freely within canvas | No impact on other layers |
| **Recolor** | Change colors of specific elements | Isolated color modification |

**Sources:** [README.md:91-98]()

---

## Variable Layer Decomposition Examples

The system supports flexible layer counts, demonstrated through variable-layer decomposition examples.

```mermaid
graph TB
    subgraph "Variable Layer Example"
        TestImage["Same Test Image"]
        Config3["layers=3"]
        Config8["layers=8"]
        
        Result3["3-Layer Decomposition<br/>(coarser separation)"]
        Result8["8-Layer Decomposition<br/>(finer separation)"]
    end
    
    TestImage --> Config3
    TestImage --> Config8
    Config3 --> Result3
    Config8 --> Result8
```

### Example: 3 vs 8 Layer Decomposition

Using the same test image with different `layers` parameter values:

**3-Layer Configuration:**
```python
inputs = {
    "image": image,
    "layers": 3,
    # ... other parameters
}
```

**8-Layer Configuration:**
```python
inputs = {
    "image": image,
    "layers": 8,
    # ... other parameters
}
```

The variable layer capability allows users to adjust granularity based on image complexity and editing needs.

**Sources:** [README.md:101-103]()

---

## Recursive Decomposition Example

Individual layers can themselves be further decomposed, enabling infinite granularity.

```mermaid
flowchart TB
    Original["Original Test Image"]
    FirstDecomp["First Decomposition<br/>(e.g., 4 layers)"]
    Layer1["Layer 1"]
    Layer2["Layer 2"]
    Layer3["Layer 3"]
    Layer4["Layer 4"]
    
    SecondDecomp["Second Decomposition<br/>(decompose Layer 2)"]
    SubLayer1["Sub-layer 2.1"]
    SubLayer2["Sub-layer 2.2"]
    SubLayer3["Sub-layer 2.3"]
    
    Original --> FirstDecomp
    FirstDecomp --> Layer1
    FirstDecomp --> Layer2
    FirstDecomp --> Layer3
    FirstDecomp --> Layer4
    
    Layer2 --> SecondDecomp
    SecondDecomp --> SubLayer1
    SecondDecomp --> SubLayer2
    SecondDecomp --> SubLayer3
```

### Recursive Workflow

**Step 1: Initial Decomposition**
```python
# Decompose original test image
output = pipeline(image=test_image, layers=4, **params)
initial_layers = output.images[0]
```

**Step 2: Select and Re-decompose Layer**
```python
# Select specific layer for further decomposition
target_layer = initial_layers[1]  # e.g., Layer 2

# Decompose the selected layer
sub_output = pipeline(image=target_layer, layers=3, **params)
sub_layers = sub_output.images[0]
```

This recursive capability enables users to achieve infinite decomposition granularity for complex editing scenarios.

**Sources:** [README.md:105-107]()

---

## Web Interface Testing

The Gradio-based web interfaces provide interactive ways to test with the example images.

### Decomposition Interface

Launch the decomposition web UI to interactively test with any image:

```bash
python src/app.py
```

**Features:**
- Upload test images or use custom images
- Adjust decomposition parameters (layers, resolution, steps)
- View decomposed layers in gallery
- Export to PPTX for manual editing

**Sources:** [README.md:66-69]()

### Editing Interface

Launch the editing web UI to modify individual RGBA layers:

```bash
python src/tool/edit_rgba_image.py
```

**Features:**
- Upload RGBA layer (e.g., decomposed layer)
- Enter text prompt for editing
- Uses `QwenImageEditPlusPipeline` for generation
- Applies RMBG-2.0 for background removal
- Download edited RGBA layer

**Sources:** [README.md:71-74]()

---

## Code Entity Reference

The following table maps example workflows to specific code entities:

| Workflow Component | Code Entity | Location |
|--------------------|-------------|----------|
| Pipeline initialization | `QwenImageLayeredPipeline.from_pretrained()` | diffusers library |
| Image loading | `Image.open()`, `.convert("RGBA")` | PIL |
| Decomposition execution | `pipeline(**inputs)` | QwenImageLayeredPipeline |
| Layer saving | `image.save(f"{i}.png")` | PIL.Image |
| Web interface (decomp) | Gradio application | [src/app.py]() |
| Web interface (edit) | Gradio application | [src/tool/edit_rgba_image.py]() |
| Editing pipeline | `QwenImageEditPlusPipeline` | diffusers library |
| Background removal | RMBG-2.0 model | [src/tool/edit_rgba_image.py]() |

**Sources:** [README.md:34-74]()

---

