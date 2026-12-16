<!-- source: DeepWiki mcp.deepwiki.com · repo guoyww/AnimateDiff · page 4 Using AnimateDiff · fetched 2026-11-19 -->

# Using AnimateDiff

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [__assets__/demos/scribble/scribble_2_readme.png](__assets__/demos/scribble/scribble_2_readme.png)
- [__assets__/docs/animatediff.md](__assets__/docs/animatediff.md)
- [__assets__/docs/gallery.md](__assets__/docs/gallery.md)
- [__assets__/figs/adapter_explain.png](__assets__/figs/adapter_explain.png)
- [__assets__/figs/gradio.jpg](__assets__/figs/gradio.jpg)
- [animatediff/utils/convert_lora_safetensor_to_diffusers.py](animatediff/utils/convert_lora_safetensor_to_diffusers.py)
- [animatediff/utils/util.py](animatediff/utils/util.py)
- [app.py](app.py)
- [scripts/animate.py](scripts/animate.py)

</details>



This document provides a comprehensive guide on how to use AnimateDiff to generate animations from text prompts. AnimateDiff is a plug-and-play module that turns community text-to-image models into animation generators without specific tuning. For information about how the AnimateDiff system works internally, see [Core Components](#3). For training your own models, see [Training AnimateDiff](#6).

## 1. Usage Options

There are two main ways to use AnimateDiff:

1. **Command Line Interface** - For advanced users comfortable with YAML configuration and command-line tools
2. **Web UI (Gradio App)** - For users preferring a graphical interface

Let's examine the overall usage workflow:

```mermaid
flowchart TD
    subgraph "User Interface"
        CLI["Command Line\nscripts/animate.py"]
        WebUI["Web UI\napp.py"]
    end
    
    subgraph "Configuration"
        Config["YAML Configuration Files\n- Model parameters\n- Prompts\n- Motion settings"]
        UIParams["UI Parameters\n- Prompt\n- Model selection\n- Sampling settings"]
    end
    
    subgraph "Models & Components"
        MotionModule["Motion Module"]
        BaseModel["Base Model\n(DreamBooth)"]
        LoRA["LoRA Adapters"]
        SparseCtrl["SparseControlNet\n(optional)"]
    end
    
    subgraph "Output"
        AnimOut["Generated Animation"]
    end
    
    CLI --> Config
    WebUI --> UIParams
    Config --> MotionModule
    Config --> BaseModel
    Config --> LoRA
    Config --> SparseCtrl
    UIParams --> MotionModule
    UIParams --> BaseModel
    UIParams --> LoRA
    MotionModule --> AnimOut
    BaseModel --> AnimOut
    LoRA --> AnimOut
    SparseCtrl --> AnimOut
```

Sources:
- [scripts/animate.py]()
- [app.py]()
- [README.md]()

## 2. Command Line Interface

The command line interface is implemented in `scripts/animate.py` and offers the most direct control over the animation generation process through YAML configuration files.

### 2.1 Basic Usage

To generate animations using the CLI:

```bash
python -m scripts.animate --config configs/prompts/1_animate/1_1_animate_RealisticVision.yaml
```

The script accepts the following arguments:

| Argument | Description | Default Value |
|----------|-------------|---------------|
| `--config` | Path to YAML configuration file | Required |
| `--pretrained-model-path` | Base model path | runwayml/stable-diffusion-v1-5 |
| `--inference-config` | Inference configuration file | configs/inference/inference-v1.yaml |
| `--L` | Video length (number of frames) | 16 |
| `--W` | Frame width | 512 |
| `--H` | Frame height | 512 |
| `--without-xformers` | Disable xformers optimization | False |

Sources:
- [scripts/animate.py:184-196]()
- [README.md:67-79]()

### 2.2 CLI Animation Process Flow

The command line interface follows this process when generating animations:

```mermaid
sequenceDiagram
    participant User
    participant CLI as "scripts/animate.py"
    participant Config as "YAML Config"
    participant AP as "AnimationPipeline"
    participant Models as "Model Components"
    participant Output as "Generated Animation"
    
    User->>CLI: Run with config file
    CLI->>Config: Load configuration
    CLI->>CLI: Initialize components
    
    CLI->>Models: Load text encoder
    CLI->>Models: Load VAE
    CLI->>Models: Load UNet
    CLI->>Models: Load motion module
    CLI->>Models: Load DreamBooth (optional)
    CLI->>Models: Load LoRA (optional)
    CLI->>Models: Load SparseControlNet (optional)
    
    CLI->>AP: Initialize AnimationPipeline
    
    loop For each prompt in config
        CLI->>AP: Set prompt and parameters
        AP->>AP: Generate animation
        AP->>Output: Save animation
    end
    
    CLI->>Output: Save combined output
```

Sources:
- [scripts/animate.py:31-181]()
- [animatediff/utils/util.py:91-184]()

## 3. Web UI (Gradio App)

AnimateDiff provides a user-friendly web interface using Gradio, which makes generating animations more accessible without dealing with YAML files directly.

### 3.1 Starting the Web UI

To start the web interface:

```bash
python -u app.py
```

By default, the web UI is accessible at `http://localhost:7860`.

Sources:
- [app.py:341-344]()
- [README.md:93-99]()

### 3.2 Web UI Structure and Controls

The web UI provides several sections for controlling animation generation:

```mermaid
graph TD
    subgraph "Web UI Components"
        ModelSection["Model Selection Section"]
        PromptSection["Prompt Configuration Section"]
        GenerationSection["Generation Parameters Section"]
        OutputSection["Output Display Section"]
    end
    
    subgraph "Model Selection"
        ModelSection --> SDModel["Pretrained Model\n(stable_diffusion_dropdown)"]
        ModelSection --> MMModel["Motion Module\n(motion_module_dropdown)"]
        ModelSection --> DBModel["DreamBooth Model\n(base_model_dropdown)"]
        ModelSection --> LoRAModel["LoRA Model\n(lora_model_dropdown)"]
        ModelSection --> LoRAAlpha["LoRA Alpha\n(lora_alpha_dropdown)"]
    end
    
    subgraph "Prompt Configuration"
        PromptSection --> PositivePrompt["Positive Prompt\n(prompt_textbox)"]
        PromptSection --> NegativePrompt["Negative Prompt\n(negative_prompt_textbox)"]
    end
    
    subgraph "Generation Parameters"
        GenerationSection --> Sampler["Sampling Method\n(sampler_dropdown)"]
        GenerationSection --> Steps["Sampling Steps\n(sample_step_slider)"]
        GenerationSection --> Width["Width\n(width_slider)"]
        GenerationSection --> Height["Height\n(height_slider)"]
        GenerationSection --> Length["Animation Length\n(length_slider)"]
        GenerationSection --> CFG["CFG Scale\n(cfg_scale_slider)"]
        GenerationSection --> Seed["Seed\n(seed_textbox)"]
        GenerationSection --> Generate["Generate Button"]
    end
    
    subgraph "Output"
        OutputSection --> ResultVideo["Generated Animation\n(result_video)"]
    end
    
    Generate --> AnimateDiffController["AnimateController\n(controller.animate)"]
    AnimateDiffController --> ResultVideo
```

Sources:
- [app.py:224-337]()
- [app.py:54-218]()

### 3.3 Web UI Animation Generation Process

When generating animations through the web UI, the following sequence of operations occurs:

```mermaid
sequenceDiagram
    participant User
    participant UI as "Web UI"
    participant Controller as "AnimateController"
    participant Pipeline as "AnimationPipeline"
    participant Output as "Video Display"
    
    User->>UI: Select models
    UI->>Controller: Update pipeline
    Controller->>Pipeline: Initialize with models
    
    User->>UI: Set prompt and parameters
    User->>UI: Click Generate
    
    UI->>Controller: Call animate() with params
    Controller->>Pipeline: Pass parameters
    Pipeline->>Pipeline: Generate animation
    Pipeline->>Controller: Return video
    Controller->>Output: Display animation
    Controller->>Output: Save to disk
```

Sources:
- [app.py:169-218]()
- [app.py:316-337]()

## 4. Configuration Files

AnimateDiff uses YAML configuration files to specify the generation parameters, models, and prompts.

### 4.1 Configuration File Structure

```mermaid
graph TD
    subgraph "Configuration File Structure"
        ConfigList["List of Model Configurations"]
        ModelConfig["Model Configuration"]
        PromptList["List of Prompts"]
        NPromptList["List of Negative Prompts"]
        
        ConfigList --> ModelConfig
        ModelConfig --> MotionModule["motion_module: Path to motion module"]
        ModelConfig --> DreamBooth["dreambooth_path: Path to DreamBooth model"]
        ModelConfig --> LoRA["lora_model_path: Path to LoRA model"]
        ModelConfig --> LoRAAlpha["lora_alpha: LoRA weight"]
        ModelConfig --> AdapterLoRA["adapter_lora_path: Path to adapter LoRA"]
        ModelConfig --> MotionLoRA["motion_module_lora_configs: List of MotionLoRA configurations"]
        ModelConfig --> PromptList["prompt: List of text prompts"]
        ModelConfig --> NPromptList["n_prompt: List of negative prompts"]
        ModelConfig --> Seed["seed: Random seed"]
        ModelConfig --> Steps["steps: Number of diffusion steps"]
        ModelConfig --> GuidanceScale["guidance_scale: CFG scale"]
        ModelConfig --> Size["W, H: Width and height"]
        ModelConfig --> Length["L: Animation length"]
        ModelConfig --> ControlNet["controlnet_path: Path to controlnet model (optional)"]
        ModelConfig --> ControlNetImages["controlnet_images: Input control images (optional)"]
    end
```

Example configuration file:

```yaml
# Sample configuration structure
- motion_module: models/Motion_Module/v3_sd15_mm.ckpt
  dreambooth_path: models/DreamBooth_LoRA/realisticVisionV60B1_v51VAE.safetensors
  lora_model_path: 
  lora_alpha: 0.8
  adapter_lora_path: models/Motion_Module/v3_sd15_adapter.ckpt
  steps: 25
  guidance_scale: 7.5
  W: 512
  H: 512
  L: 16
  prompt:
    - "a beautiful landscape with mountains and a lake"
  n_prompt:
    - "low quality, blurry, pixelated"
  seed: [42]
```

Sources:
- [README.md:70-78]()
- [scripts/animate.py:40-181]()

### 4.2 Types of Configurations

The repository includes several pre-configured YAML files:

1. **Basic Animation**: `configs/prompts/1_animate/*.yaml`
   - Examples: RealisticVision, FilmVelvia, ToonYou, etc.

2. **MotionLoRA Control**: `configs/prompts/2_motionlora/*.yaml`
   - For controlling specific motion patterns

3. **SparseCtrl**: `configs/prompts/3_sparsectrl/*.yaml`
   - For using RGB images or sketches to control animation

Sources:
- [README.md:70-91]()

## 5. Animation Parameters and Models

This section covers the various parameters and model components that can be used to control the animation generation process.

### 5.1 Core Models

AnimateDiff requires several model components to function:

| Component | Purpose | Default/Example |
|-----------|---------|-----------------|
| Pretrained Model | Base text-to-image model | runwayml/stable-diffusion-v1-5 |
| Motion Module | Provides temporal consistency | v3_sd15_mm.ckpt |
| DreamBooth Model | Custom trained model (optional) | realisticVisionV60B1_v51VAE.safetensors |
| LoRA Model | Fine-tuned adapter (optional) | Various community models |
| Adapter LoRA | Domain adapter (optional) | v3_sd15_adapter.ckpt |
| MotionLoRA | Motion control adapter (optional) | v2_lora_ZoomIn.ckpt |
| SparseControlNet | Spatial control model (optional) | v3_sd15_sparsectrl_scribble.ckpt |

Sources:
- [animatediff/utils/util.py:18-42]()
- [app.py:42-46]()
- [README.md:144-158]()

### 5.2 Generation Parameters

The following parameters control the animation generation process:

| Parameter | Description | Typical Range |
|-----------|-------------|---------------|
| Width/Height | Frame dimensions | 256-1024 (multiple of 64) |
| Length | Number of frames | 8-24 frames |
| Steps | Diffusion sampling steps | 25-50 |
| Guidance Scale | How closely to follow the prompt | 5.0-15.0 |
| Sampler | Diffusion scheduler | DDIM, Euler, PNDM |
| Seed | Random seed for reproducibility | Any integer or -1 for random |

Sources:
- [app.py:297-305]()
- [scripts/animate.py:148-169]()

### 5.3 Using MotionLoRA for Motion Control

MotionLoRA adapters provide control over specific camera movements:

| MotionLoRA | Effect |
|------------|--------|
| ZoomIn | Camera zooms into the scene |
| ZoomOut | Camera zooms out from the scene |
| PanLeft | Camera pans to the left |
| PanRight | Camera pans to the right |
| TiltUp | Camera tilts upward |
| TiltDown | Camera tilts downward |
| RollingClockwise | Camera rolls clockwise |
| RollingAnticlockwise | Camera rolls anti-clockwise |

To use MotionLoRA, add the appropriate configuration in your YAML file:

```yaml
motion_module_lora_configs:
  - path: models/Motion_Module/v2_lora_ZoomIn.ckpt
    alpha: 1.0
```

Sources:
- [README.md:240-247]()
- [animatediff/utils/util.py:30-37]()

### 5.4 Using SparseControlNet

SparseControlNet allows for spatial control of animations using RGB images or sketch inputs:

```yaml
# Example SparseControlNet configuration
controlnet_path: models/Motion_Module/v3_sd15_sparsectrl_scribble.ckpt
controlnet_images: path/to/sketch_image.png
```

The system supports:
1. RGB image control
2. Sketch/scribble control 

Sources:
- [README.md:86-91]()
- [scripts/animate.py:58-115]()

## 6. Practical Examples

Below are some practical examples of using AnimateDiff:

### 6.1 Generate Basic Animation (CLI)

```bash
# Using Realistic Vision model
python -m scripts.animate --config configs/prompts/1_animate/1_1_animate_RealisticVision.yaml

# Using ToonYou model
python -m scripts.animate --config configs/prompts/1_animate/1_3_animate_ToonYou.yaml
```

### 6.2 Generate Animation with Motion Control (CLI)

```bash
# Using MotionLoRA for specific camera movements
python -m scripts.animate --config configs/prompts/2_motionlora/2_motionlora_RealisticVision.yaml
```

### 6.3 Generate Animation with SparseCtrl (CLI)

```bash
# Using sketch control
python -m scripts.animate --config configs/prompts/3_sparsectrl/3_3_sparsectrl_sketch_RealisticVision.yaml

# Using RGB image control
python -m scripts.animate --config configs/prompts/3_sparsectrl/3_2_sparsectrl_rgb_RealisticVision.yaml
```

### 6.4 Web UI Example Workflow

1. Start the web UI: `python -u app.py`
2. Navigate to http://localhost:7860
3. Select models:
   - Motion Module: v3_sd15_mm.ckpt
   - Base DreamBooth model: realisticVisionV60B1_v51VAE.safetensors
4. Enter prompt and negative prompt
5. Adjust generation parameters
6. Click Generate button

Sources:
- [README.md:70-98]()
- [app.py:224-337]()

## 7. Troubleshooting

Here are some common issues and their solutions:

### 7.1 Model Loading Issues

If you encounter errors when loading models:

1. Check that the model files exist in the correct locations
2. The system will automatically attempt to download missing models from Hugging Face

```python
# Auto-download functionality in utils.py
def auto_download(local_path, is_dreambooth_lora=False):
    hf_repo = "guoyww/animatediff_t2i_backups" if is_dreambooth_lora else "guoyww/animatediff"
    folder, filename = os.path.split(local_path)

    if not os.path.exists(local_path):
        print(f"local file {local_path} does not exist. trying to download from {hf_repo}")
        # ... download logic
```

### 7.2 CUDA Out of Memory Errors

If you encounter CUDA out of memory errors:

1. Reduce image dimensions (W and H)
2. Reduce animation length (L)
3. Use the `--without-xformers` flag if xformers is causing issues

### 7.3 Different Versions of AnimateDiff

AnimateDiff has several versions with different capabilities:

| Version | Key Features | Motion Module |
|---------|--------------|--------------|
| v1 | Initial release | mm_sd_v15.ckpt |
| v2 | Improved motion, MotionLoRA | mm_sd_v15_v2.ckpt |
| v3 | Domain Adapter LoRA, SparseCtrl | v3_sd15_mm.ckpt |
| SDXL-Beta | High-resolution support | mm_sdxl_v10_beta.ckpt |

To use a specific version, make sure to use the corresponding motion module and inference configuration.

Sources:
- [README.md:140-223]()
- [animatediff/utils/util.py:76-88]()
- [app.py:96-106]()

## 8. Summary

AnimateDiff provides a flexible system for generating animations from text prompts, with options for both command-line and web-based interfaces. By combining different models and parameters, users can create a wide variety of animated content with control over both the content and motion characteristics.

The key workflow involves:
1. Selecting the base models (Pretrained Model, Motion Module, and optional DreamBooth/LoRA models)
2. Setting your text prompt and parameters
3. Generating the animation via CLI or Web UI
4. Saving and sharing the results

For more advanced usage including training custom models, see [Training AnimateDiff](#6).

Sources:
- [README.md]()
- [scripts/animate.py]()
- [app.py]()
- [animatediff/utils/util.py]()

---

