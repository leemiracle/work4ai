<!-- source: DeepWiki mcp.deepwiki.com · repo WeChatCV/Wan-Alpha · page 5 ComfyUI Integration · fetched 2026-11-12 -->

# ComfyUI Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- comfyui/RGBA_save_tools.py
- comfyui/wan_alpha_t2v_14B.json
- readme.md

</details>



This document covers the integration of Wan-Alpha with ComfyUI's visual workflow system. ComfyUI provides a node-based interface for constructing text-to-video generation pipelines without writing code. This page details the required model organization, the provided workflow, the custom RGBA save node, and how to modify workflows for different use cases.

For information about CLI-based generation, see [CLI Usage Guide](#4). For details on the underlying model architecture that both interfaces use, see [Model Architecture](#7).

---

## Model File Organization

ComfyUI requires models to be organized into a specific directory structure under `ComfyUI/models/`. The Wan-Alpha models must be reorganized from their original checkpoint format into ComfyUI's convention.

### Directory Structure

The following table shows the required organization:

| Model Type | Directory | File |
|------------|-----------|------|
| Base DiT Model | `diffusion_models/` | `wan2.1_t2v_14B_fp16.safetensors` |
| Text Encoder | `text_encoders/` | `umt5_xxl_fp8_e4m3fn_scaled.safetensors` |
| LightX2V LoRA | `loras/` | `lightx2v_T2V_14B_cfg_step_distill_v2_lora_rank64_bf16.safetensors` |
| RGBA Dora LoRA | `loras/` | `epoch-13-1500_changed.safetensors` |
| RGB VAE Decoder | `vae/` | `wan_alpha_2.1_vae_rgb_channel.safetensors.safetensors` |
| Alpha VAE Decoder | `vae/` | `wan_alpha_2.1_vae_alpha_channel.safetensors.safetensors` |

### File Structure Diagram

```mermaid
graph TB
    ROOT["ComfyUI/models/"]
    
    DIFF_DIR["diffusion_models/"]
    TEXT_DIR["text_encoders/"]
    LORA_DIR["loras/"]
    VAE_DIR["vae/"]
    CUSTOM_DIR["custom_nodes/"]
    
    BASE["wan2.1_t2v_14B_fp16.safetensors<br/>14B parameter base model<br/>fp16 precision"]
    T5["umt5_xxl_fp8_e4m3fn_scaled.safetensors<br/>UMT5-XXL text encoder<br/>fp8 quantized"]
    LIGHTX2V["lightx2v_T2V_14B_cfg_step_distill_v2_lora_rank64_bf16.safetensors<br/>4-step distillation LoRA<br/>rank64, bf16"]
    DORA["epoch-13-1500_changed.safetensors<br/>RGBA DoRA adapter<br/>epoch 13, step 1500"]
    RGB_VAE["wan_alpha_2.1_vae_rgb_channel.safetensors.safetensors<br/>3-channel RGB decoder"]
    ALPHA_VAE["wan_alpha_2.1_vae_alpha_channel.safetensors.safetensors<br/>1-channel alpha decoder"]
    CUSTOM["RGBA_save_tools.py<br/>Custom RGBA preview/save node"]
    
    ROOT --> DIFF_DIR
    ROOT --> TEXT_DIR
    ROOT --> LORA_DIR
    ROOT --> VAE_DIR
    ROOT --> CUSTOM_DIR
    
    DIFF_DIR --> BASE
    TEXT_DIR --> T5
    LORA_DIR --> LIGHTX2V
    LORA_DIR --> DORA
    VAE_DIR --> RGB_VAE
    VAE_DIR --> ALPHA_VAE
    CUSTOM_DIR --> CUSTOM
```

**Sources:** [readme.md:111-125](), [readme.md:104-109]()

---

## Workflow Architecture

The ComfyUI workflow is defined in JSON format and loaded through the ComfyUI interface. The workflow graph specifies nodes, their connections, and parameter values.

### Node Graph Overview

```mermaid
graph TB
    subgraph "Model Loading"
        N37["UNETLoader<br/>node_id: 37<br/>Load wan2.1_t2v_14B_fp16"]
        N38["CLIPLoader<br/>node_id: 38<br/>Load umt5_xxl_fp8"]
        N39["VAELoader<br/>node_id: 39<br/>Load RGB VAE"]
        N51["VAELoader<br/>node_id: 51<br/>Load Alpha VAE"]
    end
    
    subgraph "LoRA Application"
        N59["LoraLoaderModelOnly<br/>node_id: 59<br/>Apply LightX2V<br/>strength: 1.0"]
        N65["LoraLoaderModelOnly<br/>node_id: 65<br/>Apply RGBA Dora<br/>strength: 1.0"]
    end
    
    subgraph "Text Encoding"
        N6["CLIPTextEncode<br/>node_id: 6<br/>Positive prompt"]
        N7["CLIPTextEncode<br/>node_id: 7<br/>Negative prompt"]
    end
    
    subgraph "Sampling Configuration"
        N40["EmptyHunyuanLatentVideo<br/>node_id: 40<br/>832x480x33 frames"]
        N48["ModelSamplingSD3<br/>node_id: 48<br/>shift: 5.0"]
        N3["KSampler<br/>node_id: 3<br/>steps: 4, cfg: 1.0<br/>sampler: uni_pc"]
    end
    
    subgraph "VAE Decoding"
        N8["VAEDecode<br/>node_id: 8<br/>RGB decoder"]
        N52["VAEDecode<br/>node_id: 52<br/>Alpha decoder"]
    end
    
    subgraph "Output"
        N73["SavePNGZIP_and_Preview_RGBA_AnimatedWEBP<br/>node_id: 73<br/>fps: 16, lossless: true"]
    end
    
    N37 --> N59
    N59 --> N65
    N65 --> N48
    N48 --> N3
    
    N38 --> N6
    N38 --> N7
    N6 --> N3
    N7 --> N3
    
    N40 --> N3
    
    N3 --> N8
    N3 --> N52
    
    N39 --> N8
    N51 --> N52
    
    N8 --> N73
    N52 --> N73
```

**Sources:** [comfyui/wan_alpha_t2v_14B.json:6-689]()

### Key Node Parameters

| Node ID | Node Type | Key Parameters |
|---------|-----------|----------------|
| 37 | `UNETLoader` | `model_name`: `"wan2.1_t2v_14B_fp16.safetensors"` |
| 38 | `CLIPLoader` | `clip_name`: `"umt5_xxl_fp8_e4m3fn_scaled.safetensors"`, `type`: `"wan"` |
| 59 | `LoraLoaderModelOnly` | `lora_name`: `"lightx2v_T2V_14B_cfg_step_distill_v2_lora_rank64_bf16.safetensors"`, `strength_model`: `1.0` |
| 65 | `LoraLoaderModelOnly` | `lora_name`: `"epoch-13-1500_changed.safetensors"`, `strength_model`: `1.0` |
| 40 | `EmptyHunyuanLatentVideo` | `width`: `832`, `height`: `480`, `length`: `33`, `batch_size`: `1` |
| 48 | `ModelSamplingSD3` | `shift`: `5.0` |
| 3 | `KSampler` | `steps`: `4`, `cfg`: `1.0`, `sampler_name`: `"uni_pc"`, `scheduler`: `"simple"`, `denoise`: `1.0` |

**Sources:** [comfyui/wan_alpha_t2v_14B.json:283-313](), [comfyui/wan_alpha_t2v_14B.json:80-136](), [comfyui/wan_alpha_t2v_14B.json:355-389]()

### Workflow Execution Flow

```mermaid
sequenceDiagram
    participant User
    participant ComfyUI
    participant UNETLoader
    participant LoraLoaders
    participant CLIPLoader
    participant KSampler
    participant VAEDecoders
    participant CustomNode
    
    User->>ComfyUI: Load wan_alpha_t2v_14B.json
    ComfyUI->>UNETLoader: Load base DiT model (node 37)
    UNETLoader-->>ComfyUI: MODEL tensor
    
    ComfyUI->>LoraLoaders: Apply LightX2V LoRA (node 59)
    LoraLoaders->>LoraLoaders: Apply RGBA Dora LoRA (node 65)
    LoraLoaders-->>ComfyUI: Modified MODEL
    
    ComfyUI->>CLIPLoader: Load T5 encoder (node 38)
    CLIPLoader-->>ComfyUI: CLIP encoder
    
    User->>ComfyUI: Input prompt text
    ComfyUI->>CLIPLoader: Encode positive prompt (node 6)
    ComfyUI->>CLIPLoader: Encode negative prompt (node 7)
    CLIPLoader-->>ComfyUI: CONDITIONING tensors
    
    ComfyUI->>KSampler: Initialize latent (node 40)
    ComfyUI->>KSampler: Sample 4 steps (node 3)
    KSampler-->>ComfyUI: LATENT output
    
    par Dual VAE Decoding
        ComfyUI->>VAEDecoders: Decode RGB (node 8)
        ComfyUI->>VAEDecoders: Decode Alpha (node 52)
    end
    VAEDecoders-->>ComfyUI: IMAGE tensors (RGB + Alpha)
    
    ComfyUI->>CustomNode: SavePNGZIP_and_Preview (node 73)
    CustomNode-->>User: WebP preview + PNG ZIP
```

**Sources:** [comfyui/wan_alpha_t2v_14B.json:555-675]()

---

## Custom RGBA Save Node

The `SavePNGZIP_and_Preview_RGBA_AnimatedWEBP` node is implemented in `RGBA_save_tools.py` and provides specialized output handling for RGBA videos.

### Node Class Definition

```python
class SavePNGZIP_and_Preview_RGBA_AnimatedWEBP
```

Located at [comfyui/RGBA_save_tools.py:11-116]()

### Input/Output Specification

| Port | Type | Description |
|------|------|-------------|
| **Inputs** | | |
| `images_rgb` | `IMAGE` | RGB video frames from RGB VAE decoder |
| `images_alpha` | `IMAGE` | Alpha channel frames from Alpha VAE decoder (converted to grayscale) |
| `filename_prefix` | `STRING` | Output filename prefix (default: `"ComfyUI"`) |
| `fps` | `FLOAT` | Frame rate for WebP animation (default: `16.0`) |
| `lossless` | `BOOLEAN` | Lossless WebP compression (default: `True`) |
| `quality` | `INT` | WebP quality 0-100 (default: `80`) |
| `method` | `ENUM` | Compression method: `"default"`, `"fastest"`, `"slowest"` |
| **Outputs** | | |
| (none) | | Node saves files directly to disk |

**Sources:** [comfyui/RGBA_save_tools.py:18-31]()

### Processing Pipeline

```mermaid
graph TB
    INPUT_RGB["RGB frames<br/>IMAGE tensor<br/>shape: [N, H, W, 3]"]
    INPUT_ALPHA["Alpha frames<br/>IMAGE tensor<br/>shape: [N, H, W, 3]"]
    
    CONVERT_RGB["image_to_np()<br/>Convert to [0, 255] uint8<br/>lines 59-61"]
    CONVERT_ALPHA["image_to_single_color_np()<br/>Average RGB to grayscale<br/>Normalize to [0, 1]<br/>lines 63-66"]
    
    CHECKER["create_checkerboard()<br/>Generate background pattern<br/>140/113 gray alternating<br/>lines 46-53"]
    
    COMPOSE_RGBA["Concatenate RGBA<br/>np.concatenate([RGB, A*255])<br/>line 71"]
    COMPOSE_PREVIEW["Alpha composite<br/>RGB*A + checker*(1-A)<br/>line 74"]
    
    SAVE_WEBP["Save animated WebP<br/>PIL.Image.save()<br/>with exif metadata<br/>lines 78-100"]
    SAVE_ZIP["Create ZIP archive<br/>cv2.imencode PNG frames<br/>zipfile.ZipFile<br/>lines 102-113"]
    
    OUTPUT_WEBP["filename_00000_.webp<br/>Preview with checkerboard"]
    OUTPUT_ZIP["filename_00000.zip<br/>Lossless PNG frames"]
    
    INPUT_RGB --> CONVERT_RGB
    INPUT_ALPHA --> CONVERT_ALPHA
    
    CONVERT_RGB --> COMPOSE_RGBA
    CONVERT_ALPHA --> COMPOSE_RGBA
    COMPOSE_RGBA --> SAVE_ZIP
    
    CONVERT_RGB --> COMPOSE_PREVIEW
    CONVERT_ALPHA --> COMPOSE_PREVIEW
    CHECKER --> COMPOSE_PREVIEW
    COMPOSE_PREVIEW --> SAVE_WEBP
    
    SAVE_WEBP --> OUTPUT_WEBP
    SAVE_ZIP --> OUTPUT_ZIP
```

**Sources:** [comfyui/RGBA_save_tools.py:40-116]()

### Implementation Details

#### Alpha Channel Conversion

The node converts the alpha input (which arrives as a 3-channel IMAGE) to grayscale by averaging:

```python
def image_to_single_color_np(image):
    i = 1. * image.cpu().numpy()
    i = (i[:,:,0:1] + i[:,:,1:2] + i[:,:,2:3]) / 3.
    return np.clip(i, 0, 1)
```

Located at [comfyui/RGBA_save_tools.py:63-66]()

#### Checkerboard Background

A checkerboard pattern is generated for visualization using PIL ImageDraw:

```python
def create_checkerboard(size=30, pattern_size=(830, 480), 
                       color1=(140, 140, 140), color2=(113, 113, 113)):
    img = Image.new('RGB', (pattern_size[0], pattern_size[1]), color1)
    draw = ImageDraw.Draw(img)
    for i in range(0, pattern_size[0], size):
        for j in range(0, pattern_size[1], size):
            if (i + j) // size % 2 == 0:
                draw.rectangle([i, j, i+size, j+size], fill=color2)
    return img
```

Located at [comfyui/RGBA_save_tools.py:46-53]()

#### Output Files

The node generates two output files:

1. **Animated WebP**: Preview file with checkerboard background showing transparency effects. Uses PIL's WebP encoder with configurable quality and compression method. Located at [comfyui/RGBA_save_tools.py:93-94]()

2. **ZIP Archive**: Contains individual PNG frames with full RGBA channels encoded using OpenCV's PNG encoder. Frame naming follows `img_{idx:03d}.png` pattern. Located at [comfyui/RGBA_save_tools.py:105-113]()

**Sources:** [comfyui/RGBA_save_tools.py:40-116]()

### Node Registration

The custom node is registered with ComfyUI through the module-level mapping:

```python
NODE_CLASS_MAPPINGS = {
    "SavePNGZIP_and_Preview_RGBA_AnimatedWEBP": SavePNGZIP_and_Preview_RGBA_AnimatedWEBP,
}
```

Located at [comfyui/RGBA_save_tools.py:119-121]()

**Sources:** [comfyui/RGBA_save_tools.py:119-121]()

---

## Workflow JSON Structure

The workflow file `wan_alpha_t2v_14B.json` defines the node graph as a JSON object with the following structure:

### Top-Level Structure

```json
{
  "id": "c265fdcc-11cd-4a1d-9a0d-bc37c45667d6",
  "revision": 0,
  "last_node_id": 73,
  "last_link_id": 157,
  "nodes": [...],
  "links": [...],
  "groups": [],
  "config": {},
  "extra": {...}
}
```

Located at [comfyui/wan_alpha_t2v_14B.json:1-690]()

### Node Definition Format

Each node in the `nodes` array follows this structure:

```json
{
  "id": <integer>,
  "type": "<NodeClassName>",
  "pos": [x, y],
  "size": [width, height],
  "inputs": [{
    "name": "<input_name>",
    "type": "<data_type>",
    "link": <link_id>
  }],
  "outputs": [{
    "name": "<output_name>",
    "type": "<data_type>",
    "links": [<link_ids>]
  }],
  "properties": {...},
  "widgets_values": [...]
}
```

**Sources:** [comfyui/wan_alpha_t2v_14B.json:6-553]()

### Link Definition Format

Links connect node outputs to inputs:

```json
[
  <link_id>,
  <source_node_id>,
  <source_output_index>,
  <target_node_id>,
  <target_input_index>,
  "<data_type>"
]
```

**Sources:** [comfyui/wan_alpha_t2v_14B.json:555-675]()

---

## Modifying Workflows

To create custom workflows, you can modify the JSON file or use ComfyUI's visual editor.

### Common Modifications

| Modification | Node(s) to Edit | Parameter(s) |
|--------------|-----------------|--------------|
| Change resolution | Node 40 (`EmptyHunyuanLatentVideo`) | `width`, `height` |
| Change frame count | Node 40 (`EmptyHunyuanLatentVideo`) | `length` |
| Change sampling steps | Node 3 (`KSampler`) | `steps` |
| Change CFG guidance | Node 3 (`KSampler`) | `cfg` (currently 1.0) |
| Change sampler algorithm | Node 3 (`KSampler`) | `sampler_name` (`"uni_pc"` or `"dpm_pp"`) |
| Adjust LoRA strength | Node 59 or 65 (`LoraLoaderModelOnly`) | `strength_model` |
| Change output FPS | Node 73 (`SavePNGZIP_and_Preview_RGBA_AnimatedWEBP`) | `fps` |

### Supported Resolutions

The `EmptyHunyuanLatentVideo` node accepts various resolutions. Common configurations:

| Resolution | Width | Height | Aspect Ratio |
|------------|-------|--------|--------------|
| Default | 832 | 480 | 16:9 (landscape) |
| 720p | 1280 | 720 | 16:9 |
| Portrait | 480 | 832 | 9:16 |
| Square | 640 | 640 | 1:1 |

**Note:** Higher resolutions require more VRAM. Frame count (`length`) also impacts memory usage linearly.

**Sources:** [comfyui/wan_alpha_t2v_14B.json:71-75]()

### Adding Nodes

To extend the workflow:

1. **Image-to-Video**: Replace `EmptyHunyuanLatentVideo` with a CLIP Vision encoder node and image input node
2. **Multiple Generations**: Add multiple `KSampler` nodes with different seeds
3. **Post-processing**: Add video upscaling, frame interpolation, or color correction nodes after VAE decoding
4. **Batching**: Increase `batch_size` in `EmptyHunyuanLatentVideo` to generate multiple videos

**Sources:** [readme.md:99-134](), [comfyui/wan_alpha_t2v_14B.json:1-690]()

---

