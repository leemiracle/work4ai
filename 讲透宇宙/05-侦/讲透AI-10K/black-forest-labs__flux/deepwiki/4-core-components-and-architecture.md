<!-- source: DeepWiki mcp.deepwiki.com · repo black-forest-labs/flux · page 4 Core Components and Architecture · fetched 2026-11-19 -->

# Core Components and Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yaml](.github/workflows/ci.yaml)
- [model_licenses/LICENSE-FLUX1-dev](model_licenses/LICENSE-FLUX1-dev)
- [src/flux/__init__.py](src/flux/__init__.py)
- [src/flux/model.py](src/flux/model.py)
- [src/flux/sampling.py](src/flux/sampling.py)
- [src/flux/util.py](src/flux/util.py)

</details>



This page provides a comprehensive overview of FLUX's internal architecture, core components, and technical implementation. It focuses on the fundamental building blocks that make up the FLUX image generation system, including model architectures, processing pipelines, and component integration patterns.

## System Architecture Overview

FLUX implements a layered architecture with distinct component responsibilities for image generation. The system separates model loading, text processing, image processing, and sampling logic into specialized modules.

### High-Level Component Architecture

```mermaid
graph TB
    subgraph "Model Loading Layer"
        ModelSpec["ModelSpec<br>src/flux/util.py:286-294"]
        configs["configs dictionary<br>src/flux/util.py:297-581"]
        load_flow_model["load_flow_model()<br>src/flux/util.py:625-654"]
    end
    
    subgraph "Core Model Components"
        Flux["Flux<br>src/flux/model.py:34-120"]
        FluxLoraWrapper["FluxLoraWrapper<br>src/flux/model.py:122-144"]
        FluxParams["FluxParams<br>src/flux/model.py:17-32"]
    end
    
    subgraph "Text Processing"
        load_t5["load_t5()<br>src/flux/util.py:657-659"]
        load_clip["load_clip()<br>src/flux/util.py:662-663"]
        HFEmbedder["HFEmbedder<br>src/flux/modules/conditioner.py"]
    end
    
    subgraph "Image Processing"
        AutoEncoder["AutoEncoder<br>src/flux/modules/autoencoder.py"]
        load_ae["load_ae()<br>src/flux/util.py:666-679"]
        AutoEncoderParams["AutoEncoderParams<br>src/flux/modules/autoencoder.py"]
    end
    
    subgraph "Sampling Pipeline"
        get_noise["get_noise()<br>src/flux/sampling.py:17-33"]
        prepare["prepare()<br>src/flux/sampling.py:36-67"]
        denoise["denoise()<br>src/flux/sampling.py:308-353"]
        unpack["unpack()<br>src/flux/sampling.py:356-364"]
    end
    
    configs --> load_flow_model
    ModelSpec --> load_flow_model
    load_flow_model --> Flux
    load_flow_model --> FluxLoraWrapper
    FluxParams --> Flux
    
    load_t5 --> HFEmbedder
    load_clip --> HFEmbedder
    load_ae --> AutoEncoder
    AutoEncoderParams --> AutoEncoder
    
    get_noise --> prepare
    prepare --> denoise
    denoise --> unpack
    
    Flux --> denoise
    HFEmbedder --> prepare
    AutoEncoder --> unpack
```

Sources: [src/flux/util.py:286-294](), [src/flux/util.py:297-581](), [src/flux/util.py:625-654](), [src/flux/model.py:17-32](), [src/flux/model.py:34-120](), [src/flux/model.py:122-144](), [src/flux/sampling.py:17-33](), [src/flux/sampling.py:36-67](), [src/flux/sampling.py:308-353](), [src/flux/sampling.py:356-364]()

## Core Model Components

FLUX implements a transformer-based architecture with specialized components for different generation tasks. The system centers around the `Flux` class and its `FluxLoraWrapper` variant for LoRA adaptations.

### Flux Model Architecture

The core `Flux` class implements a transformer model for flow matching on sequences. Key architectural components include:

