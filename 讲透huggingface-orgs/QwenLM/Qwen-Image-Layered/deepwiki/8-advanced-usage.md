<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen-Image-Layered · page 8 Advanced Usage · fetched 2026-11-18 -->

# Advanced Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [src/app.py](src/app.py)

</details>



This document covers advanced features and workflows for power users of the Qwen-Image-Layered system. These capabilities extend beyond basic decomposition to include PowerPoint export for external editing, elementary layer manipulation operations, recursive decomposition strategies, and advanced parameter optimization techniques.

For basic decomposition usage, see [Quick Start Tutorial](#2.2). For core concepts underlying these advanced features, see [Core Concepts](#3). For detailed parameter reference, consult [Input Parameters Reference](#5.2).

---

## PowerPoint Export for External Editing

The system provides a PowerPoint export feature that converts decomposed RGBA layers into editable presentation slides. This enables manual layer manipulation using familiar office software tools.

### Export Workflow Architecture

```mermaid
flowchart LR
    Input["Decomposed Layers<br/>(List of PIL Images)"]
    Gallery["Gradio Gallery<br/>file paths"]
    ExportFunc["export_gallery()"]
    PPTXFunc["imagelist_to_pptx()"]
    
    subgraph "Conversion Process"
        LoadImg["Load First Image<br/>Get Dimensions"]
        CalcEMU["px_to_emu()<br/>Convert pixels to EMU"]
        CreatePres["Create Presentation<br/>pptx.Presentation()"]
        SetDims["Set Slide Dimensions<br/>width/height in EMU"]
        AddSlide["Add Single Slide<br/>blank layout [6]"]
        StackLayers["Add Pictures<br/>overlay at (0,0)"]
    end
    
    Output["PPTX File<br/>tempfile.NamedTemporaryFile"]
    
    Input --> Gallery
    Gallery --> ExportFunc
    ExportFunc --> PPTXFunc
    PPTXFunc --> LoadImg
    LoadImg --> CalcEMU
    CalcEMU --> CreatePres
    CreatePres --> SetDims
    SetDims --> AddSlide
    AddSlide --> StackLayers
    StackLayers --> Output
```

**Sources:** [src/app.py:18-45]()

### EMU Conversion and Slide Setup

PowerPoint uses **EMU (English Metric Units)** for measurements, where 1 inch = 914,400 EMU. The conversion assumes 96 DPI:

```
EMU = (pixels / 96 DPI) × 914,400
```

The `px_to_emu()` function [src/app.py:22-25]() performs this conversion. The presentation slide dimensions are set to match the image dimensions exactly, ensuring no scaling artifacts.

| Component | Implementation | Location |
|-----------|---------------|----------|
| Pixel to EMU conversion | `px_to_emu(px, dpi=96)` | [src/app.py:22-25]() |
| Presentation creation | `pptx.Presentation()` | [src/app.py:27]() |
| Slide dimension setup | `prs.slide_width`, `prs.slide_height` | [src/app.py:28-29]() |
| Blank slide layout | `prs.slide_layouts[6]` | [src/app.py:31]() |
| Layer stacking | `slide.shapes.add_picture()` | [src/app.py:34-35]() |

### Layer Stacking in PowerPoint

All layers are added to a **single slide** at position `(0, 0)` with identical dimensions [src/app.py:33-35](). This creates a stacked layer structure where:

1. Earlier layers appear **on top** in the PowerPoint z-order
2. Each layer is a separate shape object that can be selected individually
3. Transparency (alpha channel) is preserved in the RGBA PNG format
4. Layers can be reordered, moved, resized, or deleted independently in PowerPoint

### Using the Export Feature

```mermaid
sequenceDiagram
    participant User
    participant DecompUI as "Decomposition UI<br/>(src/app.py)"
    participant Pipeline as "QwenImageLayeredPipeline"
    participant Gallery as "gr.Gallery"
    participant ExportBtn as "Export Button"
    participant PPT as "PowerPoint File"
    
    User->>DecompUI: "Upload image + configure"
    DecompUI->>Pipeline: "Decompose image"
    Pipeline-->>Gallery: "Display N layers"
    User->>ExportBtn: "Click 'Export as PPTX'"
    ExportBtn->>Gallery: "Get layer file paths"
    Gallery-->>ExportBtn: "List of image paths"
    ExportBtn->>PPT: "imagelist_to_pptx()"
    PPT-->>User: "Download .pptx file"
    
    Note over User,PPT: "Open in PowerPoint/Keynote<br/>Edit layers manually<br/>Export back to images"
```

**Sources:** [src/app.py:175-182](), [README.md:66-69]()

The export button is connected via `export_btn.click()` [src/app.py:178-182](), which calls `export_gallery()` [src/app.py:41-45]() to extract file paths from the gallery and pass them to `imagelist_to_pptx()` [src/app.py:18-39]().

---

## Elementary Layer Operations

Once layers are decomposed, they support **high-fidelity elementary operations** that maintain consistency by operating on physically isolated components. These operations do not require AI generation and can be performed manually or programmatically.

### Supported Operations

| Operation | Description | Implementation Method |
|-----------|-------------|----------------------|
| **Resize** | Scale individual layers without distortion | PowerPoint shape resize or PIL `Image.resize()` |
| **Reposition** | Move layers freely within canvas | PowerPoint drag-and-drop or coordinate adjustment |
| **Recolor** | Change layer colors while preserving structure | PowerPoint color filters or PIL pixel manipulation |
| **Delete** | Remove unwanted layers cleanly | PowerPoint delete shape or exclude from composition |

**Sources:** [README.md:12-13](), [README.md:91-98]()

### Operation Workflow Patterns

```mermaid
flowchart TB
    Layers["Decomposed RGBA Layers<br/>(Physically Isolated)"]
    
    subgraph "Manual Operations (PowerPoint)"
        PP["Open PPTX File"]
        SelectLayer["Select Target Layer<br/>(Single Shape)"]
        
        Op1["Resize:<br/>Drag corners/edges"]
        Op2["Reposition:<br/>Drag to new location"]
        Op3["Recolor:<br/>Apply color filters"]
        Op4["Delete:<br/>Press Delete key"]
    end
    
    subgraph "Programmatic Operations (PIL)"
        LoadPNG["Load PNG Files"]
        
        OpA["Resize:<br/>img.resize(new_size)"]
        OpB["Reposition:<br/>Paste on larger canvas"]
        OpC["Recolor:<br/>Adjust RGB channels"]
        OpD["Delete:<br/>Exclude from list"]
    end
    
    Composite["Composite Layers<br/>for Final Output"]
    
    Layers --> PP
    Layers --> LoadPNG
    
    PP --> SelectLayer
    SelectLayer --> Op1
    SelectLayer --> Op2
    SelectLayer --> Op3
    SelectLayer --> Op4
    
    LoadPNG --> OpA
    LoadPNG --> OpB
    LoadPNG --> OpC
    LoadPNG --> OpD
    
    Op1 --> Composite
    Op2 --> Composite
    Op3 --> Composite
    Op4 --> Composite
    OpA --> Composite
    OpB --> Composite
    OpC --> Composite
    OpD --> Composite
```

**Sources:** [README.md:82-98]()

### Consistency Guarantees

Elementary operations maintain consistency because:

1. **Physical Isolation**: Each layer is a separate file/object with its own alpha channel
2. **No Inter-layer Dependencies**: Operating on one layer cannot affect others
3. **Preserved Transparency**: RGBA format maintains alpha channel during transformations
4. **Deterministic Results**: No AI generation involved; operations are pixel-perfect

### Example: Object Resizing

The README demonstrates resizing an object without distortion [README.md:94-95](). The workflow:

1. Decompose image into layers using `QwenImageLayeredPipeline`
2. Identify the layer containing the target object
3. In PowerPoint: select the layer shape and drag corner handles
4. The object scales proportionally while other layers remain unchanged
5. Export slide as images or use in presentation

**Sources:** [README.md:94-95]()

### Example: Object Deletion

Clean object removal [README.md:91-92]() is achieved by:

1. Identifying the layer containing the unwanted object
2. Simply deleting that layer (PowerPoint) or excluding it from composition (programmatic)
3. The background and other objects remain perfectly intact
4. No inpainting or generative filling required

**Sources:** [README.md:91-92]()

---

## Recursive and Variable-Layer Decomposition

The system supports **variable-layer decomposition** (flexible layer counts) and **recursive decomposition** (decomposing layers into sub-layers) for infinite granularity.

### Variable-Layer Decomposition

```mermaid
graph TB
    Input["Input Image"]
    Pipeline["QwenImageLayeredPipeline"]
    
    Config2["layers=2"]
    Config3["layers=3"]
    Config8["layers=8"]
    Config10["layers=10"]
    
    Output2["2 Layers<br/>(Coarse separation)"]
    Output3["3 Layers<br/>(Basic decomposition)"]
    Output8["8 Layers<br/>(Fine-grained)"]
    Output10["10 Layers<br/>(Maximum detail)"]
    
    Input --> Pipeline
    Pipeline --> Config2
    Pipeline --> Config3
    Pipeline --> Config8
    Pipeline --> Config10
    
    Config2 --> Output2
    Config3 --> Output3
    Config8 --> Output8
    Config10 --> Output10
    
    Note1["Same input image<br/>Different layer counts<br/>Model adapts decomposition"]
```

**Sources:** [README.md:101-103](), [src/app.py:160-166]()

The `layers` parameter [src/app.py:160-166]() accepts values from 2 to 10, allowing users to control decomposition granularity:

- **2-3 layers**: Coarse separation (e.g., foreground/background)
- **4-6 layers**: Standard decomposition (default: 4)
- **7-10 layers**: Fine-grained separation for complex images

### Recursive Decomposition Architecture

```mermaid
flowchart TB
    Original["Original Image"]
    
    FirstDecomp["First Decomposition<br/>QwenImageLayeredPipeline<br/>layers=4"]
    
    Layer1["Layer 1"]
    Layer2["Layer 2"]
    Layer3["Layer 3"]
    Layer4["Layer 4"]
    
    SelectLayer["Select Layer 2<br/>for Further Decomposition"]
    
    SecondDecomp["Second Decomposition<br/>QwenImageLayeredPipeline<br/>layers=3"]
    
    SubLayer1["Sub-layer 2.1"]
    SubLayer2["Sub-layer 2.2"]
    SubLayer3["Sub-layer 2.3"]
    
    FinalComposite["Final Composition:<br/>Layer 1 + (2.1, 2.2, 2.3) + Layer 3 + Layer 4"]
    
    Original --> FirstDecomp
    FirstDecomp --> Layer1
    FirstDecomp --> Layer2
    FirstDecomp --> Layer3
    FirstDecomp --> Layer4
    
    Layer2 --> SelectLayer
    SelectLayer --> SecondDecomp
    
    SecondDecomp --> SubLayer1
    SecondDecomp --> SubLayer2
    SecondDecomp --> SubLayer3
    
    Layer1 --> FinalComposite
    SubLayer1 --> FinalComposite
    SubLayer2 --> FinalComposite
    SubLayer3 --> FinalComposite
    Layer3 --> FinalComposite
    Layer4 --> FinalComposite
```

**Sources:** [README.md:105-107]()

### Recursive Decomposition Implementation

```python
# Pseudocode for recursive decomposition workflow
from diffusers import QwenImageLayeredPipeline

pipeline = QwenImageLayeredPipeline.from_pretrained("Qwen/Qwen-Image-Layered")

# Step 1: Initial decomposition
first_pass_layers = pipeline(image=original_image, layers=4).images[0]

# Step 2: Select a layer for further decomposition
complex_layer = first_pass_layers[1]  # Select layer 2

# Step 3: Recursive decomposition
sub_layers = pipeline(image=complex_layer, layers=3).images[0]

# Step 4: Combine layers (replacing layer 2 with its sub-layers)
final_layers = [first_pass_layers[0]] + list(sub_layers) + first_pass_layers[2:]
```

**Sources:** [README.md:105-107](), [src/app.py:47-91]()

### Use Cases for Recursive Decomposition

| Scenario | Strategy | Layer Configuration |
|----------|----------|-------------------|
| Complex foreground object | Decompose foreground layer into sub-components | Initial: 3 layers, Recursive: 4 sub-layers |
| Detailed background | Decompose background layer into elements | Initial: 2 layers, Recursive: 5 sub-layers |
| Multiple object types | Decompose mixed layers by object type | Initial: 4 layers, Recursive: 2-3 sub-layers each |
| Fine-grained control | Iteratively decompose until desired granularity | Progressive: layers=10, then layers=5 on each |

**Sources:** [README.md:105-107]()

---

## Advanced Parameter Configuration

Optimizing decomposition quality requires understanding the interaction between parameters.

### Parameter Interaction Matrix

```mermaid
graph LR
    subgraph "Input Parameters"
        Layers["layers<br/>(2-10)"]
        Resolution["resolution<br/>(640 or 1024)"]
        Steps["num_inference_steps<br/>(1-50)"]
        CFGScale["true_cfg_scale<br/>(1.0-10.0)"]
        CFGNorm["cfg_normalize<br/>(True/False)"]
        Prompt["prompt<br/>(Optional)"]
    end
    
    subgraph "Quality Factors"
        Separation["Layer Separation<br/>Quality"]
        Detail["Detail Preservation"]
        Speed["Processing Speed"]
        Coherence["Semantic Coherence"]
    end
    
    Layers -->|"Higher = more detail"| Separation
    Resolution -->|"640 recommended"| Detail
    Steps -->|"50 = best quality"| Detail
    CFGScale -->|"4.0 default"| Coherence
    CFGNorm -->|"True recommended"| Coherence
    Prompt -->|"Optional guidance"| Coherence
    
    Steps -->|"Lower = faster"| Speed
    Layers -->|"Higher = slower"| Speed
```

**Sources:** [src/app.py:47-91](), [README.md:44-55]()

### Resolution Settings

The `resolution` parameter [src/app.py:82]() supports two bucket sizes:

- **640** (recommended): Balance between quality and compatibility
- **1024**: Higher resolution but may require more memory

The resolution determines the internal processing size, not the output size. Output dimensions match input dimensions.

### CFG Normalization Impact

The `cfg_normalize` parameter [src/app.py:83]() affects classifier-free guidance:

- **True** (recommended): Normalizes CFG for more stable decomposition
- **False**: Raw CFG scaling, may produce more variation

When enabled [src/app.py:169](), normalization helps maintain consistent layer separation across different `true_cfg_scale` values.

### Prompt Strategy

The `prompt` parameter [src/app.py:130-135]() is **optional** and supports guidance:

- **Empty/None**: Automatic captioning based on `use_en_prompt` flag
- **Descriptive text**: Guides decomposition to emphasize specific aspects
- **Language control**: `use_en_prompt` [src/app.py:170]() selects English (True) or Chinese (False) for automatic captions

**Sources:** [src/app.py:73-85](), [README.md:44-55]()

### Parameter Optimization Guidelines

| Goal | Recommended Settings | Rationale |
|------|---------------------|-----------|
| Fast preview | `layers=3`, `steps=20`, `resolution=640` | Minimal computation while maintaining structure |
| High quality | `layers=4-6`, `steps=50`, `cfg_normalize=True` | Balanced separation with stable guidance |
| Maximum detail | `layers=8-10`, `steps=50`, `resolution=640` | Fine-grained decomposition at recommended resolution |
| Specific decomposition | Provide descriptive `prompt` | Guides model to emphasize desired separation strategy |

**Sources:** [src/app.py:47-91](), [README.md:44-55]()

---

## Integration Workflows

### End-to-End Advanced Workflow

```mermaid
sequenceDiagram
    participant User
    participant API as "Python API"
    participant Pipeline as "QwenImageLayeredPipeline"
    participant Files as "Layer Files"
    participant PowerPoint as "PowerPoint"
    participant EditUI as "Edit UI"
    
    User->>API: "Load image"
    API->>Pipeline: "Decompose: layers=8, steps=50"
    Pipeline-->>API: "8 RGBA layers"
    API->>Files: "Save as PNG files"
    
    User->>Files: "Identify complex layer"
    Files->>Pipeline: "Recursive decomposition: layers=4"
    Pipeline-->>Files: "4 sub-layers"
    
    User->>Files: "Export all layers"
    Files->>PowerPoint: "imagelist_to_pptx()"
    PowerPoint-->>User: "Download PPTX"
    
    User->>PowerPoint: "Manual operations:<br/>resize, recolor, reposition"
    PowerPoint->>Files: "Export edited layers"
    
    opt "AI-guided editing"
        User->>EditUI: "Upload layer + prompt"
        EditUI-->>User: "Edited layer with transparency"
    end
    
    User->>Files: "Composite final layers"
    Files-->>User: "Final edited image"
```

**Sources:** [README.md:76-107](), [src/app.py:1-213]()

---

This document has covered the advanced capabilities of the Qwen-Image-Layered system. For detailed subsystem documentation, see:
- [PowerPoint Export Workflow](#8.1) - Deep dive into PPTX conversion
- [Elementary Layer Operations](#8.2) - Examples of manual editing operations  
- [Recursive Decomposition Techniques](#8.3) - Best practices for multi-level decomposition

---

