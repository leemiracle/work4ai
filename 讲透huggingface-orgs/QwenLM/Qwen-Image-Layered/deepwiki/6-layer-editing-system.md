<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen-Image-Layered · page 6 Layer Editing System · fetched 2026-11-18 -->

# Layer Editing System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [src/tool/edit_rgba_image.py](src/tool/edit_rgba_image.py)

</details>



## Purpose and Scope

The Layer Editing System provides AI-powered modification capabilities for individual RGBA layers produced by the decomposition system. This system enables text-guided edits while preserving layer transparency, allowing users to modify specific layers without affecting other content in the image.

This page provides an overview of the editing architecture and how its components work together. For detailed information about specific components, see:
- [QwenImageEditPlusPipeline](#6.1) - The text-guided image generation model
- [RMBG-2.0 Background Removal](#6.2) - The alpha mask generation model
- [Complete Editing Workflow](#6.3) - Step-by-step editing process

For information about creating the initial RGBA layers, see [Decomposition System](#5).

## System Architecture

The Layer Editing System uses a two-stage pipeline to modify RGBA layers while preserving transparency:

1. **Generation Stage**: `QwenImageEditPlusPipeline` generates an edited RGB image based on text prompts
2. **Background Removal Stage**: `RMBG-2.0` model generates an alpha mask to restore transparency

This separation ensures that edited content maintains the same RGBA format as the original decomposed layers, enabling seamless reintegration into the layered image structure.

```mermaid
graph TB
    subgraph "Input"
        InputLayer["RGBA Layer<br/>(PIL Image)"]
        Prompt["Edit Prompt<br/>(text instruction)"]
    end
    
    subgraph "Stage 1: Generation"
        BlendFunc["blend_with_green_bg()<br/>Composite on green"]
        EditPipe["QwenImageEditPlusPipeline<br/>Generate edited RGB"]
    end
    
    subgraph "Stage 2: Background Removal"
        RMBGTransform["rmbg_transforms<br/>Resize + Normalize"]
        RMBGModel["rmbg_model<br/>Generate alpha mask"]
        ApplyMask["putalpha()<br/>Combine RGB + mask"]
    end
    
    subgraph "Output"
        OutputLayer["Edited RGBA Layer<br/>(PIL Image)"]
    end
    
    InputLayer --> BlendFunc
    BlendFunc --> EditPipe
    Prompt --> EditPipe
    
    EditPipe --> RMBGTransform
    RMBGTransform --> RMBGModel
    RMBGModel --> ApplyMask
    EditPipe --> ApplyMask
    
    ApplyMask --> OutputLayer
```

**Sources:** [src/tool/edit_rgba_image.py:1-160](), [README.md:70-74]()

## Core Components

### QwenImageEditPlusPipeline

The `QwenImageEditPlusPipeline` is a diffusion-based image editing model from the `diffusers` library, loaded from the `Qwen/Qwen-Image-Edit-2509` HuggingFace repository. It accepts an RGB image and text prompt, generating a modified version based on the instructions.

**Key Characteristics:**
- Model source: `Qwen/Qwen-Image-Edit-2509`
- Dtype: `torch.bfloat16`
- Device: CUDA (if available) or CPU
- Output: RGB PIL Image (no transparency)

The pipeline is initialized at module load time and used in the `infer()` function.

**Sources:** [src/tool/edit_rgba_image.py:16](), [src/tool/edit_rgba_image.py:62-70]()

### RMBG-2.0 Model

The RMBG-2.0 (Remove Background 2.0) model is a background segmentation model from `briaai/RMBG-2.0` that generates alpha masks. It operates on 1024×1024 normalized images and outputs a single-channel mask indicating foreground regions.

**Key Characteristics:**
- Model source: `briaai/RMBG-2.0` 
- Preprocessing: Resize to 1024×1024, normalize with ImageNet statistics
- Output: Single-channel mask (0-1 range after sigmoid)

The model is initialized with `AutoModelForImageSegmentation` and set to evaluation mode.

**Sources:** [src/tool/edit_rgba_image.py:17](), [src/tool/edit_rgba_image.py:18-22](), [src/tool/edit_rgba_image.py:73-79]()

### Helper Functions

#### blend_with_green_bg()

This function composites an RGBA layer onto a green background (`RGB(30, 215, 96)`) to prepare it for the editing pipeline, which expects RGB input.

```python
def blend_with_green_bg(input_img):
    bg = Image.new("RGB", input_img.size, (30, 215, 96)).convert("RGBA")
    input_rgba = input_img.convert("RGBA")
    blended = Image.alpha_composite(bg, input_rgba).convert("RGB")
    return blended
```

**Rationale:** The green background provides contrast for the RMBG-2.0 model to accurately detect foreground content after editing.

**Sources:** [src/tool/edit_rgba_image.py:27-31](), [src/tool/edit_rgba_image.py:59]()

## Data Flow Architecture

The following diagram maps the complete data transformation pipeline through specific code entities:

```mermaid
flowchart LR
    subgraph "Input Processing"
        RGBA["RGBA PIL Image<br/>input_image parameter"]
        Text["Text Prompt<br/>prompt parameter"]
    end
    
    subgraph "infer() Function"
        direction TB
        Blend["blend_with_green_bg(image)<br/>Returns RGB Image"]
        
        subgraph "pipe() Call"
            Gen["QwenImageEditPlusPipeline<br/>true_cfg_scale<br/>num_inference_steps<br/>generator"]
            GenOut["edited_image<br/>(RGB PIL)"]
        end
        
        subgraph "RMBG Processing"
            Trans["rmbg_transforms(edited_image)<br/>Tensor: [1,3,1024,1024]"]
            Model["rmbg_model(input_images)<br/>Returns predictions"]
            Sigmoid["preds[-1].sigmoid().cpu()<br/>Mask tensor"]
            ToPIL["ToPILImage()(pred)<br/>mask PIL Image"]
            Resize["mask.resize(edited_image.size)"]
        end
        
        Alpha["edited_image.putalpha(mask)<br/>Apply transparency"]
    end
    
    subgraph "Output"
        Result["Edited RGBA Image<br/>result display"]
        Seed["seed value<br/>(for reproducibility)"]
    end
    
    RGBA --> Blend
    Text --> Gen
    Blend --> Gen
    Gen --> GenOut
    GenOut --> Trans
    Trans --> Model
    Model --> Sigmoid
    Sigmoid --> ToPIL
    ToPIL --> Resize
    Resize --> Alpha
    GenOut --> Alpha
    Alpha --> Result
```

**Sources:** [src/tool/edit_rgba_image.py:34-81]()

## Implementation: edit_rgba_image.py

The Layer Editing System is implemented as a Gradio web application in [src/tool/edit_rgba_image.py:1-160](). The file structure is organized as follows:

| Section | Lines | Purpose |
|---------|-------|---------|
| Model Loading | 11-22 | Initialize `pipe`, `rmbg_model`, and `rmbg_transforms` |
| Helper Functions | 24-31 | `blend_with_green_bg()` for background compositing |
| Inference Function | 34-81 | `infer()` orchestrates the complete editing workflow |
| Gradio UI | 86-159 | Web interface definition with input controls |

### Key Functions

#### infer()

The `infer()` function at [src/tool/edit_rgba_image.py:34-81]() is the main entry point for the editing pipeline. It accepts the following parameters:

| Parameter | Type | Default | Purpose |
|-----------|------|---------|---------|
| `image` | PIL Image | Required | Input RGBA layer |
| `prompt` | str | Required | Edit instruction |
| `seed` | int | 42 | Random seed for reproducibility |
| `randomize_seed` | bool | False | Whether to use random seed |
| `true_guidance_scale` | float | 1.0 | Guidance strength for generation |
| `num_inference_steps` | int | 50 | Number of diffusion steps |

The function returns a tuple: `(edited_image, seed)`.

**Sources:** [src/tool/edit_rgba_image.py:34-81]()

## Integration with Decomposition System

The Layer Editing System operates on outputs from the Decomposition System (see [Decomposition System](#5)). The typical workflow is:

```mermaid
sequenceDiagram
    participant User
    participant DecompUI as "src/app.py<br/>Decomposition UI"
    participant DecompPipe as "QwenImageLayeredPipeline"
    participant Files as "Saved PNG Files"
    participant EditUI as "src/tool/edit_rgba_image.py<br/>Editing UI"
    participant EditSys as "Layer Editing System"
    
    User->>DecompUI: "Upload image"
    DecompUI->>DecompPipe: "Decompose into layers"
    DecompPipe-->>DecompUI: "Return RGBA layers"
    DecompUI->>Files: "Save as .png files"
    DecompUI-->>User: "Display layer gallery"
    
    Note over User,Files: User identifies layer to edit
    
    User->>EditUI: "Upload specific RGBA layer"
    User->>EditUI: "Enter edit prompt"
    EditUI->>EditSys: "infer(image, prompt, ...)"
    EditSys-->>EditUI: "Return edited RGBA layer"
    EditUI-->>User: "Display result"
    
    opt Save Edited Layer
        User->>Files: "Save edited layer"
        Note over Files: Replace original layer<br/>or save as new variant
    end
```

**Key Integration Points:**

1. **Format Compatibility**: Both systems use RGBA PIL Images, ensuring seamless data exchange
2. **File-Based Workflow**: Decomposed layers are saved as PNG files, which can be uploaded to the editing interface
3. **Transparency Preservation**: The two-stage editing pipeline maintains transparency, ensuring edited layers remain compatible with the layered structure

**Sources:** [README.md:70-90](), [src/tool/edit_rgba_image.py:1-160]()

## Web Interface

The editing system is launched via:

```bash
python src/tool/edit_rgba_image.py
```

This starts a Gradio interface at [src/tool/edit_rgba_image.py:94-159]() with the following components:

### UI Components

| Component | Type | Purpose |
|-----------|------|---------|
| `input_image` | `gr.Image` | RGBA layer upload (type="pil", image_mode="RGBA") |
| `prompt` | `gr.Text` | Edit instruction input |
| `run_button` | `gr.Button` | Trigger editing process |
| `result` | `gr.Image` | Display edited RGBA layer |
| Advanced Settings | Accordion | Seed, guidance scale, inference steps controls |

### Default Parameter Values

The Gradio interface provides default values for inference parameters:

- `seed`: 0 (range: 0 to 2,147,483,647)
- `randomize_seed`: True
- `true_guidance_scale`: 4.0 (range: 1.0 to 10.0)
- `num_inference_steps`: 50 (range: 1 to 50)

**Sources:** [src/tool/edit_rgba_image.py:94-159]()

## Model Configuration

Both models are configured at module initialization time:

```mermaid
graph TB
    subgraph "Device Configuration"
        DeviceCheck["torch.cuda.is_available()"]
        Device["device = 'cuda' or 'cpu'"]
        Dtype["dtype = torch.bfloat16"]
    end
    
    subgraph "Pipeline Loading"
        PipeLoad["QwenImageEditPlusPipeline.from_pretrained()<br/>model: Qwen/Qwen-Image-Edit-2509"]
        PipeConfig["pipe.to(device, dtype)"]
    end
    
    subgraph "RMBG Loading"
        RMBGLoad["AutoModelForImageSegmentation.from_pretrained()<br/>model: briaai/RMBG-2.0"]
        RMBGConfig["rmbg_model.eval().to(device)"]
        RMBGTransforms["transforms.Compose([<br/>Resize(1024,1024),<br/>ToTensor(),<br/>Normalize(...)<br/>])"]
    end
    
    DeviceCheck --> Device
    Device --> PipeConfig
    Dtype --> PipeConfig
    PipeLoad --> PipeConfig
    
    Device --> RMBGConfig
    RMBGLoad --> RMBGConfig
    RMBGConfig --> RMBGTransforms
```

**Note:** The `torch.bfloat16` dtype is used for both models, requiring compatible hardware (modern NVIDIA GPUs or other accelerators with bfloat16 support).

**Sources:** [src/tool/edit_rgba_image.py:11-22]()

## Usage Example

A typical editing workflow in code:

```python
# Assume infer() function and models are loaded from edit_rgba_image.py

# Load a decomposed RGBA layer
layer = Image.open("layer_2.png").convert("RGBA")

# Define edit instruction
prompt = "change the shirt color to blue"

# Generate edited version
edited_layer, seed = infer(
    image=layer,
    prompt=prompt,
    seed=42,
    randomize_seed=False,
    true_guidance_scale=4.0,
    num_inference_steps=50
)

# Save result
edited_layer.save("layer_2_edited.png")
```

The function handles the complete pipeline: background blending, generation, background removal, and alpha mask application.

**Sources:** [src/tool/edit_rgba_image.py:34-81]()

## Technical Requirements

The Layer Editing System requires the following dependencies:

- **PyTorch** with CUDA support (for GPU acceleration)
- **transformers** library (for `AutoModelForImageSegmentation`)
- **diffusers** library (for `QwenImageEditPlusPipeline`)
- **torchvision** (for image transforms)
- **Gradio** (for web interface)
- **PIL/Pillow** (for image handling)
- **numpy** (for array operations)

Model weights are automatically downloaded from HuggingFace on first run:
- `Qwen/Qwen-Image-Edit-2509` (~several GB)
- `briaai/RMBG-2.0` (~hundreds of MB)

**Sources:** [src/tool/edit_rgba_image.py:1-22](), [README.md:23-31]()

---