```mermaid
graph TB
    subgraph "Input Processing"
        img_in["img_in<br>nn.Linear(in_channels, hidden_size)"]
        txt_in["txt_in<br>nn.Linear(context_in_dim, hidden_size)"]
        time_in["time_in<br>MLPEmbedder(256, hidden_size)"]
        vector_in["vector_in<br>MLPEmbedder(vec_in_dim, hidden_size)"]
        guidance_in["guidance_in<br>MLPEmbedder(256, hidden_size)"]
    end
    
    subgraph "Core Architecture"
        pe_embedder["pe_embedder<br>EmbedND(pe_dim, theta, axes_dim)"]
        double_blocks["double_blocks<br>nn.ModuleList[DoubleStreamBlock]"]
        single_blocks["single_blocks<br>nn.ModuleList[SingleStreamBlock]"]
        final_layer["final_layer<br>LastLayer(hidden_size, 1, out_channels)"]
    end
    
    subgraph "Processing Flow"
        img_input["Image Input<br>Tensor"]
        txt_input["Text Input<br>Tensor"]
        timesteps["Timesteps<br>Tensor"]
        guidance["Guidance<br>Tensor"]
        output["Model Output<br>Tensor"]
    end
    
    img_input --> img_in
    txt_input --> txt_in
    timesteps --> time_in
    guidance --> guidance_in
    
    img_in --> double_blocks
    txt_in --> double_blocks
    time_in --> vector_in
    vector_in --> double_blocks
    guidance_in --> vector_in
    
    pe_embedder --> double_blocks
    double_blocks --> single_blocks
    single_blocks --> final_layer
    final_layer --> output
```

Sources: [src/flux/model.py:34-120](), [src/flux/model.py:17-32]()

### Model Configuration System

The model configuration system uses the `ModelSpec` dataclass to define model parameters and loading information:

```mermaid
graph LR
    subgraph "ModelSpec Components"
        params["params<br>FluxParams"]
        ae_params["ae_params<br>AutoEncoderParams"]
        repo_info["Repository Info<br>repo_id, repo_flow, repo_ae"]
        lora_info["LoRA Info<br>lora_repo_id, lora_filename"]
    end
    
    subgraph "Model Variants"
        flux_dev["flux-dev<br>configs[flux-dev]"]
        flux_schnell["flux-schnell<br>configs[flux-schnell]"]
        flux_canny["flux-dev-canny<br>configs[flux-dev-canny]"]
        flux_fill["flux-dev-fill<br>configs[flux-dev-fill]"]
        flux_redux["flux-dev-redux<br>configs[flux-dev-redux]"]
    end
    
    params --> flux_dev
    ae_params --> flux_dev
    repo_info --> flux_dev
    
    params --> flux_schnell
    params --> flux_canny
    params --> flux_fill
    params --> flux_redux
    
    lora_info --> flux_canny
```

Sources: [src/flux/util.py:286-294](), [src/flux/util.py:297-581]()

### Model Loading Pipeline

The model loading process handled by `load_flow_model()` follows this sequence:

| Step | Function | Description |
|------|----------|-------------|
| 1 | `configs[name]` | Lookup model specification |
| 2 | `get_checkpoint_path()` | Resolve model file path |
| 3 | `torch.device("meta")` | Initialize model on meta device |
| 4 | `Flux()` or `FluxLoraWrapper()` | Instantiate model architecture |
| 5 | `load_sft()` | Load safetensors weights |
| 6 | `model.load_state_dict()` | Apply weights to model |
| 7 | LoRA loading (if applicable) | Load LoRA adapter weights |

Sources: [src/flux/util.py:625-654](), [src/flux/util.py:64-105]()

## Text Processing Pipeline

FLUX uses a dual-encoder approach for text processing, combining T5 and CLIP encoders to capture both semantic context and visual-semantic alignment.

### Text Encoder Architecture

