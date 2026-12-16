<!-- source: DeepWiki mcp.deepwiki.com · repo mlc-ai/web-stable-diffusion · page 5 Tutorials and Examples · fetched 2026-11-18 -->

# Tutorials and Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [requirements.txt](requirements.txt)
- [site/img/fig/pipeline.svg](site/img/fig/pipeline.svg)
- [walkthrough.ipynb](walkthrough.ipynb)

</details>



This page provides an overview of the tutorials and examples available for Web Stable Diffusion. These resources will help you learn how to build, deploy, and use Stable Diffusion models entirely inside web browsers with no server support.

For detailed step-by-step guidance, see the [Walkthrough Guide](#5.1). For specific usage examples with different prompts and settings, see [Example Usage](#5.2).

## Walkthrough Overview

The main walkthrough tutorial is available as a Jupyter notebook that guides you through the entire Web Stable Diffusion pipeline, from model import to web deployment.

### Tutorial Structure Diagram

```mermaid
graph TD
    A["Install Prerequisites"] --> B["Import SD Models"]
    B --> C["Transform Models to TVM IRModule"]
    C --> D["Optimize IRModule"]
    D --> E["Build for Target"]
    E --> F["Deploy Locally/Web"]

    C1["clip_to_text_embeddings()"] --> C
    C2["unet_latents_to_noise_pred()"] --> C
    C3["vae_to_image()"] --> C
    C4["concat_embeddings()"] --> C
    C5["image_to_rgba()"] --> C
    
    D1["relax.pipeline.get_pipeline()"] --> D
    D2["relax.transform.LiftTransformParams()"] --> D
    
    E1["relax.build()"] --> E
    E2["export_library()"] --> E
```

Sources: [walkthrough.ipynb:7-18](), [walkthrough.ipynb:93-105]()

### 1. Installation and Setup

The tutorial begins with installing necessary packages and setting up the environment:

```python
# Install PyTorch and dependencies
python3 -m pip install --pre torch --upgrade --index-url https://download.pytorch.org/whl/nightly/cpu
python3 -m pip install -r requirements.txt

# Install TVM Unity (MLC AI package)
python3 -m pip install mlc-ai-nightly -f https://mlc.ai/wheels
```

Sources: [walkthrough.ipynb:29-41](), [requirements.txt:1-4]()

### 2. Model Import Process

The tutorial explains how to import standard Stable Diffusion models from Hugging Face and transform them into TVM's IRModule format:

```python
# Import from Hugging Face
pipe = StableDiffusionPipeline.from_pretrained("runwayml/stable-diffusion-v1-5")

# Transform components to TVM format
clip = clip_to_text_embeddings(pipe)
unet = unet_latents_to_noise_pred(pipe, torch_dev_key)
vae = vae_to_image(pipe)

# Combine into a single IRModule
mod = utils.merge_irmodules(clip, unet, vae, concat_embeddings, image_to_rgba, *schedulers)
```

Sources: [walkthrough.ipynb:444-465]()

### 3. Optimization and Model Building

The tutorial covers model optimization and separation of weights from computation graph:

```python
# Separate weights from computation
mod, params = relax.frontend.detach_params(mod)

# Apply optimization pipeline
mod = relax.pipeline.get_pipeline()(mod)
mod = relax.transform.DeadCodeElimination(entry_funcs)(mod)
mod = relax.transform.LiftTransformParams()(mod)

# Split into build and deployment modules
mod_transform, mod_deploy = utils.split_transform_deploy_mod(mod, model_names, entry_funcs)
```

Sources: [walkthrough.ipynb:485-486](), [walkthrough.ipynb:650-678](), [walkthrough.ipynb:695-696](), [walkthrough.ipynb:754-756]()

### 4. Model Building and Parameter Transformation

The walkthrough demonstrates building the model and saving parameters:

```python
# Compute and save constants
trace.compute_save_scheduler_consts(artifact_path="dist")
new_params = utils.transform_params(mod_transform, params)
utils.save_params(new_params, artifact_path="dist")

# Build the model
ex = relax.build(mod=mod_deploy, target=target)
ex.export_library("dist/stable_diffusion.so")
```

Sources: [walkthrough.ipynb:832-836](), [walkthrough.ipynb:1074](), [walkthrough.ipynb:1110]()

### 5. Local Deployment and Testing

The tutorial shows how to load and test the model locally:

```python
# Load model and parameters
const_params_dict = utils.load_params(artifact_path="dist", device=device)
ex = tvm.runtime.load_module("dist/stable_diffusion.so")
vm = relax.VirtualMachine(rt_mod=ex, device=device)

# Create a scheduler and pipeline
scheduler = DPMSolverMultistepScheduler(artifact_path="dist", device=device)
pipeline = StableDiffusionPipeline(vm, tokenizer, scheduler, const_params_dict, device)

# Generate an image
image = pipeline("a photo of an astronaut riding a horse on the moon")
```

Sources: [walkthrough.ipynb:1145-1157](), [walkthrough.ipynb:1173](), [walkthrough.ipynb:1206-1252](), [walkthrough.ipynb:1443]()

## Web Runtime Architecture

The Web Stable Diffusion application runs entirely in the browser using WebGPU for GPU acceleration.

### Execution Flow Diagram

```mermaid
sequenceDiagram
    participant User as "User"
    participant WebUI as "Web UI"
    participant SDJS as "stable_diffusion.js"
    participant WASM as "WebAssembly Module"
    participant WebGPU as "WebGPU API"

    User->>WebUI: "Enter prompt"
    User->>WebUI: "Click Generate"
    WebUI->>SDJS: "Call asyncOnGenerate()"
    SDJS->>WASM: "Load model & tokenizer"
    SDJS->>WASM: "Tokenize prompt"
    WASM->>SDJS: "Return token IDs"
    
    SDJS->>WASM: "clipToTextEmbeddings(tokens)"
    WASM->>WebGPU: "Execute CLIP model"
    WebGPU->>WASM: "Return text embeddings"
    WASM->>SDJS: "Return embeddings"
    
    SDJS->>SDJS: "Generate initial latents"
    
    loop "For each diffusion step"
        SDJS->>WASM: "unetLatentsToNoisePred(latents, timestep, embeddings)"
        WASM->>WebGPU: "Execute UNet model"
        WebGPU->>WASM: "Return noise prediction"
        WASM->>SDJS: "Return noise prediction"
        
        SDJS->>WASM: "scheduler.step(...)"
        WASM->>WebGPU: "Execute scheduler step"
        WebGPU->>WASM: "Return updated latents"
        WASM->>SDJS: "Return updated latents"
        
        opt "If showing intermediate results"
            SDJS->>WASM: "vaeToImage(latents)"
            WASM->>WebGPU: "Execute VAE model"
            WebGPU->>WASM: "Return intermediate image"
            WASM->>WebUI: "Display intermediate image"
        end
    end
    
    SDJS->>WASM: "vaeToImage(latents)"
    WASM->>WebGPU: "Execute VAE model"
    WebGPU->>WASM: "Return generated image"
    WASM->>SDJS: "Return image data"
    SDJS->>WebUI: "Display final image"
    WebUI->>User: "Show generated image"
```

Sources: [walkthrough.ipynb:9-18]()

## Example Usage

This section covers examples of how to use Web Stable Diffusion both via the Python API for local testing and via the web interface.

### Basic Text-to-Image Generation

The simplest example is generating an image from a text prompt:

```python
# Local Python API
image = pipeline("a photo of an astronaut riding a horse on the moon")

# Displayed image will be a 512x512 pixel RGB image
image.save("astronaut_on_moon.png")
```

For the web interface, simply type the prompt into the text field and click "Generate".

Sources: [walkthrough.ipynb:1443]()

### Parameters and Configuration

Web Stable Diffusion supports various parameters to control the generation process:

| Parameter | Description | Typical Values |
|-----------|-------------|----------------|
| `prompt` | Text description of the desired image | "a photo of an astronaut riding a horse on the moon" |
| `negative_prompt` | Text describing what to avoid | "blurry, bad quality, distorted" |
| `num_inference_steps` | Number of denoising steps | 20-50 (higher = better quality but slower) |
| `guidance_scale` | How closely to follow the prompt | 7.0-9.0 (higher = more faithful but less creative) |
| `seed` | Random seed for reproducibility | Any integer |

Example with advanced parameters:

```python
image = pipeline(
    prompt="a beautiful landscape with mountains and a lake at sunset",
    negative_prompt="blurry, oversaturated, text, watermarks",
    num_inference_steps=30,
    guidance_scale=8.5,
    seed=42
)
```

Sources: [walkthrough.ipynb:1270-1443]()

### Schedulers

The tutorial implements multiple diffusion schedulers, which control how the denoising process works:

| Scheduler | Characteristics |
|-----------|-----------------|
| DPM-Solver Multistep | Fast convergence, good quality |
| PNDM | Default scheduler for SD 1.5, balanced speed/quality |

The scheduler is selected during pipeline initialization:

```python
# Use DPM-Solver Multistep scheduler
scheduler = DPMSolverMultistepScheduler(artifact_path="dist", device=device)
pipeline = StableDiffusionPipeline(vm, tokenizer, scheduler, const_params_dict, device)
```

Sources: [walkthrough.ipynb:280-318](), [walkthrough.ipynb:1206-1252]()

## Performance Tips

When using Web Stable Diffusion, consider these performance considerations:

1. **Memory Usage**: The model requires significant GPU memory, especially on WebGPU
   - Parameter separation techniques help minimize memory footprint
   - Browser memory limits may restrict model size

2. **Computation Time**:
   - Generation time scales approximately linearly with the number of inference steps
   - WebGPU performance varies by device and browser

3. **Browser Compatibility**:
   - Requires a browser with WebGPU support
   - Chrome/Edge with appropriate flags or Chrome Canary recommended

Sources: [walkthrough.ipynb:122-129](), [walkthrough.ipynb:472-477](), [walkthrough.ipynb:813-829]()

## Next Steps

After working through the tutorials and examples, you can:

1. Experiment with different prompts and settings to understand how they affect the generated images
2. Build your own web application using the Web Stable Diffusion framework
3. Explore modifying the model pipeline to support different variants (like inpainting or image-to-image)
4. Contribute optimizations to the codebase to improve performance

For more detailed step-by-step guidance, see the [Walkthrough Guide](#5.1). For specific usage examples with different prompts and settings, see [Example Usage](#5.2).

Sources: [walkthrough.ipynb:1-18]()

---

