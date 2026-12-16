<!-- source: DeepWiki mcp.deepwiki.com · repo PKU-YuanGroup/ConsisID · page 5 Inference · fetched 2026-11-12 -->

# Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- app.py
- infer.py

</details>



This document explains how to use the ConsisID system to generate identity-preserving videos from text prompts and reference images. The inference process leverages the trained ConsisIDTransformer3DModel to create videos that maintain consistent identity representation across frames. For information about training the model, see [Training System](#4).

## Overview of the Inference Process

ConsisID provides two interfaces for inference: a web-based Gradio interface and a command-line interface. Both interfaces use the same underlying pipeline but offer different ways to interact with the system.

```mermaid
flowchart TD
    subgraph "Input"
        A["Reference Image (with Face)"]
        B["Text Prompt"]
        C["Optional Parameters"]
    end
    
    subgraph "Inference Process"
        D["Face Processing"]
        E["Text Encoding"]
        F["Diffusion Process"]
        G["Post-processing"]
    end
    
    subgraph "Output"
        H["Identity-Preserving Video"]
    end
    
    A --> D
    B --> E
    C --> F
    D --> F
    E --> F
    F --> G
    G --> H
```

Sources: [infer.py:20-146](), [app.py:68-125]()

## Inference Interfaces

### Command Line Interface

The command-line interface is implemented in `infer.py` and provides a flexible way to generate videos with various parameters.

```mermaid
flowchart TD
    A["infer.py"] --> B["ArgumentParser"]
    B --> C["generate_video()"]
    
    C --> D["prepare_face_models()"]
    C --> E["ConsisIDPipeline.from_pretrained()"]
    C --> F["process_face_embeddings_infer()"]
    C --> G["pipe(prompt, image, etc.)"]
    
    subgraph "Optional Post-processing"
        H["Upscaling (RealESRGAN)"]
        I["Frame Interpolation (RIFE)"]
    end
    
    G --> J["export_to_video()"]
    G -->|"if is_upscale"| H
    G -->|"if is_frame_interpolation"| I
    H --> J
    I --> J
```

Sources: [infer.py:20-146](), [infer.py:149-207]()

### Web Interface (Gradio)

The web interface is implemented using Gradio in `app.py` and provides an interactive UI for generating videos.

```mermaid
flowchart TD
    A["app.py"] --> B["gr.Blocks()"]
    B --> C["Image Input"]
    B --> D["Text Prompt Input"]
    B --> E["Parameter Controls"]
    B --> F["Generate Button"]
    
    F -->|"click event"| G["generate() function"]
    
    G --> H["process_face_embeddings_infer()"]
    G --> I["pipe(prompt, image, etc.)"]
    G --> J["save_video()"]
    
    subgraph "Optional Post-processing"
        K["upscale_batch_and_concatenate()"]
        L["rife_inference_with_latents()"]
    end
    
    I -->|"if scale_status"| K
    I -->|"if rife_status"| L
    K --> J
    L --> J
    
    J --> M["Video Display"]
    J --> N["Download Options"]
```

Sources: [app.py:68-125](), [app.py:159-323]()

## Core Inference Process

The main inference process consists of several key steps that transform a reference image and text prompt into an identity-preserving video.

### Step 1: Face Processing

The first step extracts identity information from the reference image, which is crucial for maintaining consistent identity in the generated video.

```mermaid
flowchart LR
    A["Reference Image"] --> B["prepare_face_models()"]
    
    B --> C["face_helper_1"]
    B --> D["face_helper_2"]
    B --> E["face_clip_model"]
    B --> F["face_main_model"]
    
    C & D & E & F --> G["process_face_embeddings_infer()"]
    
    G --> H["id_cond"]
    G --> I["id_vit_hidden"]
    G --> J["image"]
    G --> K["face_kps"]
```

Sources: [infer.py:68](), [app.py:40](), [infer.py:92-95](), [app.py:82-85]()

### Step 2: Pipeline Configuration

The ConsisIDPipeline is loaded and configured before generation.

```mermaid
flowchart TD
    A["ConsisIDPipeline.from_pretrained()"] --> B["Load Model Weights"]
    
    subgraph "Optional LoRA Loading"
        C["load_lora_weights()"]
        D["fuse_lora()"]
    end
    
    B -->|"if lora_path"| C
    C --> D
    B --> E["Move to Device"]
    
    subgraph "Optional Memory Optimization"
        F["enable_model_cpu_offload()"]
        G["enable_sequential_cpu_offload()"]
    end
    
    E -->|"if memory constrained"| F
    E -->|"if memory constrained"| G
```

Sources: [infer.py:72-88](), [app.py:44-58]()

### Step 3: Video Generation

The core video generation process uses a diffusion-based approach with the identity embedding as conditioning.

```mermaid
sequenceDiagram
    participant Input as "Inputs"
    participant Pipe as "ConsisIDPipeline"
    participant Model as "ConsisIDTransformer3DModel"
    participant Output as "Output"
    
    Input->>Pipe: prompt, image, id_cond, id_vit_hidden, kps_cond
    Pipe->>Pipe: Text Encoding
    loop Diffusion Steps
        Pipe->>Model: Forward Pass
        Model->>Pipe: Denoised Latents
        Pipe->>Pipe: Scheduler Step
    end
    Pipe->>Pipe: VAE Decode
    Pipe->>Output: Generated Video Frames
```

Sources: [infer.py:104-118](), [app.py:93-107]()

### Step 4: Post-Processing (Optional)

After generation, optional enhancement steps can be applied.

```mermaid
flowchart TD
    A["Raw Generated Frames"] -->|"if is_upscale"| B["upscale_batch_and_concatenate()"]
    A -->|"if is_frame_interpolation"| C["rife_inference_with_latents()"]
    
    B --> D["Higher Resolution Video"]
    C --> E["Higher Frame Rate Video"]
    
    D & E --> F["VaeImageProcessor.pt_to_numpy()"]
    F --> G["VaeImageProcessor.numpy_to_pil()"]
    G --> H["export_to_video() / save_video()"]
```

Sources: [infer.py:124-141](), [app.py:111-124]()

## Key Parameters for Inference

The following table summarizes the important parameters that control the inference process:

| Parameter | Description | Default Value | Source |
|-----------|-------------|---------------|--------|
| `prompt` | Text description of the desired video | Required | [infer.py:158]() |
| `negative_prompt` | Text description of undesired elements | None | [infer.py:159]() |
| `img_file_path` | Path to reference image with face | Required | [infer.py:157]() |
| `model_path` | Path to ConsisID model weights | "ckpts" | [infer.py:153]() |
| `num_inference_steps` | Number of diffusion steps | 50 | [infer.py:164]() |
| `guidance_scale` | Scale for classifier-free guidance | 6.0 | [infer.py:163]() |
| `num_videos_per_prompt` | Number of videos to generate | 1 | [infer.py:165]() |
| `num_frames` | Number of frames in generated video | 49 | [infer.py:110](), [app.py:99]() |
| `seed` | Random seed for reproducibility | 42 | [infer.py:167]() |
| `is_upscale` | Enable super-resolution | False | [infer.py:169]() |
| `is_frame_interpolation` | Enable frame interpolation | False | [infer.py:170]() |

Sources: [infer.py:149-171](), [app.py:68-75]()

## Command Line Usage Examples

The command-line interface provides a flexible way to generate videos with various parameters. Here's an example command:

```bash
python infer.py \
  --prompt "A man walking in a park on a sunny day" \
  --img_file_path "path/to/reference_image.jpg" \
  --output_path "./output" \
  --num_inference_steps 50 \
  --guidance_scale 6.0 \
  --seed 42 \
  --is_upscale \
  --is_frame_interpolation
```

For more options and parameters, use:

```bash
python infer.py --help
```

Sources: [infer.py:149-207]()

## Web Interface Usage

The Gradio web interface provides an interactive way to generate videos:

1. Upload a reference image containing a clear face
2. Enter a detailed text prompt describing the desired video
3. Configure parameters like inference steps and guidance scale
4. Optionally enable super-resolution and frame interpolation
5. Click "Generate Video" button
6. Download the generated video or GIF

```mermaid
sequenceDiagram
    participant User
    participant Interface as "Gradio Interface"
    participant Backend as "ConsisID Backend"
    
    User->>Interface: Upload Reference Image
    User->>Interface: Enter Text Prompt
    User->>Interface: Configure Parameters
    User->>Interface: Click "Generate Video"
    Interface->>Backend: Call generate() function
    Backend->>Backend: Process Face Embeddings
    Backend->>Backend: Run Diffusion Pipeline
    Backend->>Backend: Apply Post-processing
    Backend->>Interface: Return Generated Video
    Interface->>User: Display Video
    User->>Interface: Download Video/GIF
```

Sources: [app.py:159-323]()

## Advanced Features

### LoRA Integration

ConsisID supports LoRA (Low-Rank Adaptation) for fine-tuning capabilities:

```mermaid
flowchart TD
    A["ConsisIDPipeline"] -->|"lora_path provided"| B["load_lora_weights()"]
    B --> C["fuse_lora()"]
    C --> D["Enhanced Model with LoRA Weights"]
```

Sources: [infer.py:76-78](), [app.py:47-49]()

### Memory Optimization

For systems with limited GPU memory, several optimization options are available:

```mermaid
flowchart TD
    A["ConsisIDPipeline"] --> B["Memory Optimization Options"]
    B --> C["enable_model_cpu_offload()"]
    B --> D["enable_sequential_cpu_offload()"]
    B --> E["vae.enable_slicing()"]
    B --> F["vae.enable_tiling()"]
```

Sources: [infer.py:85-88](), [app.py:55-58]()

## Troubleshooting and Tips

1. **Memory Issues**: If encountering out-of-memory errors:
   - Enable model offloading (`enable_model_cpu_offload()` and `enable_sequential_cpu_offload()`)
   - Reduce the number of inference steps
   - Use a lower resolution reference image

2. **Quality Issues**:
   - Use a clear reference image with a well-visible face
   - Write detailed, descriptive prompts (ConsisID is sensitive to prompt quality)
   - Increase `num_inference_steps` for higher quality (at the cost of longer generation time)
   - Try different `guidance_scale` values (5-8 usually works well)

3. **Reproducibility**:
   - Set a fixed seed value to get reproducible results
   - Document all parameters used for successful generations

Sources: [infer.py:85-88](), [app.py:55-58](), [app.py:181-183]()

---