```mermaid
graph TB
    subgraph "Text Input Processing"
        text_prompt["Text Prompt<br>str or list[str]"]
        t5_encoder["T5 Encoder<br>load_t5()"]
        clip_encoder["CLIP Encoder<br>load_clip()"]
    end
    
    subgraph "HFEmbedder Components"
        t5_embedder["HFEmbedder<br>google/t5-v1_1-xxl"]
        clip_embedder["HFEmbedder<br>openai/clip-vit-large-patch14"]
        t5_config["max_length=512<br>torch_dtype=bfloat16"]
        clip_config["max_length=77<br>torch_dtype=bfloat16"]
    end
    
    subgraph "Output Embeddings"
        txt_embedding["txt<br>Context embedding (4096 dim)"]
        vec_embedding["vec<br>Vector embedding (768 dim)"]
        txt_ids["txt_ids<br>Position identifiers"]
    end
    
    text_prompt --> t5_encoder
    text_prompt --> clip_encoder
    
    t5_encoder --> t5_embedder
    clip_encoder --> clip_embedder
    
    t5_config --> t5_embedder
    clip_config --> clip_embedder
    
    t5_embedder --> txt_embedding
    clip_embedder --> vec_embedding
    txt_embedding --> txt_ids
```

Sources: [src/flux/util.py:657-663](), [src/flux/sampling.py:50-59]()

## Image Processing Pipeline

The image processing pipeline handles conversion between pixel space and latent space using the AutoEncoder component, along with specialized image conditioning.

### AutoEncoder Integration

```mermaid
graph LR
    subgraph "Image Input/Output"
        pixel_image["Pixel Image<br>RGB channels"]
        latent_repr["Latent Representation<br>16 channels"]
        generated_image["Generated Image<br>RGB channels"]
    end
    
    subgraph "AutoEncoder Components"
        ae_encoder["AutoEncoder.encode()<br>Pixel → Latent"]
        ae_decoder["AutoEncoder.decode()<br>Latent → Pixel"]
        ae_params["AutoEncoderParams<br>scale_factor=0.3611<br>shift_factor=0.1159"]
    end
    
    subgraph "Processing Functions"
        prepare_fn["prepare()<br>Image preparation"]
        unpack_fn["unpack()<br>Latent unpacking"]
        watermark_fn["embed_watermark()<br>Watermark embedding"]
    end
    
    pixel_image --> ae_encoder
    ae_encoder --> latent_repr
    latent_repr --> prepare_fn
    prepare_fn --> unpack_fn
    unpack_fn --> ae_decoder
    ae_decoder --> watermark_fn
    watermark_fn --> generated_image
    
    ae_params --> ae_encoder
    ae_params --> ae_decoder
```

Sources: [src/flux/util.py:666-679](), [src/flux/sampling.py:356-364](), [src/flux/util.py:701-742]()

### Specialized Conditioning Pipelines

Different model variants use specialized preparation functions for conditional generation:

| Model Type | Preparation Function | Input Channels | Conditioning Type |
|------------|---------------------|----------------|------------------|
| Base (text-to-image) | `prepare()` | 64 | Text only |
| Structural (Canny/Depth) | `prepare_control()` | 128 | Text + structural image |
| Fill (inpainting) | `prepare_fill()` | 384 | Text + image + mask |
| Redux (variation) | `prepare_redux()` | 64 | Text + reference image |
| Kontext (editing) | `prepare_kontext()` | 64 | Text + context image |

Sources: [src/flux/sampling.py:36-67](), [src/flux/sampling.py:70-104](), [src/flux/sampling.py:107-157](), [src/flux/sampling.py:160-207](), [src/flux/sampling.py:210-274]()

## Sampling and Generation Pipeline

The core generation process implements flow matching-based denoising, progressing from initial noise to final generated images through iterative refinement.

### Denoising Process Flow

```mermaid
graph TB
    subgraph "Initialization"
        get_noise_fn["get_noise()<br>Generate initial noise"]
        get_schedule_fn["get_schedule()<br>Generate timestep schedule"]
        seed["Seed<br>Random number generator"]
    end
    
    subgraph "Denoising Loop"
        denoise_fn["denoise()<br>Main denoising function"]
        timestep_loop["Timestep Loop<br>for t_curr, t_prev in timesteps"]
        model_pred["model()<br>Flux model prediction"]
        update_step["img = img + (t_prev - t_curr) * pred"]
    end
    
    subgraph "Model Inputs"
        img_input["img<br>Noisy latent"]
        img_ids["img_ids<br>Position identifiers"]
        txt_tokens["txt<br>T5 text embeddings"]
        txt_ids["txt_ids<br>Text position IDs"]
        vec_tokens["vec<br>CLIP vector embeddings"]
        guidance_vec["guidance_vec<br>Guidance strength"]
    end
    
    seed --> get_noise_fn
    get_noise_fn --> denoise_fn
    get_schedule_fn --> timestep_loop
    
    denoise_fn --> timestep_loop
    timestep_loop --> model_pred
    
    img_input --> model_pred
    img_ids --> model_pred
    txt_tokens --> model_pred
    txt_ids --> model_pred
    vec_tokens --> model_pred
    guidance_vec --> model_pred
    
    model_pred --> update_step
    update_step --> timestep_loop
```

Sources: [src/flux/sampling.py:17-33](), [src/flux/sampling.py:289-305](), [src/flux/sampling.py:308-353]()

### Timestep Scheduling

The `get_schedule()` function implements adaptive timestep scheduling with optional shifting:

```mermaid
graph LR
    subgraph "Schedule Parameters"
        num_steps["num_steps<br>Number of denoising steps"]
        image_seq_len["image_seq_len<br>Sequence length"]
        base_shift["base_shift=0.5<br>Base shift value"]
        max_shift["max_shift=1.15<br>Maximum shift value"]
    end
    
    subgraph "Schedule Generation"
        linear_schedule["torch.linspace(1, 0, num_steps + 1)"]
        time_shift_fn["time_shift(mu, sigma, t)<br>Adaptive time shifting"]
        get_lin_function["get_lin_function()<br>Linear interpolation"]
    end
    
    subgraph "Output"
        timesteps["timesteps<br>List of float values"]
    end
    
    num_steps --> linear_schedule
    image_seq_len --> get_lin_function
    base_shift --> get_lin_function
    max_shift --> get_lin_function
    
    get_lin_function --> time_shift_fn
    linear_schedule --> time_shift_fn
    time_shift_fn --> timesteps
```

Sources: [src/flux/sampling.py:277-305](), [src/flux/sampling.py:281-286]()

## Extending FLUX

When extending FLUX with new functionality, consider the following patterns and guidelines.

### Adding a New Model Variant

To add a new model variant:

1. Define a new entry in the `configs` dictionary in [src/flux/util.py:63-302]()
2. Specify the model parameters, paths, and repository information
3. If needed, implement specialized preparation functions in `sampling.py`

```python
# Example of adding a new model configuration
configs["my-new-model"] = ModelSpec(
    repo_id="my-org/my-model-repo",
    repo_flow="my-model.safetensors",
    repo_ae="ae.safetensors",
    ckpt_path=os.getenv("MY_MODEL_PATH"),
    lora_path=None,
    params=FluxParams(
        in_channels=64,
        out_channels=64,
        # Other parameters...
    ),
    ae_path=os.getenv("AE_PATH"),
    ae_params=AutoEncoderParams(
        # Autoencoder parameters...
    ),
)
```

### Implementing a New Conditioning Type

To add a new type of conditioning:

1. Create a new image encoder in `src/flux/modules/image_embedders.py`
2. Implement a preparation function in `src/flux/sampling.py` similar to `prepare_control()`
3. Define a model configuration with the appropriate input channels

### TensorRT Optimization

FLUX supports TensorRT optimization for faster inference. To work with TensorRT:

1. Install the TensorRT dependencies: `pip install -e ".[tensorrt]"`
2. Use the TensorRT manager in `src/flux/trt/trt_manager.py`
3. Export models to ONNX format using exporters in `src/flux/trt/exporter/`
4. Build TensorRT engines using the engine builders in `src/flux/trt/engine/`

## Licensing Considerations

When developing with FLUX, be aware of the licensing terms. The FLUX.1 [dev] models are available under the FLUX.1 [dev] Non-Commercial License, which restricts usage to non-commercial purposes.

Review the full license in [model_licenses/LICENSE-FLUX1-dev]() before distributing or extending the models.

For commercial use or extensions, contact Black Forest Labs at info@blackforestlabs.ai as specified in the license.

Sources: [model_licenses/LICENSE-FLUX1-dev:1-42]()

---

