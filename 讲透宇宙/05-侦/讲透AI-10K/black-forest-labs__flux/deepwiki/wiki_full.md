# Page: FLUX Image Generation System Overview

# FLUX Image Generation System Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pyproject.toml](pyproject.toml)

</details>



**Purpose**: This document provides a high-level introduction to the FLUX image generation system, explaining what it is, its core capabilities, model variants, and licensing structure. For detailed information about specific subsystems, see: installation and setup ([#1.2](#1.2)), user interfaces ([#2](#2)), model-specific usage guides ([#3](#3)), and technical architecture ([#4](#4)).

**Scope**: This page covers the conceptual understanding of FLUX as a system. It does not cover implementation details, deployment instructions, or usage tutorials—those are documented in their respective sections.

## What is FLUX?

FLUX is an inference codebase for generating and editing images using rectified flow transformer models developed by Black Forest Labs. The system provides a suite of 12-billion parameter models optimized for different image generation tasks, from basic text-to-image generation to specialized capabilities like structural conditioning, inpainting, and context-aware editing.

The codebase is designed as a minimal inference implementation that:
- Runs locally on consumer hardware (with CPU offloading support)
- Supports both standard PyTorch and optimized TensorRT backends
- Provides multiple user interfaces (CLI, web UIs, programmatic APIs)
- Integrates with the HuggingFace ecosystem for model distribution
- Implements commercial usage tracking for licensing compliance

**Sources**: [README.md:1-8](), [pyproject.toml:1-11]()

## Core Capabilities

FLUX supports six primary image generation and manipulation tasks, each implemented by specialized model variants:

| Capability | Description | Model Variants | Primary Use Cases |
|------------|-------------|----------------|-------------------|
| **Text-to-Image** | Generate images from text descriptions | schnell, dev, krea | Creative content generation, prototyping |
| **Structural Conditioning** | Guide generation with edge/depth maps | Canny (full/LoRA), Depth (full/LoRA) | Precise control over composition, pose transfer |
| **Inpainting/Outpainting** | Fill or extend image regions | Fill | Object removal, background extension |
| **Image Editing** | Context-aware modification | Kontext | Text-guided editing, style transfer |
| **Image Variation** | Generate variations from reference | Redux | Explore design alternatives |
| **Image-to-Image** | Transform existing images | dev, schnell (via conditioning) | Style transfer, refinement |

Each capability is implemented through the core sampling pipeline in [src/flux/sampling.py](), with specialized preparation functions for different conditioning modes.

**Sources**: [README.md:33-48]()

## System Architecture Overview

The following diagram maps the high-level system components to their corresponding code modules:

```mermaid
graph TB
    subgraph "User Layer"
        CLI["CLI Interface<br/><code>flux.cli</code><br/><code>python -m flux</code>"]
        GradioUI["Gradio Web UI<br/><code>demo_gr.py</code>"]
        StreamlitUI["Streamlit UIs<br/><code>demo_st.py</code><br/><code>demo_st_fill.py</code>"]
    end
    
    subgraph "Core Inference Engine"
        Sampling["Sampling Module<br/><code>flux.sampling</code><br/>Functions: prepare, denoise, unpack"]
        Utils["Utility Module<br/><code>flux.util</code><br/>Model loading & configs"]
    end
    
    subgraph "Model Layer"
        FluxModel["Flux Transformer<br/><code>flux.model.Flux</code><br/>12B parameters"]
        LoraWrapper["LoRA Adapter<br/><code>flux.model.FluxLoraWrapper</code>"]
        AutoEncoder["AutoEncoder<br/><code>flux.model.AutoEncoder</code><br/>Latent compression"]
    end
    
    subgraph "Text Encoders"
        T5["T5-XXL Encoder<br/>google/t5-v1_1-xxl"]
        CLIP["CLIP Encoder<br/>openai/clip"]
    end
    
    subgraph "Backend Layer"
        PyTorchBackend["PyTorch Backend<br/>torch==2.6.0"]
        TensorRTBackend["TensorRT Backend<br/><code>flux.tensorrt_backend</code><br/>Precision: BF16/FP8/FP4"]
    end
    
    subgraph "External Resources"
        HFHub["HuggingFace Hub<br/>Model distribution"]
        LocalCache["Local Cache<br/>checkpoints/ directory"]
    end
    
    CLI --> Sampling
    GradioUI --> Sampling
    StreamlitUI --> Sampling
    
    Sampling --> Utils
    Sampling --> FluxModel
    
    Utils --> T5
    Utils --> CLIP
    Utils --> AutoEncoder
    
    FluxModel --> LoraWrapper
    
    FluxModel --> PyTorchBackend
    FluxModel --> TensorRTBackend
    
    Utils --> HFHub
    HFHub --> LocalCache
    Utils --> LocalCache
```

**Key architectural principles**:

1. **Separation of concerns**: User interfaces are decoupled from the inference engine, which is decoupled from model implementation
2. **Backend flexibility**: Models can run on either PyTorch or TensorRT without code changes
3. **Modular conditioning**: Different model variants share the same core transformer, differentiated by conditioning strategies in the `prepare_*` functions
4. **Lazy loading**: Models and components are loaded on-demand to minimize memory footprint

**Sources**: [README.md:1-18](), [pyproject.toml:11-31]()

## Model Variants

FLUX provides ten distinct model variants organized into three licensing tiers:

### Licensing and Model Taxonomy

```mermaid
graph TB
    FLUX["FLUX Model Family<br/>12B parameter transformers"]
    
    subgraph "Apache 2.0 - Commercial Use"
        Schnell["FLUX.1 schnell<br/>HF: black-forest-labs/FLUX.1-schnell<br/>4 steps, fast inference"]
    end
    
    subgraph "Non-Commercial License"
        Dev["FLUX.1 dev<br/>HF: black-forest-labs/FLUX.1-dev<br/>50 steps, high quality"]
        
        Krea["FLUX.1 Krea dev<br/>HF: black-forest-labs/FLUX.1-Krea-dev<br/>Aesthetic photography"]
        
        CannyFull["FLUX.1 Canny dev<br/>HF: black-forest-labs/FLUX.1-Canny-dev<br/>Full model, edge conditioning"]
        
        DepthFull["FLUX.1 Depth dev<br/>HF: black-forest-labs/FLUX.1-Depth-dev<br/>Full model, depth conditioning"]
        
        CannyLoRA["FLUX.1 Canny dev LoRA<br/>HF: black-forest-labs/FLUX.1-Canny-dev-lora<br/>Adapter for dev base"]
        
        DepthLoRA["FLUX.1 Depth dev LoRA<br/>HF: black-forest-labs/FLUX.1-Depth-dev-lora<br/>Adapter for dev base"]
        
        Fill["FLUX.1 Fill dev<br/>HF: black-forest-labs/FLUX.1-Fill-dev<br/>384-channel input, inpainting"]
        
        Kontext["FLUX.1 Kontext dev<br/>HF: black-forest-labs/FLUX.1-Kontext-dev<br/>Context-aware editing"]
        
        Redux["FLUX.1 Redux dev<br/>HF: black-forest-labs/FLUX.1-Redux-dev<br/>Adapter for dev/schnell"]
    end
    
    FLUX --> Schnell
    FLUX --> Dev
    FLUX --> Krea
    FLUX --> CannyFull
    FLUX --> DepthFull
    FLUX --> CannyLoRA
    FLUX --> DepthLoRA
    FLUX --> Fill
    FLUX --> Kontext
    FLUX --> Redux
    
    Dev -.."base model"..-> CannyLoRA
    Dev -.."base model"..-> DepthLoRA
    Dev -.."base model"..-> Redux
    Schnell -.."base model"..-> Redux
```

### Model Variant Specifications

| Model | Type | License | Speed | Quality | Special Features |
|-------|------|---------|-------|---------|------------------|
| **schnell** | Base T2I | Apache 2.0 | 4 steps | Good | Commercial use permitted |
| **dev** | Base T2I | Non-commercial | 50 steps | Excellent | Base for adapters |
| **Krea dev** | Base T2I | Non-commercial | 50 steps | Excellent | Photography-optimized |
| **Canny dev** | Control (full) | Non-commercial | 50 steps | Excellent | Edge map conditioning |
| **Depth dev** | Control (full) | Non-commercial | 50 steps | Excellent | Depth map conditioning |
| **Canny dev LoRA** | Control (adapter) | Non-commercial | 50 steps | Excellent | Requires dev base |
| **Depth dev LoRA** | Control (adapter) | Non-commercial | 50 steps | Excellent | Requires dev base |
| **Fill dev** | Specialized | Non-commercial | 50 steps | Excellent | 384-channel architecture |
| **Kontext dev** | Specialized | Non-commercial | 50 steps | Excellent | Sequence concatenation |
| **Redux dev** | Adapter | Non-commercial | Varies | Excellent | Works with dev/schnell |

**Model selection guidelines**:
- Use **schnell** for rapid prototyping or commercial applications without licensing
- Use **dev** for high-quality non-commercial work
- Use **LoRA variants** (Canny/Depth) to save disk space (~1.6GB vs ~24GB for full models)
- Use **Fill** for precise inpainting tasks
- Use **Kontext** for complex editing operations
- Use **Redux** for variation generation

**Sources**: [README.md:33-48]()

## Licensing Structure

FLUX implements a tiered licensing model that balances open research with commercial viability:

### License Types

| License | Models | Commercial Use | Usage Tracking | Key Restrictions |
|---------|--------|----------------|----------------|------------------|
| **Apache 2.0** | schnell, AutoEncoder | ✅ Permitted | ❌ Not required | Standard open source terms |
| **FLUX.1-dev Non-Commercial** | dev, Krea, Control, Fill, Kontext, Redux | ❌ Prohibited | ✅ Required if licensed | Research, personal, non-commercial only |
| **Commercial License** | All dev models | ✅ Permitted | ✅ Required | Monthly fee, usage reporting via API |

### Commercial Usage Requirements

Organizations using dev-licensed models commercially must:

1. **Obtain a commercial license** from https://bfl.ai/pricing/licensing
2. **Set the `BFL_API_KEY` environment variable** for authentication
3. **Enable usage tracking** via the `--track_usage` CLI flag or programmatic equivalent
4. **Report usage monthly** through the automated tracking system

The tracking implementation is in [src/flux/util.py]() with the `track_usage_via_api()` function. When enabled, it reports generation counts to BFL's licensing infrastructure.

**Example with tracking**:
```bash
export BFL_API_KEY="your_api_key_here"
python -m flux kontext --track_usage --prompt "your prompt"
```

**Sources**: [README.md:56-87](), [model_licenses/]()

## Data Flow: Code Entity Mapping

The following diagram maps the image generation pipeline to specific code functions and classes:

```mermaid
graph LR
    subgraph "Input Processing"
        TextInput["User Text Prompt"]
        ImageInput["Optional Image Input"]
        
        T5Tokenize["T5EncoderModel<br/>transformers library"]
        CLIPTokenize["CLIPTextModel<br/>transformers library"]
    end
    
    subgraph "Preparation - flux.sampling"
        PrepareBase["prepare()<br/>Line ~90-125"]
        PrepareControl["prepare_control()<br/>Line ~227-268"]
        PrepareFill["prepare_fill()<br/>Line ~270-322"]
        PrepareKontext["prepare_kontext()<br/>Line ~324-377"]
        PrepareRedux["prepare_redux()<br/>Line ~379-432"]
    end
    
    subgraph "Noise Scheduling"
        GetNoise["get_noise()<br/>Line ~35-48"]
        GetSchedule["get_schedule()<br/>Line ~51-64"]
        TimeShift["time_shift()<br/>Line ~67-77"]
    end
    
    subgraph "Denoising - flux.sampling"
        DenoiseLoop["denoise()<br/>Line ~128-222<br/>Iterative refinement"]
        FluxForward["model.forward()<br/>flux.model.Flux<br/>Line ~264-304"]
    end
    
    subgraph "Post-processing - flux.util"
        UnpackFunc["unpack()<br/>Line ~225-233"]
        AEDecode["ae.decode()<br/>flux.model.AutoEncoder<br/>Line ~106-112"]
        Watermark["embed_watermark()<br/>Line ~197-207"]
        SaveImage["save_image()<br/>Line ~210-235"]
    end
    
    TextInput --> T5Tokenize
    TextInput --> CLIPTokenize
    ImageInput --> PrepareControl
    ImageInput --> PrepareFill
    ImageInput --> PrepareKontext
    ImageInput --> PrepareRedux
    
    T5Tokenize --> PrepareBase
    CLIPTokenize --> PrepareBase
    
    PrepareBase --> DenoiseLoop
    PrepareControl --> DenoiseLoop
    PrepareFill --> DenoiseLoop
    PrepareKontext --> DenoiseLoop
    PrepareRedux --> DenoiseLoop
    
    GetNoise --> DenoiseLoop
    GetSchedule --> TimeShift
    TimeShift --> DenoiseLoop
    
    DenoiseLoop --> FluxForward
    FluxForward --> DenoiseLoop
    
    DenoiseLoop --> UnpackFunc
    UnpackFunc --> AEDecode
    AEDecode --> Watermark
    Watermark --> SaveImage
```

**Pipeline stages**:

1. **Input Processing**: Text prompts are encoded by T5 (semantic) and CLIP (visual-text alignment)
2. **Preparation**: One of five `prepare_*()` functions combines embeddings based on the model variant and conditioning type
3. **Noise Scheduling**: Initial latent noise is generated, and timesteps are scheduled with optional shifting
4. **Denoising**: The `denoise()` function iteratively refines latents through the Flux transformer
5. **Post-processing**: Latents are unpacked, decoded to pixel space, watermarked, and saved with metadata

Each model variant uses the same core denoising loop but different preparation strategies to handle specialized conditioning inputs.

**Sources**: [src/flux/sampling.py](), [src/flux/model.py](), [src/flux/util.py]()

## Key Technical Characteristics

### Model Architecture
- **Parameter count**: 12 billion parameters across all variants
- **Architecture**: Rectified flow transformer with dual-stream (DoubleStreamBlock) and single-stream (SingleStreamBlock) processing
- **Latent space**: 16-channel latent representation (except Fill: 384 channels)
- **Resolution**: Native 1024×1024, supports arbitrary resolutions via packing

### Text Encoding
- **T5-XXL**: 4.7B parameter encoder for semantic understanding
- **CLIP**: Visual-text alignment and pooled embeddings
- **Combined embedding**: T5 provides per-token features, CLIP provides global context

### Inference Performance
- **schnell**: 4 denoising steps (~1-2 seconds on high-end GPUs)
- **dev models**: 50 steps (~10-20 seconds on high-end GPUs)
- **TensorRT optimization**: 2-4× speedup with FP8/FP4 quantization
- **Memory footprint**: 
  - Full model: ~24GB GPU memory
  - With CPU offloading: ~12GB GPU memory
  - LoRA adapters: ~1.6GB additional

### Content Safety
All dev-licensed models include mandatory NSFW classification via [src/flux/util.py]() to comply with license terms. The classifier runs automatically during image saving.

**Sources**: [README.md:1-111](), [src/flux/model.py]()

## Usage Patterns

FLUX supports multiple usage patterns for different user needs:

### Command-Line Interface
The primary interface for scripting and automation:
```bash
python -m flux t2i --prompt "a cat"
python -m flux control --control-image edge.png --control-mode canny
python -m flux fill --image input.png --mask mask.png
python -m flux kontext --image input.png --prompt "edit instruction"
python -m flux redux --image reference.png --prompt "variation prompt"
```

Detailed documentation: [CLI Interface](#2.1)

### Web Interfaces
Interactive demos for exploration:
- **Gradio**: Feature-complete UI with all model variants
- **Streamlit**: Specialized UIs for T2I and Fill with canvas-based editing

Detailed documentation: [Web Interfaces](#2.2, #2.3)

### Programmatic Access
Direct Python integration for custom workflows:
```python
from flux.sampling import prepare, denoise, unpack
from flux.util import load_models, configs

# Load models
model, ae, t5, clip = load_models(configs["flux-dev"])

# Generate image
# ... (full implementation in sampling module)
```

Detailed documentation: [Python API](#2.4)

### Commercial API
Cloud-hosted inference with pro-tier models:
- **BFL API**: docs.bfl.ai
- **Third-party**: Replicate, fal.ai, etc.

**Sources**: [README.md:1-111](), [src/flux/cli.py]()

## Integration Points

FLUX integrates with the broader ML ecosystem through:

1. **HuggingFace Hub**: Automatic model download via `huggingface_hub` library
2. **Diffusers Library**: Compatible with `FluxPipeline` for standardized interface
3. **ComfyUI**: Node-based workflow support (community-maintained)
4. **ONNX Export**: TensorRT optimization via ONNX intermediate format
5. **Environment Variables**: Flexible configuration via `FLUX_MODEL`, `FLUX_AE`, `FLUX_LORA`, etc.

For detailed integration instructions, see [Python API Integration](#2.4) and [TensorRT Optimization](#4.5).

**Sources**: [README.md:1-18](), [pyproject.toml:11-49]()

## Next Steps

- **New users**: Start with [Installation and Setup](#1.2) followed by [Text-to-Image Generation](#3.1)
- **Developers**: Review [System Architecture](#1.1) and [Core Components](#4) for technical details
- **Commercial users**: Review [Licensing Requirements](#5) before deployment
- **Power users**: Explore [TensorRT Optimization](#4.5) for performance tuning

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yaml](.github/workflows/ci.yaml)
- [README.md](README.md)
- [model_licenses/LICENSE-FLUX1-dev](model_licenses/LICENSE-FLUX1-dev)
- [src/flux/__init__.py](src/flux/__init__.py)
- [src/flux/model.py](src/flux/model.py)
- [src/flux/sampling.py](src/flux/sampling.py)

</details>



This document explains the high-level architecture of the FLUX image generation system, focusing on component relationships, data flow, and the separation between inference code and model weights. It covers the layered architecture, key subsystems, and how different parts interact.

For detailed information about specific model variants and their capabilities, see [Model Variants and Capabilities](#3). For implementation details of individual components, see [Core Components and Architecture](#4). For installation and environment setup, see [Installation and Setup](#1.2).

## High-Level Component Architecture

The FLUX system is organized into five primary layers: user interfaces, inference engine, model components, external resources, and commercial infrastructure. This separation enables flexible deployment across different use cases while maintaining a consistent core.

### System Layer Overview

```mermaid
graph TB
    subgraph UserInterfaces["User Interface Layer"]
        CLI["flux CLI<br/>python -m flux"]
        GradioDemo["demo_gr.py<br/>Gradio web UI"]
        StreamlitT2I["demo_st.py<br/>Streamlit T2I"]
        StreamlitFill["demo_st_fill.py<br/>Streamlit Fill"]
    end
    
    subgraph InferenceEngine["Core Inference Engine"]
        Sampling["flux.sampling module<br/>prepare(), denoise(), unpack()"]
        Util["flux.util module<br/>load_*() functions"]
        ModelCore["flux.model module<br/>Flux class, FluxLoraWrapper class"]
    end
    
    subgraph ModelComponents["Model Components"]
        TextEncoders["Text Encoders<br/>HFEmbedder for T5 & CLIP"]
        AE["AutoEncoder<br/>encoder/decoder/DiagonalGaussian"]
        ImageEncoders["Image Encoders<br/>CannyImageEncoder<br/>DepthImageEncoder<br/>ReduxImageEncoder"]
        NSFW["NSFW Classifier<br/>Content filtering"]
    end
    
    subgraph ExternalResources["External Resources"]
        HF["HuggingFace Hub<br/>Model distribution"]
        LocalCache["checkpoints/ directory<br/>Local model cache"]
        EnvVars["Environment Variables<br/>FLUX_MODEL, FLUX_AE, etc."]
    end
    
    subgraph CommercialInfra["Commercial Infrastructure"]
        UsageTracking["track_usage_via_api()<br/>BFL_API_KEY"]
        Licensing["bfl.ai licensing<br/>Commercial contracts"]
    end
    
    CLI --> Sampling
    GradioDemo --> Sampling
    StreamlitT2I --> Sampling
    StreamlitFill --> Sampling
    
    Sampling --> ModelCore
    Sampling --> Util
    Util --> TextEncoders
    Util --> AE
    Util --> ImageEncoders
    Util --> NSFW
    
    Util --> HF
    Util --> LocalCache
    Util --> EnvVars
    HF -.auto-download.-> LocalCache
    
    CLI --> UsageTracking
    UsageTracking --> Licensing
```

**Sources:** [README.md:1-110](), [src/flux/sampling.py:1-365](), [src/flux/model.py:1-144]()

### Model Variant Distribution

The FLUX family consists of 10 distinct model variants, each stored as separate weight files while sharing the same inference codebase:

| Model Name | Purpose | Channels | License | HuggingFace Repo |
|------------|---------|----------|---------|------------------|
| **FLUX.1 schnell** | Fast text-to-image (4 steps) | 64 in/64 out | Apache 2.0 | black-forest-labs/FLUX.1-schnell |
| **FLUX.1 dev** | High-quality text-to-image (50 steps) | 64 in/64 out | Non-Commercial | black-forest-labs/FLUX.1-dev |
| **FLUX.1 Krea dev** | Photography-focused text-to-image | 64 in/64 out | Non-Commercial | black-forest-labs/FLUX.1-Krea-dev |
| **FLUX.1 Canny dev** | Edge-guided generation (full model) | 128 in/64 out | Non-Commercial | black-forest-labs/FLUX.1-Canny-dev |
| **FLUX.1 Depth dev** | Depth-guided generation (full model) | 128 in/64 out | Non-Commercial | black-forest-labs/FLUX.1-Depth-dev |
| **FLUX.1 Canny dev LoRA** | Edge-guided (LoRA adapter) | N/A (adapter) | Non-Commercial | black-forest-labs/FLUX.1-Canny-dev-lora |
| **FLUX.1 Depth dev LoRA** | Depth-guided (LoRA adapter) | N/A (adapter) | Non-Commercial | black-forest-labs/FLUX.1-Depth-dev-lora |
| **FLUX.1 Fill dev** | Inpainting/Outpainting | 384 in/64 out | Non-Commercial | black-forest-labs/FLUX.1-Fill-dev |
| **FLUX.1 Kontext dev** | Context-aware image editing | 64 in/64 out | Non-Commercial | black-forest-labs/FLUX.1-Kontext-dev |
| **FLUX.1 Redux dev** | Image variation (adapter) | N/A (adapter) | Non-Commercial | black-forest-labs/FLUX.1-Redux-dev |

All models share the same `Flux` class architecture defined in [src/flux/model.py:34-121]() but differ in their channel configurations (`FluxParams.in_channels`, `FluxParams.out_channels`) and trained weights.

**Sources:** [README.md:33-50](), [model_licenses/LICENSE-FLUX1-dev:1-55]()

## Separation of Inference Code and Model Weights

A key architectural principle in FLUX is the clean separation between inference code (Python implementation) and model weights (trained parameters). This separation enables:

1. **Code Distribution**: The inference code is distributed via GitHub and PyPI
2. **Weight Distribution**: Model weights are distributed via HuggingFace Hub
3. **Independent Updates**: Code can be updated without re-downloading weights
4. **Storage Flexibility**: Weights can be cached locally in `checkpoints/` directory
5. **Environment Override**: Users can specify custom weight paths via environment variables

### Code and Weights Relationship

```mermaid
graph TB
    subgraph InferenceCode["Inference Code (GitHub/PyPI)"]
        FluxClass["Flux class<br/>src/flux/model.py:34-121"]
        FluxParams["FluxParams dataclass<br/>src/flux/model.py:17-32"]
        SamplingFunctions["sampling functions<br/>src/flux/sampling.py"]
        UtilityFunctions["utility functions<br/>src/flux/util.py"]
    end
    
    subgraph WeightDistribution["Model Weights (HuggingFace Hub)"]
        SchnellWeights["FLUX.1-schnell<br/>flux1-schnell.safetensors"]
        DevWeights["FLUX.1-dev<br/>flux1-dev.safetensors"]
        ControlWeights["Control models<br/>flux1-canny-dev.safetensors<br/>flux1-depth-dev.safetensors"]
        SpecializedWeights["Specialized models<br/>flux1-fill-dev.safetensors<br/>flux1-kontext-dev.safetensors"]
        AdapterWeights["Adapters<br/>*.lora.safetensors<br/>flux1-redux-dev.safetensors"]
    end
    
    subgraph LoadingMechanism["Loading Mechanism"]
        LoadFlow["load_flow_model()<br/>src/flux/util.py"]
        LoadT5["load_t5()<br/>src/flux/util.py"]
        LoadCLIP["load_clip()<br/>src/flux/util.py"]
        LoadAE["load_ae()<br/>src/flux/util.py"]
        CheckpointPath["get_checkpoint_path()<br/>src/flux/util.py"]
    end
    
    subgraph LocalStorage["Local Storage"]
        CheckpointsDir["checkpoints/ directory<br/>~50-100GB per model"]
        EnvOverrides["Environment variables<br/>FLUX_MODEL<br/>FLUX_AE<br/>FLUX_LORA<br/>FLUX_REDUX"]
    end
    
    FluxClass -.loads.-> LoadFlow
    SamplingFunctions -.uses.-> FluxClass
    
    LoadFlow --> CheckpointPath
    LoadT5 --> CheckpointPath
    LoadCLIP --> CheckpointPath
    LoadAE --> CheckpointPath
    
    CheckpointPath --> CheckpointsDir
    CheckpointPath --> EnvOverrides
    
    SchnellWeights -.downloaded to.-> CheckpointsDir
    DevWeights -.downloaded to.-> CheckpointsDir
    ControlWeights -.downloaded to.-> CheckpointsDir
    SpecializedWeights -.downloaded to.-> CheckpointsDir
    AdapterWeights -.downloaded to.-> CheckpointsDir
    
    EnvOverrides -.overrides.-> CheckpointPath
```

The `FluxParams` configuration [src/flux/model.py:17-32]() defines the architecture (number of layers, hidden dimensions, etc.), while the actual trained parameters are loaded from `.safetensors` files. This means the same `Flux` class can load different model variants by simply pointing to different weight files, as long as the `FluxParams` configuration matches.

**Sources:** [README.md:33-50](), [src/flux/model.py:17-32](), [src/flux/model.py:34-121]()

## Core Inference Pipeline

The inference pipeline consists of three main stages: preparation, denoising, and unpacking. Each stage is implemented as a standalone function in [src/flux/sampling.py]().

### Sampling Pipeline Architecture

```mermaid
graph LR
    subgraph InputStage["Input Stage"]
        TextPrompt["text prompt"]
        OptionalImage["optional image<br/>(for control/fill/redux)"]
        GenParams["generation parameters<br/>width, height, steps, guidance"]
    end
    
    subgraph PreparationStage["Preparation Stage (prepare_* functions)"]
        prepare["prepare()<br/>src/flux/sampling.py:36-68"]
        prepareControl["prepare_control()<br/>src/flux/sampling.py:70-105"]
        prepareFill["prepare_fill()<br/>src/flux/sampling.py:107-158"]
        prepareRedux["prepare_redux()<br/>src/flux/sampling.py:160-208"]
        prepareKontext["prepare_kontext()<br/>src/flux/sampling.py:210-275"]
    end
    
    subgraph DenoisingStage["Denoising Stage"]
        getNoise["get_noise()<br/>src/flux/sampling.py:17-34"]
        getSchedule["get_schedule()<br/>src/flux/sampling.py:289-306"]
        denoise["denoise()<br/>src/flux/sampling.py:308-354"]
        FluxForward["model.forward()<br/>src/flux/model.py:84-119"]
    end
    
    subgraph UnpackingStage["Unpacking Stage"]
        unpack["unpack()<br/>src/flux/sampling.py:356-365"]
        aeDecode["ae.decode()<br/>AutoEncoder"]
        postProcess["embed_watermark()<br/>NSFW check<br/>save_image()"]
    end
    
    TextPrompt --> prepare
    TextPrompt --> prepareControl
    TextPrompt --> prepareFill
    TextPrompt --> prepareRedux
    TextPrompt --> prepareKontext
    
    OptionalImage --> prepareControl
    OptionalImage --> prepareFill
    OptionalImage --> prepareRedux
    OptionalImage --> prepareKontext
    
    prepare --> denoise
    prepareControl --> denoise
    prepareFill --> denoise
    prepareRedux --> denoise
    prepareKontext --> denoise
    
    GenParams --> getNoise
    GenParams --> getSchedule
    getNoise --> denoise
    getSchedule --> denoise
    
    denoise --> FluxForward
    FluxForward -.iterative.-> FluxForward
    
    denoise --> unpack
    unpack --> aeDecode
    aeDecode --> postProcess
```

### Prepare Function Variants

Each `prepare_*()` function handles a specific conditioning mode by encoding inputs and assembling them into the format expected by the `Flux` model:

| Function | Purpose | Special Processing | Output Fields |
|----------|---------|-------------------|---------------|
| `prepare()` | Base text-to-image | Text encoding only | `img`, `img_ids`, `txt`, `txt_ids`, `vec` |
| `prepare_control()` | Canny/Depth conditioning | Encodes control image via `CannyImageEncoder` or `DepthImageEncoder` | Adds `img_cond` (channel concatenation) |
| `prepare_fill()` | Inpainting/Outpainting | Encodes image+mask via `AutoEncoder` | Adds `img_cond` (384 channels) |
| `prepare_redux()` | Image variation | Encodes image via `ReduxImageEncoder` | Concatenates to `txt` (sequence) |
| `prepare_kontext()` | Context-aware editing | Encodes context image via `AutoEncoder` | Adds `img_cond_seq`, `img_cond_seq_ids` |

The key difference between conditioning modes is **where** the conditioning information is injected:

- **Channel concatenation** (`img_cond`): Control/Fill models receive extra channels alongside the noisy image
- **Sequence concatenation** (`img_cond_seq`): Kontext receives the context image as additional sequence tokens
- **Text concatenation**: Redux concatenates image embeddings to the text sequence

**Sources:** [src/flux/sampling.py:36-275](), [src/flux/sampling.py:308-354](), [src/flux/sampling.py:356-365]()

## Detailed Data Flow Through Components

The following diagram shows how data flows through the system from user input to final image, with specific function calls and data transformations at each stage.

### End-to-End Data Flow

```mermaid
graph TB
    subgraph UserInput["User Input"]
        Prompt["text prompt string"]
        Image["optional image file"]
        Params["width, height, num_steps<br/>guidance, seed"]
    end
    
    subgraph TextEncoding["Text Encoding (flux.util)"]
        T5Call["t5(prompt)<br/>HFEmbedder"]
        CLIPCall["clip(prompt)<br/>HFEmbedder"]
        T5Output["T5 embeddings<br/>shape: (bs, seq_len, 4096)"]
        CLIPOutput["CLIP embeddings<br/>shape: (bs, 768)"]
    end
    
    subgraph ImageEncoding["Image Encoding (conditional)"]
        AEEncode["ae.encode(img)<br/>AutoEncoder"]
        CannyEncode["canny_encoder(img)<br/>CannyImageEncoder"]
        DepthEncode["depth_encoder(img)<br/>DepthImageEncoder"]
        ReduxEncode["redux_encoder(img)<br/>ReduxImageEncoder"]
        LatentOutput["latent tensor<br/>shape: (bs, 16, h, w)"]
    end
    
    subgraph NoiseInit["Noise Initialization"]
        GetNoiseCall["get_noise(num_samples, height, width, device, dtype, seed)"]
        NoiseOutput["initial latent noise<br/>shape: (bs, 16, 2*ceil(h/16), 2*ceil(w/16))"]
    end
    
    subgraph Preparation["Prepare Stage"]
        PrepareCall["prepare() or prepare_control()<br/>or prepare_fill() or prepare_redux()<br/>or prepare_kontext()"]
        PackLatents["rearrange latents<br/>pack 2x2 patches"]
        AssembleDict["assemble dict with keys:<br/>img, img_ids, txt, txt_ids, vec<br/>optional: img_cond, img_cond_seq"]
    end
    
    subgraph Denoising["Denoising Loop (denoise function)"]
        ScheduleCall["get_schedule(num_steps, image_seq_len)"]
        IterativeLoop["for t_curr, t_prev in timesteps:<br/>  pred = model(img, img_ids, txt, txt_ids, vec, t_vec)<br/>  img = img + (t_prev - t_curr) * pred"]
        FluxModel["Flux.forward()<br/>src/flux/model.py:84-119"]
    end
    
    subgraph FluxForwardPass["Inside Flux.forward()"]
        ImgIn["img_in(img)<br/>Linear projection"]
        TimeVecIn["time_in + vector_in + guidance_in<br/>MLP embeddings"]
        TxtIn["txt_in(txt)<br/>Linear projection"]
        PosEnc["pe_embedder(ids)<br/>Positional encoding"]
        DoubleBlocks["for block in double_blocks:<br/>  img, txt = block(img, txt, vec, pe)"]
        SingleBlocks["for block in single_blocks:<br/>  img = block(img, vec, pe)"]
        FinalLayer["final_layer(img, vec)"]
    end
    
    subgraph Unpacking["Unpacking & Decoding"]
        UnpackCall["unpack(x, height, width)"]
        UnpackOutput["rearrange to image shape<br/>shape: (bs, 16, h, w)"]
        AEDecode["ae.decode(latent)"]
        RGBOutput["RGB image<br/>shape: (bs, 3, h, w)"]
    end
    
    subgraph PostProcessing["Post-Processing (flux.util)"]
        Watermark["embed_watermark(img)"]
        NSFWCheck["nsfw_classifier(img)"]
        SaveImage["save_image(img, filename, metadata)"]
    end
    
    Prompt --> T5Call
    Prompt --> CLIPCall
    T5Call --> T5Output
    CLIPCall --> CLIPOutput
    
    Image --> AEEncode
    Image --> CannyEncode
    Image --> DepthEncode
    Image --> ReduxEncode
    AEEncode --> LatentOutput
    
    Params --> GetNoiseCall
    GetNoiseCall --> NoiseOutput
    
    T5Output --> PrepareCall
    CLIPOutput --> PrepareCall
    LatentOutput --> PrepareCall
    NoiseOutput --> PrepareCall
    PrepareCall --> PackLatents
    PackLatents --> AssembleDict
    
    AssembleDict --> IterativeLoop
    Params --> ScheduleCall
    ScheduleCall --> IterativeLoop
    IterativeLoop --> FluxModel
    
    FluxModel --> ImgIn
    FluxModel --> TimeVecIn
    FluxModel --> TxtIn
    FluxModel --> PosEnc
    ImgIn --> DoubleBlocks
    TimeVecIn --> DoubleBlocks
    TxtIn --> DoubleBlocks
    PosEnc --> DoubleBlocks
    DoubleBlocks --> SingleBlocks
    SingleBlocks --> FinalLayer
    
    FinalLayer --> IterativeLoop
    IterativeLoop --> UnpackCall
    UnpackCall --> UnpackOutput
    UnpackOutput --> AEDecode
    AEDecode --> RGBOutput
    
    RGBOutput --> Watermark
    Watermark --> NSFWCheck
    NSFWCheck --> SaveImage
```

**Sources:** [src/flux/sampling.py:17-365](), [src/flux/model.py:84-119]()

## Component Interaction Patterns

The system follows several architectural patterns that enable modularity and extensibility.

### User Interface to Sampling Backend

All user interfaces (CLI, Gradio, Streamlit) ultimately call the same set of functions from `flux.sampling` and `flux.util`. This ensures consistency across different access methods.

```mermaid
graph TB
    subgraph CLILayer["CLI Layer (src/flux/cli.py)"]
        CLIMain["python -m flux"]
        T2ISubcommand["t2i subcommand"]
        ControlSubcommand["control subcommand"]
        FillSubcommand["fill subcommand"]
        ReduxSubcommand["redux subcommand"]
        KontextSubcommand["kontext subcommand"]
    end
    
    subgraph WebUILayer["Web UI Layer"]
        GradioDemo["demo_gr.py<br/>Gradio interface"]
        StreamlitT2I["demo_st.py<br/>Streamlit T2I"]
        StreamlitFill["demo_st_fill.py<br/>Streamlit Fill"]
    end
    
    subgraph UtilityLayer["Utility Layer (src/flux/util.py)"]
        LoadFlowModel["load_flow_model(name, device)"]
        LoadT5["load_t5(device, max_length)"]
        LoadCLIP["load_clip(device)"]
        LoadAE["load_ae(name, device)"]
        LoadControlNet["load_controlnet(name, device)"]
        LoadRedux["load_redux(name, device)"]
    end
    
    subgraph SamplingLayer["Sampling Layer (src/flux/sampling.py)"]
        PrepareVariants["prepare*() functions"]
        GetNoise["get_noise()"]
        GetSchedule["get_schedule()"]
        Denoise["denoise()"]
        Unpack["unpack()"]
    end
    
    subgraph ModelLayer["Model Layer"]
        FluxInstance["Flux instance"]
        FluxLoraInstance["FluxLoraWrapper instance"]
        AutoEncoderInstance["AutoEncoder instance"]
        T5Instance["HFEmbedder (T5) instance"]
        CLIPInstance["HFEmbedder (CLIP) instance"]
    end
    
    T2ISubcommand --> LoadFlowModel
    T2ISubcommand --> LoadT5
    T2ISubcommand --> LoadCLIP
    T2ISubcommand --> LoadAE
    
    ControlSubcommand --> LoadFlowModel
    ControlSubcommand --> LoadControlNet
    
    FillSubcommand --> LoadFlowModel
    ReduxSubcommand --> LoadRedux
    KontextSubcommand --> LoadFlowModel
    
    GradioDemo --> LoadFlowModel
    GradioDemo --> LoadT5
    StreamlitT2I --> LoadFlowModel
    StreamlitFill --> LoadFlowModel
    
    LoadFlowModel --> FluxInstance
    LoadFlowModel --> FluxLoraInstance
    LoadT5 --> T5Instance
    LoadCLIP --> CLIPInstance
    LoadAE --> AutoEncoderInstance
    
    FluxInstance --> Denoise
    FluxLoraInstance --> Denoise
    T5Instance --> PrepareVariants
    CLIPInstance --> PrepareVariants
    AutoEncoderInstance --> PrepareVariants
    
    PrepareVariants --> Denoise
    GetNoise --> Denoise
    GetSchedule --> Denoise
    Denoise --> Unpack
```

### Model Loading and Caching Strategy

Model loading follows a three-tier strategy: HuggingFace auto-download, local cache lookup, and environment variable override.

```mermaid
graph TB
    subgraph LoadRequest["Load Request"]
        CallLoadModel["load_flow_model(name='flux-dev', device='cuda')"]
    end
    
    subgraph CheckpointResolution["Checkpoint Path Resolution"]
        GetCheckpointPath["get_checkpoint_path(name, repo_id)"]
        CheckEnv["Check environment variable<br/>FLUX_MODEL"]
        CheckLocal["Check local cache<br/>checkpoints/"]
        DownloadFromHF["Download from HuggingFace<br/>huggingface_hub.hf_hub_download()"]
    end
    
    subgraph ModelInstantiation["Model Instantiation"]
        LoadSafetensors["Load weights from .safetensors file"]
        CreateFlux["Create Flux instance with FluxParams"]
        LoadStateDict["model.load_state_dict(weights)"]
        SetEval["model.eval()"]
        MoveToDevice["model.to(device)"]
    end
    
    subgraph OptionalLoRA["Optional LoRA Loading (if lora_path specified)"]
        CreateLoraWrapper["Create FluxLoraWrapper"]
        LoadLoraWeights["Load LoRA weights"]
        SetLoraScale["set_lora_scale()"]
    end
    
    CallLoadModel --> GetCheckpointPath
    GetCheckpointPath --> CheckEnv
    CheckEnv -- "if set" --> LoadSafetensors
    CheckEnv -- "not set" --> CheckLocal
    CheckLocal -- "found" --> LoadSafetensors
    CheckLocal -- "not found" --> DownloadFromHF
    DownloadFromHF --> LoadSafetensors
    
    LoadSafetensors --> CreateFlux
    CreateFlux --> LoadStateDict
    LoadStateDict --> SetEval
    SetEval --> MoveToDevice
    
    MoveToDevice --> CreateLoraWrapper
    CreateLoraWrapper --> LoadLoraWeights
    LoadLoraWeights --> SetLoraScale
```

The `configs` dictionary in `flux.util` maps model names to their `ModelSpec` configurations, which include repository IDs, parameter configurations, and file paths. This centralized configuration enables adding new model variants without changing the core loading logic.

**Sources:** [src/flux/sampling.py:1-365](), [src/flux/model.py:1-144]()

## Performance and Optimization Layer

The system includes multiple optimization strategies for different deployment scenarios and hardware configurations.

| Optimization Type | Implementation | Configuration | Use Case |
|------------------|----------------|---------------|----------|
| **TensorRT Engines** | `src/flux/trt/` | `pip install -e ".[tensorrt]"` | NVIDIA GPU acceleration |
| **CPU Offloading** | `--offload` flag | Memory management | Limited GPU memory |
| **Mixed Precision** | BF16, FP8, FP4 | TensorRT engines | Faster inference |
| **LoRA Adapters** | `FluxLoraWrapper` | `lora_rank`, `lora_scale` | Memory-efficient fine-tuning |
| **Usage Tracking** | `--track_usage` | `BFL_API_KEY` | Commercial licensing |

```mermaid
graph TB
    subgraph "Memory Management"
        CPUOffload["CPU Offload<br/>--offload flag"]
        GPUMemory["GPU Memory<br/>Shared Memory"]
        ModelPartitioning["Model Partitioning<br/>Component-wise loading"]
    end
    
    subgraph "Hardware Acceleration"
        TensorRTOptimization["TensorRT Optimization<br/>src/flux/trt/"]
        PrecisionModes["Precision Modes<br/>BF16, FP8, FP4"]
        NVIDIARuntime["NVIDIA Runtime<br/>Docker container"]
    end
    
    subgraph "Model Optimization"
        LoRAAdaptation["LoRA Adaptation<br/>FluxLoraWrapper"]
        LinearLoRA["LinearLora<br/>src/flux/modules/lora.py"]
        ScaleControl["Scale Control<br/>set_lora_scale()"]
    end
    
    subgraph "Commercial Integration"
        UsageTracking["Usage Tracking<br/>--track_usage"]
        APIKeyManagement["API Key Management<br/>BFL_API_KEY"]
        LicensingIntegration["Licensing Integration<br/>BFL API"]
    end
    
    CPUOffload --> GPUMemory
    GPUMemory --> ModelPartitioning
    
    TensorRTOptimization --> PrecisionModes
    PrecisionModes --> NVIDIARuntime
    
    LoRAAdaptation --> LinearLoRA
    LinearLoRA --> ScaleControl
    
    UsageTracking --> APIKeyManagement
    APIKeyManagement --> LicensingIntegration
```

**Sources:** [README.md:20-31](), [README.md:55-85](), [src/flux/model.py:122-144](), [.github/workflows/ci.yaml:1-21]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pyproject.toml](pyproject.toml)
- [src/flux/util.py](src/flux/util.py)

</details>



This document covers the installation process for the FLUX inference codebase, including both standard PyTorch setup and optimized TensorRT deployment. It also explains model weight management, environment variable configuration, and HuggingFace authentication requirements. For information about using the installed system, see [Command Line Interface](#2.1), [Gradio Web Interface](#2.2), or [Python API Integration](#2.4).

---

## Prerequisites

The FLUX codebase requires the following system prerequisites:

| Requirement | Specification |
|------------|---------------|
| Python | 3.10 or higher |
| CUDA | Required for GPU inference (NVIDIA GPU) |
| Disk Space | ~50-100GB per model variant |
| RAM | Minimum 32GB recommended |
| VRAM | Minimum 24GB for standard inference |

**Sources:** [pyproject.toml:8](), [README.md:10-18]()

---

## Installation Options

The system supports two installation modes with different complexity and performance characteristics:

```mermaid
graph LR
    User["User"]
    
    subgraph StandardInstall["Standard Installation"]
        StdClone["git clone"]
        StdVenv["python3.10 -m venv"]
        StdPip["pip install -e .[all]"]
    end
    
    subgraph TRTInstall["TensorRT Installation"]
        TRTEnroot["enroot import"]
        TRTCreate["enroot create"]
        TRTStart["enroot start"]
        TRTPip["pip install -e .[tensorrt]"]
    end
    
    subgraph Backends["Inference Backends"]
        PyTorch["PyTorch 2.6.0<br/>Standard inference"]
        TensorRT["TensorRT 10.12.0.36<br/>Optimized inference<br/>BF16/FP8/FP4"]
    end
    
    User --> StdClone
    User --> TRTEnroot
    
    StdClone --> StdVenv
    StdVenv --> StdPip
    StdPip --> PyTorch
    
    TRTEnroot --> TRTCreate
    TRTCreate --> TRTStart
    TRTStart --> TRTPip
    TRTPip --> TensorRT
    
    PyTorch -.slower but simpler.-> User
    TensorRT -.faster but complex.-> User
```

**Diagram: Installation Flow Comparison**

**Sources:** [README.md:10-31](), [pyproject.toml:27-54]()

---

## Standard Installation

Standard installation uses PyTorch as the inference backend. This is the recommended approach for most users.

### Installation Steps

```bash
cd $HOME && git clone https://github.com/black-forest-labs/flux
cd $HOME/flux
python3.10 -m venv .venv
source .venv/bin/activate
pip install -e ".[all]"
```

### Package Dependencies

The `[all]` extra includes all optional dependencies. You can also install specific components:

| Extra | Purpose | Key Dependencies |
|-------|---------|------------------|
| `[torch]` | PyTorch backend | `torch==2.6.0`, `torchvision` |
| `[gradio]` | Gradio web interface | `gradio` |
| `[streamlit]` | Streamlit web interface | `streamlit`, `streamlit-drawable-canvas` |
| `[all]` | All components | Combination of above |

Core dependencies (always installed) include:
- `transformers >= 4.45.2` - For T5 and CLIP tokenizers
- `safetensors` - For model weight loading
- `huggingface-hub` - For model downloads
- `invisible-watermark` - For watermark embedding
- `einops`, `fire`, `requests`, `protobuf` - Utility libraries

**Sources:** [README.md:10-18](), [pyproject.toml:11-54]()

---

## TensorRT Installation

TensorRT installation enables optimized inference with multiple precision options. This requires NVIDIA's PyTorch container and the enroot containerization tool.

### Prerequisites for TensorRT

First, install [enroot](https://github.com/NVIDIA/enroot) following the official installation instructions.

### Installation Steps

```bash
cd $HOME && git clone https://github.com/black-forest-labs/flux
enroot import 'docker://$oauthtoken@nvcr.io#nvidia/pytorch:25.01-py3'
enroot create -n pti2501 nvidia+pytorch+25.01-py3.sqsh
enroot start --rw -m ${PWD}/flux:/workspace/flux -r pti2501
cd flux
pip install -e ".[tensorrt]" --extra-index-url https://pypi.nvidia.com
```

### TensorRT Dependencies

The `[tensorrt]` extra includes specialized dependencies:

| Package | Version | Purpose |
|---------|---------|---------|
| `tensorrt-cu12` | 10.12.0.36 | Core TensorRT library |
| `onnx` | >=1.18.0 | ONNX model format |
| `onnxruntime` | ~1.22.0 | ONNX runtime (CPU) |
| `onnxruntime-gpu` | ~1.22.0 | ONNX runtime (GPU) |
| `onnx-graphsurgeon` | Latest | ONNX graph manipulation |
| `polygraphy` | >=0.49.22 | TensorRT debugging |
| `opencv-python-headless` | 4.8.0.74 | Image processing |

**Sources:** [README.md:20-31](), [pyproject.toml:40-49]()

---

## Environment Variables

The system uses environment variables for configuration, model path overrides, and authentication.

```mermaid
graph TB
    subgraph EnvVars["Environment Variables"]
        FLUX_MODEL["FLUX_MODEL<br/>Override main model path"]
        FLUX_AE["FLUX_AE<br/>Override autoencoder path"]
        FLUX_LORA["FLUX_LORA<br/>Override LoRA adapter path"]
        FLUX_REDUX["FLUX_REDUX<br/>Override Redux adapter path"]
        HF_TOKEN["HF_TOKEN<br/>HuggingFace authentication"]
        BFL_API_KEY["BFL_API_KEY<br/>Usage tracking (commercial)"]
        TRT_ENGINE_DIR["TRT_ENGINE_DIR<br/>TensorRT engine cache"]
    end
    
    subgraph Defaults["Default Behavior"]
        CheckpointsDir["checkpoints/ directory"]
        AutoDownload["Automatic download<br/>from HuggingFace"]
        TRTDefault["checkpoints/trt_engines/"]
    end
    
    subgraph CodeUsage["Code Functions"]
        GetCheckpoint["get_checkpoint_path()<br/>src/flux/util.py:64-105"]
        LoadFlowModel["load_flow_model()<br/>src/flux/util.py:657-686"]
        LoadAE["load_ae()<br/>src/flux/util.py:698-711"]
        TrackUsage["track_usage_via_api()<br/>src/flux/util.py:206-241"]
    end
    
    FLUX_MODEL -.overrides.-> GetCheckpoint
    FLUX_AE -.overrides.-> GetCheckpoint
    FLUX_LORA -.overrides.-> GetCheckpoint
    
    GetCheckpoint -.falls back to.-> AutoDownload
    AutoDownload --> CheckpointsDir
    
    HF_TOKEN --> AutoDownload
    BFL_API_KEY --> TrackUsage
    
    TRT_ENGINE_DIR -.overrides.-> TRTDefault
    
    GetCheckpoint --> LoadFlowModel
    GetCheckpoint --> LoadAE
```

**Diagram: Environment Variable System and Code Integration**

### Model Path Override Variables

| Variable | Purpose | Example |
|----------|---------|---------|
| `FLUX_MODEL` | Override main transformer model path | `/path/to/flux1-dev.safetensors` |
| `FLUX_AE` | Override autoencoder model path | `/path/to/ae.safetensors` |
| `FLUX_LORA` | Override LoRA adapter path | `/path/to/lora.safetensors` |
| `FLUX_REDUX` | Override Redux adapter path | `/path/to/redux.safetensors` |

These variables are checked by the `get_checkpoint_path()` function in [src/flux/util.py:64-105](). If the specified path exists, it is used instead of downloading from HuggingFace.

### Authentication Variables

| Variable | Purpose | Usage |
|----------|---------|-------|
| `HF_TOKEN` | HuggingFace authentication token | Required for gated models (FLUX.1-dev variants) |
| `BFL_API_KEY` | Black Forest Labs API key | Required for commercial usage tracking |

The `HF_TOKEN` is used by `ensure_hf_auth()` in [src/flux/util.py:27-42](). The `BFL_API_KEY` is required when using `--track_usage` flag for commercial licensing compliance.

### Infrastructure Variables

| Variable | Purpose | Default |
|----------|---------|---------|
| `TRT_ENGINE_DIR` | TensorRT engine cache directory | `checkpoints/trt_engines/` |

This is set in [src/flux/util.py:23]() and used by the TensorRT engine system.

**Sources:** [src/flux/util.py:19-24](), [src/flux/util.py:64-105](), [README.md:68-70]()

---

## Model Weight Management

The system implements automatic model downloading with caching, manual path overrides, and authentication handling.

```mermaid
graph TB
    subgraph UserRequest["User Request"]
        CLIRequest["CLI: python -m flux t2i<br/>--name flux-dev"]
        APIRequest["Python: load_flow_model('flux-dev')"]
    end
    
    subgraph PathResolution["Path Resolution Flow"]
        CheckEnv["Check FLUX_MODEL env var<br/>src/flux/util.py:66-69"]
        EnvExists{"Path<br/>exists?"}
        UseEnv["Use environment path"]
        
        CheckCache["Check checkpoints/<br/>safe_repo_name/<br/>filename"]
        CacheExists{"File<br/>exists?"}
        UseCache["Use cached file"]
        
        NeedDownload["Need to download"]
    end
    
    subgraph Authentication["HuggingFace Authentication"]
        CheckAuth["ensure_hf_auth()<br/>src/flux/util.py:27-42"]
        HasToken{"HF_TOKEN<br/>or cached?"}
        TryDownload["Try hf_hub_download()"]
        IsGated{"Gated<br/>repo error?"}
        PromptAuth["prompt_for_hf_auth()<br/>Interactive login"]
        AuthSuccess{"Success?"}
        RetryDownload["Retry download"]
        AuthFail["Raise RuntimeError"]
    end
    
    subgraph LocalStorage["Local Storage"]
        CheckpointsDir["checkpoints/<br/>black-forest-labs_FLUX.1-dev/<br/>flux1-dev.safetensors"]
        TRTEngines["checkpoints/trt_engines/<br/>Compiled TRT engines"]
    end
    
    CLIRequest --> CheckEnv
    APIRequest --> CheckEnv
    
    CheckEnv --> EnvExists
    EnvExists -->|Yes| UseEnv
    EnvExists -->|No| CheckCache
    
    CheckCache --> CacheExists
    CacheExists -->|Yes| UseCache
    CacheExists -->|No| NeedDownload
    
    NeedDownload --> CheckAuth
    CheckAuth --> HasToken
    HasToken -->|Yes| TryDownload
    HasToken -->|No| PromptAuth
    
    TryDownload --> IsGated
    IsGated -->|No| CheckpointsDir
    IsGated -->|Yes| PromptAuth
    
    PromptAuth --> AuthSuccess
    AuthSuccess -->|Yes| RetryDownload
    AuthSuccess -->|No| AuthFail
    
    RetryDownload --> CheckpointsDir
    
    UseEnv --> LocalStorage
    UseCache --> CheckpointsDir
```

**Diagram: Model Download and Authentication Flow**

### Automatic Download Process

When a model is requested, the system follows this process:

1. **Environment Variable Check**: The `get_checkpoint_path()` function first checks if an environment variable (e.g., `FLUX_MODEL`) points to an existing file [src/flux/util.py:66-75]()

2. **Local Cache Check**: If no environment variable is set, it creates a directory under `checkpoints/` using a safe name derived from the repository ID [src/flux/util.py:77-82]()

3. **Download if Missing**: If the file doesn't exist locally, it downloads from HuggingFace using `hf_hub_download()` [src/flux/util.py:84-103]()

4. **Authentication Handling**: If a gated repository error occurs, it prompts for interactive authentication [src/flux/util.py:90-101]()

### Model Repository Mapping

The `configs` dictionary in [src/flux/util.py:298-613]() maps model names to their specifications:

| Model Name | HuggingFace Repository | Main Weight File |
|------------|----------------------|------------------|
| `flux-dev` | `black-forest-labs/FLUX.1-dev` | `flux1-dev.safetensors` |
| `flux-schnell` | `black-forest-labs/FLUX.1-schnell` | `flux1-schnell.safetensors` |
| `flux-dev-canny` | `black-forest-labs/FLUX.1-Canny-dev` | `flux1-canny-dev.safetensors` |
| `flux-dev-depth` | `black-forest-labs/FLUX.1-Depth-dev` | `flux1-depth-dev.safetensors` |
| `flux-dev-fill` | `black-forest-labs/FLUX.1-Fill-dev` | `flux1-fill-dev.safetensors` |
| `flux-dev-kontext` | `black-forest-labs/FLUX.1-Kontext-dev` | `flux1-kontext-dev.safetensors` |
| `flux-dev-redux` | `black-forest-labs/FLUX.1-Redux-dev` | `flux1-redux-dev.safetensors` |
| `flux-dev-krea` | `black-forest-labs/FLUX.1-Krea-dev` | `flux1-krea-dev.safetensors` |

Each `ModelSpec` also includes:
- `repo_ae`: Autoencoder weight file (typically `ae.safetensors`)
- `params`: FluxParams configuration for model architecture
- `ae_params`: AutoEncoderParams configuration
- `lora_repo_id` and `lora_filename`: For LoRA variants

### TensorRT ONNX Model Downloads

For TensorRT inference, ONNX models must be downloaded separately. The `download_onnx_models_for_trt()` function in [src/flux/util.py:108-199]() handles this:

| Model Name | ONNX Repository |
|------------|----------------|
| `flux-dev` | `black-forest-labs/FLUX.1-dev-onnx` |
| `flux-schnell` | `black-forest-labs/FLUX.1-schnell-onnx` |
| `flux-dev-canny` | `black-forest-labs/FLUX.1-Canny-dev-onnx` |
| `flux-dev-depth` | `black-forest-labs/FLUX.1-Depth-dev-onnx` |
| `flux-dev-fill` | `black-forest-labs/FLUX.1-Fill-dev-onnx` |
| `flux-dev-kontext` | `black-forest-labs/FLUX.1-Kontext-dev-onnx` |
| `flux-dev-redux` | `black-forest-labs/FLUX.1-Redux-dev-onnx` |

ONNX models are organized with multiple precision variants:
- `transformer.opt/bf16/model.onnx` - BFloat16 precision (balanced)
- `transformer.opt/fp8/model.onnx` - FP8 precision (faster)
- `transformer.opt/fp4/model.onnx` - FP4 precision (fastest, lower quality)

**Sources:** [src/flux/util.py:64-105](), [src/flux/util.py:108-199](), [src/flux/util.py:298-613]()

---

## HuggingFace Authentication

Most FLUX.1-dev model variants require HuggingFace authentication due to licensing restrictions.

### Authentication Methods

The system supports three authentication methods:

1. **Environment Variable** (Recommended for automation):
   ```bash
   export HF_TOKEN="your_token_here"
   ```
   Checked by `ensure_hf_auth()` in [src/flux/util.py:28-36]()

2. **Cached Token** (From previous login):
   The system checks for `~/.cache/huggingface/token` [src/flux/util.py:38-40]()

3. **Interactive Prompt** (Fallback):
   If neither is available, `prompt_for_hf_auth()` prompts for manual entry [src/flux/util.py:45-61]()

### Obtaining a HuggingFace Token

1. Visit https://huggingface.co/settings/tokens
2. Create a new token with "Read" permission
3. Accept license terms for gated models (e.g., FLUX.1-dev)
4. Set the token using one of the methods above

### Gated Model Access

When accessing gated repositories, the system detects authentication errors and provides guidance:

```
Error: Cannot access black-forest-labs/FLUX.1-dev -- this is a gated repository.
```

The system then attempts interactive authentication via `prompt_for_hf_auth()` before retrying the download [src/flux/util.py:90-101]().

**Sources:** [src/flux/util.py:27-62](), [src/flux/util.py:86-103]()

---

## Directory Structure

After installation and first run, the repository follows this structure:

```mermaid
graph TB
    subgraph Repository["flux/ - Repository Root"]
        SrcDir["src/flux/<br/>Python package source"]
        CheckpointsDir["checkpoints/<br/>Model weight cache<br/>Created by util.py:19-20"]
        VenvDir[".venv/<br/>Virtual environment"]
        DocsDir["docs/<br/>Documentation"]
    end
    
    subgraph CheckpointContents["checkpoints/ Contents"]
        RepoDir1["black-forest-labs_FLUX.1-dev/<br/>flux1-dev.safetensors<br/>ae.safetensors"]
        RepoDir2["black-forest-labs_FLUX.1-schnell/<br/>flux1-schnell.safetensors<br/>ae.safetensors"]
        RepoDirOnnx["black-forest-labs_FLUX.1-dev-onnx/<br/>clip.opt/model.onnx<br/>t5.opt/model.onnx<br/>transformer.opt/bf16/model.onnx<br/>vae.opt/model.onnx"]
        TRTEngines["trt_engines/<br/>Compiled TensorRT engines<br/>Set by TRT_ENGINE_DIR"]
    end
    
    subgraph SourceCode["src/flux/ Package Structure"]
        Model["model.py<br/>Flux, FluxLoraWrapper"]
        Util["util.py<br/>Model loaders, configs"]
        Sampling["sampling.py<br/>Inference pipeline"]
        CLI["cli.py<br/>Command-line interface"]
        Modules["modules/<br/>autoencoder.py<br/>conditioner.py"]
    end
    
    CheckpointsDir --> RepoDir1
    CheckpointsDir --> RepoDir2
    CheckpointsDir --> RepoDirOnnx
    CheckpointsDir --> TRTEngines
    
    SrcDir --> Model
    SrcDir --> Util
    SrcDir --> Sampling
    SrcDir --> CLI
    SrcDir --> Modules
```

**Diagram: Repository Directory Structure and Key Files**

### Key Directories

| Directory | Purpose | Size | Created By |
|-----------|---------|------|------------|
| `src/flux/` | Python package source code | <100MB | Repository |
| `checkpoints/` | Model weight cache | 50-500GB | [src/flux/util.py:19-20]() |
| `checkpoints/trt_engines/` | Compiled TensorRT engines | 10-50GB | [src/flux/util.py:23-24]() |
| `.venv/` | Python virtual environment | ~2GB | User (during install) |
| `docs/` | Usage documentation | <10MB | Repository |

### Checkpoint Subdirectories

Each model creates a subdirectory under `checkpoints/` using a sanitized repository name:

- Repository ID: `black-forest-labs/FLUX.1-dev`
- Directory name: `black-forest-labs_FLUX.1-dev`
- Created by: [src/flux/util.py:78-80]()

This directory contains:
- Main transformer weights (e.g., `flux1-dev.safetensors`)
- Autoencoder weights (`ae.safetensors`)
- LoRA weights (if applicable, e.g., `flux1-canny-dev-lora.safetensors`)

**Sources:** [src/flux/util.py:19-24](), [src/flux/util.py:77-82]()

---

## Verifying Installation

After installation, verify the setup by running a simple generation command.

### Standard PyTorch Verification

```bash
# Activate virtual environment
source .venv/bin/activate

# Run a quick generation with FLUX.1-schnell (Apache 2.0, no auth required)
python -m flux t2i --name flux-schnell --prompt "a cat" --num_steps 4 --seed 42
```

This will:
1. Download FLUX.1-schnell model (~23GB) on first run
2. Download autoencoder (~300MB) on first run
3. Download T5 and CLIP encoders (several GB) on first run
4. Generate `output/img_0.jpg`

Expected output in console:
```
Init model
Loading checkpoint: checkpoints/black-forest-labs_FLUX.1-schnell/flux1-schnell.safetensors
Init AE
Loading AE checkpoint: checkpoints/black-forest-labs_FLUX.1-schnell/ae.safetensors
...
Saving output/img_0.jpg
```

### TensorRT Verification

```bash
# Inside enroot container
cd /workspace/flux

# Generate with TensorRT
python -m flux t2i --name flux-schnell --prompt "a cat" --num_steps 4 --seed 42 --trt
```

On first run with `--trt`, the system will:
1. Download ONNX models from `black-forest-labs/FLUX.1-schnell-onnx`
2. Compile TensorRT engines (takes 10-30 minutes)
3. Cache engines in `checkpoints/trt_engines/`
4. Generate the image using optimized inference

### Troubleshooting

| Issue | Cause | Solution |
|-------|-------|----------|
| `ImportError: No module named 'flux'` | Not in virtual environment | Run `source .venv/bin/activate` |
| `Authentication required for black-forest-labs/FLUX.1-dev` | Missing HF token for gated model | Set `HF_TOKEN` environment variable |
| `CUDA out of memory` | Insufficient VRAM | Use `--offload` flag or smaller model |
| `RuntimeError: TensorRT not found` | TensorRT not installed | Use standard installation or install TensorRT extras |
| `FileNotFoundError: No such file or directory: 'checkpoints'` | Missing checkpoints directory | Directory is auto-created by [src/flux/util.py:19-20]() |

**Sources:** [README.md:10-31](), [src/flux/util.py:657-686](), [src/flux/util.py:698-711]()

---

## Commercial Usage Setup

For commercial use of FLUX.1-dev models, usage tracking is required. See [Usage Tracking and API Integration](#5.2) for complete details.

### Basic Setup

```bash
# Set your BFL API key
export BFL_API_KEY="your_api_key_here"

# Run with tracking enabled
python -m flux kontext --track_usage --prompt "your prompt"
```

The `track_usage_via_api()` function in [src/flux/util.py:206-241]() reports generation counts to the BFL API for licensing compliance.

**Sources:** [README.md:56-86](), [src/flux/util.py:206-241]()

---

# Page: User Interfaces

# User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [demo_st.py](demo_st.py)
- [src/flux/__main__.py](src/flux/__main__.py)

</details>



This page provides a comprehensive overview of the different interfaces available for interacting with the FLUX image generation system. FLUX offers multiple ways to access its image generation capabilities, ranging from programmatic APIs to graphical user interfaces, catering to different user needs and technical expertise levels.

For information about the specific model capabilities accessible through these interfaces, see [Models and Capabilities](#3). For details on installation, see [Installation Guide](#1.2).

## Interface Overview

FLUX provides four main interfaces for interacting with the system:

1. **Command Line Interface (CLI)** - For direct command-line generation and scripting with multiple specialized commands
2. **Gradio Web Interface** - A web-based graphical interface using Gradio framework
3. **Streamlit Web Interface** - An alternative web-based graphical interface using Streamlit framework
4. **Python API Integration** - For programmatic access through diffusers library and external APIs

The choice of interface depends on your specific needs, technical expertise, and deployment scenario.

### FLUX Interface Architecture

```mermaid
graph TD
    subgraph "User Types"
        Developer["Developer/Scripter"]
        EndUser["End User"]
        Integrator["Integration Developer"]
    end
    
    subgraph "User Interfaces"
        CLI["Command Line Interface<br>python -m flux"]
        GradioUI["Gradio Web Interface<br>demo_gr.py"]
        StreamlitUI["Streamlit Web Interface<br>demo_st.py"]
        PyAPI["Python API<br>diffusers integration"]
    end
    
    subgraph "CLI Commands"
        T2ICmd["t2i<br>flux.cli"]
        ControlCmd["control<br>flux.cli_control"]
        FillCmd["fill<br>flux.cli_fill"]
        KontextCmd["kontext<br>flux.cli_kontext"]
        ReduxCmd["redux<br>flux.cli_redux"]
    end
    
    subgraph "Core Generation"
        FluxGenerator["FluxGenerator<br>demo_gr.py"]
        SamplingPipeline["Sampling Pipeline<br>flux.sampling"]
        ModelUtils["Model Utilities<br>flux.util"]
    end
    
    Developer --> CLI
    EndUser --> GradioUI
    EndUser --> StreamlitUI
    Integrator --> PyAPI
    
    CLI --> T2ICmd
    CLI --> ControlCmd
    CLI --> FillCmd
    CLI --> KontextCmd
    CLI --> ReduxCmd
    
    GradioUI --> FluxGenerator
    StreamlitUI --> SamplingPipeline
    
    T2ICmd --> ModelUtils
    ControlCmd --> ModelUtils
    FillCmd --> ModelUtils
    KontextCmd --> ModelUtils
    ReduxCmd --> ModelUtils
    
    FluxGenerator --> SamplingPipeline
    SamplingPipeline --> ModelUtils
```

Sources: [src/flux/__main__.py](), [demo_gr.py](), [demo_st.py]()

## Interface Capabilities Comparison

The following table compares the key capabilities of each interface:

| Feature | CLI | Gradio UI | Streamlit UI | Python API |
|---------|-----|-----------|--------------|------------|
| Text-to-Image | ✓ | ✓ | ✓ | ✓ |
| Image-to-Image | ✓ | ✓ | ✓ | ✓ |
| Interactive Mode | ✓ | ✓ | ✓ | ✗ |
| Batch Processing | ✓ | ✗ | ✗ | ✓ |
| Custom Dimensions | ✓ | ✓ | ✓ | ✓ |
| NSFW Detection | ✓ | ✓ | ✓ | ✓ |
| Model Offloading | ✓ | ✓ | ✓ | ✓ |
| Usage Tracking | ✓ | ✓ | ✓ | ✓ |
| Multiple Model Types | ✓ | ✗ | ✗ | ✓ |
| Specialized Commands | ✓ | ✗ | ✗ | ✗ |
| Real-time Preview | ✗ | ✓ | ✓ | ✗ |
| File Upload | ✗ | ✓ | ✓ | ✗ |

Sources: [src/flux/__main__.py](), [demo_gr.py](), [demo_st.py]()

## Command Line Interface

The Command Line Interface (CLI) provides a direct way to generate images using FLUX models from the terminal. It's designed for developers, advanced users, and automation tasks. The CLI is modular with specialized commands for different FLUX model variants.

### CLI Command Structure

The CLI provides multiple specialized commands accessed through `python -m flux`:

```bash
python -m flux t2i --prompt="Your prompt here" --name="flux-schnell"
python -m flux control --image=input.jpg --prompt="Your prompt here"
python -m flux fill --image=input.jpg --mask=mask.jpg --prompt="Your prompt here"
python -m flux kontext --image=input.jpg --prompt="Your prompt here"
python -m flux redux --image=input.jpg --prompt="Your prompt here"
```

### CLI Architecture

```mermaid
graph TD
    subgraph "CLI Entry Point"
        MainEntry["__main__.py<br>python -m flux"]
        FireRouter["Fire Router<br>Command Dispatcher"]
    end
    
    subgraph "CLI Commands"
        T2ICommand["t2i<br>cli_main"]
        ControlCommand["control<br>control_main"]
        FillCommand["fill<br>fill_main"]
        KontextCommand["kontext<br>kontext_main"]
        ReduxCommand["redux<br>redux_main"]
    end
    
    subgraph "Core Components"
        SamplingOptions["SamplingOptions<br>flux.cli"]
        ModelLoading["Model Loading<br>flux.util"]
        SamplingPipeline["Sampling Pipeline<br>flux.sampling"]
        ImageProcessing["Image Processing<br>embed_watermark"]
    end
    
    MainEntry --> FireRouter
    FireRouter --> T2ICommand
    FireRouter --> ControlCommand
    FireRouter --> FillCommand
    FireRouter --> KontextCommand
    FireRouter --> ReduxCommand
    
    T2ICommand --> SamplingOptions
    ControlCommand --> SamplingOptions
    FillCommand --> SamplingOptions
    KontextCommand --> SamplingOptions
    ReduxCommand --> SamplingOptions
    
    SamplingOptions --> ModelLoading
    ModelLoading --> SamplingPipeline
    SamplingPipeline --> ImageProcessing
```

Sources: [src/flux/__main__.py]()

### Available Commands

| Command | Purpose | Model Support |
|---------|---------|---------------|
| `t2i` | Text-to-image generation | flux-schnell, flux-dev |
| `control` | Structural conditioning (Canny, Depth) | flux-dev variants |
| `fill` | Inpainting and outpainting | flux-fill-dev |
| `kontext` | Context-aware image editing | flux-kontext-dev |
| `redux` | Image variation generation | flux-redux-dev |

Each command has its own specialized parameters and requirements. For example, `control` requires an input image, while `t2i` works with text prompts alone.

Sources: [src/flux/__main__.py:10-17]()

## Python API Integration

The Python API provides programmatic access to FLUX models through direct integration with the core sampling pipeline and utilities. This allows for deep integration into Python applications, notebooks, or custom workflows.

### Core Integration Components

```mermaid
graph TD
    subgraph "Python Integration"
        DirectImport["Direct Import<br>from flux.sampling import *"]
        UtilFunctions["Utility Functions<br>flux.util"]
        SamplingAPI["Sampling API<br>flux.sampling"]
        CLIOptions["CLI Options<br>flux.cli.SamplingOptions"]
    end
    
    subgraph "Core Functions"
        LoadModels["load_flow_model()<br>load_t5(), load_clip(), load_ae()"]
        GetNoise["get_noise()<br>Initial noise generation"]
        Prepare["prepare()<br>Text encoding preparation"]
        Denoise["denoise()<br>Denoising process"]
        Unpack["unpack()<br>Latent unpacking"]
        Decode["ae.decode()<br>Image decoding"]
    end
    
    subgraph "Model Management"
        ModelConfig["configs<br>flux.util"]
        TrackUsage["track_usage_via_api()<br>flux.util"]
        EmbedWatermark["embed_watermark()<br>flux.util"]
    end
    
    DirectImport --> SamplingAPI
    SamplingAPI --> GetNoise
    SamplingAPI --> Prepare
    SamplingAPI --> Denoise
    SamplingAPI --> Unpack
    
    UtilFunctions --> LoadModels
    UtilFunctions --> ModelConfig
    UtilFunctions --> TrackUsage
    UtilFunctions --> EmbedWatermark
    
    LoadModels --> Prepare
    GetNoise --> Denoise
    Prepare --> Denoise
    Denoise --> Unpack
    Unpack --> Decode
    Decode --> EmbedWatermark
```

### Direct Model Usage

For direct model usage in Python:

```python
import torch
from flux.sampling import denoise, get_noise, get_schedule, prepare, unpack
from flux.util import load_ae, load_clip, load_flow_model, load_t5
from flux.cli import SamplingOptions

# Initialize models
device = torch.device("cuda")
model = load_flow_model("flux-schnell", device=device)
ae = load_ae("flux-schnell", device=device)
t5 = load_t5(device, max_length=256)
clip = load_clip(device)

# Create sampling options
opts = SamplingOptions(
    prompt="A beautiful beach",
    width=1360,
    height=768,
    num_steps=4,
    guidance=3.5,
    seed=42
)

# Generate image
x = get_noise(1, opts.height, opts.width, device=device, dtype=torch.bfloat16, seed=opts.seed)
inp = prepare(t5=t5, clip=clip, img=x, prompt=opts.prompt)
timesteps = get_schedule(opts.num_steps, x.shape[-1] * x.shape[-2] // 4)
x = denoise(model, **inp, timesteps=timesteps, guidance=opts.guidance)
x = unpack(x.float(), opts.height, opts.width)
image = ae.decode(x)
```

### External API Integration

FLUX integrates with external APIs through the HuggingFace diffusers library and BFL's commercial API service. This allows access to commercial models and cloud-based inference.

Sources: [demo_gr.py:12-26](), [demo_st.py:16-26]()

## Gradio Web Interface

The Gradio web interface provides a clean, modern web UI for interactive image generation. It's built around the `FluxGenerator` class and offers both text-to-image and image-to-image generation capabilities.

### Running the Gradio Interface

```bash
python demo_gr.py --name=flux-schnell --device=cuda --share
```

Command-line options:
- `--name`: Model name from available configurations
- `--device`: Compute device (cuda/cpu)
- `--offload`: Enable CPU offloading for memory management
- `--share`: Create public sharing link
- `--track_usage`: Enable usage tracking for commercial licensing

### Gradio Architecture

```mermaid
graph TD
    subgraph "Gradio Demo Structure"
        CreateDemo["create_demo()<br>demo_gr.py:175"]
        FluxGenerator["FluxGenerator<br>demo_gr.py:36"]
        GetModels["get_models()<br>demo_gr.py:27"]
        GenerateImage["generate_image()<br>demo_gr.py:51"]
    end
    
    subgraph "UI Components"
        GradioBlocks["gr.Blocks<br>Main Container"]
        PromptTextbox["gr.Textbox<br>Prompt Input"]
        Img2ImgCheckbox["gr.Checkbox<br>Image-to-Image Toggle"]
        InitImage["gr.Image<br>Input Image"]
        AdvancedAccordion["gr.Accordion<br>Advanced Options"]
        GenerateButton["gr.Button<br>Generate"]
        OutputImage["gr.Image<br>Generated Image"]
        DownloadFile["gr.File<br>Download"]
    end
    
    subgraph "Model Management"
        LoadT5["load_t5()<br>flux.util"]
        LoadClip["load_clip()<br>flux.util"]
        LoadFlowModel["load_flow_model()<br>flux.util"]
        LoadAE["load_ae()<br>flux.util"]
        NSFWClassifier["pipeline()<br>nsfw_image_detection"]
    end
    
    CreateDemo --> FluxGenerator
    FluxGenerator --> GetModels
    GetModels --> LoadT5
    GetModels --> LoadClip
    GetModels --> LoadFlowModel
    GetModels --> LoadAE
    GetModels --> NSFWClassifier
    
    GradioBlocks --> PromptTextbox
    GradioBlocks --> Img2ImgCheckbox
    GradioBlocks --> InitImage
    GradioBlocks --> AdvancedAccordion
    GradioBlocks --> GenerateButton
    GradioBlocks --> OutputImage
    GradioBlocks --> DownloadFile
    
    GenerateButton --> GenerateImage
    GenerateImage --> OutputImage
    GenerateImage --> DownloadFile
```

### FluxGenerator Class

The `FluxGenerator` class encapsulates the entire generation pipeline:

```python
class FluxGenerator:
    def __init__(self, model_name: str, device: str, offload: bool, track_usage: bool):
        # Initialize models and components
        self.model, self.ae, self.t5, self.clip, self.nsfw_classifier = get_models(...)
        
    def generate_image(self, width, height, num_steps, guidance, seed, prompt, 
                      init_image=None, image2image_strength=0.0, add_sampling_metadata=True):
        # Main generation pipeline
```

Key features:
- Automatic model management with offloading support
- NSFW content detection with configurable threshold (0.85)
- EXIF metadata embedding for generated images
- Support for both text-to-image and image-to-image generation
- Usage tracking integration for commercial licensing

Sources: [demo_gr.py:36-173](), [demo_gr.py:175-243]()

### Advanced Options

The Gradio interface includes an accordion with advanced options:

- Width/Height sliders (128-8192, step 16)
- Number of steps slider (1-50, default 4 for schnell, 50 for dev)
- Guidance slider (1.0-10.0, disabled for schnell)
- Seed input (-1 for random)
- Metadata inclusion toggle

Sources: [demo_gr.py:199-209]()

## Streamlit Web Interface

The Streamlit interface offers a more interactive experience with real-time updates and dynamic UI elements. It uses Streamlit's caching system for efficient model loading.

### Running the Streamlit Interface

```bash
streamlit run demo_st.py
```

Or with Fire integration:

```bash
python demo_st.py --device=cuda --offload --track_usage
```

### Streamlit Architecture

```mermaid
graph TD
    subgraph "Streamlit App Structure"
        MainFunc["main()<br>demo_st.py:58"]
        GetModels["get_models()<br>@st.cache_resource"]
        GetImage["get_image()<br>demo_st.py:41"]
        SamplingOptions["SamplingOptions<br>flux.cli"]
    end
    
    subgraph "UI Components"
        ModelSelectbox["st.selectbox<br>Model Selection"]
        LoadModelCheckbox["st.checkbox<br>Load Model"]
        Img2ImgCheckbox["st.checkbox<br>Image-to-Image"]
        FileUploader["st.file_uploader<br>Input Image"]
        KeyupPrompt["st_keyup<br>Interactive Prompt"]
        NumberInputs["st.number_input<br>Width/Height/Steps"]
        SampleButton["st.button<br>Sample"]
        DisplayImage["st.image<br>Generated Image"]
        DownloadButton["st.download_button<br>Download"]
    end
    
    subgraph "Session State"
        SessionState["st.session_state<br>samples, seed"]
        SeedCounter["Seed Counter<br>Increment/Decrement"]
    end
    
    subgraph "Generation Pipeline"
        PrepareInput["prepare()<br>flux.sampling"]
        DenoiseStep["denoise()<br>flux.sampling"]
        UnpackStep["unpack()<br>flux.sampling"]
        DecodeStep["ae.decode()"]
        NSFWCheck["nsfw_classifier"]
    end
    
    MainFunc --> GetModels
    MainFunc --> SamplingOptions
    
    ModelSelectbox --> LoadModelCheckbox
    LoadModelCheckbox --> GetModels
    Img2ImgCheckbox --> FileUploader
    FileUploader --> GetImage
    
    KeyupPrompt --> SamplingOptions
    NumberInputs --> SamplingOptions
    SampleButton --> PrepareInput
    
    PrepareInput --> DenoiseStep
    DenoiseStep --> UnpackStep
    UnpackStep --> DecodeStep
    DecodeStep --> NSFWCheck
    NSFWCheck --> SessionState
    
    SessionState --> DisplayImage
    SessionState --> DownloadButton
    
    SeedCounter --> SessionState
```

### Interactive Features

The Streamlit interface includes several unique interactive features:

- **Real-time prompt updates**: Uses `st_keyup` with 300ms debounce for responsive prompt editing
- **Seed increment/decrement**: For flux-schnell, provides buttons to quickly iterate through seeds
- **Dynamic UI**: Controls visibility changes based on model selection (e.g., guidance disabled for schnell)
- **Session state management**: Maintains generation results across interactions
- **Cached model loading**: Uses `@st.cache_resource()` to persist loaded models

```python
# Dynamic seed controls for flux-schnell
if name == "flux-schnell":
    cols = st.columns([5, 1, 1, 5])
    with cols[1]:
        st.button("↩", on_click=increment_counter)
    with cols[2]:
        st.button("↪", on_click=decrement_counter)
```

Sources: [demo_st.py:31-38](), [demo_st.py:123](), [demo_st.py:157-162]()

### Image Processing

The Streamlit interface includes sophisticated image processing:

- **Automatic image preprocessing**: Converts uploaded images to tensors with proper normalization
- **Dynamic resizing**: Option to resize images or use original dimensions for img2img
- **Format handling**: Supports JPG, JPEG, PNG upload formats
- **Memory management**: Automatic cleanup and offloading for efficient resource usage

Sources: [demo_st.py:41-54](), [demo_st.py:171-184]()

## Usage Tracking and Commercial Integration

FLUX interfaces include built-in support for usage tracking and commercial licensing through the BFL API. This enables compliance with commercial licensing terms and access to premium model features.

### Usage Tracking Implementation

```mermaid
graph TD
    subgraph "Usage Tracking Flow"
        GenerateRequest["Image Generation Request"]
        CheckTracking["track_usage parameter"]
        TrackUsageAPI["track_usage_via_api()<br>flux.util"]
        BFLEndpoint["BFL API Endpoint"]
        UsageLogging["Usage Logging"]
    end
    
    subgraph "Interface Integration"
        CLITracking["CLI --track_usage"]
        GradioTracking["Gradio track_usage"]
        StreamlitTracking["Streamlit track_usage"]
    end
    
    GenerateRequest --> CheckTracking
    CheckTracking -- "if enabled" --> TrackUsageAPI
    TrackUsageAPI --> BFLEndpoint
    BFLEndpoint --> UsageLogging
    
    CLITracking --> CheckTracking
    GradioTracking --> CheckTracking
    StreamlitTracking --> CheckTracking
```

### Integration Points

All main interfaces support usage tracking:

- **CLI**: `--track_usage` flag enables tracking for command-line usage
- **Gradio**: `track_usage` parameter in `FluxGenerator` constructor
- **Streamlit**: `track_usage` parameter in `main()` function

When enabled, each successful image generation triggers a call to `track_usage_via_api()` with the model name and generation count.

Sources: [demo_gr.py:167-168](), [demo_st.py:266-267]()

## Common Interface Components

Despite their differences, all FLUX interfaces share common underlying components and utilities:

### Shared Component Architecture

```mermaid
graph TD
    subgraph "User Interfaces"
        CLI["CLI Commands<br>flux.__main__"]
        GradioUI["Gradio UI<br>demo_gr.py"]
        StreamlitUI["Streamlit UI<br>demo_st.py"]
        PythonAPI["Python API<br>Direct Integration"]
    end
    
    subgraph "Shared Core Components"
        SamplingOptions["SamplingOptions<br>flux.cli"]
        ModelUtils["Model Utilities<br>flux.util"]
        SamplingPipeline["Sampling Pipeline<br>flux.sampling"]
        NSFWDetection["NSFW Detection<br>Falconsai/nsfw_image_detection"]
        UsageTracking["Usage Tracking<br>track_usage_via_api()"]
    end
    
    subgraph "Model Management"
        LoadFlowModel["load_flow_model()<br>flux.util"]
        LoadT5["load_t5()<br>flux.util"]
        LoadClip["load_clip()<br>flux.util"]
        LoadAE["load_ae()<br>flux.util"]
        EmbedWatermark["embed_watermark()<br>flux.util"]
    end
    
    subgraph "Sampling Functions"
        GetNoise["get_noise()<br>flux.sampling"]
        Prepare["prepare()<br>flux.sampling"]
        Denoise["denoise()<br>flux.sampling"]
        Unpack["unpack()<br>flux.sampling"]
        GetSchedule["get_schedule()<br>flux.sampling"]
    end
    
    CLI --> SamplingOptions
    CLI --> ModelUtils
    CLI --> SamplingPipeline
    CLI --> UsageTracking
    
    GradioUI --> SamplingOptions
    GradioUI --> ModelUtils
    GradioUI --> SamplingPipeline
    GradioUI --> NSFWDetection
    GradioUI --> UsageTracking
    
    StreamlitUI --> SamplingOptions
    StreamlitUI --> ModelUtils
    StreamlitUI --> SamplingPipeline
    StreamlitUI --> NSFWDetection
    StreamlitUI --> UsageTracking
    
    PythonAPI --> SamplingPipeline
    PythonAPI --> ModelUtils
    
    ModelUtils --> LoadFlowModel
    ModelUtils --> LoadT5
    ModelUtils --> LoadClip
    ModelUtils --> LoadAE
    ModelUtils --> EmbedWatermark
    
    SamplingPipeline --> GetNoise
    SamplingPipeline --> Prepare
    SamplingPipeline --> Denoise
    SamplingPipeline --> Unpack
    SamplingPipeline --> GetSchedule
```

### Core Shared Functions

| Component | Function | Purpose |
|-----------|----------|---------|
| `flux.util` | `load_flow_model()` | Loads main FLUX model |
| `flux.util` | `load_t5()` | Loads T5 text encoder |
| `flux.util` | `load_clip()` | Loads CLIP text encoder |
| `flux.util` | `load_ae()` | Loads autoencoder |
| `flux.util` | `embed_watermark()` | Embeds watermark in images |
| `flux.util` | `track_usage_via_api()` | Tracks usage for licensing |
| `flux.sampling` | `get_noise()` | Generates initial noise |
| `flux.sampling` | `prepare()` | Prepares text embeddings |
| `flux.sampling` | `denoise()` | Performs denoising |
| `flux.sampling` | `unpack()` | Unpacks latents |
| `flux.sampling` | `get_schedule()` | Gets sampling schedule |

Sources: [demo_gr.py:12-26](), [demo_st.py:16-26]()

## Choosing an Interface

Each interface is designed for specific use cases:

- **Command Line Interface**: Best for scripting, batch processing, and technical users who prefer terminal-based tools.
- **Python API**: Ideal for integrating FLUX capabilities into Python applications, notebooks, or custom workflows.
- **Gradio UI**: Good for users who want a simple, clean interface with all options visible at once.
- **Streamlit UI**: Suited for users who prefer a more interactive and dynamic interface with real-time updates.
- **External API**: Best for production applications that need access to premium models or don't want to manage local model deployments.

For more details on specific interface usage, refer to their respective documentation pages:
- [Command Line Interface](#2.1)
- [Python API](#2.2)
- [Gradio UI](#2.3)
- [Streamlit UI](#2.4)

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo_st.py](demo_st.py)
- [src/flux/__main__.py](src/flux/__main__.py)
- [src/flux/cli.py](src/flux/cli.py)

</details>



## Purpose and Scope

This document provides comprehensive coverage of the FLUX command line interface (CLI), which offers the primary method for generating images from the terminal. The CLI supports text-to-image generation, structural conditioning, inpainting/outpainting, image editing, and image variation generation through five specialized subcommands. This page focuses on CLI usage patterns, command syntax, and execution modes.

For details about the underlying sampling algorithms invoked by the CLI, see [Sampling and Denoising Pipeline](#4.2). For web-based interfaces, see [Gradio Web Interface](#2.2) and [Streamlit Interfaces](#2.3). For commercial licensing and usage tracking, see [Usage Tracking and API Integration](#5.2).

---

## CLI Entry Point and Subcommand Structure

The FLUX CLI is invoked using Python's module execution syntax: `python -m flux`. This entry point provides access to five specialized subcommands, each corresponding to a different model variant or generation mode.

### Subcommand Architecture

```mermaid
graph TB
    Entry["python -m flux<br/>Entry point: __main__.py"]
    
    Entry --> T2I["t2i<br/>Text-to-Image<br/>cli.py:main()"]
    Entry --> Control["control<br/>Structural Conditioning<br/>cli_control.py:main()"]
    Entry --> Fill["fill<br/>Inpainting/Outpainting<br/>cli_fill.py:main()"]
    Entry --> Kontext["kontext<br/>Image Editing<br/>cli_kontext.py:main()"]
    Entry --> Redux["redux<br/>Image Variation<br/>cli_redux.py:main()"]
    
    T2I --> Models1["flux-schnell<br/>flux-dev<br/>flux-dev-krea"]
    Control --> Models2["flux-canny-dev<br/>flux-depth-dev<br/>+ LoRA variants"]
    Fill --> Models3["flux-fill-dev"]
    Kontext --> Models4["flux-kontext-dev"]
    Redux --> Models5["flux-redux-dev<br/>+ base model"]
    
    style Entry fill:#e1f5ff
    style T2I fill:#ffe1e1
    style Control fill:#fff4e1
    style Fill fill:#e8ffe8
    style Kontext fill:#ffe1f5
    style Redux fill:#e1ffe8
```

**Subcommand Routing**: The entry point uses Fire library to dispatch commands to their respective handler functions. Each subcommand is a separate module with its own `main()` function.

The routing table is defined in [src/flux/__main__.py:10-18]() using a dictionary that maps subcommand names to their implementation functions:

| Subcommand | Handler Function | Primary Use Case |
|------------|-----------------|------------------|
| `t2i` | `cli.main()` | Generate images from text prompts |
| `control` | `cli_control.main()` | Generate with Canny/Depth structural guidance |
| `fill` | `cli_fill.main()` | Inpaint or outpaint images with masks |
| `kontext` | `cli_kontext.main()` | Edit images with context awareness |
| `redux` | `cli_redux.main()` | Generate variations from reference images |

**Sources**: [src/flux/__main__.py:1-18]()

---

## Text-to-Image Command (t2i)

The `t2i` subcommand implements the core text-to-image generation capability and serves as the foundation for understanding CLI patterns. It supports both single-shot generation and interactive modes.

### Basic Invocation

```bash
python -m flux t2i \
  --name flux-dev \
  --prompt "a photo of a forest with mist" \
  --width 1360 \
  --height 768 \
  --num_steps 50 \
  --guidance 3.5 \
  --seed 42 \
  --output_dir ./outputs
```

### Parameter Reference

The `main()` function in [src/flux/cli.py:103-122]() accepts the following parameters:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `name` | str | `"flux-dev-krea"` | Model variant to load from `configs` dictionary |
| `width` | int | `1360` | Image width in pixels (rounded to multiple of 16) |
| `height` | int | `768` | Image height in pixels (rounded to multiple of 16) |
| `seed` | int \| None | `None` | Random seed for reproducibility |
| `prompt` | str | Default example | Text prompt for generation |
| `device` | str | Auto-detect | PyTorch device (`"cuda"`, `"cpu"`, `"mps"`) |
| `num_steps` | int \| None | Auto (4 or 50) | Denoising steps (4 for schnell, 50 for others) |
| `loop` | bool | `False` | Enable interactive mode |
| `guidance` | float | `2.5` | Guidance scale for classifier-free guidance |
| `offload` | bool | `False` | Enable CPU offloading for memory management |
| `output_dir` | str | `"output"` | Directory for saving generated images |
| `add_sampling_metadata` | bool | `True` | Embed prompt in EXIF metadata |
| `trt` | bool | `False` | Use TensorRT backend for optimization |
| `trt_transformer_precision` | str | `"bf16"` | TensorRT precision (`"bf16"`, `"fp8"`, `"fp4"`) |
| `track_usage` | bool | `False` | Enable commercial usage tracking |

**Automatic Defaults**: The CLI implements intelligent defaults based on model selection. For `flux-schnell`, `num_steps` defaults to 4 and guidance is ignored (single-step distilled model). For guidance-distilled models, `num_steps` defaults to 50. Resolution is automatically quantized to multiples of 16 [src/flux/cli.py:168-169]().

**Sources**: [src/flux/cli.py:103-143]()

---

## Execution Flow and Pipeline Integration

The t2i command orchestrates multiple components to generate images. Understanding this flow is essential for troubleshooting and optimization.

```mermaid
graph TB
    subgraph "Initialization Phase"
        ParseArgs["Parse Arguments<br/>cli.py:103-143"]
        ValidateModel["Validate Model Name<br/>Check configs dict<br/>cli.py:159-161"]
        SetupOutput["Setup Output Directory<br/>Create dir, find next idx<br/>cli.py:171-180"]
    end
    
    subgraph "Model Loading Phase"
        LoadBackend{"Backend Type?"}
        LoadPyTorch["Load PyTorch Models<br/>load_t5(), load_clip()<br/>load_flow_model(), load_ae()<br/>cli.py:183-186"]
        LoadTRT["Load TensorRT Engines<br/>TRTManager.load_engines()<br/>cli.py:188-219"]
        LoadNSFW["Load NSFW Classifier<br/>Falconsai/nsfw_image_detection<br/>cli.py:157"]
    end
    
    subgraph "Generation Loop"
        ParsePrompt["Parse Prompt/Commands<br/>parse_prompt() if loop=True<br/>cli.py:232"]
        InitNoise["Initialize Noise Tensor<br/>get_noise()<br/>cli.py:241-248"]
        PrepareEmbeddings["Prepare Text Embeddings<br/>prepare(t5, clip, x, prompt)<br/>cli.py:254"]
        ComputeSchedule["Compute Timestep Schedule<br/>get_schedule()<br/>cli.py:255"]
        Denoise["Iterative Denoising<br/>denoise(model, **inp, timesteps)<br/>cli.py:264"]
        Decode["Decode Latents<br/>unpack() + ae.decode()<br/>cli.py:273-275"]
    end
    
    subgraph "Post-Processing Phase"
        SaveImage["Save Image<br/>save_image() with NSFW check<br/>cli.py:284-286"]
        LoopCheck{"Loop Mode?"}
        Cleanup["Cleanup TRT Runtime<br/>trt_ctx_manager.stop_runtime()<br/>cli.py:297-298"]
    end
    
    ParseArgs --> ValidateModel
    ValidateModel --> SetupOutput
    SetupOutput --> LoadBackend
    
    LoadBackend -->|trt=False| LoadPyTorch
    LoadBackend -->|trt=True| LoadTRT
    LoadPyTorch --> LoadNSFW
    LoadTRT --> LoadNSFW
    
    LoadNSFW --> ParsePrompt
    ParsePrompt --> InitNoise
    InitNoise --> PrepareEmbeddings
    PrepareEmbeddings --> ComputeSchedule
    ComputeSchedule --> Denoise
    Denoise --> Decode
    Decode --> SaveImage
    
    SaveImage --> LoopCheck
    LoopCheck -->|loop=True| ParsePrompt
    LoopCheck -->|loop=False| Cleanup
    
    style LoadBackend fill:#fff4e1
    style Denoise fill:#ffe1e1
```

**Offloading Strategy**: When `offload=True`, the CLI implements a sequential model loading pattern to minimize peak GPU memory. Text encoders (T5, CLIP) are loaded to GPU only during embedding preparation [src/flux/cli.py:253-254](), then offloaded to CPU before the transformer model is loaded [src/flux/cli.py:258-261](). Similarly, the autoencoder decoder is loaded only during decoding [src/flux/cli.py:267-270]().

**Sources**: [src/flux/cli.py:103-302]()

---

## Interactive Mode

Interactive mode (`--loop`) enables iterative refinement and experimentation without reloading models. It provides a command interface for adjusting generation parameters between prompts.

### Interactive Commands

The `parse_prompt()` function [src/flux/cli.py:35-99]() implements a command parser that intercepts lines starting with `/`:

| Command | Syntax | Effect | Example |
|---------|--------|--------|---------|
| `/w` | `/w <width>` | Set image width (quantized to 16) | `/w 1024` |
| `/h` | `/h <height>` | Set image height (quantized to 16) | `/h 768` |
| `/g` | `/g <guidance>` | Set guidance scale | `/g 4.0` |
| `/s` | `/s <seed>` | Set random seed | `/s 12345` |
| `/n` | `/n <steps>` | Set number of denoising steps | `/n 30` |
| `/q` | `/q` | Quit interactive session | `/q` |
| `/h` | `/h` (no space) | Display help text | `/h` |
| Empty line | (just press Enter) | Repeat previous prompt | |

**State Management**: Interactive mode uses a `SamplingOptions` dataclass [src/flux/cli.py:25-32]() to maintain state between iterations. The dataclass encapsulates all generation parameters:

```python
@dataclass
class SamplingOptions:
    prompt: str
    width: int
    height: int
    num_steps: int
    guidance: float
    seed: int | None
```

**Interactive Session Flow**:

```mermaid
stateDiagram-v2
    [*] --> PromptInput: loop=True
    
    PromptInput --> ParseCommand: Input starts with /
    PromptInput --> UsePrompt: Input is text
    PromptInput --> RepeatPrompt: Input is empty
    
    ParseCommand --> SetWidth: /w command
    ParseCommand --> SetHeight: /h command
    ParseCommand --> SetGuidance: /g command
    ParseCommand --> SetSeed: /s command
    ParseCommand --> SetSteps: /n command
    ParseCommand --> ShowHelp: /h command (no space)
    ParseCommand --> Quit: /q command
    ParseCommand --> InvalidCommand: Unknown command
    
    SetWidth --> PromptInput
    SetHeight --> PromptInput
    SetGuidance --> PromptInput
    SetSeed --> PromptInput
    SetSteps --> PromptInput
    ShowHelp --> PromptInput
    InvalidCommand --> PromptInput
    
    UsePrompt --> Generate
    RepeatPrompt --> Generate
    
    Generate --> SaveOutput
    SaveOutput --> PromptInput
    
    Quit --> [*]
```

**Usage Example**:

```bash
python -m flux t2i --name flux-dev --loop

# Session begins
Next prompt (write /h for help, /q to quit and leave empty to repeat):
a serene mountain landscape
# Image generated

Next prompt:
/w 1920
Setting resolution to 1920 x 768 (1.47MP)
Next prompt:
/h 1080
Setting resolution to 1920 x 1088 (2.09MP)
Next prompt:
a serene mountain landscape at sunset
# Image generated with new resolution

Next prompt:
/q
Quitting
```

**Sources**: [src/flux/cli.py:35-99](), [src/flux/cli.py:231-295]()

---

## Batch Processing

Batch processing enables generating multiple images with different prompts in a single invocation, avoiding model reload overhead.

### Pipe-Separated Prompts

The CLI supports batch mode through pipe-separated prompt strings [src/flux/cli.py:145-155]():

```bash
python -m flux t2i \
  --prompt "a mountain|a forest|a desert|an ocean" \
  --name flux-dev
```

**Parsing Logic**: The prompt string is split on `|` characters. The first segment becomes the initial prompt, while remaining segments are stored in `additional_prompts` list [src/flux/cli.py:145-151](). After each generation, the next prompt is popped from the list [src/flux/cli.py:291-293]().

**Constraint**: Batch mode is mutually exclusive with interactive mode. The assertion at [src/flux/cli.py:153-155]() enforces this:

```python
assert not (
    (additional_prompts is not None) and loop
), "Do not provide additional prompts and set loop to True"
```

**Batch Execution Flow**:

```mermaid
graph LR
    Init["Initialize:<br/>prompt.split('|')"]
    First["Set prompt = prompts[0]<br/>additional_prompts = prompts[1:]"]
    Gen1["Generate Image"]
    Check{"additional_prompts<br/>not empty?"}
    Pop["prompt = additional_prompts.pop(0)"]
    GenN["Generate Next Image"]
    Done["Exit"]
    
    Init --> First
    First --> Gen1
    Gen1 --> Check
    Check -->|Yes| Pop
    Pop --> GenN
    GenN --> Check
    Check -->|No| Done
```

**Output Handling**: Each image in the batch is saved with an incrementing index. The index tracking logic [src/flux/cli.py:171-180]() ensures continuity across invocations by scanning the output directory for existing files matching the pattern `img_*.jpg`.

**Sources**: [src/flux/cli.py:145-155](), [src/flux/cli.py:171-180](), [src/flux/cli.py:288-295]()

---

## Backend Selection

The CLI supports two inference backends: standard PyTorch and optimized TensorRT. Backend selection affects performance, memory usage, and setup complexity.

### PyTorch Backend (Default)

The standard backend loads models using utility functions from `flux.util` [src/flux/cli.py:183-186]():

```python
t5 = load_t5(torch_device, max_length=256 if name == "flux-schnell" else 512)
clip = load_clip(torch_device)
model = load_flow_model(name, device="cpu" if offload else torch_device)
ae = load_ae(name, device="cpu" if offload else torch_device)
```

**Characteristics**:
- Simpler setup (no container or ONNX conversion required)
- Broader hardware compatibility (CPU, CUDA, MPS)
- Standard PyTorch performance profile
- Suitable for development and experimentation

### TensorRT Backend

Enabled via `--trt` flag, TensorRT backend provides significant speedups at the cost of setup complexity [src/flux/cli.py:187-219]():

```bash
python -m flux t2i \
  --trt \
  --trt_transformer_precision fp8 \
  --name flux-dev
```

**TensorRT Initialization**: The lazy import pattern [src/flux/cli.py:188-189]() keeps TensorRT optional. The `TRTManager` orchestrates engine lifecycle:

```python
from flux.trt.trt_manager import ModuleName, TRTManager

trt_ctx_manager = TRTManager(
    trt_transformer_precision=trt_transformer_precision,
    trt_t5_precision=os.getenv("TRT_T5_PRECISION", "bf16"),
)
engines = trt_ctx_manager.load_engines(
    model_name=name,
    module_names={ModuleName.CLIP, ModuleName.TRANSFORMER, 
                  ModuleName.T5, ModuleName.VAE},
    engine_dir=os.environ.get("TRT_ENGINE_DIR", "./engines"),
    custom_onnx_paths=onnx_dir or os.environ.get("CUSTOM_ONNX_PATHS", ""),
    trt_image_height=height,
    trt_image_width=width,
    # ... additional parameters
)
```

**Precision Options**: The `trt_transformer_precision` parameter controls speed/quality trade-off:

| Precision | Relative Speed | Memory Usage | Quality Impact |
|-----------|----------------|--------------|----------------|
| `bf16` | 1.0x (baseline) | 100% | Negligible |
| `fp8` | ~1.5-2x faster | ~50% | Minimal |
| `fp4` | ~2-3x faster | ~25% | Noticeable but acceptable |

**ONNX Access Check**: Before initializing TensorRT, the CLI verifies ONNX model availability via `check_onnx_access_for_trt()` [src/flux/cli.py:192](). This function handles HuggingFace authentication if required for accessing private ONNX repositories.

**Runtime Cleanup**: TensorRT engines maintain persistent state. The cleanup call [src/flux/cli.py:297-298]() ensures proper resource deallocation:

```python
if trt:
    trt_ctx_manager.stop_runtime()
```

**Sources**: [src/flux/cli.py:182-219](), [src/flux/cli.py:297-298]()

---

## Memory Management

For systems with limited VRAM, the CLI provides CPU offloading to enable running large models.

### Offloading Strategy

When `--offload` is enabled, models are sequentially moved between CPU and GPU memory to minimize peak VRAM usage [src/flux/cli.py:250-275]():

```mermaid
graph TB
    Start["Start Generation"]
    
    subgraph "Encoding Phase"
        E1["Load T5 + CLIP to GPU<br/>cli.py:253"]
        E2["Compute Text Embeddings<br/>prepare()"]
        E3["Move T5 + CLIP to CPU<br/>cli.py:259"]
        E4["Empty CUDA Cache<br/>torch.cuda.empty_cache()"]
    end
    
    subgraph "Denoising Phase"
        D1["Load Transformer to GPU<br/>cli.py:261"]
        D2["Run Denoising Loop<br/>denoise()"]
        D3["Move Transformer to CPU<br/>cli.py:268"]
        D4["Empty CUDA Cache"]
    end
    
    subgraph "Decoding Phase"
        Dec1["Load AE Decoder to GPU<br/>cli.py:270"]
        Dec2["Decode Latents<br/>ae.decode()"]
    end
    
    Start --> E1
    E1 --> E2
    E2 --> E3
    E3 --> E4
    E4 --> D1
    D1 --> D2
    D2 --> D3
    D3 --> D4
    D4 --> Dec1
    Dec1 --> Dec2
    
    style E1 fill:#e1f5ff
    style D1 fill:#ffe1e1
    style Dec1 fill:#fff4e1
```

**Peak Memory Reduction**: This strategy reduces peak VRAM from `T5 + CLIP + Transformer + AE` to approximately `max(T5 + CLIP, Transformer, AE)`, enabling generation on GPUs with ~16-20GB VRAM instead of requiring 40GB+.

**Performance Trade-off**: Offloading introduces overhead from PCIe transfers. For a typical generation:
- Without offloading: ~10-15s per image (on A100)
- With offloading: ~20-30s per image (on A100)

The overhead is acceptable for single-image generation but becomes significant for batch processing.

**Initial Loading**: During model initialization, offloaded models are loaded to CPU [src/flux/cli.py:185-186]():

```python
model = load_flow_model(name, device="cpu" if offload else torch_device)
ae = load_ae(name, device="cpu" if offload else torch_device)
```

**Sources**: [src/flux/cli.py:185-186](), [src/flux/cli.py:250-275]()

---

## Output Management

The CLI implements automatic output file management with index tracking and metadata embedding.

### File Naming and Index Tracking

Generated images are saved with sequential naming: `img_0.jpg`, `img_1.jpg`, etc. The indexing logic [src/flux/cli.py:171-180]() maintains continuity across invocations:

```python
output_name = os.path.join(output_dir, "img_{idx}.jpg")
if not os.path.exists(output_dir):
    os.makedirs(output_dir)
    idx = 0
else:
    fns = [fn for fn in iglob(output_name.format(idx="*")) 
           if re.search(r"img_[0-9]+\.jpg$", fn)]
    if len(fns) > 0:
        idx = max(int(fn.split("_")[-1].split(".")[0]) for fn in fns) + 1
    else:
        idx = 0
```

**Index Discovery**: The glob pattern matches all files, then regex filters for exact format, then extracts numeric indices to find the next available number. This approach is robust to manual file additions/deletions.

### Content Safety and Metadata

Image saving is handled by `save_image()` utility function [src/flux/cli.py:284-286](), which implements:

1. **NSFW Classification**: Uses `Falconsai/nsfw_image_detection` model [src/flux/cli.py:157]() to classify content
2. **Watermarking**: Embeds invisible watermark for provenance tracking
3. **EXIF Metadata**: Optionally embeds generation parameters [src/flux/cli.py:118]()
4. **Usage Tracking**: Optionally reports generation to BFL API [src/flux/cli.py:121]()

The NSFW threshold is set to 0.85 [src/flux/cli.py:22](). Images exceeding this threshold are not saved, protecting users from generating prohibited content.

**Metadata Structure**: When `add_sampling_metadata=True`, the EXIF data includes:
- Software: "AI generated;txt2img;flux"
- Make: "Black Forest Labs"
- Model: Model variant name (e.g., "flux-dev")
- ImageDescription: The prompt text

**Sources**: [src/flux/cli.py:22](), [src/flux/cli.py:157](), [src/flux/cli.py:171-180](), [src/flux/cli.py:284-286]()

---

## Specialized Subcommands Overview

While this document focuses on the `t2i` subcommand, the CLI provides four additional specialized subcommands. Each follows similar patterns but with model-specific variations.

### Subcommand Comparison

| Subcommand | Model Variants | Key Differences | Additional Inputs |
|------------|----------------|-----------------|-------------------|
| `t2i` | schnell, dev, krea | Base text-to-image | None |
| `control` | canny-dev, depth-dev, LoRAs | Adds structural conditioning | Control image (edges/depth) |
| `fill` | fill-dev | Modified channel count (384) | Input image + mask |
| `kontext` | kontext-dev | Context-aware editing | Context image + edit regions |
| `redux` | redux-dev + base | Adapter-based variation | Reference image |

**Architectural Consistency**: All subcommands follow the same high-level structure:
1. Parse arguments and validate model name
2. Load models (text encoders, transformer, autoencoder)
3. Prepare inputs with variant-specific conditioning
4. Run denoising loop
5. Decode and save with safety checks

**Preparation Function Variants**: Each specialized subcommand uses a different preparation function from `flux.sampling`:
- `t2i`: `prepare(t5, clip, img, prompt)`
- `control`: `prepare_control(t5, clip, img, prompt, controlnet_cond)`
- `fill`: `prepare_fill(t5, clip, img, prompt, mask)`
- `kontext`: `prepare_kontext(t5, clip, img, prompt, context_image)`
- `redux`: `prepare_redux(t5, clip, img, prompt, redux_cond)`

For detailed information on these specialized modes, see:
- Structural conditioning: [Structural Conditioning](#3.2)
- Inpainting/outpainting: [Image Inpainting and Outpainting](#3.3)
- Image editing: [Image Editing](#3.4)
- Image variations: [Image Variation Generation](#3.5)

**Sources**: [src/flux/__main__.py:1-18]()

---

## Common Usage Patterns

### Quick Generation (Schnell Model)

```bash
python -m flux t2i \
  --name flux-schnell \
  --prompt "a serene lake at sunset" \
  --width 1024 \
  --height 1024
```

Fast 4-step generation for rapid prototyping.

### High-Quality Generation (Dev Model)

```bash
python -m flux t2i \
  --name flux-dev \
  --prompt "a detailed oil painting of a medieval castle" \
  --width 1360 \
  --height 768 \
  --num_steps 50 \
  --guidance 3.5 \
  --seed 42
```

50-step generation with guidance for best quality.

### Memory-Constrained Generation

```bash
python -m flux t2i \
  --name flux-dev \
  --offload \
  --prompt "a futuristic cityscape"
```

Enables generation on GPUs with limited VRAM.

### Optimized Generation (TensorRT)

```bash
python -m flux t2i \
  --trt \
  --trt_transformer_precision fp8 \
  --name flux-dev \
  --prompt "a photorealistic portrait"
```

Fastest inference with FP8 precision.

### Interactive Experimentation

```bash
python -m flux t2i \
  --name flux-dev \
  --loop
```

Launch interactive mode for iterative refinement.

### Batch Generation

```bash
python -m flux t2i \
  --name flux-dev \
  --prompt "mountains|forests|deserts|oceans" \
  --num_steps 30
```

Generate multiple images without model reload.

**Sources**: [src/flux/cli.py:103-302]()

---

# Page: Gradio Web Interface

# Gradio Web Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [demo_gr.py](demo_gr.py)

</details>



This document covers the Gradio-based web interface for FLUX image generation, which provides an interactive web application for generating images using FLUX models. The interface supports both text-to-image and image-to-image generation with configurable parameters and real-time feedback.

For command-line usage, see [Command Line Interface](#2.1). For other web interfaces, see [Streamlit Interfaces](#2.3). For programmatic integration, see [Python API Integration](#2.4).

## Purpose and Architecture

The Gradio web interface serves as an interactive frontend for FLUX image generation, built around the `FluxGenerator` class and Gradio's web framework. It provides a user-friendly way to experiment with FLUX models without requiring command-line knowledge.

### System Architecture

```mermaid
graph TB
    subgraph "Web Interface Layer"
        GradioApp["gr.Blocks()"]
        UIComponents["UI Components"]
        EventHandlers["Event Handlers"]
    end
    
    subgraph "Application Logic"
        FluxGenerator["FluxGenerator class"]
        CreateDemo["create_demo()"]
        GetModels["get_models()"]
    end
    
    subgraph "FLUX Core Integration"
        ModelLoader["Model Loading"]
        SamplingPipeline["Sampling Pipeline"]
        ImageProcessing["Image Processing"]
    end
    
    subgraph "Model Components"
        T5Model["T5 Text Encoder"]
        CLIPModel["CLIP Text Encoder"]
        FlowModel["Flow Model"]
        AutoEncoder["AutoEncoder"]
        NSFWClassifier["NSFW Classifier"]
    end
    
    subgraph "Output Processing"
        WatermarkEmbedding["embed_watermark()"]
        ImageSaving["Image Saving"]
        MetadataEmbedding["EXIF Metadata"]
        UsageTracking["track_usage_via_api()"]
    end
    
    GradioApp --> CreateDemo
    CreateDemo --> FluxGenerator
    FluxGenerator --> GetModels
    GetModels --> ModelLoader
    
    FluxGenerator --> SamplingPipeline
    SamplingPipeline --> ImageProcessing
    
    ModelLoader --> T5Model
    ModelLoader --> CLIPModel
    ModelLoader --> FlowModel
    ModelLoader --> AutoEncoder
    ModelLoader --> NSFWClassifier
    
    ImageProcessing --> WatermarkEmbedding
    WatermarkEmbedding --> ImageSaving
    ImageSaving --> MetadataEmbedding
    FluxGenerator --> UsageTracking
    
    UIComponents --> EventHandlers
    EventHandlers --> FluxGenerator
```

Sources: [demo_gr.py:1-263]()

## Core Components

### FluxGenerator Class

The `FluxGenerator` class encapsulates the entire image generation pipeline and model management:

```mermaid
graph TB
    subgraph "FluxGenerator Initialization"
        Constructor["__init__()"]
        ModelName["model_name"]
        Device["device"]
        Offload["offload"]
        TrackUsage["track_usage"]
    end
    
    subgraph "Model Loading"
        GetModelsCall["get_models()"]
        T5Load["load_t5()"]
        CLIPLoad["load_clip()"]
        FlowLoad["load_flow_model()"]
        AELoad["load_ae()"]
        NSFWLoad["pipeline()"]
    end
    
    subgraph "Generation Pipeline"
        GenerateImage["generate_image()"]
        SamplingOptions["SamplingOptions"]
        NoiseGeneration["get_noise()"]
        Schedule["get_schedule()"]
        Prepare["prepare()"]
        Denoise["denoise()"]
        Decode["ae.decode()"]
        Unpack["unpack()"]
    end
    
    Constructor --> GetModelsCall
    GetModelsCall --> T5Load
    GetModelsCall --> CLIPLoad
    GetModelsCall --> FlowLoad
    GetModelsCall --> AELoad
    GetModelsCall --> NSFWLoad
    
    GenerateImage --> SamplingOptions
    SamplingOptions --> NoiseGeneration
    NoiseGeneration --> Schedule
    Schedule --> Prepare
    Prepare --> Denoise
    Denoise --> Decode
    Decode --> Unpack
```

Sources: [demo_gr.py:36-173]()

| Component | Purpose | Key Features |
|-----------|---------|--------------|
| `FluxGenerator.__init__()` | Initialize generator with model configuration | Device management, model loading, offload support |
| `FluxGenerator.generate_image()` | Core generation method | Supports text-to-image and image-to-image |
| `get_models()` | Load all required models | T5, CLIP, Flow model, AutoEncoder, NSFW classifier |

### User Interface Components

The Gradio interface provides comprehensive controls for image generation:

```mermaid
graph TB
    subgraph "Input Controls"
        Prompt["gr.Textbox 'Prompt'"]
        DoImg2Img["gr.Checkbox 'Image to Image'"]
        InitImage["gr.Image 'Input Image'"]
        ImageStrength["gr.Slider 'Noising strength'"]
    end
    
    subgraph "Advanced Options"
        Width["gr.Slider 'Width'"]
        Height["gr.Slider 'Height'"]
        NumSteps["gr.Slider 'Number of steps'"]
        Guidance["gr.Slider 'Guidance'"]
        Seed["gr.Textbox 'Seed'"]
        AddMetadata["gr.Checkbox 'Add sampling metadata'"]
    end
    
    subgraph "Output Components"
        OutputImage["gr.Image 'Generated Image'"]
        SeedOutput["gr.Number 'Used Seed'"]
        WarningText["gr.Textbox 'Warning'"]
        DownloadBtn["gr.File 'Download'"]
    end
    
    subgraph "Actions"
        GenerateBtn["gr.Button 'Generate'"]
        UpdateImg2Img["update_img2img()"]
    end
    
    Prompt --> GenerateBtn
    DoImg2Img --> UpdateImg2Img
    UpdateImg2Img --> InitImage
    UpdateImg2Img --> ImageStrength
    
    GenerateBtn --> OutputImage
    GenerateBtn --> SeedOutput
    GenerateBtn --> WarningText
    GenerateBtn --> DownloadBtn
```

Sources: [demo_gr.py:184-243]()

### Model-Specific Behavior

The interface adapts its behavior based on the selected model:

| Model | Steps Default | Guidance | Image-to-Image |
|-------|---------------|----------|----------------|
| `flux-schnell` | 4 | Fixed (non-interactive) | Disabled |
| `flux-dev` | 50 | Adjustable (1.0-10.0) | Enabled |

Sources: [demo_gr.py:182, 193, 202-205]()

## Key Features

### Memory Management and Offloading

The interface supports CPU offloading for memory-constrained environments:

```mermaid
graph TB
    subgraph "Normal Mode"
        AllGPU["All models on GPU"]
        FastInference["Fast inference"]
        HighMemory["High memory usage"]
    end
    
    subgraph "Offload Mode"
        CPUStorage["Models on CPU"]
        GPUTransfer["Dynamic GPU transfer"]
        LowMemory["Low memory usage"]
        SlowerInference["Slower inference"]
    end
    
    subgraph "Offload Sequence"
        T5ToGPU["T5 + CLIP to GPU"]
        PrepareInputs["prepare()"]
        TEToCPU["T5 + CLIP to CPU"]
        ModelToGPU["Flow model to GPU"]
        Denoise["denoise()"]
        ModelToCPU["Flow model to CPU"]
        AEToGPU["AutoEncoder to GPU"]
        Decode["decode()"]
        AEToCPU["AutoEncoder to CPU"]
    end
    
    CPUStorage --> T5ToGPU
    T5ToGPU --> PrepareInputs
    PrepareInputs --> TEToCP
    TEToCP --> ModelToGPU
    ModelToGPU --> Denoise
    Denoise --> ModelToCPU
    ModelToCPU --> AEToGPU
    AEToGPU --> Decode
    Decode --> AEToCPU
```

Sources: [demo_gr.py:87-141]()

### NSFW Content Filtering

The interface includes automatic NSFW content detection:

- Uses `Falconsai/nsfw_image_detection` model
- Threshold set to `NSFW_THRESHOLD = 0.85`
- Blocks output and shows warning for detected NSFW content

Sources: [demo_gr.py:24, 32, 151-172]()

### Image Metadata and Export

Generated images include comprehensive metadata:

| EXIF Field | Value |
|------------|-------|
| `Software` | `"AI generated;txt2img;flux"` or `"AI generated;img2img;flux"` |
| `Make` | `"Black Forest Labs"` |
| `Model` | Model name (e.g., `"flux-schnell"`) |
| `ImageDescription` | User prompt (if metadata enabled) |

Sources: [demo_gr.py:156-165]()

### Usage Tracking Integration

When enabled, the interface tracks usage for commercial licensing:

```mermaid
graph TB
    subgraph "Usage Tracking Flow"
        GenerateSuccess["Successful generation"]
        NSFWCheck["NSFW score < threshold"]
        TrackUsageFlag["track_usage = True"]
        TrackUsageAPI["track_usage_via_api()"]
    end
    
    GenerateSuccess --> NSFWCheck
    NSFWCheck --> TrackUsageFlag
    TrackUsageFlag --> TrackUsageAPI
```

Sources: [demo_gr.py:167-168]()

## Configuration and Deployment

### Command Line Arguments

The interface accepts several configuration options:

| Argument | Default | Purpose |
|----------|---------|---------|
| `--name` | `"flux-schnell"` | Model name from available configs |
| `--device` | Auto-detect | Device for model execution |
| `--offload` | `False` | Enable CPU offloading |
| `--share` | `False` | Create public Gradio link |
| `--track_usage` | `False` | Enable usage tracking |

Sources: [demo_gr.py:249-262]()

### Deployment Example

```bash
# Basic deployment
python demo_gr.py --name flux-dev

# Memory-efficient deployment
python demo_gr.py --name flux-dev --offload --device cuda

# Public deployment with tracking
python demo_gr.py --name flux-dev --share --track_usage
```

### Integration with FLUX Core

The interface integrates with core FLUX components:

```mermaid
graph TB
    subgraph "demo_gr.py Imports"
        CLIImport["from flux.cli import SamplingOptions"]
        SamplingImport["from flux.sampling import denoise, get_noise, get_schedule, prepare, unpack"]
        UtilImport["from flux.util import configs, embed_watermark, load_ae, load_clip, load_flow_model, load_t5, track_usage_via_api"]
    end
    
    subgraph "Core Usage"
        SamplingOpts["SamplingOptions(prompt, width, height, num_steps, guidance, seed)"]
        NoiseGen["get_noise() -> noise tensor"]
        Scheduler["get_schedule() -> timesteps"]
        TextPrep["prepare() -> conditioning"]
        Denoiser["denoise() -> latents"]
        Unpacker["unpack() -> processed latents"]
    end
    
    CLIImport --> SamplingOpts
    SamplingImport --> NoiseGen
    SamplingImport --> Scheduler
    SamplingImport --> TextPrep
    SamplingImport --> Denoiser
    SamplingImport --> Unpacker
```

Sources: [demo_gr.py:12-22, 67-134]()

The Gradio interface provides a comprehensive, user-friendly way to interact with FLUX models while maintaining full integration with the core sampling pipeline and model management systems.

---

# Page: Streamlit Interfaces

# Streamlit Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [demo_st.py](demo_st.py)
- [demo_st_fill.py](demo_st_fill.py)
- [docs/fill.md](docs/fill.md)
- [src/flux/__main__.py](src/flux/__main__.py)

</details>



The FLUX system provides two Streamlit-based web interfaces for interactive image generation and editing. These interfaces offer user-friendly web applications for accessing FLUX model capabilities without requiring command-line expertise.

For command-line usage, see [Command Line Interface](#2.1). For other web interfaces, see [Gradio Web Interface](#2.2).

## Interface Overview

FLUX includes two primary Streamlit applications:

| Interface | File | Purpose | Supported Models |
|-----------|------|---------|------------------|
| Main Demo | `demo_st.py` | Text-to-image and image-to-image generation | `flux-schnell`, `flux-dev` |
| Fill Demo | `demo_st_fill.py` | Inpainting and outpainting operations | `flux-dev-fill` |

```mermaid
graph TB
    subgraph "Streamlit Interfaces"
        MainDemo["demo_st.py<br/>Text-to-Image Interface"]
        FillDemo["demo_st_fill.py<br/>Inpainting Interface"]
    end
    
    subgraph "Core Components"
        ModelCache["@st.cache_resource()<br/>get_models()"]
        SamplingEngine["flux.sampling module<br/>denoise, prepare"]
        UtilModule["flux.util module<br/>load_*, embed_watermark"]
    end
    
    subgraph "User Interactions"
        FileUpload["st.file_uploader()<br/>Image input"]
        Canvas["st_canvas()<br/>Mask drawing"]
        Controls["st.slider(), st.number_input()<br/>Parameter controls"]
        TextInput["st_keyup()<br/>Prompt input"]
    end
    
    subgraph "Model Operations"
        FluxDev["flux-dev model<br/>Standard generation"]
        FluxSchnell["flux-schnell model<br/>Fast generation"]
        FluxFill["flux-dev-fill model<br/>Inpainting operations"]
    end
    
    MainDemo --> ModelCache
    FillDemo --> ModelCache
    ModelCache --> SamplingEngine
    ModelCache --> UtilModule
    
    MainDemo --> FileUpload
    FillDemo --> FileUpload
    FillDemo --> Canvas
    MainDemo --> Controls
    FillDemo --> Controls
    MainDemo --> TextInput
    FillDemo --> TextInput
    
    ModelCache --> FluxDev
    ModelCache --> FluxSchnell
    ModelCache --> FluxFill
```

**Sources:** [demo_st.py:1-297](), [demo_st_fill.py:1-503]()

## Main Text-to-Image Interface

The primary Streamlit interface in `demo_st.py` provides comprehensive text-to-image and image-to-image generation capabilities.

### Model Loading and Caching

The interface uses Streamlit's caching mechanism for efficient model management:

```mermaid
graph TB
    subgraph "Model Loading Pipeline"
        CacheDecorator["@st.cache_resource()<br/>get_models() function"]
        ModelSelection["st.selectbox()<br/>Model selection UI"]
        LoadCheckbox["st.checkbox()<br/>Load model control"]
    end
    
    subgraph "Model Components"
        T5["load_t5()<br/>Text encoder"]
        CLIP["load_clip()<br/>Image encoder"]
        FlowModel["load_flow_model()<br/>Main generative model"]
        AutoEncoder["load_ae()<br/>Latent space conversion"]
        NSFWClassifier["pipeline()<br/>NSFW detection"]
    end
    
    subgraph "Device Management"
        DeviceParam["device parameter<br/>CUDA/CPU selection"]
        OffloadParam["offload parameter<br/>Memory optimization"]
        CPUOffload["CPU offloading<br/>Memory management"]
    end
    
    ModelSelection --> CacheDecorator
    LoadCheckbox --> CacheDecorator
    CacheDecorator --> T5
    CacheDecorator --> CLIP
    CacheDecorator --> FlowModel
    CacheDecorator --> AutoEncoder
    CacheDecorator --> NSFWClassifier
    
    DeviceParam --> T5
    DeviceParam --> CLIP
    OffloadParam --> CPUOffload
    CPUOffload --> FlowModel
    CPUOffload --> AutoEncoder
```

The `get_models()` function handles model instantiation with device placement and memory optimization:

- **T5 Text Encoder**: Maximum length varies by model (256 for schnell, 512 for dev)
- **CLIP Encoder**: Standard OpenAI CLIP model for image understanding
- **Flow Model**: Core FLUX generative model with CPU offloading support
- **AutoEncoder**: Latent space encoder/decoder with offloading capability
- **NSFW Classifier**: Falconsai model for content filtering

**Sources:** [demo_st.py:31-38](), [demo_st.py:65-76]()

### Generation Pipeline

The interface implements a complete generation pipeline with parameter controls:

```mermaid
graph TB
    subgraph "Parameter Controls"
        PromptInput["st_keyup()<br/>Interactive prompt input"]
        DimensionControls["st.number_input()<br/>Width/Height (16-pixel aligned)"]
        StepControl["st.number_input()<br/>Number of steps"]
        GuidanceControl["st.number_input()<br/>Guidance scale"]
        SeedControl["st.text_input()<br/>Seed specification"]
    end
    
    subgraph "Generation Process"
        NoiseGeneration["get_noise()<br/>Initial noise tensor"]
        ScheduleGeneration["get_schedule()<br/>Timestep schedule"]
        TextPreparation["prepare()<br/>Text conditioning"]
        Denoising["denoise()<br/>Iterative denoising"]
        Unpacking["unpack()<br/>Latent unpacking"]
        Decoding["ae.decode()<br/>Pixel space conversion"]
    end
    
    subgraph "Output Processing"
        Watermarking["embed_watermark()<br/>Watermark embedding"]
        NSFWCheck["nsfw_classifier()<br/>Content filtering"]
        ImageSaving["Image.save()<br/>JPEG with EXIF"]
        DisplayResult["st.image()<br/>Result display"]
    end
    
    PromptInput --> TextPreparation
    DimensionControls --> NoiseGeneration
    StepControl --> ScheduleGeneration
    GuidanceControl --> Denoising
    SeedControl --> NoiseGeneration
    
    NoiseGeneration --> Denoising
    ScheduleGeneration --> Denoising
    TextPreparation --> Denoising
    Denoising --> Unpacking
    Unpacking --> Decoding
    
    Decoding --> Watermarking
    Watermarking --> NSFWCheck
    NSFWCheck --> ImageSaving
    ImageSaving --> DisplayResult
```

**Sources:** [demo_st.py:186-234](), [demo_st.py:240-289]()

### Image-to-Image Functionality

The interface supports image-to-image generation with controllable noising strength:

- **Upload Handling**: `get_image()` function processes uploaded images with normalization
- **Strength Control**: Slider for controlling how much noise is added to input images
- **Dimension Management**: Automatic resizing or cropping to maintain aspect ratios
- **Latent Encoding**: Input images are encoded to latent space before processing

**Sources:** [demo_st.py:41-55](), [demo_st.py:78-99](), [demo_st.py:171-184]()

## Fill Interface for Inpainting and Outpainting

The `demo_st_fill.py` interface provides specialized functionality for image inpainting and outpainting operations.

### Inpainting Mode

Inpainting allows users to draw masks on images to specify areas for regeneration:

```mermaid
graph TB
    subgraph "Canvas Interface"
        ImageUpload["st.file_uploader()<br/>Image input"]
        CanvasWidget["st_canvas()<br/>Interactive drawing"]
        BrushControls["st.slider()<br/>Brush size control"]
        MaskCreation["canvas_result.image_data<br/>Alpha channel extraction"]
    end
    
    subgraph "Image Processing"
        ImageResize["resize()<br/>Dimension constraints"]
        DimensionCheck["32-pixel alignment<br/>Validation"]
        MaskGeneration["Image.fromarray()<br/>Mask creation"]
        TempFileManagement["tempfile.NamedTemporaryFile<br/>File handling"]
    end
    
    subgraph "Generation Pipeline"
        FillPreparation["prepare_fill()<br/>Inpainting conditioning"]
        NoiseGeneration["get_noise()<br/>Noise tensor"]
        Denoising["denoise()<br/>Masked denoising"]
        ResultDecoding["unpack() + ae.decode()<br/>Result processing"]
    end
    
    ImageUpload --> ImageResize
    ImageResize --> DimensionCheck
    DimensionCheck --> CanvasWidget
    CanvasWidget --> BrushControls
    CanvasWidget --> MaskCreation
    MaskCreation --> MaskGeneration
    MaskGeneration --> TempFileManagement
    
    TempFileManagement --> FillPreparation
    FillPreparation --> NoiseGeneration
    NoiseGeneration --> Denoising
    Denoising --> ResultDecoding
```

The inpainting mode uses the `streamlit_drawable_canvas` component for interactive mask creation with dimension tracking and state management.

**Sources:** [demo_st_fill.py:279-306](), [demo_st_fill.py:335-348]()

### Outpainting Mode

Outpainting extends images by adding borders and generating content in the expanded areas:

```mermaid
graph TB
    subgraph "Outpainting Controls"
        ZoomAllControl["st.slider()<br/>Zoom Out Amount"]
        AdvancedControls["st.expander()<br/>Per-side zoom controls"]
        LeftZoom["zoom_left slider"]
        RightZoom["zoom_right slider"]
        UpZoom["zoom_up slider"]
        DownZoom["zoom_down slider"]
        OverlapControl["st.slider()<br/>Overlap control"]
    end
    
    subgraph "Border Generation"
        BorderCalculation["add_border_and_mask()<br/>Border size calculation"]
        ImageExpansion["Image.new()<br/>Expanded canvas"]
        MaskCreation["Image.new()<br/>White mask generation"]
        OverlapAdjustment["Overlap region<br/>Fine-tuning"]
    end
    
    subgraph "Preview and Generation"
        PreviewDisplay["st.columns()<br/>Side-by-side preview"]
        ImagePreview["Bordered image display"]
        MaskPreview["Mask visualization"]
        GenerationProcess["Same as inpainting<br/>prepare_fill() pipeline"]
    end
    
    ZoomAllControl --> BorderCalculation
    AdvancedControls --> LeftZoom
    AdvancedControls --> RightZoom
    AdvancedControls --> UpZoom
    AdvancedControls --> DownZoom
    OverlapControl --> BorderCalculation
    
    BorderCalculation --> ImageExpansion
    ImageExpansion --> MaskCreation
    MaskCreation --> OverlapAdjustment
    
    OverlapAdjustment --> PreviewDisplay
    PreviewDisplay --> ImagePreview
    PreviewDisplay --> MaskPreview
    ImagePreview --> GenerationProcess
    MaskPreview --> GenerationProcess
```

The `add_border_and_mask()` function creates bordered images with precise control over expansion in each direction and mask overlap regions.

**Sources:** [demo_st_fill.py:31-79](), [demo_st_fill.py:244-277]()

## Common Features and Utilities

Both interfaces share several common features and utility functions:

### Image Size Management

- **Automatic Resizing**: The `resize()` function ensures images stay within 0.5-2.0 megapixel bounds
- **32-Pixel Alignment**: All dimensions are rounded to multiples of 32 for model compatibility
- **Downscaling Controls**: Interactive sliders for reducing image size when needed

### Memory Management

- **CPU Offloading**: Models can be moved between CPU and GPU to manage memory usage
- **Torch Cache Clearing**: `torch.cuda.empty_cache()` calls optimize GPU memory
- **Device Management**: Automatic device selection with CUDA availability detection

### Content Safety

- **NSFW Detection**: Both interfaces use the Falconsai NSFW classifier
- **Threshold Filtering**: Images above 0.85 NSFW score are blocked
- **Content Warnings**: User-friendly warnings for potentially inappropriate content

### Output Management

- **EXIF Metadata**: Generated images include model information and generation parameters
- **Watermarking**: `embed_watermark()` function adds invisible watermarks to outputs
- **File Naming**: Automatic sequential naming with conflict resolution
- **Download Support**: Streamlit download buttons for full-resolution images

**Sources:** [demo_st.py:240-278](), [demo_st_fill.py:92-113](), [demo_st_fill.py:427-457]()

## Usage and Deployment

Both Streamlit interfaces can be launched directly as Python applications:

```bash
# Main text-to-image interface
python demo_st.py

# Fill interface for inpainting/outpainting
python demo_st_fill.py
```

The interfaces accept the same parameters as the CLI tools, including device selection, memory offloading, and output directory configuration.

**Sources:** [demo_st.py:292-297](), [demo_st_fill.py:497-503]()

---

# Page: Python API Integration

# Python API Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/text-to-image.md](docs/text-to-image.md)
- [model_licenses/LICENSE-FLUX1-dev](model_licenses/LICENSE-FLUX1-dev)
- [src/flux/sampling.py](src/flux/sampling.py)
- [src/flux/util.py](src/flux/util.py)

</details>



This page documents programmatic access to FLUX models through Python. FLUX supports multiple integration methods: HuggingFace Diffusers library for standardized access, direct imports from the `flux` module for custom workflows, and ecosystem compatibility with tools like ComfyUI.

## Overview

FLUX models can be integrated into Python applications through four primary approaches:

| Approach | Best For | Complexity | Flexibility |
|----------|----------|------------|-------------|
| **HuggingFace Diffusers** | Quick integration, standard pipelines | Low | Medium |
| **Direct Python Imports** | Custom workflows, research | Medium | High |
| **ComfyUI Integration** | Node-based workflows, UI-driven generation | Low | Medium |
| **BFL API Client** | Cloud-based inference, no local resources | Low | Low |

**Python Integration Architecture**

```mermaid
graph TB
    subgraph "User Code"
        UserApp["Python Application"]
    end
    
    subgraph "Diffusers Integration"
        FluxPipeline["FluxPipeline<br/>from diffusers"]
        HFHub["HuggingFace Hub<br/>Model Downloads"]
    end
    
    subgraph "Direct Integration"
        LoadFlowModel["load_flow_model()<br/>src/flux/util.py:657"]
        LoadT5["load_t5()<br/>src/flux/util.py:689"]
        LoadClip["load_clip()<br/>src/flux/util.py:694"]
        LoadAE["load_ae()<br/>src/flux/util.py:698"]
        Prepare["prepare()<br/>src/flux/sampling.py:36"]
        Denoise["denoise()<br/>src/flux/sampling.py:308"]
        Unpack["unpack()<br/>src/flux/sampling.py:356"]
    end
    
    subgraph "Ecosystem"
        ComfyUI["ComfyUI Nodes<br/>Third-party"]
    end
    
    UserApp -->|"FluxPipeline.from_pretrained()"| FluxPipeline
    UserApp -->|"from flux.util import *"| LoadFlowModel
    UserApp -->|"Node-based workflow"| ComfyUI
    
    FluxPipeline --> HFHub
    
    LoadFlowModel --> Prepare
    LoadT5 --> Prepare
    LoadClip --> Prepare
    Prepare --> Denoise
    Denoise --> Unpack
    LoadAE --> Unpack
    
    ComfyUI -.->|"Uses internally"| LoadFlowModel
```

Sources: [docs/text-to-image.md:69-99](), [src/flux/util.py:657-711](), [src/flux/sampling.py:36-365]()

## Installation and Setup

### HuggingFace Diffusers Integration

The recommended approach is using the HuggingFace Diffusers library, which provides seamless integration with FLUX models:

```bash
pip install git+https://github.com/huggingface/diffusers.git
```

This approach doesn't require the FLUX repository to be installed locally, as models are downloaded automatically from HuggingFace Hub.

### Direct Model Loading

For advanced use cases or local development, install the FLUX package:

```bash
cd $HOME && git clone https://github.com/black-forest-labs/flux
cd $HOME/flux
python3.10 -m venv .venv
source .venv/bin/activate
pip install -e ".[all]"
```

### API Integration Setup

For cloud-based inference, obtain an API key from Black Forest Labs:

1. Register at [api.bfl.ml](https://api.bfl.ml/)
2. Set the environment variable:
   ```bash
   export BFL_API_KEY=<your_key_here>
   ```

Sources: [docs/text-to-image.md:70-74](), [README.md:8-16](), [src/flux/api.py:124-127]()

## HuggingFace Diffusers Integration

### FluxPipeline Class

The `FluxPipeline` class is the primary interface for using FLUX models through the Diffusers library. It provides a standardized API for text-to-image generation.

#### Available Models

| Model ID | Repository | License | Description |
|----------|------------|---------|-------------|
| `black-forest-labs/FLUX.1-schnell` | HuggingFace | Apache 2.0 | Fast generation (1-4 steps) |
| `black-forest-labs/FLUX.1-dev` | HuggingFace | Non-Commercial | Development model |

#### Basic Usage

```python
import torch
from diffusers import FluxPipeline

# Load the model
model_id = "black-forest-labs/FLUX.1-schnell"
pipe = FluxPipeline.from_pretrained(model_id, torch_dtype=torch.bfloat16)

# Optional: Enable CPU offloading to save VRAM
pipe.enable_model_cpu_offload()

# Generate an image
prompt = "A cat holding a sign that says hello world"
image = pipe(
    prompt,
    output_type="pil",
    num_inference_steps=4,  # Use more steps for dev model
    generator=torch.Generator("cpu").manual_seed(42)
).images[0]

# Save the result
image.save("output.png")
```

#### FluxPipeline Architecture

```mermaid
classDiagram
    class FluxPipeline {
        +FluxTransformer2DModel transformer
        +AutoencoderKL vae
        +CLIPTextModel text_encoder
        +T5EncoderModel text_encoder_2
        +CLIPTokenizer tokenizer
        +T5TokenizerFast tokenizer_2
        +FluxScheduler scheduler
        +from_pretrained() FluxPipeline
        +enable_model_cpu_offload() void
        +__call__(prompt, height, width, num_inference_steps, guidance_scale, generator) StableDiffusionPipelineOutput
    }
    
    class StableDiffusionPipelineOutput {
        +List[PIL.Image] images
        +List[bool] nsfw_content_detected
    }
    
    FluxPipeline --> StableDiffusionPipelineOutput : returns
```

Sources: [docs/text-to-image.md:68-98]()

### FluxPipeline Parameters

The `FluxPipeline.__call__()` method accepts the following parameters:

| Parameter | Type | Description | Default | Notes |
|-----------|------|-------------|---------|-------|
| `prompt` | str / list[str] | Text prompt(s) for generation | (Required) | Supports batch generation |
| `height` | int | Image height in pixels | 1024 | Must be multiple of 8 |
| `width` | int | Image width in pixels | 1024 | Must be multiple of 8 |
| `num_inference_steps` | int | Number of denoising steps | 4 (schnell), 50 (dev) | More steps = higher quality |
| `guidance_scale` | float | Classifier-free guidance scale | 3.5 | Only for dev models |
| `generator` | torch.Generator | RNG for reproducibility | None | For deterministic outputs |
| `output_type` | str | Output format | "pil" | "pil" or "pt" (torch.Tensor) |
| `return_dict` | bool | Return dict vs tuple | True | - |

### Performance Optimization

The `FluxPipeline` supports several optimization techniques:

```python
# Enable CPU offloading to save VRAM
pipe.enable_model_cpu_offload()

# Use torch.compile for faster inference (PyTorch 2.0+)
pipe.transformer = torch.compile(pipe.transformer)

# Use different data types
pipe = FluxPipeline.from_pretrained(model_id, torch_dtype=torch.bfloat16)
```

Sources: [docs/text-to-image.md:78-98]()

## Direct Model Loading

Direct imports from the `flux` module provide full control over model loading and inference. This approach is used internally by the CLI and enables custom workflows.

### Model Loading Functions

The `flux.util` module provides functions for loading model components. All functions return PyTorch modules ready for inference:

**Component Loading Functions**

```mermaid
graph TB
    subgraph "flux.util Loading Functions"
        LoadFlow["load_flow_model(name, device)<br/>Line 657-686<br/>Returns: Flux or FluxLoraWrapper"]
        LoadT5["load_t5(device, max_length)<br/>Line 689-691<br/>Returns: HFEmbedder"]
        LoadClip["load_clip(device)<br/>Line 694-695<br/>Returns: HFEmbedder"]
        LoadAE["load_ae(name, device)<br/>Line 698-711<br/>Returns: AutoEncoder"]
    end
    
    subgraph "Configuration System"
        ConfigsDict["configs: dict[str, ModelSpec]<br/>Line 298-613"]
        ModelSpec["ModelSpec dataclass<br/>Line 287-296<br/>params, ae_params, repo_id"]
        GetCheckpointPath["get_checkpoint_path()<br/>Line 64-105<br/>Downloads from HF if needed"]
    end
    
    subgraph "Model Classes"
        FluxClass["Flux(FluxParams)<br/>src/flux/model.py"]
        FluxLoraWrapper["FluxLoraWrapper<br/>src/flux/model.py"]
        HFEmbedder["HFEmbedder<br/>src/flux/modules/conditioner.py"]
        AutoEncoder["AutoEncoder<br/>src/flux/modules/autoencoder.py"]
    end
    
    LoadFlow --> ConfigsDict
    ConfigsDict --> ModelSpec
    LoadFlow --> GetCheckpointPath
    GetCheckpointPath --> FluxClass
    GetCheckpointPath --> FluxLoraWrapper
    
    LoadT5 --> HFEmbedder
    LoadClip --> HFEmbedder
    LoadAE --> AutoEncoder
```

**Supported Model Names**

The `configs` dictionary [src/flux/util.py:298-613]() defines model specifications for:

| Model Name | Config Key | Type | Notes |
|------------|------------|------|-------|
| FLUX.1 dev | `"flux-dev"` | Full model | Base dev model |
| FLUX.1 schnell | `"flux-schnell"` | Full model | Apache 2.0 license |
| FLUX.1 Krea dev | `"flux-dev-krea"` | Full model | Photography-focused |
| FLUX.1 Canny dev | `"flux-dev-canny"` | Full model (128 in_channels) | Edge conditioning |
| FLUX.1 Canny dev LoRA | `"flux-dev-canny-lora"` | LoRA adapter | Requires dev base |
| FLUX.1 Depth dev | `"flux-dev-depth"` | Full model (128 in_channels) | Depth conditioning |
| FLUX.1 Depth dev LoRA | `"flux-dev-depth-lora"` | LoRA adapter | Requires dev base |
| FLUX.1 Redux dev | `"flux-dev-redux"` | Adapter | Image variation |
| FLUX.1 Fill dev | `"flux-dev-fill"` | Full model (384 in_channels) | Inpainting |
| FLUX.1 Kontext dev | `"flux-dev-kontext"` | Full model | Image editing |

### Complete Generation Example

```python
import torch
from flux.util import load_flow_model, load_t5, load_clip, load_ae, configs
from flux.sampling import get_noise, prepare, denoise, unpack, get_schedule

# Configuration
name = "flux-schnell"
device = torch.device("cuda")
num_steps = 4
seed = 42
prompt = "A serene mountain landscape at sunset"
width, height = 1024, 1024

# Load all components
model = load_flow_model(name, device=device)
t5 = load_t5(device=device, max_length=512)
clip = load_clip(device=device)
ae = load_ae(name, device=device)

# Generate initial noise
x = get_noise(
    num_samples=1,
    height=height,
    width=width,
    device=device,
    dtype=torch.bfloat16,
    seed=seed
)

# Prepare embeddings and packed latents
inp = prepare(t5, clip, x, prompt)

# Get timestep schedule
timesteps = get_schedule(
    num_steps=num_steps,
    image_seq_len=(height // 16) * (width // 16),
    shift=False  # No shift for schnell
)

# Denoise
x = denoise(
    model=model,
    **inp,
    timesteps=timesteps,
    guidance=1.0  # No guidance for schnell
)

# Unpack and decode
x = unpack(x.float(), height, width)
with torch.autocast(device_type=device.type, dtype=torch.bfloat16):
    x = ae.decode(x)

# x is now a torch.Tensor with shape [1, 3, height, width] in range [-1, 1]
```

Sources: [src/flux/util.py:657-711](), [src/flux/sampling.py:17-365](), [src/flux/util.py:298-613]()

### Environment Variables for Model Paths

The `get_checkpoint_path()` function [src/flux/util.py:64-105]() checks environment variables before downloading from HuggingFace:

| Variable | Used By | Description | Priority |
|----------|---------|-------------|----------|
| `FLUX_MODEL` | `load_flow_model()` | Main FLUX transformer model | 1st check |
| `FLUX_AE` | `load_ae()` | AutoEncoder for encode/decode | 1st check |
| `FLUX_LORA` | `load_flow_model()` | LoRA adapter weights | 1st check |
| `FLUX_REDUX` | Redux models | Redux image encoder | 1st check |
| `HF_TOKEN` | All loaders | HuggingFace authentication | Auth only |

**Path Resolution Order:**

1. Check environment variable (e.g., `FLUX_MODEL`)
2. Check local cache: `checkpoints/<repo_id>/<filename>`
3. Download from HuggingFace using `hf_hub_download()`

```python
# Example: Override model paths
import os
os.environ["FLUX_MODEL"] = "/path/to/custom/flux1-dev.safetensors"
os.environ["FLUX_AE"] = "/path/to/custom/ae.safetensors"

# Now load_flow_model will use the custom paths
from flux.util import load_flow_model, load_ae
model = load_flow_model("flux-dev")
ae = load_ae("flux-dev")
```

**HuggingFace Authentication**

For gated models, set `HF_TOKEN` or use `huggingface-cli login`:

```bash
export HF_TOKEN=hf_xxxxxxxxxxxxx
```

The `ensure_hf_auth()` function [src/flux/util.py:27-42]() handles authentication automatically.

Sources: [src/flux/util.py:64-105](), [src/flux/util.py:27-42](), [docs/text-to-image.md:13-16]()

## Custom Workflows with Direct Imports

Direct imports enable custom workflows beyond standard text-to-image generation.

### Specialized Prepare Functions

The `flux.sampling` module provides specialized `prepare` variants for different conditioning modes:

| Function | Purpose | Input Conditioning | Used By |
|----------|---------|-------------------|---------|
| `prepare()` | Base text-to-image | T5 + CLIP text embeddings | flux-dev, flux-schnell |
| `prepare_control()` | Structural control | Canny or Depth image encoder | flux-dev-canny, flux-dev-depth |
| `prepare_fill()` | Inpainting/outpainting | Image + binary mask | flux-dev-fill |
| `prepare_redux()` | Image variation | Redux image encoder | flux-dev-redux |
| `prepare_kontext()` | Context-aware editing | Image sequence concatenation | flux-dev-kontext |

**Control Model Workflow**

```python
from flux.util import load_flow_model, load_t5, load_clip, load_ae
from flux.sampling import prepare_control, denoise, unpack, get_schedule, get_noise
from flux.modules.image_embedders import CannyImageEncoder

# Load components
model = load_flow_model("flux-dev-canny")
t5, clip = load_t5(), load_clip()
ae = load_ae("flux-dev-canny")
encoder = CannyImageEncoder()

# Initialize noise
x = get_noise(1, height=1024, width=1024, device="cuda", dtype=torch.bfloat16, seed=42)

# Prepare with Canny edge conditioning
inp = prepare_control(
    t5=t5,
    clip=clip,
    img=x,
    prompt="A detailed architectural drawing",
    ae=ae,
    encoder=encoder,
    img_cond_path="edges.png"  # Canny edge map
)

# Denoise and decode
timesteps = get_schedule(num_steps=50, image_seq_len=(1024//16)*(1024//16), shift=True)
x = denoise(model, **inp, timesteps=timesteps, guidance=3.5)
x = unpack(x.float(), 1024, 1024)
x = ae.decode(x)
```

**Fill (Inpainting) Workflow**

```python
from flux.sampling import prepare_fill

# prepare_fill loads both image and mask
inp = prepare_fill(
    t5=t5,
    clip=clip,
    img=x,
    prompt="A red brick wall",
    ae=ae,
    img_cond_path="input.png",
    mask_path="mask.png"  # White = inpaint, Black = keep
)

# Rest of pipeline same as standard generation
```

**Redux (Image Variation) Workflow**

```python
from flux.modules.image_embedders import ReduxImageEncoder
from flux.sampling import prepare_redux

encoder = ReduxImageEncoder()

# Encode input image into text sequence
inp = prepare_redux(
    t5=t5,
    clip=clip,
    img=x,
    prompt="Same style, different composition",
    encoder=encoder,
    img_cond_path="reference.png"
)

# Redux concatenates image embeddings to text sequence
# inp["txt"] shape: [batch, seq_len + redux_len, 4096]
```

Sources: [src/flux/sampling.py:36-275](), [src/flux/modules/image_embedders.py]()

### Custom Sampling Parameters

**Timestep Scheduling**

The `get_schedule()` function [src/flux/sampling.py:289-305]() supports resolution-dependent timestep shifting:

```python
from flux.sampling import get_schedule

# Standard schedule (no shift for schnell)
timesteps = get_schedule(
    num_steps=4,
    image_seq_len=(1024 // 16) * (1024 // 16),
    shift=False
)

# Adaptive shift for dev models (higher shift for larger images)
timesteps = get_schedule(
    num_steps=50,
    image_seq_len=(1536 // 16) * (1536 // 16),
    base_shift=0.5,
    max_shift=1.15,
    shift=True
)
```

The shift is calculated using `time_shift()` [src/flux/sampling.py:277-278]() with `mu` linearly interpolated based on `image_seq_len`.

**Guidance Scale**

```python
# No guidance (schnell)
x = denoise(model, **inp, timesteps=timesteps, guidance=1.0)

# Classifier-free guidance (dev)
x = denoise(model, **inp, timesteps=timesteps, guidance=3.5)
```

Sources: [src/flux/sampling.py:277-305](), [src/flux/sampling.py:308-353]()

## ComfyUI Integration

ComfyUI is a node-based UI for Stable Diffusion and FLUX models. FLUX models are compatible with ComfyUI through custom nodes.

### Integration Method

ComfyUI uses the same underlying model loading mechanism as the FLUX repository:

1. Models are loaded using safetensors format
2. Text encoders (T5, CLIP) are shared between implementations
3. AutoEncoder is compatible with standard VAE interfaces

**ComfyUI Model Placement**

```
ComfyUI/
├── models/
│   ├── unet/           # Place flux1-dev.safetensors here
│   ├── vae/            # Place ae.safetensors here
│   ├── clip/           # T5 and CLIP encoders
│   └── loras/          # LoRA adapters (canny, depth)
```

### Workflow Structure

ComfyUI workflows define a DAG of nodes that process data. Example FLUX workflow:

```mermaid
graph LR
    subgraph "ComfyUI FLUX Workflow"
        LoadCLIP["Load CLIP<br/>openai/clip-vit-large-patch14"]
        LoadT5["Load T5<br/>google/t5-v1_1-xxl"]
        LoadUNet["Load UNet<br/>flux1-dev.safetensors"]
        LoadVAE["Load VAE<br/>ae.safetensors"]
        
        TextPrompt["Text Prompt Node<br/>User input"]
        EmptyLatent["Empty Latent Image<br/>1024x1024"]
        
        CLIPEncode["CLIP Text Encode"]
        T5Encode["T5 Text Encode"]
        
        KSampler["KSampler<br/>Denoising loop"]
        VAEDecode["VAE Decode<br/>Latent to pixels"]
        
        SaveImage["Save Image Node"]
    end
    
    LoadCLIP --> CLIPEncode
    LoadT5 --> T5Encode
    TextPrompt --> CLIPEncode
    TextPrompt --> T5Encode
    
    LoadUNet --> KSampler
    EmptyLatent --> KSampler
    CLIPEncode --> KSampler
    T5Encode --> KSampler
    
    KSampler --> VAEDecode
    LoadVAE --> VAEDecode
    VAEDecode --> SaveImage
```

### Custom Node Integration

Third-party ComfyUI nodes for FLUX typically wrap the FLUX sampling functions:

- **Model Loading**: Uses `load_flow_model()` internally
- **Conditioning**: Implements `prepare()`, `prepare_control()`, etc.
- **Sampling**: Wraps `denoise()` in ComfyUI's sampler interface

Sources: ComfyUI ecosystem (external), inference based on FLUX architecture

## Integration Architecture

This diagram shows how different Python integration approaches work with FLUX models:

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant FP as "FluxPipeline"
    participant HF as "HuggingFace Hub"
    participant LocalModel as "Local Models"
    participant UtilModule as "flux.util"
    participant SamplingModule as "flux.sampling"
    
    Note over User, SamplingModule: HuggingFace Diffusers Flow
    User->>FP: FluxPipeline.from_pretrained()
    FP->>HF: Download model components
    HF-->>FP: Return model files
    User->>FP: pipe(prompt, ...)
    FP->>FP: Text encoding + denoising
    FP-->>User: Return PIL Image
    
    Note over User, SamplingModule: Direct Model Loading Flow
    User->>UtilModule: load_flux_model()
    UtilModule->>LocalModel: Load model files
    LocalModel-->>UtilModule: Return models
    User->>SamplingModule: get_noise() -> prepare() -> denoise()
    SamplingModule-->>User: Return generated image
```

Sources: [docs/text-to-image.md:68-98](), [src/flux/util.py](), [src/flux/sampling.py]()

## Internal Implementation Details

The `ImageRequest` class manages the state of a request through several instance variables:

- `request_json`: Contains the validated parameters to send to the API
- `request_id`: Stores the ID returned by the API after the initial request
- `result`: Stores the result dictionary once generation is complete
- `_image_bytes`: Caches the image bytes after first retrieval
- `_url`: Caches the image URL after first retrieval

API requests are handled through the `requests` library, and responses are validated to ensure proper error handling.

Sources: [src/flux/api.py:106-127](), [src/flux/api.py:180-202]()

---

# Page: Model Variants and Capabilities

# Model Variants and Capabilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [model_cards/FLUX.1-dev.md](model_cards/FLUX.1-dev.md)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the FLUX model family, including all available model variants, their capabilities, licensing terms, and selection criteria. It covers the ten open-weight models offered by Black Forest Labs and explains the architectural differences between base models, adapters, and specialized variants.

For detailed usage instructions for specific model types:
- Text-to-image generation: see [3.1](#3.1)
- Structural conditioning (Canny/Depth): see [3.2](#3.2)  
- Inpainting and outpainting: see [3.3](#3.3)
- Image editing: see [3.4](#3.4)
- Image variation generation: see [3.5](#3.5)

For licensing details and commercial usage requirements: see [5](#5)

---

## Model Family Overview

The FLUX model family consists of **12 billion parameter rectified flow transformers** capable of generating and manipulating images. All models share a common architectural foundation implemented in [src/flux/model.py]() but differ in their training objectives, conditioning mechanisms, and licensing terms.

The family can be categorized into three types:

1. **Base Models**: Standalone models that can generate images independently
2. **Adapters**: Lightweight modifications that must be loaded with a base model
3. **Specialized Models**: Full models trained for specific tasks (inpainting, editing)

### Architecture Foundation

All FLUX models are built on the `Flux` class defined in [src/flux/model.py](), which implements a hybrid transformer architecture with:
- `DoubleStreamBlock`: Processes image and text embeddings in parallel streams
- `SingleStreamBlock`: Processes concatenated embeddings in a unified stream
- 19 double-stream blocks followed by 38 single-stream blocks

Sources: [README.md:1-111](), [model_cards/FLUX.1-dev.md:1-47]()

---

## Complete Model Variants

The following table summarizes all ten open-weight FLUX models:

| Model Name | Type | Primary Capability | Steps | License | HuggingFace Repo |
|------------|------|-------------------|-------|---------|------------------|
| FLUX.1 schnell | Base | Text-to-Image | 4 (fast) | Apache 2.0 | black-forest-labs/FLUX.1-schnell |
| FLUX.1 dev | Base | Text-to-Image | ~50 (high quality) | Non-Commercial | black-forest-labs/FLUX.1-dev |
| FLUX.1 Krea dev | Base | Text-to-Image (aesthetic) | ~50 | Non-Commercial | black-forest-labs/FLUX.1-Krea-dev |
| FLUX.1 Canny dev | Specialized | Edge-based conditioning | ~50 | Non-Commercial | black-forest-labs/FLUX.1-Canny-dev |
| FLUX.1 Depth dev | Specialized | Depth-based conditioning | ~50 | Non-Commercial | black-forest-labs/FLUX.1-Depth-dev |
| FLUX.1 Canny dev LoRA | Adapter | Edge conditioning (lightweight) | ~50 | Non-Commercial | black-forest-labs/FLUX.1-Canny-dev-lora |
| FLUX.1 Depth dev LoRA | Adapter | Depth conditioning (lightweight) | ~50 | Non-Commercial | black-forest-labs/FLUX.1-Depth-dev-lora |
| FLUX.1 Fill dev | Specialized | Inpainting/Outpainting | ~50 | Non-Commercial | black-forest-labs/FLUX.1-Fill-dev |
| FLUX.1 Kontext dev | Specialized | Context-aware editing | ~50 | Non-Commercial | black-forest-labs/FLUX.1-Kontext-dev |
| FLUX.1 Redux dev | Adapter | Image-to-image variation | ~50 | Non-Commercial | black-forest-labs/FLUX.1-Redux-dev |

**Note**: FLUX.1 pro is also available but exclusively through the BFL API at [docs.bfl.ai](https://docs.bfl.ai). It is not included in this repository.

Sources: [README.md:33-48]()

---

## Model Variant Taxonomy with Code Mappings

```mermaid
graph TB
    subgraph BaseModels["Base Models - Standalone Operation"]
        Schnell["FLUX.1 schnell<br/>configs['flux-schnell']<br/>ModelSpec: 4 steps"]
        Dev["FLUX.1 dev<br/>configs['flux-dev']<br/>ModelSpec: ~50 steps"]
        Krea["FLUX.1 Krea dev<br/>configs['flux-krea']<br/>Aesthetic specialization"]
    end
    
    subgraph Adapters["Adapters - Require Base Model"]
        CannyLoRA["FLUX.1 Canny dev LoRA<br/>FluxLoraWrapper<br/>lora_paths parameter"]
        DepthLoRA["FLUX.1 Depth dev LoRA<br/>FluxLoraWrapper<br/>lora_paths parameter"]
        Redux["FLUX.1 Redux dev<br/>prepare_redux()<br/>Sequence concatenation"]
    end
    
    subgraph Specialized["Specialized Models - Task-Specific"]
        CannyFull["FLUX.1 Canny dev<br/>prepare_control()<br/>control_mode='canny'"]
        DepthFull["FLUX.1 Depth dev<br/>prepare_control()<br/>control_mode='depth'"]
        Fill["FLUX.1 Fill dev<br/>prepare_fill()<br/>384 input channels"]
        Kontext["FLUX.1 Kontext dev<br/>prepare_kontext()<br/>Image editing"]
    end
    
    subgraph CoreFunctions["Core Sampling Functions"]
        Prepare["prepare()<br/>Base preparation"]
        PrepareControl["prepare_control()<br/>Channel concatenation"]
        PrepareFill["prepare_fill()<br/>Masked conditioning"]
        PrepareRedux["prepare_redux()<br/>Text concatenation"]
        PrepareKontext["prepare_kontext()<br/>Context encoding"]
    end
    
    Schnell --> Prepare
    Dev --> Prepare
    Krea --> Prepare
    
    CannyLoRA -.loads onto.-> Dev
    DepthLoRA -.loads onto.-> Dev
    Redux -.loads onto.-> Dev
    Redux -.loads onto.-> Schnell
    
    CannyFull --> PrepareControl
    DepthFull --> PrepareControl
    Fill --> PrepareFill
    Redux --> PrepareRedux
    Kontext --> PrepareKontext
```

**Key Code Entities**:
- `configs`: Dictionary mapping model names to `ModelSpec` objects in [src/flux/util.py]()
- `prepare()`: Base preparation function in [src/flux/sampling.py]()
- `prepare_control()`: Handles Canny/Depth conditioning in [src/flux/sampling.py]()
- `prepare_fill()`: Handles inpainting/outpainting in [src/flux/sampling.py]()
- `prepare_redux()`: Handles image variation in [src/flux/sampling.py]()
- `prepare_kontext()`: Handles image editing in [src/flux/sampling.py]()
- `FluxLoraWrapper`: LoRA adapter wrapper in [src/flux/model.py]()

Sources: [README.md:33-48]()

---

## Licensing Structure

```mermaid
graph TB
    subgraph Apache["Apache 2.0 License<br/>Commercial Use Permitted"]
        SchnellLic["FLUX.1 schnell<br/>✓ Commercial allowed<br/>✓ No tracking required<br/>✓ 4-step generation"]
    end
    
    subgraph NonCommercial["FLUX.1-dev Non-Commercial License<br/>Commercial Use Requires Agreement"]
        DevBase["FLUX.1 dev<br/>✗ Commercial requires license<br/>✓ track_usage=True<br/>✓ BFL_API_KEY required"]
        
        DevVariants["All other dev models<br/>Canny, Depth, Fill<br/>Kontext, Redux, Krea<br/>Same license as dev"]
    end
    
    subgraph ProTier["Pro Tier - API Only"]
        ProModel["FLUX.1 pro<br/>docs.bfl.ai<br/>Highest quality<br/>Commercial API access"]
    end
    
    UsageTracking["track_usage_via_api()<br/>src/flux/util.py<br/>Monthly usage reporting"]
    
    DevBase --> UsageTracking
    DevVariants --> UsageTracking
    
    UsageTracking --> BFLPortal["bfl.ai/pricing/licensing<br/>Commercial contracts"]
```

**Commercial Usage Requirements**:

For Apache 2.0 models (schnell):
- No restrictions on commercial use
- No tracking required
- No API key needed

For Non-Commercial models (all dev variants):
- Personal and research use: free without restrictions
- Commercial use: requires licensing agreement from [bfl.ai/pricing/licensing](https://bfl.ai/pricing/licensing)
- Usage tracking: must call `track_usage_via_api()` function with `BFL_API_KEY` environment variable set
- CLI flag: `--track_usage` must be enabled for commercial deployments
- Reporting: automatically tracks generation count and model type

Sources: [README.md:56-86]()

---

## Model Selection Guide

### When to Use Each Variant

#### Base Text-to-Image Models

**FLUX.1 schnell** - Use when:
- Rapid prototyping or real-time generation needed
- Commercial deployment without licensing overhead
- Quality requirements are moderate (4-step distilled model)
- Inference speed is critical

**FLUX.1 dev** - Use when:
- Highest quality from open-weight models required
- Non-commercial or licensed commercial use
- Willing to accept slower generation (~50 steps)
- Base for applying LoRA adapters

**FLUX.1 Krea dev** - Use when:
- Aesthetic photography style preferred
- Same considerations as FLUX.1 dev apply

#### Structural Conditioning Models

**Full Models (Canny/Depth dev)** - Use when:
- Need structural conditioning as primary workflow
- Don't need base text-to-image model
- Can accommodate full model size (~23GB per model)

**LoRA Adapters (Canny/Depth dev LoRA)** - Use when:
- Already using FLUX.1 dev for text-to-image
- Want to add structural conditioning capability
- Memory constrained (LoRA ~1-2GB additional)
- Need flexibility to enable/disable conditioning

#### Specialized Task Models

**FLUX.1 Fill dev** - Use when:
- Inpainting or outpainting is primary task
- Need to edit specific regions of images
- Require seamless blending at mask boundaries

**FLUX.1 Kontext dev** - Use when:
- Image editing with text instructions required
- Need context-aware modifications
- Want to preserve unedited regions precisely

**FLUX.1 Redux dev** - Use when:
- Generating variations of existing images
- Need image-to-image translation
- Want to maintain visual style consistency
- Can be combined with schnell or dev base models

Sources: [README.md:33-48]()

---

## Conditioning Mechanisms and Input Channels

Different model variants use different strategies for incorporating conditioning information:

```mermaid
graph LR
    subgraph TextOnly["Text-Only Models"]
        T2I["schnell, dev, Krea<br/>Text embeddings only<br/>T5 + CLIP inputs"]
    end
    
    subgraph ChannelConcat["Channel Concatenation"]
        CannyModel["Canny models<br/>64 + canny_channels<br/>Edge maps added"]
        DepthModel["Depth models<br/>64 + depth_channels<br/>Depth maps added"]
        FillModel["Fill model<br/>384 input channels<br/>Image + mask concat"]
    end
    
    subgraph SeqConcat["Sequence Concatenation"]
        KontextModel["Kontext model<br/>Image patches<br/>Added to sequence"]
    end
    
    subgraph TextConcat["Text Concatenation"]
        ReduxModel["Redux adapter<br/>Image embeddings<br/>Concatenated to text"]
    end
    
    T2I --> PrepareFunc["prepare()"]
    CannyModel --> PrepareControlFunc["prepare_control()"]
    DepthModel --> PrepareControlFunc
    FillModel --> PrepareFillFunc["prepare_fill()"]
    KontextModel --> PrepareKontextFunc["prepare_kontext()"]
    ReduxModel --> PrepareReduxFunc["prepare_redux()"]
```

### Input Channel Specifications

| Model Type | Input Channels | Conditioning Method | Code Reference |
|------------|----------------|---------------------|----------------|
| Base (schnell, dev, Krea) | 64 | Text embeddings only | `prepare()` |
| Canny | 64 + edge channels | Channel concatenation | `prepare_control(control_mode='canny')` |
| Depth | 64 + depth channels | Channel concatenation | `prepare_control(control_mode='depth')` |
| Fill | 384 | Image + mask concatenation | `prepare_fill()` |
| Kontext | 64 | Sequence concatenation | `prepare_kontext()` |
| Redux | 64 | Text concatenation | `prepare_redux()` |

**Note**: The base latent dimension is 64 channels. Control models concatenate additional channels for conditioning images, while Fill increases to 384 channels to accommodate the masked image input.

Sources: [README.md:33-48]()

---

## Adapter Architecture: LoRA and Redux

### LoRA Adapters

LoRA (Low-Rank Adaptation) adapters modify the behavior of base models through small weight updates without replacing the entire model:

```mermaid
graph TB
    BaseModel["Base Model: FLUX.1 dev<br/>12B parameters<br/>~23GB checkpoint"]
    
    LoRAWeights["LoRA Weights<br/>Low-rank matrices<br/>~1-2GB per adapter"]
    
    Wrapper["FluxLoraWrapper<br/>src/flux/model.py<br/>Combines base + LoRA"]
    
    LoadFunc["load_from_checkpoint()<br/>lora_paths parameter<br/>Loads multiple LoRAs"]
    
    Output["Modified Model<br/>Structural conditioning<br/>Original + adapter behavior"]
    
    BaseModel --> Wrapper
    LoRAWeights --> LoadFunc
    LoadFunc --> Wrapper
    Wrapper --> Output
```

**LoRA Implementation Details**:
- Wraps base `Flux` model with `FluxLoraWrapper` class
- Supports loading multiple LoRA weights simultaneously via `lora_paths` parameter
- LoRA weights stored separately from base model
- Can be enabled/disabled by including/excluding from `lora_paths`
- Canny and Depth LoRA adapters available for FLUX.1 dev

### Redux Adapter

Redux differs from LoRA in that it operates by augmenting text embeddings rather than modifying model weights:

**Redux Operation**:
1. Encodes input image through specialized image encoder
2. Produces image embedding vector
3. Concatenates image embedding to text embedding via `prepare_redux()`
4. Passes combined embedding to base model (dev or schnell)
5. Base model generates variation guided by image embedding

**Key Difference**: Redux is a conditioning adapter, not a weight adapter. It requires the base model checkpoint but adds its own image encoder component.

Sources: [README.md:46]()

---

## Model Loading and Configuration

All model variants are defined in the `configs` dictionary in [src/flux/util.py](). Each configuration is a `ModelSpec` object specifying:

```mermaid
graph TB
    ConfigDict["configs: dict<br/>src/flux/util.py<br/>Model specifications"]
    
    ModelSpec["ModelSpec dataclass<br/>- repo_id: HuggingFace path<br/>- repo_flow: Model checkpoint<br/>- repo_ae: Autoencoder<br/>- ckpt_path: Local override"]
    
    LoadFunc["load_from_checkpoint()<br/>Downloads from HF<br/>Caches locally"]
    
    FluxModel["Flux model instance<br/>or FluxLoraWrapper<br/>Ready for inference"]
    
    ConfigDict --> ModelSpec
    ModelSpec --> LoadFunc
    LoadFunc --> FluxModel
    
    EnvVars["Environment Variables<br/>FLUX_MODEL<br/>FLUX_AE<br/>FLUX_LORA<br/>FLUX_REDUX"]
    
    EnvVars -.overrides.-> ModelSpec
```

### Available Model Configurations

The `configs` dictionary contains entries for:
- `"flux-schnell"`: Apache 2.0 base model
- `"flux-dev"`: Non-commercial base model  
- `"flux-krea"`: Aesthetic-focused variant
- Additional keys for control, fill, kontext, and redux variants

### Loading Flow

1. CLI or Python code requests model by name (e.g., `"flux-dev"`)
2. `configs` dictionary provides `ModelSpec` with HuggingFace repository paths
3. `load_from_checkpoint()` downloads weights to local `checkpoints/` directory
4. Environment variables (`FLUX_MODEL`, `FLUX_AE`, etc.) can override default paths
5. Model instantiated as `Flux` or `FluxLoraWrapper` based on variant type

Sources: [README.md:33-48]()

---

## Performance Characteristics

| Model | Parameters | Checkpoint Size | Steps | Relative Speed | Quality Tier |
|-------|-----------|----------------|-------|----------------|--------------|
| schnell | 12B | ~23GB | 4 | Fastest (baseline) | Good |
| dev | 12B | ~23GB | ~50 | 1/12.5× schnell | Excellent |
| Krea dev | 12B | ~23GB | ~50 | 1/12.5× schnell | Excellent (aesthetic) |
| Canny dev | 12B | ~23GB | ~50 | 1/12.5× schnell | Excellent (structured) |
| Depth dev | 12B | ~23GB | ~50 | 1/12.5× schnell | Excellent (structured) |
| Canny LoRA | +LoRA | +1-2GB | ~50 | 1/12.5× schnell | Excellent (structured) |
| Depth LoRA | +LoRA | +1-2GB | ~50 | 1/12.5× schnell | Excellent (structured) |
| Fill dev | 12B | ~23GB | ~50 | 1/12.5× schnell | Excellent (inpainting) |
| Kontext dev | 12B | ~23GB | ~50 | 1/12.5× schnell | Excellent (editing) |
| Redux dev | +adapter | +adapter size | ~50 | 1/12.5× schnell | Excellent (variation) |

**Performance Notes**:
- Schnell achieves 4-step generation through distillation, trading quality for speed
- All dev models use ~50 steps by default (configurable)
- LoRA adapters add minimal memory overhead compared to full models
- TensorRT optimization can significantly improve inference speed across all variants (see [4.5](#4.5))
- CPU offloading (`--offload` flag) enables running on lower-memory systems at cost of speed

Sources: [model_cards/FLUX.1-dev.md:1-47]()

---

## Command Line Interface for Model Variants

Each model variant has a corresponding CLI subcommand:

| Model Type | CLI Subcommand | Example |
|-----------|----------------|---------|
| Base T2I | `python -m flux t2i` | `python -m flux t2i --prompt "astronaut"` |
| Canny control | `python -m flux control` | `python -m flux control --control-image edges.jpg` |
| Depth control | `python -m flux control` | `python -m flux control --control-image depth.jpg` |
| Fill | `python -m flux fill` | `python -m flux fill --image input.jpg --mask mask.jpg` |
| Kontext | `python -m flux kontext` | `python -m flux kontext --image input.jpg --prompt "edit instructions"` |
| Redux | `python -m flux redux` | `python -m flux redux --image ref.jpg --prompt "variation"` |

**Model Selection Flags**:
- `--name`: Specifies model variant (e.g., `flux-dev`, `flux-schnell`)
- `--lora`: Path(s) to LoRA adapter weights for combining with base model
- `--track_usage`: Enables commercial usage tracking (required for licensed use)

For detailed CLI usage: see [2.1](#2.1)

Sources: [README.md:62-82]()

---

## Architectural Differences Between Variants

While all models share the base `Flux` transformer architecture, they differ in:

### 1. Input Processing
- **Base models**: Process text embeddings only
- **Control models**: Concatenate control image channels to latent input
- **Fill model**: Uses 384 input channels (vs 64 for base) to accommodate masked image
- **Kontext**: Adds image patches to transformer sequence
- **Redux**: Concatenates image embeddings to text embeddings

### 2. Training Objectives
- **schnell**: Trained with guidance distillation for 4-step generation
- **dev**: Trained with standard diffusion objective for 50-step generation
- **Krea**: Fine-tuned for aesthetic photography outputs
- **Control models**: Trained to respect structural conditioning
- **Fill**: Trained specifically for masked region generation
- **Kontext**: Trained for context-aware editing
- **Redux**: Trained for image-guided variation generation

### 3. Model Weights
- **Base models**: Standalone checkpoint files
- **LoRA adapters**: Small weight matrices applied to base model
- **Redux**: Additional image encoder + adapter weights

### 4. Preparation Functions

Different `prepare_*()` functions in [src/flux/sampling.py]() handle variant-specific input processing:

| Function | Models | Purpose |
|----------|--------|---------|
| `prepare()` | schnell, dev, Krea | Base text-to-image preparation |
| `prepare_control()` | Canny, Depth (full) | Structural conditioning setup |
| `prepare_fill()` | Fill | Masked image preparation |
| `prepare_kontext()` | Kontext | Image editing preparation |
| `prepare_redux()` | Redux | Image variation preparation |

Sources: [README.md:33-48]()

---

## Summary

The FLUX model family provides ten open-weight variants spanning three architectural patterns:

1. **Base Models** (schnell, dev, Krea): Standalone text-to-image generation
2. **Adapters** (Canny/Depth LoRA, Redux): Lightweight additions to base models  
3. **Specialized Models** (Canny/Depth full, Fill, Kontext): Task-specific architectures

All models share a 12B parameter rectified flow transformer core but differ in:
- Licensing (Apache 2.0 for schnell, non-commercial for dev variants)
- Speed/quality trade-offs (4 steps for schnell vs ~50 for dev models)
- Conditioning mechanisms (channel/sequence/text concatenation)
- Task specialization (generation, conditioning, inpainting, editing, variation)

Model selection depends on use case requirements, licensing constraints, computational resources, and quality/speed priorities. See child pages [3.1](#3.1) through [3.5](#3.5) for detailed usage instructions for each model type.

Sources: [README.md:1-111](), [model_cards/FLUX.1-dev.md:1-47]()

---

# Page: Text-to-Image Generation

# Text-to-Image Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/flux-1-krea-dev-grid.png](assets/flux-1-krea-dev-grid.png)
- [docs/text-to-image.md](docs/text-to-image.md)
- [model_cards/FLUX.1-Krea-dev.md](model_cards/FLUX.1-Krea-dev.md)
- [model_cards/FLUX.1-dev.md](model_cards/FLUX.1-dev.md)

</details>



This page covers the base text-to-image models in the FLUX family: FLUX.1 schnell, FLUX.1 dev, and FLUX.1 Krea dev. These models generate images directly from text prompts without requiring any additional conditioning inputs.

For specialized generation tasks, see: Structural Conditioning ([#3.2](#3.2)), Image Inpainting/Outpainting ([#3.3](#3.3)), Image Editing ([#3.4](#3.4)), and Image Variation ([#3.5](#3.5)). For licensing details, see Model Licenses and Restrictions ([#5.1](#5.1)).

---

## Model Variants Overview

FLUX provides three text-to-image models, each optimized for different use cases and deployment scenarios.

### FLUX.1 schnell

FLUX.1 schnell is the fast, permissively-licensed model designed for rapid prototyping and commercial applications.

**Key Characteristics:**
- **Speed**: 1-4 inference steps (recommended: 4 steps)
- **License**: Apache 2.0 (commercial use permitted)
- **Quality**: Good quality with fast generation time
- **HuggingFace Repository**: `black-forest-labs/FLUX.1-schnell`
- **Model Size**: ~50GB checkpoint
- **Primary Use**: Rapid iteration, production deployments requiring speed

Sources: [docs/text-to-image.md:1-9](), [model_cards/FLUX.1-dev.md:7]()

### FLUX.1 dev

FLUX.1 dev is the high-quality research model offering state-of-the-art output second only to FLUX.1 pro.

**Key Characteristics:**
- **Speed**: 20-50 inference steps (recommended: 50 steps)
- **License**: FLUX.1-dev Non-Commercial License
- **Quality**: Cutting-edge output quality with competitive prompt following
- **HuggingFace Repository**: `black-forest-labs/FLUX.1-dev`
- **Training**: Guidance distillation for efficiency
- **Primary Use**: Research, non-commercial creative work, high-quality output

Sources: [docs/text-to-image.md:1-9](), [model_cards/FLUX.1-dev.md:1-11]()

### FLUX.1 Krea dev

FLUX.1 Krea dev is a specialized variant optimized for aesthetic photography generation.

**Key Characteristics:**
- **Focus**: Aesthetic photography style
- **Speed**: 20-50 inference steps (similar to FLUX.1 dev)
- **License**: FLUX.1-dev Non-Commercial License
- **Compatibility**: Drop-in replacement for FLUX.1 dev
- **HuggingFace Repository**: `black-forest-labs/FLUX.1-Krea-dev`
- **Primary Use**: Photography-focused creative work

Sources: [docs/text-to-image.md:9](), [model_cards/FLUX.1-Krea-dev.md:1-12]()

---

## Model Comparison

| Feature | FLUX.1 schnell | FLUX.1 dev | FLUX.1 Krea dev |
|---------|----------------|------------|-----------------|
| **Inference Steps** | 1-4 (recommend 4) | 20-50 (recommend 50) | 20-50 (recommend 50) |
| **License** | Apache 2.0 | Non-Commercial | Non-Commercial |
| **Commercial Use** | ✅ Permitted | ❌ Prohibited | ❌ Prohibited |
| **Quality Level** | Good/Fast | State-of-the-art | State-of-the-art (photography) |
| **SHA256** | 9403429e... | 4610115b... | 4610115b... |
| **CLI Name** | `flux-schnell` | `flux-dev` | `flux-krea` |
| **Typical Use** | Production, iteration | Research, quality | Photography focus |
| **Content Filters** | Optional | Mandatory | Mandatory |

Sources: [docs/text-to-image.md:5-9](), [model_cards/FLUX.1-dev.md:6-11](), [model_cards/FLUX.1-Krea-dev.md:7-12]()

---

## Text-to-Image Generation Pipeline

```mermaid
graph TB
    subgraph Input["User Input"]
        Prompt["Text Prompt<br/>String"]
        Params["Generation Parameters<br/>width, height, steps<br/>guidance, seed"]
    end
    
    subgraph ModelSelection["Model Selection"]
        NameFlag["--name flag<br/>or FLUX_MODEL env var"]
        ModelChoice{"Model Choice"}
        SchnellPath["flux-schnell<br/>4 steps"]
        DevPath["flux-dev<br/>50 steps"]
        KreaPath["flux-krea<br/>50 steps + photography"]
    end
    
    subgraph TextEncoding["Text Encoding - flux.util"]
        LoadT5["load_t5<br/>google/t5-v1_1-xxl"]
        LoadCLIP["load_clip<br/>openai/clip-vit-large-patch14"]
        T5Embed["T5 text embeddings<br/>semantic understanding"]
        CLIPEmbed["CLIP pooled embeddings<br/>visual-text alignment"]
    end
    
    subgraph SamplingPipeline["Sampling Pipeline - flux.sampling"]
        GetNoise["get_noise<br/>Initial latent noise"]
        GetSchedule["get_schedule<br/>Timestep schedule"]
        Prepare["prepare<br/>Pack embeddings & latents"]
        Denoise["denoise<br/>Iterative refinement<br/>Flux transformer"]
        Unpack["unpack<br/>Reshape latents"]
    end
    
    subgraph PostProcess["Post-Processing - flux.util"]
        AEDecode["Autoencoder.decode<br/>FLUX_AE env var<br/>Latent to pixel"]
        Watermark["embed_watermark<br/>Invisible provenance"]
        NSFW["nsfw_classifier<br/>Content safety"]
        SaveImage["save_image<br/>EXIF metadata"]
    end
    
    Prompt --> LoadT5
    Prompt --> LoadCLIP
    NameFlag --> ModelChoice
    ModelChoice --> SchnellPath
    ModelChoice --> DevPath
    ModelChoice --> KreaPath
    
    LoadT5 --> T5Embed
    LoadCLIP --> CLIPEmbed
    
    T5Embed --> Prepare
    CLIPEmbed --> Prepare
    Params --> GetNoise
    Params --> GetSchedule
    GetNoise --> Denoise
    GetSchedule --> Denoise
    Prepare --> Denoise
    
    Denoise --> Unpack
    Unpack --> AEDecode
    AEDecode --> Watermark
    Watermark --> NSFW
    NSFW --> SaveImage
    
    SchnellPath -.loads model.-> Denoise
    DevPath -.loads model.-> Denoise
    KreaPath -.loads model.-> Denoise
```

**Diagram: Text-to-Image Generation Data Flow**

This diagram shows how text prompts flow through the complete generation pipeline. The model selection determines which checkpoint is loaded for the denoising step. All three models share the same text encoders, sampling logic, and post-processing pipeline.

Sources: [docs/text-to-image.md:11-40]()

---

## Usage Methods

### Command Line Interface

The primary CLI interface for text-to-image generation uses the `t2i` subcommand.

#### Interactive Mode

Interactive mode allows continuous generation with prompt input:

```bash
python -m flux t2i --name flux-schnell --loop
```

```bash
python -m flux t2i --name flux-dev --loop
```

The `--loop` flag enables interactive mode where you can enter multiple prompts without reloading the model.

Sources: [docs/text-to-image.md:19-23]()

#### Single Image Generation

Generate a single image with explicit parameters:

```bash
python -m flux t2i --name flux-schnell \
  --height 1024 --width 1024 \
  --prompt "A cat holding a sign that says hello world" \
  --num_steps 4 \
  --guidance 3.5 \
  --seed 42
```

```bash
python -m flux t2i --name flux-dev \
  --height 1024 --width 1024 \
  --prompt "A serene landscape with mountains at sunset" \
  --num_steps 50 \
  --guidance 3.5
```

Sources: [docs/text-to-image.md:27-31]()

#### TensorRT Accelerated Inference

For optimized performance with TensorRT engines:

```bash
python -m flux t2i --name flux-schnell --loop \
  --trt \
  --trt_transformer_precision bf16
```

Precision options:
- `bf16`: Balanced quality and speed
- `fp8`: Faster inference with minimal quality loss
- `fp4`: Fastest inference with more quality trade-off

**Constraints**: ONNX exports require `height` and `width` between 768 and 1344 pixels.

Sources: [docs/text-to-image.md:33-40]()

### Model Weight Management

#### Automatic Download

Model weights automatically download from HuggingFace to the `checkpoints/` directory on first use:

```
checkpoints/
├── flux1-schnell.safetensors
├── flux1-dev.safetensors
├── ae.safetensors
├── t5xxl_fp16.safetensors
└── clip_l.safetensors
```

Sources: [docs/text-to-image.md:13]()

#### Manual Path Configuration

Override automatic paths using environment variables:

```bash
export FLUX_MODEL=/path/to/custom/flux-model.safetensors
export FLUX_AE=/path/to/custom/autoencoder.safetensors
```

These variables are read by [src/flux/util.py]() functions `load_flow_model()` and `load_ae()`.

Sources: [docs/text-to-image.md:14-17]()

---

## Web Interface Demos

### Gradio Demo

The Gradio demo provides an interactive web UI for text-to-image generation with real-time parameter adjustment.

**Launch Command:**

```bash
python demo_gr.py --name flux-schnell --device cuda
```

**Available Options:**

| Flag | Description | Default |
|------|-------------|---------|
| `--name` | Model selection (`flux-schnell` or `flux-dev`) | Required |
| `--device` | Compute device (`cuda`, `cpu`, `mps`) | `cuda` if available |
| `--offload` | Offload model to CPU when idle | Disabled |
| `--share` | Create public Gradio link | Disabled |

**Example with CPU Offloading:**

```bash
python demo_gr.py --name flux-dev --device cuda --offload --share
```

The `--offload` flag is useful for systems with limited GPU memory, swapping models to CPU RAM between generations.

Sources: [docs/text-to-image.md:50-67]()

### Streamlit Demo

The Streamlit demo supports both text-to-image and image-to-image generation in a single interface.

**Launch Command:**

```bash
streamlit run demo_st.py
```

**Features:**
- Text-to-image generation with all three models
- Image-to-image generation (using input image as conditioning)
- Parameter sliders for steps, guidance, strength
- Seed control for reproducibility

Sources: [docs/text-to-image.md:44-48]()

---

## HuggingFace Diffusers Integration

```mermaid
graph TB
    subgraph DiffusersAPI["HuggingFace Diffusers API"]
        Pipeline["FluxPipeline"]
        FromPretrained["from_pretrained<br/>black-forest-labs/FLUX.1-schnell<br/>black-forest-labs/FLUX.1-dev"]
        EnableOffload["enable_model_cpu_offload<br/>Memory optimization"]
    end
    
    subgraph PipelineCall["Pipeline Invocation"]
        CallMethod["pipe(prompt, ...)<br/>Main generation method"]
        Parameters["num_inference_steps<br/>generator (seed)<br/>output_type"]
    end
    
    subgraph InternalComponents["Internal Components"]
        TextEncoder["Text Encoders<br/>T5, CLIP"]
        Transformer["Flux Transformer<br/>Loaded from model_id"]
        VAE["Autoencoder<br/>Encode/Decode"]
        Scheduler["FlowMatchEulerDiscreteScheduler<br/>Timestep management"]
    end
    
    subgraph Output["Output"]
        PILImage["PIL Image object<br/>images[0]"]
        SaveMethod["image.save('output.png')"]
    end
    
    FromPretrained --> Pipeline
    EnableOffload --> Pipeline
    Pipeline --> CallMethod
    Parameters --> CallMethod
    
    CallMethod --> TextEncoder
    CallMethod --> Transformer
    CallMethod --> VAE
    CallMethod --> Scheduler
    
    TextEncoder --> PILImage
    Transformer --> PILImage
    VAE --> PILImage
    Scheduler --> PILImage
    
    PILImage --> SaveMethod
```

**Diagram: FluxPipeline Integration Architecture**

The `FluxPipeline` class provides a high-level interface that abstracts away the internal sampling logic, text encoding, and model management.

Sources: [docs/text-to-image.md:69-99]()

### Installation

```bash
pip install git+https://github.com/huggingface/diffusers.git
```

Sources: [docs/text-to-image.md:73-75]()

### Python Usage Example

```python
import torch
from diffusers import FluxPipeline

# Load model - choose schnell or dev
model_id = "black-forest-labs/FLUX.1-schnell"
# model_id = "black-forest-labs/FLUX.1-dev"

pipe = FluxPipeline.from_pretrained(
    model_id, 
    torch_dtype=torch.bfloat16
)

# Enable CPU offloading to save GPU memory
pipe.enable_model_cpu_offload()

prompt = "A cat holding a sign that says hello world"
seed = 42

image = pipe(
    prompt,
    output_type="pil",
    num_inference_steps=4,  # Use 50 for dev models
    generator=torch.Generator("cpu").manual_seed(seed)
).images[0]

image.save("output.png")
```

**Key Parameters:**

| Parameter | Description | schnell | dev |
|-----------|-------------|---------|-----|
| `num_inference_steps` | Denoising iterations | 4 | 50 |
| `guidance_scale` | Classifier-free guidance strength | 0-3.5 | 0-3.5 |
| `generator` | Random seed for reproducibility | Required for deterministic output | Required for deterministic output |
| `output_type` | Return format (`"pil"` or `"latent"`) | `"pil"` | `"pil"` |

Sources: [docs/text-to-image.md:77-99]()

### Model Variants in Diffusers

All three text-to-image models are available through Diffusers:

```python
# Fast, Apache 2.0 licensed
pipe = FluxPipeline.from_pretrained("black-forest-labs/FLUX.1-schnell", torch_dtype=torch.bfloat16)

# High quality, non-commercial
pipe = FluxPipeline.from_pretrained("black-forest-labs/FLUX.1-dev", torch_dtype=torch.bfloat16)

# Photography-focused, non-commercial
pipe = FluxPipeline.from_pretrained("black-forest-labs/FLUX.1-Krea-dev", torch_dtype=torch.bfloat16)
```

Sources: [docs/text-to-image.md:83](), [model_cards/FLUX.1-Krea-dev.md:15-19]()

---

## Generation Parameters

### Common Parameters

| Parameter | Type | Description | Typical Range | Default |
|-----------|------|-------------|---------------|---------|
| `prompt` | string | Text description of desired image | - | Required |
| `width` | int | Output image width in pixels | 768-1344 | 1024 |
| `height` | int | Output image height in pixels | 768-1344 | 1024 |
| `num_steps` | int | Number of denoising iterations | schnell: 1-4<br/>dev: 20-50 | Model-dependent |
| `guidance` | float | Classifier-free guidance scale | 1.5-5.0 | 3.5 |
| `seed` | int | Random seed for reproducibility | 0-2^32 | Random |

### Model-Specific Recommendations

**FLUX.1 schnell:**
- `num_steps`: 4 (optimal quality/speed trade-off)
- `guidance`: 3.0-3.5 (higher values may oversaturate)
- Use case: Real-time generation, rapid iteration

**FLUX.1 dev:**
- `num_steps`: 50 (full quality, can use 20-30 for faster results)
- `guidance`: 3.5 (balanced prompt following)
- Use case: Final high-quality renders

**FLUX.1 Krea dev:**
- `num_steps`: 50 (same as dev)
- `guidance`: 3.5 (same as dev)
- Use case: Photography and aesthetic-focused generation

Sources: [docs/text-to-image.md:27-31](), [model_cards/FLUX.1-dev.md:9]()

---

## Code Entity Reference

```mermaid
graph TB
    subgraph CLIEntry["CLI Entry Point - src/flux/cli.py"]
        MainModule["python -m flux"]
        T2ICommand["t2i subcommand<br/>SamplingOptions dataclass"]
    end
    
    subgraph SamplingModule["Sampling Module - src/flux/sampling.py"]
        GetNoise["get_noise(height, width, ...)<br/>Returns initial latent"]
        GetSchedule["get_schedule(num_steps, ...)<br/>Returns timestep array"]
        Prepare["prepare(t5, clip, img, ...)<br/>Packs embeddings"]
        Denoise["denoise(model, img, ...)<br/>Main diffusion loop"]
        Unpack["unpack(img, height, width)<br/>Reshapes output"]
    end
    
    subgraph UtilModule["Utility Module - src/flux/util.py"]
        LoadFlowModel["load_flow_model(name, ...)<br/>Loads Flux transformer"]
        LoadT5["load_t5(device, ...)<br/>T5-XXL encoder"]
        LoadCLIP["load_clip(device, ...)<br/>CLIP-L encoder"]
        LoadAE["load_ae(name, ...)<br/>Autoencoder"]
        Configs["configs: dict<br/>Model specifications"]
    end
    
    subgraph ModelModule["Model Module - src/flux/model.py"]
        FluxClass["Flux(params)<br/>Main transformer"]
        FluxParams["FluxParams dataclass<br/>Architecture config"]
    end
    
    subgraph DemoFiles["Demo Applications"]
        GradioDemo["demo_gr.py<br/>Gradio interface"]
        StreamlitDemo["demo_st.py<br/>Streamlit T2I"]
    end
    
    MainModule --> T2ICommand
    T2ICommand --> LoadFlowModel
    T2ICommand --> LoadT5
    T2ICommand --> LoadCLIP
    T2ICommand --> LoadAE
    
    LoadFlowModel --> FluxClass
    Configs -.defines specs.-> LoadFlowModel
    
    T2ICommand --> GetNoise
    T2ICommand --> GetSchedule
    GetNoise --> Denoise
    GetSchedule --> Denoise
    LoadT5 --> Prepare
    LoadCLIP --> Prepare
    Prepare --> Denoise
    Denoise --> Unpack
    Unpack --> LoadAE
    
    GradioDemo --> SamplingModule
    StreamlitDemo --> SamplingModule
    GradioDemo --> UtilModule
    StreamlitDemo --> UtilModule
```

**Diagram: Code Entity Map for Text-to-Image**

This diagram maps the conceptual pipeline to actual code entities. The entry point is `python -m flux` which loads the CLI from [src/flux/cli.py](). The `t2i` subcommand orchestrates calls to [src/flux/sampling.py]() functions (`prepare`, `denoise`, `unpack`) and [src/flux/util.py]() loaders (`load_flow_model`, `load_t5`, `load_clip`, `load_ae`). The model architecture is defined in [src/flux/model.py]() with the `Flux` class.

Sources: [docs/text-to-image.md:19-67]()

---

## Model Configuration Details

The `configs` dictionary in [src/flux/util.py]() defines model specifications:

```python
# Conceptual structure - actual implementation in src/flux/util.py
configs = {
    "flux-schnell": ModelSpec(
        repo_id="black-forest-labs/FLUX.1-schnell",
        repo_flow="flux1-schnell.safetensors",
        repo_ae="ae.safetensors",
        ckpt_path=None,  # Auto-download from HF
        ae_path=None,    # Auto-download from HF
    ),
    "flux-dev": ModelSpec(
        repo_id="black-forest-labs/FLUX.1-dev",
        repo_flow="flux1-dev.safetensors",
        repo_ae="ae.safetensors",
        ckpt_path=None,
        ae_path=None,
    ),
    "flux-krea": ModelSpec(
        repo_id="black-forest-labs/FLUX.1-Krea-dev",
        repo_flow="flux1-krea-dev.safetensors",
        repo_ae="ae.safetensors",
        ckpt_path=None,
        ae_path=None,
    ),
}
```

The `ModelSpec` dataclass contains:
- `repo_id`: HuggingFace repository identifier
- `repo_flow`: Filename of the transformer checkpoint
- `repo_ae`: Filename of the autoencoder checkpoint
- `ckpt_path`: Optional manual override for model path
- `ae_path`: Optional manual override for autoencoder path

Environment variables `FLUX_MODEL` and `FLUX_AE` override the `ckpt_path` and `ae_path` respectively.

Sources: [docs/text-to-image.md:13-17]()

---

## External API Access

Text-to-image models are also available via commercial APIs:

### BFL API

- **Endpoint**: https://docs.bfl.ml/
- **Model**: Currently FLUX.1 pro (highest quality)
- **Access**: Requires API key and commercial license

### Third-Party APIs

**Replicate:**
- Collection: https://replicate.com/collections/flux
- Models: schnell, dev, and pro variants

**fal.ai:**
- Endpoint: https://fal.ai/models/fal-ai/flux/dev
- Models: dev variant with hosted inference

Sources: [model_cards/FLUX.1-dev.md:17-21]()

---

## ComfyUI Integration

All three text-to-image models support ComfyUI for node-based workflow design:

1. Install ComfyUI from https://github.com/comfyanonymous/ComfyUI
2. Place model checkpoints in `ComfyUI/models/unet/` directory
3. Use the standard FLUX nodes in the workflow editor

ComfyUI provides visual workflow construction with nodes for:
- Text prompt input
- Model loading
- Sampling parameters
- Image output

This enables complex multi-stage workflows combining text-to-image with other operations.

Sources: [model_cards/FLUX.1-dev.md:23-24](), [model_cards/FLUX.1-Krea-dev.md:19]()

---

## Content Safety and Limitations

### Non-Commercial License Requirements

FLUX.1 dev and FLUX.1 Krea dev models require content filtering under the non-commercial license:

- **NSFW Classifier**: Mandatory for dev models (implemented in [src/flux/content_filters.py]())
- **Manual Review**: Alternative to automated filtering
- **Enforcement**: BFL may verify filter implementation with deployers

Sources: [model_cards/FLUX.1-Krea-dev.md:52]()

### Model Limitations

All FLUX text-to-image models share inherent limitations:

| Limitation | Description |
|------------|-------------|
| Factual accuracy | Not designed for factual information generation |
| Societal bias | May amplify existing biases in training data |
| Prompt adherence | May fail to match complex prompts exactly |
| Style sensitivity | Output heavily influenced by prompting style |

Sources: [model_cards/FLUX.1-dev.md:27-31](), [model_cards/FLUX.1-Krea-dev.md:23-27]()

### Out-of-Scope Uses

Prohibited uses (enforced in license terms):

- Violations of applicable laws
- Exploitation or harm of minors (CSAM)
- Generation of false/harmful information
- Generation of personal identifiable information for harm
- Harassment or bullying
- Non-consensual nudity or illegal pornography
- Automated decision-making affecting legal rights
- Large-scale disinformation campaigns

Sources: [model_cards/FLUX.1-dev.md:33-43](), [model_cards/FLUX.1-Krea-dev.md:31-42]()

---

## Risk Mitigation Strategies

FLUX.1 Krea dev documentation provides insight into BFL's comprehensive risk mitigation approach:

1. **Pre-training mitigation**: NSFW and unlawful content filtered from training data
2. **Post-training mitigation**: Partnership with Internet Watch Foundation for CSAM filtering
3. **Targeted fine-tuning**: Multiple rounds inhibiting abusive behaviors
4. **Pre-release evaluation**: Internal and third-party adversarial testing
5. **Inference filters**: Required in repository implementations (see [src/flux/content_filters.py]())
6. **Policy enforcement**: License terms prohibit unlawful content generation
7. **Ongoing monitoring**: Post-release pattern detection and developer bans for violations

Sources: [model_cards/FLUX.1-Krea-dev.md:46-56]()

---

# Page: Structural Conditioning

# Structural Conditioning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/structural-conditioning.md](docs/structural-conditioning.md)

</details>



Structural conditioning is a specialized technique in FLUX that allows users to generate images that maintain the structural elements of an input image while applying new content or styles specified in a text prompt. This approach uses either canny edge detection or depth maps to guide the generation process, making it particularly effective for retexturing images or reimagining scenes while preserving spatial composition.

For information about other image generation capabilities like basic text-to-image generation, see [Text-to-Image Generation](#3.1) or for inpainting capabilities, see [Image In/Outpainting](#3.3).

## Overview of Structural Conditioning

Structural conditioning provides a middle ground between pure text-to-image generation and image-to-image transformation. It extracts and preserves structural information from an input image while allowing creative freedom in textures, materials, and stylistic elements.

### Architecture

The following diagram shows where structural conditioning fits within the FLUX system architecture:

```mermaid
graph TD
    User["User"] --> Interfaces["User Interfaces"]
    
    subgraph Interfaces["User Interfaces"]
        CLI["Command Line Interface<br>src/flux/cli.py"]
        API["Python API<br>src/flux/api.py"]
        CtrlCLI["Control CLI<br>src/flux/cli_control.py"]
        GradioUI["Gradio UI<br>demo_gr.py"]
        StreamUI["Streamlit UI<br>demo_st.py"]
    end
    
    subgraph CoreSystem["Core System"]
        Models["Model Loading<br>src/flux/util.py"]
        Sampling["Sampling Logic<br>src/flux/sampling.py"]
    end
    
    subgraph ModelTypes["Model Types"]
        TextToImage["Text-to-Image Models"]
        StructCond["Structural Conditioning Models"]
        Inpainting["In/Out-painting Models"]
        Redux["Image Variation Models"]
    end
    
    Interfaces --> CoreSystem
    CoreSystem --> ModelTypes
    
    StructCond --> Canny["Canny Edge Models"]
    StructCond --> Depth["Depth Map Models"]
```

Sources: [docs/structural-conditioning.md:1-13](docs/structural-conditioning.md:1-13)

## Available Models

FLUX offers several structural conditioning models, divided into two categories based on their conditioning mechanism:

```mermaid
graph TD
    StructCond["Structural Conditioning"] --> Edge["Edge-based Models"]
    StructCond --> Depth["Depth-based Models"]
    
    Edge --> CannyDev["FLUX.1 Canny [dev]<br>Full model, open weights"]
    Edge --> CannyLora["FLUX.1 Canny [dev] LoRA<br>Adapter, open weights"]
    Edge --> CannyPro["FLUX.1 Canny [pro]<br>Full model, API only"]
    
    Depth --> DepthDev["FLUX.1 Depth [dev]<br>Full model, open weights"]
    Depth --> DepthLora["FLUX.1 Depth [dev] LoRA<br>Adapter, open weights"]
    Depth --> DepthPro["FLUX.1 Depth [pro]<br>Full model, API only"]
```

| Name | HuggingFace Repository | License | SHA256 |
|------|----------------------|---------|--------|
| `FLUX.1 Canny [dev]` | https://huggingface.co/black-forest-labs/FLUX.1-Canny-dev | FLUX.1-dev Non-Commercial License | 996876670169591cb412b937fbd46ea14cbed6933aef17c48a2dcd9685c98cdb |
| `FLUX.1 Depth [dev]` | https://huggingface.co/black-forest-labs/FLUX.1-Depth-dev | FLUX.1-dev Non-Commercial License | 41360d1662f44ca45bc1b665fe6387e91802f53911001630d970a4f8be8dac21 |
| `FLUX.1 Canny [dev] LoRA` | https://huggingface.co/black-forest-labs/FLUX.1-Canny-dev-lora | FLUX.1-dev Non-Commercial License | 8eaa21b9c43d5e7242844deb64b8cf22ae9010f813f955ca8c05f240b8a98f7e |
| `FLUX.1 Depth [dev] LoRA` | https://huggingface.co/black-forest-labs/FLUX.1-Depth-dev-lora | FLUX.1-dev Non-Commercial License | 1938b38ea0fdd98080fa3e48beb2bedfbc7ad102d8b65e6614de704a46d8b907 |

Sources: [docs/structural-conditioning.md:5-10]()

## How Structural Conditioning Works

The structural conditioning process extracts structural information from an input image and uses it to guide the text-based image generation:

```mermaid
flowchart TD
    Start["User Input"] --> UserPrompt["Text Prompt"]
    Start --> CondImage["Conditioning Image"]
    
    CondImage --> StructExtract{"Structure Extraction"}
    StructExtract -- "Canny Edge Detection" --> EdgeMap["Edge Map"]
    StructExtract -- "Depth Estimation" --> DepthMap["Depth Map"]
    
    EdgeMap --> StructEmbed["Structure Embeddings"]
    DepthMap --> StructEmbed
    UserPrompt --> TextEmbed["Text Embeddings<br>T5/CLIP Encoding"]
    
    StructEmbed --> Noise["Initial Noise Generation"]
    TextEmbed --> Noise
    
    Noise --> Denoise["Denoising Diffusion Process"]
    
    Denoise --> Latents["Image Latents"]
    Latents --> Decode["Decode with Autoencoder"]
    Decode --> FinalImage["Final Image"]
```

Key steps in the process:

1. **Structure Extraction**: The input image is processed to extract either canny edges or a depth map
2. **Embedding Generation**: The structural information is encoded into embeddings that can guide the diffusion process
3. **Text Processing**: The user's prompt is encoded using T5 and CLIP models
4. **Guided Diffusion**: The initial noise is denoised using both text and structural guidance
5. **Decoding**: The resulting latents are decoded into the final image using the autoencoder

Sources: [src/flux/cli_control.py:323-370](src/flux/cli_control.py:323-370)

## Implementation Details

**Code Architecture for Structural Conditioning**

```mermaid
graph TD
    CLI["cli_control.main()"] --> ParseOptions["SamplingOptions"]
    CLI --> LoadModels["Model Loading"]
    
    subgraph LoadModels["Model Loading Functions"]
        LoadT5["load_t5()"]
        LoadCLIP["load_clip()"]
        LoadFlow["load_flow_model()"]
        LoadAE["load_ae()"]
    end
    
    CLI --> ImageEmbedders["Image Encoder Selection"]
    
    subgraph ImageEmbedders["Image Encoders"]
        CannyEncoder["CannyImageEncoder"]
        DepthEncoder["DepthImageEncoder"]
    end
    
    ParseOptions --> SamplingLoop["Generation Loop"]
    LoadModels --> SamplingLoop
    ImageEmbedders --> SamplingLoop
    
    subgraph SamplingLoop["Sampling Pipeline"]
        GetNoise["get_noise()"]
        PrepareControl["prepare_control()"]
        GetSchedule["get_schedule()"]
        Denoise["denoise()"]
        Unpack["unpack()"]
        AEDecode["ae.decode()"]
    end
    
    SamplingLoop --> SaveImage["save_image()"]
    
    subgraph TRTPath["TensorRT Path"]
        TRTManager["TRTManager"]
        TRTEngines["TRT Engines"]
    end
    
    CLI --> TRTPath
    TRTPath --> SamplingLoop
```

### Key Components

- **CLI Control Interface**: [src/flux/cli_control.py]() implements the `main()` function for structural conditioning
- **Image Embedders**: `CannyImageEncoder` and `DepthImageEncoder` classes in [src/flux/modules/image_embedders.py]() extract and encode structural information
- **Sampling Logic**: Functions like `prepare_control()`, `denoise()`, `get_noise()`, `get_schedule()`, and `unpack()` in [src/flux/sampling.py]() handle the conditioning and diffusion process
- **Model Loading**: Functions `load_flow_model()`, `load_ae()`, `load_t5()`, and `load_clip()` in [src/flux/util.py]() load the various models

### Default Guidance Values

Different guidance values are used depending on the model type:
- Canny edge models: 30.0
- Depth models: 10.0

These defaults are defined in [src/flux/cli_control.py:214-220]()

Sources: [src/flux/cli_control.py:11-13](), [src/flux/cli_control.py:239-244](), [src/flux/cli_control.py:214-220]()

## Using Structural Conditioning

### Command Line Interface

The primary interface for using structural conditioning is the Control CLI:

```bash
python -m flux control --name <model_name> --prompt "<your_prompt>" --img_cond_path "<path_to_image>"
```

For interactive use with multiple generations:

```bash
python -m flux control --name <model_name> --loop
```

Where `<model_name>` is one of:
- `flux-dev-canny`: Full canny edge model
- `flux-dev-depth`: Full depth model
- `flux-dev-canny-lora`: LoRA adapter for canny edge conditioning
- `flux-dev-depth-lora`: LoRA adapter for depth conditioning

Sources: [docs/structural-conditioning.md:32-36]()

### Important Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `--name` | Model name | Required |
| `--prompt` | Text prompt for generation | "a robot made out of gold" |
| `--img_cond_path` | Path to conditioning image | "assets/robot.webp" |
| `--width` | Output image width | 1024 |
| `--height` | Output image height | 1024 |
| `--num_steps` | Number of sampling steps | 50 |
| `--guidance` | Guidance scale | 30.0 for canny, 10.0 for depth |
| `--seed` | Random seed | Random |
| `--lora_scale` | Scale factor for LoRA models | 0.85 |

Sources: [src/flux/cli_control.py:164-182](src/flux/cli_control.py:164-182)

### Weight Loading

The model weights will be downloaded automatically from HuggingFace when you run the CLI. For manual control over model paths, you can use environment variables:

```bash
export FLUX_MODEL=<your model path here>
export FLUX_AE=<your autoencoder path here>

# optional for LoRA models
export FLUX_LORA=<your lora path here>
```

**Note**: LoRA models (`flux-dev-canny-lora` and `flux-dev-depth-lora`) require the base FLUX.1 [dev] model to be downloaded first. The system will automatically download both the base model and the LoRA adapter when using these variants.

Sources: [docs/structural-conditioning.md:19-28]()

### TensorRT Optimization

For faster inference, you can use TensorRT-optimized versions of the structural conditioning models:

```bash
python flux control --name=<name> --loop --img_cond_path="assets/robot.webp" --trt --static_shape=False --trt_transformer_precision <precision>
```

Where `<precision>` is one of:
- `bf16`: BFloat16 precision (default)
- `fp8`: 8-bit floating point precision
- `fp4`: 4-bit floating point precision

**Note**: TensorRT optimization does not support LoRA models. The `TRTManager` class in [src/flux/trt/]() handles the TensorRT engine loading and management.

Sources: [docs/structural-conditioning.md:42-45](), [src/flux/cli_control.py:206]()

### Diffusers Integration

The structural conditioning models are also compatible with the `diffusers` Python library. For usage instructions, refer to the [diffusers documentation](https://huggingface.co/docs/diffusers/main/en/api/pipelines/flux).

Sources: [docs/structural-conditioning.md:47-49]()

## Examples

The following examples demonstrate the capabilities of structural conditioning in FLUX:

### Canny Edge Conditioning

This approach preserves the edges and shapes from the original image while allowing for complete retexturing and stylistic changes.

![Canny edge conditioning examples from the documentation](../assets/docs/canny.png)

### Depth Map Conditioning

Depth conditioning maintains the spatial relationships and 3D structure of the scene while allowing for changes in textures, materials, and style.

![Depth conditioning examples from the documentation](../assets/docs/depth.png)

Sources: [docs/structural-conditioning.md:14-15]()

## Limitations and Considerations

- Structural conditioning works best when the input image has clear structural elements
- Edge-based conditioning is better for preserving exact shapes, while depth-based conditioning is better for preserving spatial relationships
- LoRA adapters require loading the base FLUX.1 [dev] model first, then applying the adapter
- Different guidance values are needed for optimal results with different conditioning types

---

# Page: Image Inpainting and Outpainting

# Image Inpainting and Outpainting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [demo_st_fill.py](demo_st_fill.py)
- [docs/fill.md](docs/fill.md)

</details>



## Purpose and Scope

This document describes the FLUX.1 Fill model variant, which enables inpainting (filling masked regions within an image) and outpainting (extending images beyond their original boundaries). It covers the model architecture, input requirements, CLI and UI usage, and technical implementation details.

For general text-to-image generation, see [Text-to-Image Generation](#3.1). For context-aware image editing with different conditioning approaches, see [Image Editing](#3.4).

---

## Overview

FLUX.1 Fill is a specialized variant of the FLUX.1 model designed for seamless inpainting and outpainting operations. The model integrates image and mask conditioning directly into the diffusion process, allowing it to generate content that naturally blends with existing imagery.

**Model Specifications:**

| Property | Value |
|----------|-------|
| Model Name | `flux-dev-fill` |
| HuggingFace Repository | `black-forest-labs/FLUX.1-Fill-dev` |
| License | FLUX.1-dev Non-Commercial License |
| Input Channels | 384 (192 for image conditioning + 192 for mask + standard input) |
| SHA256 | `03e289f530df51d014f48e675a9ffa2141bc003259bf5f25d75b957e920a41ca` |

**Sources:** [README.md:41](), [docs/fill.md:1-8]()

---

## Inpainting vs Outpainting

The FLUX.1 Fill model supports two distinct use cases:

### Inpainting

Inpainting fills in masked regions within an existing image. The user provides:
- An input image
- A mask indicating which areas to regenerate (white = generate, black = preserve)
- A text prompt describing the desired content

The model generates new content only in the masked regions, preserving the rest of the image.

### Outpainting

Outpainting extends an image beyond its original boundaries. This is accomplished by:
1. Adding a black border around the original image
2. Creating a mask that covers the border area (and optionally overlaps slightly with the original)
3. Generating content in the masked border regions

The original image is placed in the center of a larger canvas, and the model extends it outward based on the prompt.

```mermaid
graph TB
    subgraph Inpainting["Inpainting Process"]
        InpInput["Original Image"]
        InpMask["User-drawn Mask<br/>(white = generate)"]
        InpPrompt["Text Prompt"]
        InpPrepare["prepare_fill()<br/>Channel concatenation"]
        InpDenoise["denoise()<br/>Generate masked regions"]
        InpResult["Result: Filled Image<br/>(original preserved outside mask)"]
        
        InpInput --> InpPrepare
        InpMask --> InpPrepare
        InpPrompt --> InpPrepare
        InpPrepare --> InpDenoise
        InpDenoise --> InpResult
    end
    
    subgraph Outpainting["Outpainting Process"]
        OutInput["Original Image"]
        OutBorder["add_border_and_mask()<br/>Add black border"]
        OutMask["Auto-generated Mask<br/>(border = white)"]
        OutPrompt["Text Prompt"]
        OutPrepare["prepare_fill()<br/>Channel concatenation"]
        OutDenoise["denoise()<br/>Extend image outward"]
        OutResult["Result: Extended Image<br/>(original in center)"]
        
        OutInput --> OutBorder
        OutBorder --> OutMask
        OutBorder --> OutPrepare
        OutMask --> OutPrepare
        OutPrompt --> OutPrepare
        OutPrepare --> OutDenoise
        OutDenoise --> OutResult
    end
```

**Sources:** [demo_st_fill.py:31-79](), [demo_st_fill.py:244-278](), [docs/fill.md:9-12]()

---

## Model Architecture and Conditioning

### Channel Concatenation Strategy

FLUX.1 Fill uses a channel concatenation approach for conditioning, distinct from sequence concatenation (used by Kontext) or text concatenation (used by Redux). The model receives 384 input channels:

- **Standard latent input:** Base noisy latent representation
- **Image conditioning channels (192):** Encoded image providing structural context
- **Mask channels (192):** Encoded mask indicating generation regions

```mermaid
graph LR
    subgraph Input["Input Preparation"]
        OrigImg["Input Image<br/>(RGB)"]
        Mask["Mask Image<br/>(Grayscale)"]
        Noise["Noise Latent<br/>get_noise()"]
    end
    
    subgraph Encoding["Encoding Stage"]
        AE["AutoEncoder<br/>ae.encode()"]
        OrigImg --> AE
        Mask --> AE
        ImgLatent["Image Latent<br/>(192 channels)"]
        MaskLatent["Mask Latent<br/>(192 channels)"]
        AE --> ImgLatent
        AE --> MaskLatent
    end
    
    subgraph Prepare["prepare_fill()"]
        Concat["Channel Concatenation<br/>img + mask + noise"]
        ImgLatent --> Concat
        MaskLatent --> Concat
        Noise --> Concat
        Combined["Combined Input<br/>(384 channels)"]
        Concat --> Combined
    end
    
    subgraph Pipeline["Diffusion Pipeline"]
        Combined --> Flux["Flux Model<br/>denoise()"]
        Flux --> Output["Output Latent"]
        Output --> Decode["ae.decode()"]
        Decode --> Final["Generated Image"]
    end
```

**Sources:** [demo_st_fill.py:390-398](), [README.md:41]()

---

## Mask Format Requirements

Masks must adhere to strict format requirements:

| Requirement | Specification |
|-------------|---------------|
| Size | Must match input image dimensions exactly |
| Color Depth | Grayscale (single channel) or RGBA with alpha channel |
| Pixel Values | Binary: 0 (black) or 255 (white) only |
| Semantic | White pixels = areas to generate, Black pixels = areas to preserve |
| Dimension Constraint | Width and height must be multiples of 32 |

### Example Mask Creation

**Inpainting:**
Users manually draw masks using canvas tools (Streamlit demo) or provide pre-created mask images (CLI).

**Outpainting:**
Masks are automatically generated by the `add_border_and_mask` function:

```mermaid
graph TB
    subgraph Parameters["Border Parameters"]
        ZoomAll["zoom_all<br/>(uniform expansion)"]
        ZoomSides["Individual sides:<br/>zoom_left, zoom_right<br/>zoom_up, zoom_down"]
        Overlap["overlap<br/>(mask extends into original)"]
    end
    
    subgraph Processing["add_border_and_mask()"]
        CalcPad["Calculate padding<br/>per side (in pixels)"]
        RoundDim["Round dimensions<br/>to multiples of 32"]
        CreateBorder["Create new image<br/>with black border"]
        PasteOrig["Paste original<br/>in center"]
        CreateMask["Create mask:<br/>white = border<br/>black = original<br/>(with overlap adjustment)"]
        
        ZoomAll --> CalcPad
        ZoomSides --> CalcPad
        CalcPad --> RoundDim
        RoundDim --> CreateBorder
        CreateBorder --> PasteOrig
        PasteOrig --> CreateMask
        Overlap --> CreateMask
    end
    
    subgraph Output["Output"]
        BorderedImg["Bordered Image"]
        MaskImg["Mask Image"]
        CreateMask --> BorderedImg
        CreateMask --> MaskImg
    end
```

**Sources:** [demo_st_fill.py:31-79](), [docs/fill.md:36]()

---

## CLI Usage

### Basic Syntax

```bash
python -m flux fill [OPTIONS]
```

### Interactive Mode

For continuous generation with changing prompts and masks:

```bash
python -m flux fill --loop
```

This launches an interactive session where you can repeatedly generate images with different prompts and input configurations.

### Single Generation

Generate a single inpainted/outpainted image:

```bash
python -m flux fill \
  --img_cond_path <path_to_input_image> \
  --img_mask_path <path_to_mask_image>
```

### Common CLI Options

| Option | Description | Default |
|--------|-------------|---------|
| `--img_cond_path` | Path to input image | Required for single generation |
| `--img_mask_path` | Path to mask image | Required for single generation |
| `--prompt` | Text description of desired content | Interactive input |
| `--num_steps` | Number of denoising steps | 50 |
| `--guidance` | Guidance scale | 30.0 |
| `--seed` | Random seed for reproducibility | Random |
| `--device` | Computation device | `cuda` or `cpu` |
| `--offload` | Enable CPU offloading for memory efficiency | `false` |
| `--track_usage` | Enable commercial usage tracking | `false` |

### Environment Variables

```bash
# Override default model paths
export FLUX_MODEL=<path_to_fill_model>
export FLUX_AE=<path_to_autoencoder>
```

**Sources:** [docs/fill.md:14-35](), [README.md:60-77]()

---

## Streamlit Interactive Demo

### Launching the Demo

```bash
streamlit run demo_st_fill.py
```

### Demo Features

The Streamlit demo provides a comprehensive interactive interface:

```mermaid
graph TB
    subgraph Interface["demo_st_fill.py Components"]
        ModelLoad["Model Loading<br/>get_models():<br/>t5, clip, ae, model,<br/>nsfw_classifier"]
        ModeSelect["Mode Selection<br/>Radio: Inpainting/Outpainting"]
        ImgUpload["Image Upload<br/>st.file_uploader()"]
        
        subgraph Inpainting["Inpainting Mode"]
            Canvas["st_canvas()<br/>Drawable canvas<br/>freedraw mode"]
            BrushSize["Brush size slider"]
            Canvas --> BrushSize
        end
        
        subgraph Outpainting["Outpainting Mode"]
            ZoomControls["Zoom sliders:<br/>all, left, right,<br/>up, down"]
            OverlapSlider["Overlap slider"]
            BorderPreview["Preview:<br/>bordered image + mask"]
            ZoomControls --> BorderPreview
            OverlapSlider --> BorderPreview
        end
        
        SampParams["Sampling Parameters:<br/>steps, guidance,<br/>seed"]
        PromptInput["st_keyup()<br/>Prompt text input"]
        GenButton["Generate Button"]
        ResultDisplay["Result Display:<br/>image, download,<br/>continue option"]
    end
    
    ModelLoad --> ModeSelect
    ModeSelect --> ImgUpload
    ImgUpload --> Inpainting
    ImgUpload --> Outpainting
    Inpainting --> SampParams
    Outpainting --> SampParams
    SampParams --> PromptInput
    PromptInput --> GenButton
    GenButton --> ResultDisplay
```

### Image Size Management

The demo enforces image size constraints:

| Constraint | Value | Reason |
|------------|-------|--------|
| Minimum Resolution | 0.5 MP | Quality threshold |
| Maximum Resolution | 2.0 MP | Memory management |
| Dimension Multiple | 32 pixels | Model architecture requirement |

**Automatic Resizing:** Images outside the 0.5-2.0 MP range are automatically resized to fit while maintaining the dimension multiple requirement.

**Manual Downscaling:** Users can manually downscale images using the "Downscale Factor" slider (0.1-1.0) in the "Image Size Control" expander.

**Sources:** [demo_st_fill.py:92-144](), [demo_st_fill.py:205-242]()

---

## Inpainting Workflow

### Canvas-Based Mask Creation

```mermaid
sequenceDiagram
    participant User
    participant Canvas as "st_canvas()"
    participant State as "Session State"
    participant Gen as "Generation Pipeline"
    
    User->>Canvas: Upload image
    Canvas->>State: Store current_image
    User->>Canvas: Draw mask (white strokes)
    Canvas->>State: Store canvas_result.image_data
    User->>Gen: Click Generate
    Gen->>State: Extract alpha channel from canvas
    Gen->>Gen: Convert to binary mask (0/255)
    Gen->>Gen: prepare_fill(image, mask, prompt)
    Gen->>Gen: denoise()
    Gen->>Gen: unpack() + decode()
    Gen->>User: Display result
```

### Implementation Details

**Canvas Configuration:**
- Drawing mode: `freedraw`
- Stroke color: White (`#fff`)
- Background: Input image
- Alpha channel stores mask data

**Mask Processing:**
```python
# Extract alpha channel from canvas data
mask = Image.fromarray(canvas_result.image_data)
mask = mask.getchannel("A")  # Get alpha channel
mask_array = np.array(mask)
mask_array = (mask_array > 0).astype(np.uint8) * 255  # Binarize
mask = Image.fromarray(mask_array)
```

**Sources:** [demo_st_fill.py:279-306](), [demo_st_fill.py:335-347]()

---

## Outpainting Workflow

### Border Expansion Parameters

The `add_border_and_mask` function provides fine-grained control over outpainting:

**Uniform Expansion:**
- `zoom_all` (1.0-3.0): Adds equal padding to all sides

**Directional Expansion:**
- `zoom_left`, `zoom_right`, `zoom_up`, `zoom_down` (0.0-1.0): Additional per-side expansion
- Values are relative to original image dimensions

**Overlap:**
- `overlap` (0.01-0.25): Extends mask into original image area
- Helps blend generated content with original

### Border Calculation Algorithm

```mermaid
graph TB
    subgraph Input["Input Parameters"]
        OrigDims["Original Image<br/>width x height"]
        ZoomAll["zoom_all"]
        ZoomDir["Directional zooms"]
        Overlap["overlap"]
    end
    
    subgraph Calculate["Padding Calculation"]
        CalcBase["Base padding per side:<br/>(zoom_all - 1.0) / 2 * dim"]
        AddDir["Add directional:<br/>zoom_side * dim"]
        TotalPad["Total padding per side"]
        
        ZoomAll --> CalcBase
        CalcBase --> AddDir
        ZoomDir --> AddDir
        AddDir --> TotalPad
    end
    
    subgraph Adjust["Dimension Adjustment"]
        NewDims["New dimensions:<br/>orig + left_pad + right_pad<br/>orig + top_pad + bottom_pad"]
        Round["Round to nearest<br/>multiple of 32"]
        TotalPad --> NewDims
        NewDims --> Round
    end
    
    subgraph Create["Image and Mask Creation"]
        BlackCanvas["Create black canvas<br/>(new dimensions)"]
        PasteCenter["Paste original at<br/>(left_pad, top_pad)"]
        WhiteMask["Create white mask<br/>(full canvas)"]
        BlackRect["Paste black rectangle<br/>with overlap adjustment:<br/>left + overlap_left to<br/>right - overlap_right"]
        
        Round --> BlackCanvas
        BlackCanvas --> PasteCenter
        Round --> WhiteMask
        WhiteMask --> BlackRect
        Overlap --> BlackRect
    end
    
    Output["Bordered Image +<br/>Mask Image"]
    PasteCenter --> Output
    BlackRect --> Output
```

**Sources:** [demo_st_fill.py:31-79](), [demo_st_fill.py:244-278]()

---

## Generation Pipeline

### Complete Data Flow

```mermaid
graph TB
    subgraph Setup["Setup Phase"]
        LoadModels["get_models()<br/>Load: t5, clip, ae,<br/>model, nsfw_classifier"]
        GetInputs["Get: image, mask,<br/>prompt, params"]
        CreateTemp["Create temporary files<br/>for image and mask"]
    end
    
    subgraph Prepare["Preparation Phase"]
        GetNoise["get_noise()<br/>seed, height, width<br/>dtype=bfloat16"]
        OffloadCheck1["if offload:<br/>Move t5, clip, ae<br/>to device"]
        PrepFill["prepare_fill(<br/>t5, clip, x,<br/>prompt, ae,<br/>img_cond_path,<br/>mask_path)"]
        GetSched["get_schedule(<br/>num_steps,<br/>img.shape[1],<br/>shift=True)"]
    end
    
    subgraph Denoise["Denoising Phase"]
        OffloadCheck2["if offload:<br/>Move t5, clip, ae to CPU<br/>Move model to device"]
        DenoiseCall["denoise(<br/>model, **inp,<br/>timesteps, guidance)"]
        OffloadCheck3["if offload:<br/>Move model to CPU<br/>Move ae.decoder to device"]
    end
    
    subgraph Decode["Decoding Phase"]
        Unpack["unpack(<br/>x.float(),<br/>height, width)"]
        AEDecode["ae.decode(x)<br/>with autocast"]
        Clamp["x.clamp(-1, 1)"]
        Watermark["embed_watermark(x)"]
        ToImage["Rearrange + convert<br/>to PIL Image"]
    end
    
    subgraph PostProcess["Post-Processing"]
        NSFW["nsfw_classifier(img)<br/>Check score < 0.85"]
        AddEXIF["Add EXIF metadata:<br/>Software, Make, Model,<br/>ImageDescription"]
        Save["Save to output/<br/>Track usage if enabled"]
        Display["Display result +<br/>download button +<br/>continue option"]
    end
    
    LoadModels --> GetInputs
    GetInputs --> CreateTemp
    CreateTemp --> GetNoise
    GetNoise --> OffloadCheck1
    OffloadCheck1 --> PrepFill
    PrepFill --> GetSched
    GetSched --> OffloadCheck2
    OffloadCheck2 --> DenoiseCall
    DenoiseCall --> OffloadCheck3
    OffloadCheck3 --> Unpack
    Unpack --> AEDecode
    AEDecode --> Clamp
    Clamp --> Watermark
    Watermark --> ToImage
    ToImage --> NSFW
    NSFW --> AddEXIF
    AddEXIF --> Save
    Save --> Display
```

**Sources:** [demo_st_fill.py:369-468]()

---

## Technical Implementation Details

### Model Loading

The demo uses cached model loading to avoid reloading on every interaction:

```python
@st.cache_resource()
def get_models(name: str, device: torch.device, offload: bool):
    t5 = load_t5(device, max_length=128)
    clip = load_clip(device)
    model = load_flow_model(name, device="cpu" if offload else device)
    ae = load_ae(name, device="cpu" if offload else device)
    nsfw_classifier = pipeline("image-classification", 
                               model="Falconsai/nsfw_image_detection", 
                               device=device)
    return model, ae, t5, clip, nsfw_classifier
```

**Sources:** [demo_st_fill.py:82-89]()

### Memory Management

**CPU Offloading:**
When `--offload` is enabled, models are moved between CPU and GPU as needed:

1. **Preparation:** T5, CLIP, and AE moved to GPU for encoding
2. **Post-preparation:** T5, CLIP, and AE moved to CPU; main model moved to GPU
3. **Denoising:** Main model on GPU
4. **Post-denoising:** Main model to CPU; AE decoder to GPU for decoding

This reduces peak memory usage at the cost of transfer overhead.

**Sources:** [demo_st_fill.py:387-416]()

### State Management

The Streamlit demo maintains state across interactions:

| State Key | Purpose |
|-----------|---------|
| `current_image` | Stores the active image being edited |
| `current_image_name` | Tracks uploaded filename to detect changes |
| `last_image_dims` | Detects dimension changes to reset canvas |
| `samples` | Stores most recent generation result |
| `canvas` | Canvas drawing state (auto-managed by st_canvas) |

**Canvas State Clearing:**
When image dimensions change, canvas state must be cleared to prevent rendering errors:

```python
def clear_canvas_state():
    """Clear all canvas-related state"""
    keys_to_clear = ["canvas", "last_image_dims"]
    for key in keys_to_clear:
        if key in st.session_state:
            del st.session_state[key]
```

**Sources:** [demo_st_fill.py:116-128](), [demo_st_fill.py:282-287]()

---

## Content Safety

### NSFW Detection

All generated images are passed through an NSFW classifier:

**Model:** `Falconsai/nsfw_image_detection`  
**Threshold:** 0.85  
**Behavior:** If NSFW score exceeds threshold, image is not saved or displayed

```python
nsfw_score = [x["score"] for x in nsfw_classifier(img) 
              if x["label"] == "nsfw"][0]

if nsfw_score < NSFW_THRESHOLD:
    # Process and save image
else:
    st.warning("Your generated image may contain NSFW content.")
```

**Sources:** [demo_st_fill.py:28](), [demo_st_fill.py:427-456]()

---

## Commercial Usage Tracking

When using FLUX.1 Fill commercially, usage tracking must be enabled:

```bash
# Set API key
export BFL_API_KEY="your_api_key_here"

# Enable tracking in CLI
python -m flux fill --track_usage --loop

# Or in Streamlit demo
# Check "Save samples?" and set track_usage=True
```

The `track_usage_via_api` function reports generation counts to the BFL API for monthly licensing calculations. See [Usage Tracking and API Integration](#5.2) for complete details.

**Sources:** [README.md:60-86](), [demo_st_fill.py:446-447]()

---

## Best Practices

### Image Quality

| Recommendation | Rationale |
|----------------|-----------|
| Use 1-2 MP images | Balances quality and memory usage |
| Ensure proper aspect ratio | Prevents distortion in bordered images |
| Use high-contrast masks | Clear distinction between preserve/generate areas |
| Set overlap 0.01-0.05 for outpainting | Smooth blending at boundaries |

### Generation Parameters

| Parameter | Recommended Range | Notes |
|-----------|------------------|-------|
| `num_steps` | 30-50 | Higher = better quality but slower |
| `guidance` | 20-40 | Higher = stronger prompt adherence |
| `overlap` | 0.01-0.05 | For outpainting; higher = more blending |

### Prompt Engineering

- **Inpainting:** Describe the content to fill in the masked area
- **Outpainting:** Describe the scene extension, including background and context
- Be specific about style, lighting, and perspective to match the original image

**Sources:** [demo_st_fill.py:308-318](), [demo_st_fill.py:244-258]()

---

# Page: Image Editing

# Image Editing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/docs/kontext.png](assets/docs/kontext.png)
- [docs/image-editing.md](docs/image-editing.md)

</details>



This document covers the FLUX image editing capabilities, specifically the FLUX.1 Kontext model for context-aware image editing and modification. The Kontext model enables precise editing of existing images by applying text-guided modifications while preserving the original image context and structure.

For image inpainting and outpainting (filling missing regions), see [Image Inpainting and Outpainting](#3.3). For creating variations of existing images, see [Image Variation Generation](#3.5).

## FLUX Kontext Model Overview

FLUX.1 Kontext [dev] is a specialized model variant designed for context-aware image editing. Unlike text-to-image generation, the Kontext model takes an existing image as conditioning input and applies targeted modifications based on text prompts while maintaining the original image's context and structure.

| Model Name | Repository | License | Purpose |
|------------|------------|---------|---------|
| FLUX.1 Kontext [dev] | `black-forest-labs/FLUX.1-Kontext-dev` | FLUX.1-dev Non-Commercial License | Context-aware image editing |

The model is accessed through the CLI command `python -m flux kontext` and utilizes the same core architecture as other FLUX models, with specialized conditioning for image editing tasks.

**Sources:** [docs/image-editing.md:1-45]()

## Image Editing Pipeline

The FLUX Kontext image editing pipeline processes both text prompts and input images to generate edited versions that maintain contextual coherence.

### Kontext Processing Flow

```mermaid
graph TB
    InputImage["Input Image"] --> ImageEncoder["AutoEncoder Encode"]
    TextPrompt["Text Prompt"] --> T5Encoder["T5 Text Encoder"]
    TextPrompt --> CLIPEncoder["CLIP Encoder"]
    
    ImageEncoder --> ImageCond["Image Conditioning"]
    T5Encoder --> TextCond["Text Conditioning"]
    CLIPEncoder --> TextCond
    
    ImageCond --> KontextModel["FLUX.1 Kontext Model"]
    TextCond --> KontextModel
    
    KontextModel --> SamplingLoop["Sampling Loop"]
    SamplingLoop --> LatentOutput["Latent Output"]
    LatentOutput --> AutoDecoder["AutoEncoder Decode"]
    AutoDecoder --> EditedImage["Edited Image"]
    
    subgraph "CLI Interface"
        CLICommand["python -m flux kontext"]
        CLICommand --> InputImage
        CLICommand --> TextPrompt
    end
```

### CLI Command Structure

```mermaid
graph TB
    KontextCLI["flux kontext"] --> SingleMode["Single Generation Mode"]
    KontextCLI --> LoopMode["Interactive Loop Mode"]
    
    SingleMode --> ImgCondPath["--img_cond_path"]
    SingleMode --> Prompt["--prompt"]
    SingleMode --> NumSteps["--num_steps"]
    SingleMode --> AspectRatio["--aspect_ratio"]
    SingleMode --> Guidance["--guidance"]
    SingleMode --> Seed["--seed"]
    
    LoopMode --> LoopFlag["--loop"]
    LoopMode --> TRTMode["--trt"]
    LoopMode --> TRTPrecision["--trt_transformer_precision"]
    
    subgraph "Implementation"
        CLIKontext["src/flux/cli_kontext.py"]
        CLIKontext --> SingleMode
        CLIKontext --> LoopMode
    end
```

**Sources:** [docs/image-editing.md:21-35]()

## Command Line Usage

The FLUX Kontext model is accessed through the `flux kontext` CLI command, which supports both interactive and single-generation modes.

### Interactive Mode

For interactive sampling with continuous prompting:

```bash
python -m flux kontext --loop
```

This mode allows users to iteratively edit images by providing new prompts and input images in a continuous session.

### Single Generation Mode

For generating a single edited image:

```bash
python -m flux kontext \
  --img_cond_path <path_to_input_image> \
  --prompt <your_prompt> \
  --num_steps 30 --aspect_ratio "16:9" --guidance 2.5 --seed 1
```

### CLI Parameters

| Parameter | Description | Default | Required |
|-----------|-------------|---------|----------|
| `--img_cond_path` | Path to input image for editing | - | Yes |
| `--prompt` | Text description of desired edits | - | Yes |
| `--num_steps` | Number of sampling steps | 30 | No |
| `--aspect_ratio` | Output aspect ratio | Original | No |
| `--guidance` | Guidance scale for conditioning | 2.5 | No |
| `--seed` | Random seed for reproducible results | Random | No |

**Sources:** [docs/image-editing.md:21-35]()

## TensorRT Optimization

FLUX Kontext supports TensorRT optimization for accelerated inference, providing multiple precision options for different performance requirements.

### TensorRT Precision Options

```mermaid
graph TB
    TRTKontext["flux kontext --trt"] --> BF16["--trt_transformer_precision bf16"]
    TRTKontext --> FP8["--trt_transformer_precision fp8"]
    TRTKontext --> FP4["--trt_transformer_precision fp4_sdvd32"]
    
    BF16 --> BF16Engine["BF16 TensorRT Engine"]
    FP8 --> FP8Engine["FP8 TensorRT Engine"]
    FP4 --> FP4Engine["FP4 TensorRT Engine"]
    
    subgraph "Performance Characteristics"
        BF16Engine --> HighAccuracy["High Accuracy"]
        FP8Engine --> BalancedPerf["Balanced Performance"]
        FP4Engine --> MaxSpeed["Maximum Speed"]
    end
```

### TensorRT Usage

To use TensorRT optimization with the Kontext model:

```bash
python -m flux kontext --loop --trt --trt_transformer_precision <precision>
```

Where `<precision>` can be:
- `bf16`: BFloat16 precision (highest accuracy)
- `fp8`: Float8 precision (balanced performance)
- `fp4_sdvd32`: Float4 precision (maximum speed)

**Sources:** [docs/image-editing.md:37-44]()

## Model Loading and Environment Configuration

The FLUX Kontext model integrates with the standard FLUX model loading infrastructure, supporting automatic downloads and manual model path configuration.

### Model Loading Flow

```mermaid
graph TB
    KontextCommand["flux kontext"] --> ModelLoader["Model Loader"]
    ModelLoader --> CheckEnvVars["Check Environment Variables"]
    ModelLoader --> AutoDownload["Auto-download from HuggingFace"]
    
    CheckEnvVars --> FluxModel["FLUX_MODEL env var"]
    CheckEnvVars --> FluxAE["FLUX_AE env var"]
    
    FluxModel --> ManualPath["Manual Model Path"]
    FluxAE --> ManualAEPath["Manual AutoEncoder Path"]
    
    AutoDownload --> HFRepo["black-forest-labs/FLUX.1-Kontext-dev"]
    AutoDownload --> CheckpointsDir["checkpoints/ directory"]
    
    ManualPath --> KontextModel["FLUX.1 Kontext Model"]
    ManualAEPath --> KontextModel
    CheckpointsDir --> KontextModel
    
    subgraph "Model Components"
        KontextModel --> FluxTransformer["FLUX Transformer"]
        KontextModel --> AutoEncoder["AutoEncoder"]
        KontextModel --> TextEncoders["T5 + CLIP Encoders"]
    end
```

### Environment Variables

The following environment variables can be used to specify custom model paths:

```bash
export FLUX_MODEL=<your_model_path_here>
export FLUX_AE=<your_autoencoder_path_here>
```

When these variables are not set, the system automatically downloads the required models from HuggingFace to the `checkpoints/` directory.

**Sources:** [docs/image-editing.md:15-19]()

## Integration with FLUX System

The FLUX Kontext model integrates seamlessly with the broader FLUX ecosystem, sharing core components while providing specialized image editing capabilities.

### Shared System Components

```mermaid
graph TB
    subgraph "FLUX Core System"
        ModelUtil["src/flux/util.py"]
        SamplingPipeline["src/flux/sampling.py"]
        AutoEncoder["AutoEncoder"]
        TextEncoders["T5 + CLIP Encoders"]
    end
    
    subgraph "Kontext Specific"
        CLIKontext["src/flux/cli_kontext.py"]
        KontextModel["FLUX.1 Kontext Model"]
        ImageConditioning["Image Conditioning"]
    end
    
    subgraph "Optimization Layer"
        TRTEngines["TensorRT Engines"]
        CPUOffload["CPU Offloading"]
        MemoryMgmt["Memory Management"]
    end
    
    CLIKontext --> ModelUtil
    CLIKontext --> SamplingPipeline
    ModelUtil --> KontextModel
    ModelUtil --> AutoEncoder
    ModelUtil --> TextEncoders
    
    KontextModel --> ImageConditioning
    SamplingPipeline --> KontextModel
    
    KontextModel --> TRTEngines
    ModelUtil --> CPUOffload
    ModelUtil --> MemoryMgmt
```

The Kontext model leverages the same model loading utilities ([src/flux/util.py]()), sampling pipeline ([src/flux/sampling.py]()), and optimization infrastructure as other FLUX variants, while providing specialized CLI interface ([src/flux/cli_kontext.py]()) for image editing workflows.

**Sources:** [docs/image-editing.md:35]()

---

# Page: Image Variation Generation

# Image Variation Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/image-variation.md](docs/image-variation.md)

</details>



## Purpose and Scope

This document covers the FLUX.1 Redux adapter system for generating image variations. Redux is a specialized adapter that works in conjunction with the base FLUX.1 text-to-image models (dev or schnell) to produce variations of input images while optionally incorporating text guidance.

For information about other image conditioning approaches, see [Structural Conditioning](#3.2) for Canny/Depth models and [Image Editing](#3.4) for Kontext. For base text-to-image generation, see [Text-to-Image Generation](#3.1).

---

## Redux Adapter Architecture

FLUX.1 Redux differs fundamentally from other FLUX models in that it is an **adapter** rather than a standalone model. It modifies the behavior of a base model (FLUX.1 dev or FLUX.1 schnell) to enable image-guided generation.

### Integration with Base Models

```mermaid
graph TB
    subgraph "Base Models"
        DevModel["FLUX.1 dev<br/>Base transformer<br/>50 steps"]
        SchnellModel["FLUX.1 schnell<br/>Base transformer<br/>4 steps"]
    end
    
    subgraph "Redux Adapter System"
        ReduxWeights["FLUX.1 Redux dev<br/>Adapter weights<br/>Image encoder"]
        ReduxLogic["prepare_redux()<br/>Text concatenation<br/>conditioning"]
    end
    
    subgraph "Shared Components"
        T5["T5 Encoder<br/>Text embeddings"]
        CLIP["CLIP Encoder<br/>Pooled embeddings"]
        AE["Autoencoder<br/>VAE encode/decode"]
    end
    
    subgraph "Inference Path"
        InputImage["Input Image"]
        InputText["Text Prompt<br/>Optional"]
        
        Denoise["denoise()<br/>Core sampling loop"]
        Output["Output Variation"]
    end
    
    DevModel -.requires.-> ReduxWeights
    SchnellModel -.requires.-> ReduxWeights
    
    InputImage --> ReduxWeights
    InputText --> T5
    InputText --> CLIP
    
    ReduxWeights --> ReduxLogic
    T5 --> ReduxLogic
    CLIP --> ReduxLogic
    
    ReduxLogic --> Denoise
    DevModel --> Denoise
    SchnellModel --> Denoise
    
    Denoise --> AE
    AE --> Output
    
    style ReduxWeights fill:#f9f9f9
    style ReduxLogic fill:#f9f9f9
```

**Diagram: Redux Adapter Integration Pattern**

The Redux adapter operates by encoding the input image and concatenating it with text embeddings, using a distinct conditioning strategy from other FLUX variants.

Sources: [docs/image-variation.md:1-30](), [README.md:46-46]()

---

## Conditioning Strategy

Redux uses **text concatenation** as its conditioning method, distinguishing it from other conditioning approaches in the FLUX ecosystem.

### Comparison of Conditioning Methods

| Model Type | Conditioning Method | Input Channels | Sequence Modification |
|------------|-------------------|----------------|----------------------|
| Canny/Depth/Fill | Channel concatenation | Extended (e.g., 384 for Fill) | No sequence change |
| Kontext | Sequence concatenation | Standard (16) | Extends sequence length |
| Redux | Text concatenation | Standard (16) | Modifies text embedding |

```mermaid
graph LR
    subgraph "Redux Text Concatenation Flow"
        InputImg["Input Image"]
        ImgEncoder["Redux Image Encoder<br/>Specialized encoder"]
        ImgEmbed["Image Embeddings"]
        
        TextPrompt["Text Prompt<br/>Optional guidance"]
        T5Enc["T5 Encoder"]
        CLIPEnc["CLIP Encoder"]
        TextEmbed["Text Embeddings"]
        
        Concat["Concatenation<br/>prepare_redux()"]
        Combined["Combined<br/>Text+Image Embeddings"]
        
        Denoise["denoise()<br/>With base model"]
    end
    
    InputImg --> ImgEncoder
    ImgEncoder --> ImgEmbed
    
    TextPrompt --> T5Enc
    TextPrompt --> CLIPEnc
    T5Enc --> TextEmbed
    CLIPEnc --> TextEmbed
    
    ImgEmbed --> Concat
    TextEmbed --> Concat
    Concat --> Combined
    Combined --> Denoise
```

**Diagram: Redux Text Concatenation Conditioning Pipeline**

The `prepare_redux()` function handles the concatenation of image-derived embeddings with text embeddings before passing them to the denoising process.

Sources: High-level Diagram 4 (Data Flow Pipeline)

---

## Model Specifications

### Redux Model Details

| Property | Value |
|----------|-------|
| Model Name | FLUX.1 Redux [dev] |
| Type | Adapter (not standalone) |
| Base Models | FLUX.1 dev, FLUX.1 schnell |
| License | FLUX.1-dev Non-Commercial License |
| HuggingFace Repository | `black-forest-labs/FLUX.1-Redux-dev` |
| SHA256 Checksum | `a1b3bdcb4bdc58ce04874b9ca776d61fc3e914bb6beab41efb63e4e2694dca45` |

### Base Model Requirements

Redux **requires** one of the following base models to function:

```mermaid
graph TB
    Redux["FLUX.1 Redux dev<br/>Adapter only"]
    
    subgraph "Compatible Base Models"
        Dev["flux-dev<br/>FLUX.1 dev<br/>50 steps, high quality"]
        Schnell["flux-schnell<br/>FLUX.1 schnell<br/>4 steps, fast"]
    end
    
    subgraph "Shared Infrastructure"
        AE["Autoencoder<br/>Required for latent space"]
        T5["T5 Encoder<br/>Text processing"]
        CLIP["CLIP Encoder<br/>Text-image alignment"]
    end
    
    Redux -.adapter for.-> Dev
    Redux -.adapter for.-> Schnell
    
    Redux --> AE
    Redux --> T5
    Redux --> CLIP
    Dev --> AE
    Schnell --> AE
```

**Diagram: Redux Dependency Graph**

The adapter architecture means Redux cannot be used independently—it modifies the behavior of a base model.

Sources: [docs/image-variation.md:1-8](), [README.md:46-46]()

---

## Setup and Configuration

### Automatic Weight Download

Redux weights download automatically to the `checkpoints/` directory from HuggingFace when first used. The system follows this resolution order:

```mermaid
graph TB
    Start["Start Redux Generation"]
    
    CheckEnv{"Environment<br/>variables set?"}
    EnvPath["Use FLUX_REDUX path"]
    
    CheckLocal{"Weights in<br/>checkpoints/?"}
    LocalPath["Use local weights"]
    
    Download["Download from HuggingFace<br/>black-forest-labs/FLUX.1-Redux-dev"]
    Cache["Cache in checkpoints/"]
    
    Load["Load Redux adapter"]
    
    Start --> CheckEnv
    CheckEnv -->|Yes| EnvPath
    CheckEnv -->|No| CheckLocal
    CheckLocal -->|Yes| LocalPath
    CheckLocal -->|No| Download
    Download --> Cache
    Cache --> Load
    EnvPath --> Load
    LocalPath --> Load
```

**Diagram: Redux Weight Resolution Flow**

### Environment Variable Configuration

Three environment variables control Redux operation:

```bash
# Base model path
export FLUX_MODEL=<path_to_dev_or_schnell>

# Redux adapter path
export FLUX_REDUX=<path_to_redux_weights>

# Autoencoder path
export FLUX_AE=<path_to_autoencoder>
```

| Variable | Purpose | Default Behavior |
|----------|---------|------------------|
| `FLUX_MODEL` | Specifies base model (dev or schnell) | Auto-download from HuggingFace |
| `FLUX_REDUX` | Specifies Redux adapter weights | Auto-download to `checkpoints/` |
| `FLUX_AE` | Specifies autoencoder | Auto-download from base model repo |

Sources: [docs/image-variation.md:14-21]()

---

## CLI Usage

### Basic Commands

The Redux interface is accessed via the `redux` subcommand of the main CLI:

```bash
# Interactive mode with model selection
python -m flux redux --name <base_model> --loop
```

The `--name` parameter specifies the base model and accepts:
- `flux-dev` - Use FLUX.1 dev (50 steps, higher quality)
- `flux-schnell` - Use FLUX.1 schnell (4 steps, faster)

### Command Structure

```mermaid
graph LR
    MainCLI["python -m flux"]
    ReduxCmd["redux subcommand"]
    
    subgraph "Required Parameters"
        NameParam["--name<br/>flux-dev or flux-schnell"]
    end
    
    subgraph "Optional Parameters"
        LoopFlag["--loop<br/>Interactive mode"]
        ImageInput["--image<br/>Input image path"]
        PromptInput["--prompt<br/>Text guidance"]
        OtherParams["--width, --height<br/>--steps, --guidance<br/>--seed, etc."]
    end
    
    MainCLI --> ReduxCmd
    ReduxCmd --> NameParam
    ReduxCmd --> LoopFlag
    ReduxCmd --> ImageInput
    ReduxCmd --> PromptInput
    ReduxCmd --> OtherParams
```

**Diagram: Redux CLI Command Structure**

### Interactive Mode

The `--loop` flag enables interactive mode, allowing multiple generations without reloading models:

```bash
python -m flux redux --name flux-dev --loop
```

In interactive mode, the system:
1. Loads models once
2. Prompts for input image and text
3. Generates variation
4. Returns to prompt (models stay in memory)

Sources: [docs/image-variation.md:23-29]()

---

## Usage Patterns

### Pattern 1: Image Variation with Text Guidance

Generate variations of an input image with optional text prompts to guide the style or content:

```bash
python -m flux redux --name flux-dev \
  --image input.jpg \
  --prompt "in the style of impressionist painting" \
  --steps 50 \
  --guidance 3.5
```

### Pattern 2: Pure Image Variation

Generate variations without text guidance (text prompt can be minimal or empty):

```bash
python -m flux redux --name flux-schnell \
  --image photo.jpg \
  --steps 4
```

### Pattern 3: Batch Processing

Process multiple images by combining with shell scripting:

```bash
for img in images/*.jpg; do
  python -m flux redux --name flux-schnell \
    --image "$img" \
    --output "variations/$(basename $img)"
done
```

### Use Case Comparison

| Use Case | Recommended Base | Steps | Guidance | Text Prompt |
|----------|------------------|-------|----------|-------------|
| Fast prototyping | flux-schnell | 4 | 2.0-3.0 | Optional |
| High-quality variations | flux-dev | 20-50 | 3.0-4.0 | Optional |
| Style transfer | flux-dev | 30-50 | 4.0-5.0 | Strong descriptive prompt |
| Subtle variations | flux-schnell | 4 | 1.5-2.5 | Minimal or none |

Sources: [docs/image-variation.md:10-29]()

---

## Technical Implementation

### Adapter Loading Pattern

The Redux adapter integrates into the model loading pipeline through the utilities layer:

```mermaid
graph TB
    subgraph "flux.util Module"
        LoadFlow["load_flow_model()<br/>Base model loader"]
        Configs["configs dictionary<br/>Model specifications"]
        CheckpointPath["get_checkpoint_path()<br/>Path resolution"]
    end
    
    subgraph "Redux Specific Loading"
        ReduxPath["Redux weight path<br/>From FLUX_REDUX or auto-download"]
        ReduxLoad["Load Redux encoder<br/>Image conditioning model"]
    end
    
    subgraph "flux.sampling Module"
        PrepareRedux["prepare_redux()<br/>Embedding concatenation"]
        Denoise["denoise()<br/>Main sampling loop"]
    end
    
    subgraph "Base Model"
        FluxTransformer["Flux transformer<br/>From flux.model"]
    end
    
    Configs --> CheckpointPath
    CheckpointPath --> LoadFlow
    LoadFlow --> FluxTransformer
    
    ReduxPath --> ReduxLoad
    
    ReduxLoad --> PrepareRedux
    FluxTransformer --> Denoise
    PrepareRedux --> Denoise
```

**Diagram: Redux Technical Integration Flow**

### Data Flow in Redux Generation

```mermaid
sequenceDiagram
    participant User
    participant CLI as CLI Interface
    participant Util as flux.util
    participant Redux as Redux Encoder
    participant Sampling as flux.sampling
    participant Flux as Flux Transformer
    participant AE as Autoencoder
    
    User->>CLI: redux command with image
    CLI->>Util: Load base model
    CLI->>Util: Load Redux adapter
    
    Util->>Redux: Initialize Redux encoder
    
    CLI->>Redux: Encode input image
    Redux->>Redux: Generate image embeddings
    
    CLI->>Sampling: prepare_redux()
    Sampling->>Sampling: Concatenate image + text embeddings
    
    CLI->>Sampling: denoise() loop
    loop Denoising Steps
        Sampling->>Flux: Forward pass with embeddings
        Flux->>Sampling: Predicted noise
    end
    
    Sampling->>AE: Decode latents
    AE->>CLI: Final image
    CLI->>User: Return variation
```

**Diagram: Redux Generation Sequence**

### Prepare Redux Function

The `prepare_redux()` function in the sampling module handles the unique text concatenation conditioning:

1. **Input Processing**: Receives input image and optional text prompt
2. **Image Encoding**: Passes image through Redux encoder
3. **Text Processing**: Encodes text via T5 and CLIP
4. **Embedding Concatenation**: Combines image-derived and text embeddings
5. **Shape Preparation**: Formats for Flux transformer input

This differs from other prepare functions:
- `prepare_control()` - Extends input channels
- `prepare_fill()` - Adds mask channels
- `prepare_kontext()` - Extends sequence with image tokens

Sources: High-level Diagram 4 (Data Flow Pipeline), High-level Diagram 6 (Technical Subsystems)

---

## Memory and Performance Considerations

### Memory Requirements

Redux adds minimal memory overhead beyond the base model:

| Component | Approximate Size | Notes |
|-----------|-----------------|-------|
| Base Model (dev/schnell) | ~24 GB | Main model weights |
| Redux Adapter | ~1-2 GB | Image encoder weights |
| Autoencoder | ~1 GB | Shared with base model |
| Runtime Activations | 4-8 GB | Depends on resolution |

### Base Model Selection Impact

```mermaid
graph LR
    subgraph "flux-schnell Base"
        SchnellSteps["4 steps"]
        SchnellSpeed["~5-10 seconds<br/>per image"]
        SchnellQuality["Good quality<br/>Fast iteration"]
    end
    
    subgraph "flux-dev Base"
        DevSteps["20-50 steps"]
        DevSpeed["~30-90 seconds<br/>per image"]
        DevQuality["Higher quality<br/>More control"]
    end
    
    Choice{"Use Case<br/>Requirements"}
    
    Choice -->|Speed priority| SchnellSteps
    Choice -->|Quality priority| DevSteps
    
    SchnellSteps --> SchnellSpeed
    SchnellSpeed --> SchnellQuality
    
    DevSteps --> DevSpeed
    DevSpeed --> DevQuality
```

**Diagram: Base Model Selection Trade-offs**

### Optimization Options

The Redux system supports the same optimization flags as other FLUX models:

```bash
# CPU offloading for limited VRAM
python -m flux redux --name flux-dev --offload

# TensorRT acceleration (requires TensorRT setup)
# Redux adapter must be converted to ONNX format separately
```

Sources: High-level Diagram 5 (Deployment Architecture)

---

## Licensing and Commercial Use

FLUX.1 Redux dev is licensed under the **FLUX.1-dev Non-Commercial License**. For commercial use:

1. Commercial licensing is required - see [Model Licenses and Restrictions](#5.1)
2. Usage tracking must be enabled - see [Usage Tracking and API Integration](#5.2)
3. Monthly licensing fees apply based on usage volume

For commercial deployment with Redux:

```bash
# Set API key for tracking
export BFL_API_KEY="your_api_key_here"

# Run with tracking enabled
python -m flux redux --name flux-dev --track_usage --loop
```

The base model selection (dev vs schnell) affects licensing:
- **flux-schnell**: Apache 2.0 license when used alone
- **flux-dev**: Non-commercial license
- **Redux adapter**: Always non-commercial license

Since Redux requires either dev or schnell as a base, and Redux itself is non-commercial, the combined system follows the non-commercial license regardless of base model choice.

Sources: [README.md:56-86](), [docs/image-variation.md:5-7]()

---

## Example Outputs

Redux generates variations that maintain the core structure and composition of the input image while introducing variations in style, lighting, details, and other aspects. The degree of variation can be controlled through:

- **Guidance scale**: Higher values stay closer to the input image
- **Text prompt strength**: Stronger prompts push toward described style
- **Number of steps**: More steps can produce more refined variations
- **Seed variation**: Different seeds produce different variations

Sources: [docs/image-variation.md:10-12]()

---

# Page: Core Components and Architecture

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

# Page: FLUX Model Architecture

# FLUX Model Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yaml](.github/workflows/ci.yaml)
- [model_cards/FLUX.1-dev.md](model_cards/FLUX.1-dev.md)
- [src/flux/__init__.py](src/flux/__init__.py)
- [src/flux/model.py](src/flux/model.py)

</details>



## Purpose and Scope

This page provides technical documentation for the Flux transformer model architecture, including the `Flux` class, `FluxParams` configuration, block-level components (`DoubleStreamBlock` and `SingleStreamBlock`), and LoRA integration via `FluxLoraWrapper`. This documentation focuses on the model structure and forward pass logic.

For information about the sampling and denoising pipeline that uses this model, see [Sampling and Denoising Pipeline](#4.2). For model loading and configuration management, see [Model Loading and Configuration](#4.3). For the text encoders and autoencoder that work alongside the Flux model, see [AutoEncoder and Text Encoders](#4.4).

**Sources:** [src/flux/model.py:1-144](), [model_cards/FLUX.1-dev.md:1-47]()

---

## Overview

The Flux transformer is a 12 billion parameter rectified flow transformer that generates images from text descriptions. It implements a flow matching architecture operating on sequences, combining image and text tokens through a two-stage attention mechanism.

The model architecture consists of:
- **Input embedding layers** for images, text, timesteps, and guidance
- **Double-stream blocks** that process image and text streams separately with cross-attention
- **Single-stream blocks** that process concatenated image-text sequences
- **Final projection layer** that outputs predicted image latents

**Key characteristics:**
- 12B parameters
- Rectified flow-based diffusion
- Dual-stream then single-stream processing
- Support for guidance distillation
- LoRA-compatible architecture

**Sources:** [src/flux/model.py:34-119](), [model_cards/FLUX.1-dev.md:3-11]()

---

## Architecture Diagram

```mermaid
graph TB
    subgraph Input["Input Processing"]
        ImgInput["img: Tensor<br/>(batch, seq_img, channels)"]
        TxtInput["txt: Tensor<br/>(batch, seq_txt, context_dim)"]
        Timestep["timesteps: Tensor"]
        YVec["y: Tensor<br/>(pooled embeddings)"]
        Guidance["guidance: Tensor<br/>(optional)"]
        ImgIDs["img_ids: Tensor<br/>(position IDs)"]
        TxtIDs["txt_ids: Tensor<br/>(position IDs)"]
    end
    
    subgraph Embedders["Embedding Layers"]
        ImgIn["img_in<br/>nn.Linear<br/>in_channels → hidden_size"]
        TxtIn["txt_in<br/>nn.Linear<br/>context_in_dim → hidden_size"]
        TimeIn["time_in<br/>MLPEmbedder<br/>256 → hidden_size"]
        VectorIn["vector_in<br/>MLPEmbedder<br/>vec_in_dim → hidden_size"]
        GuidanceIn["guidance_in<br/>MLPEmbedder<br/>256 → hidden_size"]
        PEEmbedder["pe_embedder<br/>EmbedND<br/>Positional encoding"]
    end
    
    subgraph DoubleStream["Double Stream Processing"]
        DB1["DoubleStreamBlock 0"]
        DB2["DoubleStreamBlock 1"]
        DBN["DoubleStreamBlock N-1<br/>(depth blocks total)"]
    end
    
    subgraph Concat["Concatenation"]
        CatOp["torch.cat((txt, img), dim=1)"]
    end
    
    subgraph SingleStream["Single Stream Processing"]
        SB1["SingleStreamBlock 0"]
        SB2["SingleStreamBlock 1"]
        SBN["SingleStreamBlock M-1<br/>(depth_single_blocks total)"]
    end
    
    subgraph Output["Output Processing"]
        Extract["Extract img tokens<br/>img[:, txt.shape[1]:, ...]"]
        FinalLayer["final_layer<br/>LastLayer<br/>hidden_size → out_channels"]
        OutTensor["Output: Tensor<br/>(batch, seq_img, out_channels)"]
    end
    
    ImgInput --> ImgIn
    TxtInput --> TxtIn
    Timestep --> TimeIn
    YVec --> VectorIn
    Guidance --> GuidanceIn
    ImgIDs --> PEEmbedder
    TxtIDs --> PEEmbedder
    
    ImgIn --> DB1
    TxtIn --> DB1
    TimeIn --> VectorIn
    GuidanceIn --> VectorIn
    VectorIn --> DB1
    PEEmbedder --> DB1
    
    DB1 --> DB2
    DB2 --> DBN
    DBN --> CatOp
    
    CatOp --> SB1
    SB1 --> SB2
    SB2 --> SBN
    
    SBN --> Extract
    Extract --> FinalLayer
    FinalLayer --> OutTensor
```

**Diagram: Flux Model Forward Pass Architecture**

This diagram shows the complete data flow through the Flux transformer. Inputs are processed by specialized embedding layers, then flow through double-stream blocks (which maintain separate image and text streams), concatenate into a unified sequence, pass through single-stream blocks, and finally project to output space.

**Sources:** [src/flux/model.py:84-119]()

---

## FluxParams Configuration

The `FluxParams` dataclass defines the architectural hyperparameters for the Flux model. Different model variants (schnell, dev, Fill, etc.) use different configurations.

### Configuration Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `in_channels` | `int` | Number of input channels for image latents |
| `out_channels` | `int` | Number of output channels for predicted latents |
| `vec_in_dim` | `int` | Dimension of pooled text embeddings (e.g., CLIP) |
| `context_in_dim` | `int` | Dimension of contextual text embeddings (e.g., T5) |
| `hidden_size` | `int` | Transformer hidden dimension |
| `mlp_ratio` | `float` | MLP expansion ratio in feed-forward layers |
| `num_heads` | `int` | Number of attention heads |
| `depth` | `int` | Number of DoubleStreamBlock layers |
| `depth_single_blocks` | `int` | Number of SingleStreamBlock layers |
| `axes_dim` | `list[int]` | Positional encoding dimensions per axis |
| `theta` | `int` | Base frequency for rotary position embeddings |
| `qkv_bias` | `bool` | Whether to use bias in QKV projections |
| `guidance_embed` | `bool` | Whether to embed guidance strength |

### Constraints

The model enforces two architectural constraints at initialization [src/flux/model.py:45-51]():

1. **Head divisibility**: `hidden_size` must be divisible by `num_heads`
   ```python
   if params.hidden_size % params.num_heads != 0:
       raise ValueError(...)
   ```

2. **Positional encoding consistency**: Sum of `axes_dim` must equal `hidden_size // num_heads`
   ```python
   pe_dim = params.hidden_size // params.num_heads
   if sum(params.axes_dim) != pe_dim:
       raise ValueError(...)
   ```

**Sources:** [src/flux/model.py:17-32](), [src/flux/model.py:45-51]()

---

## Input Embedding Layers

The Flux model uses five specialized embedding layers to project inputs into the transformer's hidden space:

### Image Embedding

```
img_in: nn.Linear(in_channels → hidden_size, bias=True)
```

Projects packed image latents from the autoencoder into transformer space. The `in_channels` parameter varies by model:
- Standard models: 64 channels
- Fill model: 384 channels (to accommodate concatenated mask and reference image)

### Text Embedding

```
txt_in: nn.Linear(context_in_dim → hidden_size)
```

Projects T5 text embeddings (typically 4096-dimensional) into transformer space.

### Timestep Embedding

```
time_in: MLPEmbedder(in_dim=256, hidden_dim=hidden_size)
```

Embeds the diffusion timestep using sinusoidal embeddings [src/flux/model.py:99]():
```python
vec = self.time_in(timestep_embedding(timesteps, 256))
```

The `timestep_embedding` function creates 256-dimensional sinusoidal features.

### Vector Embedding

```
vector_in: MLPEmbedder(vec_in_dim → hidden_size)
```

Projects pooled text embeddings (from CLIP) that provide global semantic information [src/flux/model.py:104]():
```python
vec = vec + self.vector_in(y)
```

### Guidance Embedding (Optional)

```
guidance_in: MLPEmbedder(in_dim=256, hidden_dim=hidden_size) | nn.Identity()
```

For guidance-distilled models (like dev), embeds the guidance strength [src/flux/model.py:100-103]():
```python
if self.params.guidance_embed:
    if guidance is None:
        raise ValueError("Didn't get guidance strength for guidance distilled model.")
    vec = vec + self.guidance_in(timestep_embedding(guidance, 256))
```

### Positional Encoding

```
pe_embedder: EmbedND(dim=pe_dim, theta=theta, axes_dim=axes_dim)
```

Generates N-dimensional rotary position embeddings for both image and text tokens [src/flux/model.py:107-108]():
```python
ids = torch.cat((txt_ids, img_ids), dim=1)
pe = self.pe_embedder(ids)
```

**Sources:** [src/flux/model.py:55-61](), [src/flux/model.py:99-108]()

---

## Block Architecture

### DoubleStreamBlock

The double-stream blocks process image and text sequences separately while allowing cross-stream attention. Each block maintains two parallel streams:

```
DoubleStreamBlock(hidden_size, num_heads, mlp_ratio, qkv_bias)
```

**Forward signature:**
```python
def forward(img: Tensor, txt: Tensor, vec: Tensor, pe: Tensor) -> tuple[Tensor, Tensor]
```

**Processing flow** [src/flux/model.py:110-111]():
```python
for block in self.double_blocks:
    img, txt = block(img=img, txt=txt, vec=vec, pe=pe)
```

The model contains `depth` double-stream blocks (typically 19 for base models). Each block:
1. Applies self-attention within each stream
2. Enables cross-attention between streams
3. Updates both image and text representations
4. Uses the conditioning vector `vec` to modulate processing
5. Applies rotary position embeddings `pe` for position awareness

**Key characteristics:**
- Maintains separate image and text streams
- Enables bidirectional information flow
- Uses conditioning vector for temporal/guidance control
- Output dimensions match input dimensions

### SingleStreamBlock

After double-stream processing, the model concatenates image and text tokens and processes them through single-stream blocks:

```
SingleStreamBlock(hidden_size, num_heads, mlp_ratio)
```

**Concatenation** [src/flux/model.py:113]():
```python
img = torch.cat((txt, img), 1)
```

**Forward signature:**
```python
def forward(img: Tensor, vec: Tensor, pe: Tensor) -> Tensor
```

**Processing flow** [src/flux/model.py:114-115]():
```python
for block in self.single_blocks:
    img = block(img, vec=vec, pe=pe)
```

The model contains `depth_single_blocks` single-stream blocks (typically 38 for base models). Each block:
1. Processes the concatenated sequence as a unified stream
2. Applies self-attention across all tokens
3. Uses conditioning vector `vec` for modulation
4. Maintains full context across image and text

**Token extraction** [src/flux/model.py:116]():
```python
img = img[:, txt.shape[1] :, ...]
```

After single-stream processing, only the image tokens are extracted (text tokens are discarded).

**Sources:** [src/flux/model.py:63-80](), [src/flux/model.py:110-116]()

---

## Block Configuration Comparison

Different model variants use different block configurations:

```mermaid
graph LR
    subgraph Base["Base Models (dev/schnell)"]
        BaseDS["19 DoubleStreamBlocks"]
        BaseSS["38 SingleStreamBlocks"]
        BaseDS --> BaseSS
    end
    
    subgraph Fill["Fill Model"]
        FillDS["19 DoubleStreamBlocks"]
        FillSS["38 SingleStreamBlocks"]
        FillExtra["384 input channels<br/>(vs 64 for base)"]
        FillDS --> FillSS
    end
    
    subgraph Control["Control Models (Full)"]
        ControlDS["19 DoubleStreamBlocks"]
        ControlSS["38 SingleStreamBlocks"]
        ControlCond["Additional structural<br/>conditioning"]
        ControlDS --> ControlSS
    end
```

**Diagram: Block Configuration Across Model Variants**

| Model Type | DoubleStreamBlocks | SingleStreamBlocks | Input Channels | Special Features |
|------------|-------------------|-------------------|----------------|------------------|
| dev / schnell | 19 | 38 | 64 | Standard architecture |
| Fill | 19 | 38 | 384 | Extended input for masks |
| Canny / Depth (full) | 19 | 38 | 64 | Structural conditioning |
| Canny / Depth (LoRA) | 19 | 38 | 64 | LoRA adapters only |

**Sources:** [src/flux/model.py:63-80]()

---

## Forward Pass Flow

The complete forward pass follows this sequence:

### 1. Input Validation

```python
if img.ndim != 3 or txt.ndim != 3:
    raise ValueError("Input img and txt tensors must have 3 dimensions.")
```

Both image and text inputs must be 3D tensors: `(batch, sequence, features)`.

### 2. Embedding Creation

**Image embedding** [src/flux/model.py:98]():
```python
img = self.img_in(img)
```

**Conditioning vector** [src/flux/model.py:99-104]():
```python
vec = self.time_in(timestep_embedding(timesteps, 256))
if self.params.guidance_embed:
    vec = vec + self.guidance_in(timestep_embedding(guidance, 256))
vec = vec + self.vector_in(y)
```

**Text embedding** [src/flux/model.py:105]():
```python
txt = self.txt_in(txt)
```

**Position embeddings** [src/flux/model.py:107-108]():
```python
ids = torch.cat((txt_ids, img_ids), dim=1)
pe = self.pe_embedder(ids)
```

### 3. Double-Stream Processing

```python
for block in self.double_blocks:
    img, txt = block(img=img, txt=txt, vec=vec, pe=pe)
```

Each block receives:
- `img`: Image token sequence
- `txt`: Text token sequence  
- `vec`: Conditioning vector (timestep + guidance + pooled text)
- `pe`: Positional encodings

Both streams are updated in parallel with cross-attention.

### 4. Concatenation and Single-Stream Processing

```python
img = torch.cat((txt, img), 1)  # Concatenate text and image sequences
for block in self.single_blocks:
    img = block(img, vec=vec, pe=pe)
img = img[:, txt.shape[1] :, ...]  # Extract only image tokens
```

### 5. Final Projection

```python
img = self.final_layer(img, vec)  # Output shape: (N, T, patch_size ** 2 * out_channels)
```

The `final_layer` (a `LastLayer` instance) projects from `hidden_size` to `out_channels` and applies adaptive layer normalization conditioned on `vec`.

**Sources:** [src/flux/model.py:84-119]()

---

## Tensor Shapes Through Forward Pass

| Stage | Image Shape | Text Shape | Vector Shape | Notes |
|-------|------------|------------|--------------|-------|
| Input | `(B, L_img, C_in)` | `(B, L_txt, C_ctx)` | - | Raw inputs |
| After embedding | `(B, L_img, H)` | `(B, L_txt, H)` | `(B, H)` | Projected to hidden_size |
| After double-stream | `(B, L_img, H)` | `(B, L_txt, H)` | `(B, H)` | Separate streams maintained |
| After concatenation | `(B, L_img + L_txt, H)` | - | `(B, H)` | Unified sequence |
| After single-stream | `(B, L_img + L_txt, H)` | - | `(B, H)` | Joint processing |
| After extraction | `(B, L_img, H)` | - | `(B, H)` | Text tokens removed |
| Output | `(B, L_img, C_out)` | - | - | Final prediction |

Where:
- `B` = batch size
- `L_img` = image sequence length
- `L_txt` = text sequence length
- `C_in` = `in_channels`
- `C_ctx` = `context_in_dim`
- `C_out` = `out_channels`
- `H` = `hidden_size`

**Sources:** [src/flux/model.py:84-119]()

---

## LoRA Integration: FluxLoraWrapper

The `FluxLoraWrapper` class extends the base `Flux` model with Low-Rank Adaptation (LoRA) support, enabling parameter-efficient fine-tuning.

### Class Definition

```python
class FluxLoraWrapper(Flux):
    def __init__(
        self,
        lora_rank: int = 128,
        lora_scale: float = 1.0,
        *args,
        **kwargs,
    ) -> None:
        super().__init__(*args, **kwargs)
        
        self.lora_rank = lora_rank
        
        replace_linear_with_lora(
            self,
            max_rank=lora_rank,
            scale=lora_scale,
        )
```

### How LoRA Works in Flux

1. **Initialization**: `FluxLoraWrapper` first initializes the full Flux model using `super().__init__(*args, **kwargs)`

2. **Layer replacement**: The `replace_linear_with_lora` function [src/flux/model.py:134-138]() replaces all `nn.Linear` layers in the model with `LinearLora` layers

3. **Low-rank decomposition**: Each linear transformation `W` is augmented with:
   ```
   output = W @ input + (B @ A) @ input * scale
   ```
   Where `A` and `B` are low-rank matrices with `rank = lora_rank`

### LoRA Scale Control

The wrapper provides dynamic scale adjustment [src/flux/model.py:140-143]():

```python
def set_lora_scale(self, scale: float) -> None:
    for module in self.modules():
        if isinstance(module, LinearLora):
            module.set_scale(scale=scale)
```

This allows runtime control of LoRA strength without reloading weights.

### Usage Pattern

LoRA models are used in two contexts:

1. **Control Models**: Canny and Depth LoRA variants provide structural conditioning with fewer parameters than full models

2. **Custom Fine-tuning**: Users can create LoRA adapters for specialized styles or domains

**Key benefits:**
- Memory efficient: Only LoRA parameters need training/storage
- Composable: Multiple LoRA adapters can be combined
- Base model compatibility: Works with both dev and schnell base models

**Sources:** [src/flux/model.py:122-144]()

---

## Model Instantiation Pattern

The Flux model is typically instantiated through utility functions rather than directly:

```mermaid
graph TB
    ConfigDict["configs dictionary<br/>(flux.util)"]
    ModelSpec["ModelSpec dataclass<br/>Contains FluxParams"]
    LoadModel["load_flow_model()<br/>or similar loader"]
    FluxInstance["Flux instance"]
    
    ConfigDict --> ModelSpec
    ModelSpec --> LoadModel
    LoadModel --> FluxInstance
```

**Diagram: Model Instantiation Flow**

The configuration and loading process is handled by the utility layer (documented in [Model Loading and Configuration](#4.3)). This separation allows:
- Centralized model configuration management
- Automatic checkpoint downloading
- Consistent initialization across different entry points

**Sources:** [src/flux/model.py:1-144]()

---

## Summary

The Flux model architecture implements a sophisticated dual-stage transformer:

**Core design principles:**
1. **Dual-stream processing**: Maintains separate image and text streams through DoubleStreamBlocks, enabling specialized processing of each modality
2. **Joint refinement**: Concatenates streams for SingleStreamBlocks, allowing full cross-modal attention
3. **Flexible conditioning**: Multiple conditioning pathways (timestep, guidance, pooled text) provide fine-grained control
4. **Parameter efficiency**: LoRA support enables lightweight fine-tuning and model composition

**Architectural highlights:**
- 19 DoubleStreamBlocks + 38 SingleStreamBlocks for 12B parameter model
- Rotary position embeddings via `EmbedND`
- Guidance distillation support for efficient sampling
- Extensible design for variant models (Fill, Control, etc.)

The architecture balances expressiveness (12B parameters, deep dual-stage processing) with flexibility (LoRA adapters, configurable conditioning, variant model support).

**Sources:** [src/flux/model.py:1-144](), [model_cards/FLUX.1-dev.md:1-47]()

---

# Page: Sampling and Denoising Pipeline

# Sampling and Denoising Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo_gr.py](demo_gr.py)
- [model_licenses/LICENSE-FLUX1-dev](model_licenses/LICENSE-FLUX1-dev)
- [src/flux/cli.py](src/flux/cli.py)
- [src/flux/sampling.py](src/flux/sampling.py)

</details>



## Purpose and Scope

This document describes the core diffusion sampling pipeline that generates images from noise in the FLUX system. It covers noise initialization, timestep scheduling, input preparation for different conditioning modes, the iterative denoising process, and latent unpacking. This is the central algorithmic component that orchestrates the generation process.

For details on the Flux transformer model that performs the denoising, see [FLUX Model Architecture](#4.1). For model loading and configuration, see [Model Loading and Configuration](#4.3). For the autoencoder that converts between pixel and latent space, see [AutoEncoder and Text Encoders](#4.4).

---

## Pipeline Overview

The sampling pipeline consists of five sequential stages that transform random noise into a final image:

```mermaid
graph LR
    Noise["get_noise()<br/>Random latent tensor"]
    Schedule["get_schedule()<br/>Timestep sequence"]
    Prepare["prepare() variants<br/>Encode inputs"]
    Denoise["denoise()<br/>Iterative refinement"]
    Unpack["unpack()<br/>Reshape latents"]
    
    Noise --> Denoise
    Schedule --> Denoise
    Prepare --> Denoise
    Denoise --> Unpack
    
    style Denoise fill:#f9f9f9
```

**Sources:** [src/flux/sampling.py:1-365](), [demo_gr.py:95-134](), [src/flux/cli.py:240-273]()

---

## Stage 1: Noise Initialization

The `get_noise()` function generates the initial random latent tensor from which the image will be denoised. This tensor has specific dimensions that account for the VAE's spatial downsampling and FLUX's patching strategy.

### Function Signature and Implementation

```mermaid
graph TB
    Input["Input Parameters<br/>num_samples, height, width<br/>device, dtype, seed"]
    Generator["torch.Generator<br/>CPU-based seeding"]
    Randn["torch.randn()<br/>Gaussian noise"]
    Dims["Dimensions<br/>[bs, 16, 2*ceil(h/16), 2*ceil(w/16)]"]
    Output["Output Tensor<br/>Random noise on device"]
    
    Input --> Generator
    Generator --> Randn
    Input --> Dims
    Dims --> Randn
    Randn --> Output
```

**Sources:** [src/flux/sampling.py:17-33]()

### Key Implementation Details

| Aspect | Implementation | Rationale |
|--------|----------------|-----------|
| **Channel Dimension** | Fixed at 16 channels | Matches VAE latent space dimensionality |
| **Spatial Dimensions** | `2 * math.ceil(height / 16)` and width | Accounts for 8× VAE downsampling + 2×2 patching |
| **Seed Handling** | `torch.Generator(device="cpu").manual_seed(seed)` | CPU generator ensures reproducibility across devices |
| **Device Transfer** | `.to(device)` after generation | Noise created on CPU, then moved to target device |

The spatial dimension calculation ensures that after unpacking and VAE decoding, the final image matches the requested dimensions. The formula `2 * math.ceil(height / 16)` creates enough latent space for the VAE's 8× downsampling (height/8), then accounts for the 2×2 patch structure used by FLUX (requiring doubling).

**Sources:** [src/flux/sampling.py:25-33](), [demo_gr.py:95-102](), [src/flux/cli.py:241-248]()

---

## Stage 2: Timestep Scheduling

The `get_schedule()` function generates a sequence of timestep values that control the denoising process. FLUX uses adaptive timestep shifting to improve image quality based on resolution.

```mermaid
graph TB
    Params["Schedule Parameters<br/>num_steps, image_seq_len<br/>shift=True/False"]
    Linear["torch.linspace(1, 0, steps+1)<br/>Uniform timesteps"]
    CheckShift{"shift<br/>enabled?"}
    CalcMu["get_lin_function()<br/>mu = f(image_seq_len)"]
    TimeShift["time_shift(mu, sigma, t)<br/>Non-linear transformation"]
    Output["Timestep List<br/>[1.0, ..., 0.0]"]
    
    Params --> Linear
    Linear --> CheckShift
    CheckShift -->|Yes| CalcMu
    CalcMu --> TimeShift
    TimeShift --> Output
    CheckShift -->|No| Output
```

**Sources:** [src/flux/sampling.py:277-305]()

### Timestep Shifting Formula

The time shift function applies a non-linear transformation to favor high timesteps for higher-resolution images:

```
time_shift(mu, sigma, t) = exp(mu) / (exp(mu) + (1/t - 1)^sigma)
```

The `mu` parameter is computed using linear interpolation based on image sequence length:

| Resolution | Sequence Length | mu Value | Effect |
|------------|----------------|----------|---------|
| 256×256 (low) | 256 | 0.5 (base_shift) | Minimal shifting |
| 1024×1024 (mid) | 2048 | ~0.8 | Moderate shifting |
| 2048×2048 (high) | 4096 | 1.15 (max_shift) | Maximum shifting |

**Sources:** [src/flux/sampling.py:277-305](), [demo_gr.py:103-107](), [src/flux/cli.py:255]()

### Model-Specific Behavior

The shifting behavior depends on the model variant:

- **FLUX.1 schnell**: `shift=False` - Uses uniform linear schedule for 4-step generation
- **FLUX.1 dev and variants**: `shift=True` - Uses adaptive schedule for 50-step generation

This is determined by checking the model name:

```python
shift=(name != "flux-schnell")
```

**Sources:** [src/flux/cli.py:255](), [demo_gr.py:106]()

---

## Stage 3: Input Preparation

The preparation stage encodes text prompts and optional conditioning inputs into the format required by the Flux transformer. There are five specialized `prepare` functions for different use cases.

### Prepare Function Taxonomy

```mermaid
graph TB
    Base["prepare()<br/>Base text-to-image"]
    Control["prepare_control()<br/>Canny/Depth conditioning"]
    Fill["prepare_fill()<br/>Inpainting/Outpainting"]
    Redux["prepare_redux()<br/>Image variation"]
    Kontext["prepare_kontext()<br/>Image editing"]
    
    Base -->|"+ structural control"| Control
    Base -->|"+ masked input"| Fill
    Base -->|"+ image encoding"| Redux
    Base -->|"+ image sequence"| Kontext
    
    style Base fill:#f9f9f9
```

**Sources:** [src/flux/sampling.py:36-274]()

---

### 3.1 Base Text-to-Image: `prepare()`

The base `prepare()` function encodes text prompts and creates positional embeddings for the latent image.

**Function:** [src/flux/sampling.py:36-67]()

**Inputs:**
- `t5`: T5-XXL text encoder (HFEmbedder)
- `clip`: CLIP text encoder (HFEmbedder)
- `img`: Latent noise tensor `[bs, 16, h, w]`
- `prompt`: Text prompt (string or list of strings)

**Processing Steps:**

1. **Image Patching**: Rearranges the latent tensor from spatial format to sequence format using 2×2 patches:
   ```python
   img = rearrange(img, "b c (h ph) (w pw) -> b (h w) (c ph pw)", ph=2, pw=2)
   ```
   Transforms `[bs, 16, h, w]` → `[bs, h*w/4, 64]`

2. **Image Position IDs**: Creates 3D position embeddings for each patch:
   ```python
   img_ids = torch.zeros(h // 2, w // 2, 3)
   img_ids[..., 1] = row_indices  # vertical position
   img_ids[..., 2] = col_indices  # horizontal position
   ```
   The first dimension (0) is reserved for base image, dimension 1 for Kontext conditioning.

3. **Text Encoding**: 
   - T5 encoder produces semantic embeddings `[bs, seq_len, 4096]`
   - CLIP encoder produces pooled embeddings `[bs, 768]`
   - Text position IDs are zeros `[bs, txt_len, 3]`

**Output Dictionary:**

| Key | Shape | Description |
|-----|-------|-------------|
| `"img"` | `[bs, h*w/4, 64]` | Packed latent patches |
| `"img_ids"` | `[bs, h*w/4, 3]` | Spatial position embeddings |
| `"txt"` | `[bs, txt_len, 4096]` | T5 text embeddings |
| `"txt_ids"` | `[bs, txt_len, 3]` | Text position embeddings (zeros) |
| `"vec"` | `[bs, 768]` | CLIP pooled embeddings |

**Sources:** [src/flux/sampling.py:36-67](), [demo_gr.py:116](), [src/flux/cli.py:254]()

---

### 3.2 Structural Conditioning: `prepare_control()`

Adds Canny edge or depth map conditioning through channel concatenation.

**Function:** [src/flux/sampling.py:70-104]()

**Additional Inputs:**
- `ae`: AutoEncoder for encoding conditioning image
- `encoder`: CannyImageEncoder or DepthImageEncoder
- `img_cond_path`: Path to conditioning image (edge map or depth map)

**Processing Flow:**

```mermaid
graph LR
    Load["Load Image<br/>PIL.Image.open()"]
    Resize["Resize to target<br/>width×8, height×8"]
    Process["Preprocess<br/>normalize to [-1, 1]"]
    Encode1["encoder()<br/>Extract features"]
    Encode2["ae.encode()<br/>To latent space"]
    Pack["rearrange()<br/>Pack into patches"]
    Concat["Channel Concat<br/>with base img"]
    
    Load --> Resize
    Resize --> Process
    Process --> Encode1
    Encode1 --> Encode2
    Encode2 --> Pack
    Pack --> Concat
```

The conditioning image is:
1. Loaded and resized to match the target resolution (8× the latent dimensions)
2. Normalized to [-1, 1] range
3. Processed through the specialized encoder (Canny or Depth)
4. Encoded to latent space via the autoencoder
5. Packed into the same patch format as the base image
6. Stored in the output dictionary as `"img_cond"` with shape `[bs, h*w/4, 64]`

During denoising, this conditioning is concatenated channel-wise with the noisy image:
```python
img_input = torch.cat((img, img_cond), dim=-1)  # [bs, seq_len, 128]
```

**Sources:** [src/flux/sampling.py:70-104]()

---

### 3.3 Inpainting/Outpainting: `prepare_fill()`

Prepares masked image and mask for inpainting or outpainting tasks. This is used by FLUX.1 Fill which has 384 input channels (instead of 64) to accommodate the masked image and mask.

**Function:** [src/flux/sampling.py:107-157]()

**Additional Inputs:**
- `ae`: AutoEncoder for encoding the masked image
- `img_cond_path`: Path to the image to be inpainted/outpainted
- `mask_path`: Path to the mask (white = regenerate, black = keep)

**Processing Steps:**

1. **Masked Image Encoding**:
   - Load conditioning image and mask
   - Apply mask: `img_cond = img_cond * (1 - mask)` (zeros out regions to regenerate)
   - Encode to latent space via autoencoder
   - Pack into patches: `[bs, h*w/4, 64]`

2. **Mask Encoding**:
   - Downsample mask by 8× to match latent resolution
   - Reshape to 64-channel format (8×8 pixels per patch becomes 64 mask values)
   - Pack into patches: `[bs, h*w/4, 64]`

3. **Concatenation**:
   ```python
   img_cond = torch.cat((img_cond, mask), dim=-1)  # [bs, seq_len, 128]
   ```

The result is a 128-channel conditioning tensor (64 for masked image + 64 for mask) that is concatenated with the 256-channel noise during denoising, creating a 384-channel input to the FLUX.1 Fill transformer.

**Sources:** [src/flux/sampling.py:107-157]()

---

### 3.4 Image Variation: `prepare_redux()`

Prepares image-guided generation using the Redux adapter, which encodes a reference image into text token space.

**Function:** [src/flux/sampling.py:160-207]()

**Additional Inputs:**
- `encoder`: ReduxImageEncoder that processes reference images
- `img_cond_path`: Path to reference image for variation

**Redux Conditioning Strategy:**

Unlike Control and Fill which use channel concatenation, Redux uses **text sequence concatenation**:

```mermaid
graph LR
    RefImg["Reference Image"]
    Redux["ReduxImageEncoder<br/>Extract features"]
    ImgTokens["Image Tokens<br/>[bs, 256, 4096]"]
    T5["T5 Encoder<br/>Text tokens"]
    TxtTokens["Text Tokens<br/>[bs, txt_len, 4096]"]
    Concat["torch.cat()<br/>Concatenate sequences"]
    Combined["Combined Tokens<br/>[bs, txt_len+256, 4096]"]
    
    RefImg --> Redux
    Redux --> ImgTokens
    T5 --> TxtTokens
    ImgTokens --> Concat
    TxtTokens --> Concat
    Concat --> Combined
```

The Redux encoder produces 256 tokens with 4096 dimensions each, which are appended to the T5 text embeddings:

```python
txt = t5(prompt)
txt = torch.cat((txt, img_cond.to(txt)), dim=-2)
```

This allows the reference image to influence generation through the text conditioning pathway, making Redux a lightweight adapter that works with any base model (dev or schnell).

**Sources:** [src/flux/sampling.py:160-207]()

---

### 3.5 Image Editing: `prepare_kontext()`

Prepares context-aware image editing using FLUX.1 Kontext, which uses **sequence concatenation** to append the conditioning image as additional tokens.

**Function:** [src/flux/sampling.py:210-274]()

**Additional Inputs:**
- `ae`: AutoEncoder for encoding the conditioning image
- `img_cond_path`: Path to the image to edit
- `seed`: Random seed for noise generation
- `device`: Target device
- `target_width`, `target_height`: Optional output dimensions (defaults to input size)
- `bs`: Batch size

**Kontext-Specific Processing:**

1. **Resolution Selection**: Kontext is trained on specific resolutions. The function automatically selects the closest preferred resolution based on aspect ratio:
   ```python
   _, width, height = min((abs(aspect_ratio - w / h), w, h) 
                          for w, h in PREFERED_KONTEXT_RESOLUTIONS)
   ```

2. **Image Encoding**: The conditioning image is encoded to latent space and packed into patches with shape `[bs, h*w/4, 64]`

3. **Position ID Assignment**: Unlike base images which use dimension 0, Kontext conditioning uses **dimension 0 = 1**:
   ```python
   img_cond_ids[..., 0] = 1  # First dimension set to 1
   img_cond_ids[..., 1] = row_indices
   img_cond_ids[..., 2] = col_indices
   ```

4. **Sequence Concatenation**: During denoising, the conditioning image is concatenated sequence-wise:
   ```python
   img_input = torch.cat((img_input, img_cond_seq), dim=1)  # Concat along sequence
   img_input_ids = torch.cat((img_input_ids, img_cond_seq_ids), dim=1)
   ```

**Output Dictionary Extensions:**

| Key | Shape | Description |
|-----|-------|-------------|
| `"img_cond_seq"` | `[bs, cond_seq_len, 64]` | Encoded conditioning image patches |
| `"img_cond_seq_ids"` | `[bs, cond_seq_len, 3]` | Position IDs with first dim = 1 |
| `"img_cond_orig"` | `[1, 3, h, w]` | Original conditioning image in pixel space |

The function also returns the target dimensions: `return return_dict, target_height, target_width`

**Sources:** [src/flux/sampling.py:210-274]()

---

## Stage 4: The Denoising Loop

The `denoise()` function implements the core iterative refinement process that transforms noise into a coherent image by repeatedly predicting and removing noise according to the timestep schedule.

### Denoising Algorithm

```mermaid
graph TB
    Init["Initial State<br/>img = noise<br/>timesteps = [1.0, ..., 0.0]"]
    Loop["For each (t_curr, t_prev)"]
    PrepInput["Prepare Model Input<br/>Concatenate conditioning if present"]
    Forward["model.forward()<br/>Predict velocity"]
    Slice["Slice Prediction<br/>Remove conditioning tokens"]
    Update["Euler Step<br/>img += (t_prev - t_curr) * pred"]
    Check{"More<br/>timesteps?"}
    Output["Final Latent<br/>img at t=0"]
    
    Init --> Loop
    Loop --> PrepInput
    PrepInput --> Forward
    Forward --> Slice
    Slice --> Update
    Update --> Check
    Check -->|Yes| Loop
    Check -->|No| Output
    
    style Forward fill:#f9f9f9
```

**Sources:** [src/flux/sampling.py:308-353]()

### Function Signature

```python
def denoise(
    model: Flux,
    img: Tensor,           # [bs, seq_len, 64] - latent patches
    img_ids: Tensor,       # [bs, seq_len, 3] - position IDs
    txt: Tensor,           # [bs, txt_len, 4096] - text embeddings
    txt_ids: Tensor,       # [bs, txt_len, 3] - text position IDs
    vec: Tensor,           # [bs, 768] - CLIP pooled embeddings
    timesteps: list[float],  # [1.0, ..., 0.0] - timestep schedule
    guidance: float = 4.0,   # CFG guidance scale
    img_cond: Tensor | None = None,         # Channel conditioning (Control, Fill)
    img_cond_seq: Tensor | None = None,     # Sequence conditioning (Kontext)
    img_cond_seq_ids: Tensor | None = None, # Sequence position IDs
)
```

**Sources:** [src/flux/sampling.py:308-324]()

### Conditional Input Handling

The function supports three types of conditioning, which can be combined:

| Conditioning Type | Models | Implementation | Effect |
|-------------------|--------|----------------|--------|
| **None** | FLUX.1 dev, schnell | Pass `img` directly | Base text-to-image |
| **Channel** | Control (Canny/Depth), Fill | `torch.cat((img, img_cond), dim=-1)` | Concatenate along feature dimension |
| **Sequence** | Kontext | `torch.cat((img_input, img_cond_seq), dim=1)` | Concatenate along sequence dimension |

```python
img_input = img
img_input_ids = img_ids
if img_cond is not None:
    img_input = torch.cat((img, img_cond), dim=-1)  # [bs, seq_len, 128]
if img_cond_seq is not None:
    img_input = torch.cat((img_input, img_cond_seq), dim=1)  # [bs, seq_len1+seq_len2, 64]
    img_input_ids = torch.cat((img_input_ids, img_cond_seq_ids), dim=1)
```

**Sources:** [src/flux/sampling.py:329-338]()

### Euler Integration Step

The denoising process uses Euler integration with the rectified flow formulation:

1. **Model Prediction**: At each timestep `t_curr`, the model predicts the velocity (direction to move in latent space):
   ```python
   pred = model(img=img_input, img_ids=img_input_ids, txt=txt, 
                txt_ids=txt_ids, y=vec, timesteps=t_vec, guidance=guidance_vec)
   ```

2. **Slice Conditioning**: If sequence conditioning was used, the prediction includes tokens for the conditioning image. These are removed:
   ```python
   if img_input_ids is not None:
       pred = pred[:, :img.shape[1]]  # Keep only the base image tokens
   ```

3. **Euler Step**: Update the image by moving in the predicted direction:
   ```python
   img = img + (t_prev - t_curr) * pred
   ```
   
   The step size `(t_prev - t_curr)` is negative since we're moving from t=1 to t=0, causing the image to denoise.

**Sources:** [src/flux/sampling.py:339-351]()

### Guidance Mechanism

The guidance parameter controls how strongly the model follows the text prompt:

- **FLUX.1 schnell**: Guidance is distilled into the model, so `guidance` parameter is ignored
- **FLUX.1 dev and variants**: Higher guidance values (typically 2.5-7.0) increase prompt adherence

The guidance value is broadcast to all samples:
```python
guidance_vec = torch.full((img.shape[0],), guidance, device=img.device, dtype=img.dtype)
```

**Sources:** [src/flux/sampling.py:326](), [demo_gr.py:125](), [src/flux/cli.py:264]()

---

## Stage 5: Unpacking Latents

The `unpack()` function reverses the patching operation performed during `prepare()`, transforming the sequence of patches back into a spatial latent tensor suitable for VAE decoding.

### Unpacking Formula

```mermaid
graph LR
    Input["Packed Latents<br/>[bs, h*w/4, 64]"]
    Rearrange["rearrange()<br/>ph=2, pw=2"]
    Output["Spatial Latents<br/>[bs, 16, h, w]"]
    
    Input --> Rearrange
    Rearrange --> Output
```

**Function:** [src/flux/sampling.py:356-364]()

The function uses `einops.rearrange` with the formula:
```python
x = rearrange(x, "b (h w) (c ph pw) -> b c (h ph) (w pw)",
              h=math.ceil(height / 16), w=math.ceil(width / 16),
              ph=2, pw=2)
```

**Dimension Calculation:**

| Parameter | Input | Calculation | Output |
|-----------|-------|-------------|--------|
| Batch | `b` | unchanged | `b` |
| Sequence | `h*w/4` (num patches) | expand to `h` and `w` | spatial grid |
| Features | `64` (16 channels × 2×2 patch) | split into `c=16`, `ph=2`, `pw=2` | separate channels and patch positions |
| Height | - | `h * ph = h * 2` | `math.ceil(height / 16) * 2` |
| Width | - | `w * pw = w * 2` | `math.ceil(width / 16) * 2` |

The output shape `[bs, 16, h, w]` where h and w are the latent dimensions (1/8 of the final pixel dimensions due to VAE downsampling).

**Sources:** [src/flux/sampling.py:356-364](), [demo_gr.py:134](), [src/flux/cli.py:273]()

---

## Complete Pipeline Example

Here is how the five stages are orchestrated in a typical text-to-image generation workflow:

```mermaid
sequenceDiagram
    participant User
    participant CLI as CLI/UI
    participant Noise as get_noise()
    participant Sched as get_schedule()
    participant Prep as prepare()
    participant Model as Flux
    participant Den as denoise()
    participant Unp as unpack()
    participant AE as AutoEncoder
    
    User->>CLI: prompt, width, height, steps
    CLI->>Noise: generate initial latent
    Noise-->>CLI: x [bs, 16, h, w]
    CLI->>Sched: compute timesteps
    Sched-->>CLI: timesteps [1.0, ..., 0.0]
    CLI->>Prep: encode text + pack latent
    Prep-->>CLI: {img, img_ids, txt, txt_ids, vec}
    
    loop for each (t_curr, t_prev) in timesteps
        CLI->>Den: img, timestep, guidance
        Den->>Model: forward(img, txt, vec, t)
        Model-->>Den: velocity prediction
        Den->>Den: img += (t_prev - t_curr) * pred
    end
    
    Den-->>CLI: denoised latent [bs, seq_len, 64]
    CLI->>Unp: reshape to spatial
    Unp-->>CLI: x [bs, 16, h, w]
    CLI->>AE: decode(x)
    AE-->>User: final image [bs, 3, H, W]
```

**Sources:** [demo_gr.py:95-150](), [src/flux/cli.py:240-286]()

### Code Example from CLI

The CLI implementation in [src/flux/cli.py:240-286]() shows the complete pipeline:

```python
# Stage 1: Initialize noise
x = get_noise(1, opts.height, opts.width, device=torch_device, 
              dtype=torch.bfloat16, seed=opts.seed)

# Stage 2: Get timestep schedule
timesteps = get_schedule(opts.num_steps, inp["img"].shape[1], 
                         shift=(name != "flux-schnell"))

# Stage 3: Prepare inputs
inp = prepare(t5, clip, x, prompt=opts.prompt)

# Stage 4: Denoise
x = denoise(model, **inp, timesteps=timesteps, guidance=opts.guidance)

# Stage 5: Unpack
x = unpack(x.float(), opts.height, opts.width)

# Decode to pixels
x = ae.decode(x)
```

---

## Memory Management and Offloading

For systems with limited VRAM, the pipeline supports CPU offloading to swap models between CPU and GPU memory at each stage:

```mermaid
graph TB
    Stage1["Stage 1: Noise Init<br/>AE on CPU<br/>T5/CLIP → GPU"]
    Stage2["Stage 3: Prepare<br/>T5/CLIP encode text<br/>T5/CLIP → CPU"]
    Stage3["Stage 4: Denoise<br/>Model → GPU<br/>Iterate denoising"]
    Stage4["Stage 5: Decode<br/>Model → CPU<br/>AE.decoder → GPU"]
    
    Stage1 --> Stage2
    Stage2 --> Stage3
    Stage3 --> Stage4
    
    style Stage1 fill:#f9f9f9
    style Stage2 fill:#f9f9f9
    style Stage3 fill:#f9f9f9
    style Stage4 fill:#f9f9f9
```

**Offloading Pattern in CLI:** [src/flux/cli.py:250-270]()

```python
if offload:
    # Before prepare: Move text encoders to GPU
    t5, clip = t5.to(torch_device), clip.to(torch_device)
inp = prepare(t5, clip, x, prompt=opts.prompt)

if offload:
    # After prepare: Move text encoders to CPU, model to GPU
    t5, clip = t5.cpu(), clip.cpu()
    torch.cuda.empty_cache()
    model = model.to(torch_device)

x = denoise(model, **inp, timesteps=timesteps, guidance=opts.guidance)

if offload:
    # After denoise: Move model to CPU, decoder to GPU
    model.cpu()
    torch.cuda.empty_cache()
    ae.decoder.to(x.device)
```

The `--offload` flag enables this pattern, allowing generation on GPUs with as little as 16GB VRAM by ensuring only one major component is on GPU at a time.

**Sources:** [src/flux/cli.py:116](), [src/flux/cli.py:250-270](), [demo_gr.py:87-140]()

---

## Prepare Function Comparison Table

| Function | Models | Channel Concat | Sequence Concat | Text Concat | Special Processing |
|----------|--------|----------------|-----------------|-------------|-------------------|
| `prepare()` | dev, schnell, Krea | No | No | No | Base implementation |
| `prepare_control()` | Canny, Depth | Yes (64→128) | No | No | Image encoder + AE |
| `prepare_fill()` | Fill | Yes (64→128) | No | No | Masked image + mask encoding |
| `prepare_redux()` | Redux | No | No | Yes (append 256 tokens) | ReduxImageEncoder to text space |
| `prepare_kontext()` | Kontext | No | Yes (append image sequence) | No | Position ID dimension = 1 |

**Sources:** [src/flux/sampling.py:36-274]()

---

## Key Design Principles

1. **Modular Conditioning**: Different conditioning strategies (channel, sequence, text) can be composed without modifying the core `denoise()` loop

2. **Reproducible Generation**: CPU-based random number generation ensures identical outputs for the same seed across devices

3. **Adaptive Scheduling**: Timestep shifting based on resolution improves quality for high-resolution images

4. **Memory Efficiency**: Offloading support allows generation on limited-VRAM systems by swapping models between CPU/GPU

5. **Patch-Based Processing**: 2×2 patching reduces sequence length by 4×, enabling efficient processing of high-resolution images

**Sources:** [src/flux/sampling.py:1-365](), [demo_gr.py:1-263](), [src/flux/cli.py:1-303]()

---

# Page: Model Loading and Configuration

# Model Loading and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/flux/cli.py](src/flux/cli.py)
- [src/flux/util.py](src/flux/util.py)

</details>



## Purpose and Scope

This document describes the technical infrastructure for loading and configuring FLUX models. It covers the `ModelSpec` system, the `configs` dictionary that defines all model variants, checkpoint downloading and caching, model instantiation functions, and environment variable overrides. This page focuses on the mechanical aspects of getting model weights into memory.

For details on the model architecture itself, see [FLUX Model Architecture](#4.1). For information on TensorRT optimization, see [TensorRT Optimization](#4.5). For licensing and usage tracking, see [Commercial Usage and Licensing](#5).

**Sources:** [src/flux/util.py:1-775]()

---

## Model Specification System

### ModelSpec Dataclass

The `ModelSpec` dataclass [src/flux/util.py:287-296]() is the central data structure that defines a model variant's configuration. Each model specification contains:

| Field | Type | Purpose |
|-------|------|---------|
| `params` | `FluxParams` | Architecture parameters for the Flux transformer (layer counts, dimensions, etc.) |
| `ae_params` | `AutoEncoderParams` | Configuration for the autoencoder (channels, resolution, scaling factors) |
| `repo_id` | `str` | HuggingFace repository ID for the model weights |
| `repo_flow` | `str` | Filename of the transformer weights within the repository |
| `repo_ae` | `str` | Filename of the autoencoder weights within the repository |
| `lora_repo_id` | `str \| None` | Optional: HuggingFace repository for LoRA adapter weights |
| `lora_filename` | `str \| None` | Optional: Filename of LoRA weights |

**Sources:** [src/flux/util.py:287-296]()

### The configs Dictionary

The `configs` dictionary [src/flux/util.py:298-613]() defines all available model variants. Each key is a model name string used throughout the codebase, and each value is a `ModelSpec` instance.

#### Key Model Configuration Differences

```mermaid
graph TB
    subgraph "Base Models"
        DevConfig["flux-dev<br/>FluxParams:<br/>in_channels=64<br/>guidance_embed=True"]
        SchnellConfig["flux-schnell<br/>FluxParams:<br/>in_channels=64<br/>guidance_embed=False"]
        KreaConfig["flux-dev-krea<br/>FluxParams:<br/>in_channels=64<br/>guidance_embed=True"]
    end
    
    subgraph "Control Models - Full"
        CannyConfig["flux-dev-canny<br/>FluxParams:<br/>in_channels=128<br/>guidance_embed=True"]
        DepthConfig["flux-dev-depth<br/>FluxParams:<br/>in_channels=128<br/>guidance_embed=True"]
    end
    
    subgraph "Control Models - LoRA"
        CannyLoRAConfig["flux-dev-canny-lora<br/>FluxParams:<br/>in_channels=128<br/>lora_repo_id set<br/>base: flux-dev"]
        DepthLoRAConfig["flux-dev-depth-lora<br/>FluxParams:<br/>in_channels=128<br/>lora_repo_id set<br/>base: flux-dev"]
    end
    
    subgraph "Specialized Models"
        FillConfig["flux-dev-fill<br/>FluxParams:<br/>in_channels=384<br/>guidance_embed=True"]
        KontextConfig["flux-dev-kontext<br/>FluxParams:<br/>in_channels=64<br/>guidance_embed=True"]
        ReduxConfig["flux-dev-redux<br/>FluxParams:<br/>in_channels=64<br/>guidance_embed=True"]
    end
    
    DevConfig -->|"Shared ae.safetensors"| SchnellConfig
    DevConfig -->|"Shared ae.safetensors"| CannyConfig
    
    CannyLoRAConfig -.->|"requires base model"| DevConfig
    DepthLoRAConfig -.->|"requires base model"| DevConfig
```

**Caption:** Model configurations differ primarily in `in_channels` (64 for base, 128 for control, 384 for Fill) and whether LoRA adapters are used. All models share the same autoencoder architecture but may use different checkpoint files.

**Sources:** [src/flux/util.py:298-613]()

#### Configuration Table: Base Models

| Model Name | `in_channels` | `guidance_embed` | Repository | Weights File |
|------------|---------------|------------------|------------|--------------|
| `flux-dev` | 64 | `True` | `black-forest-labs/FLUX.1-dev` | `flux1-dev.safetensors` |
| `flux-schnell` | 64 | `False` | `black-forest-labs/FLUX.1-schnell` | `flux1-schnell.safetensors` |
| `flux-dev-krea` | 64 | `True` | `black-forest-labs/FLUX.1-Krea-dev` | `flux1-krea-dev.safetensors` |

**Sources:** [src/flux/util.py:299-391]()

#### Configuration Table: Control and Specialized Models

| Model Name | `in_channels` | LoRA | Repository | Notes |
|------------|---------------|------|------------|-------|
| `flux-dev-canny` | 128 | No | `black-forest-labs/FLUX.1-Canny-dev` | Full model for edge conditioning |
| `flux-dev-canny-lora` | 128 | Yes | Base: `FLUX.1-dev`<br/>LoRA: `FLUX.1-Canny-dev-lora` | Adapter requiring base model |
| `flux-dev-depth` | 128 | No | `black-forest-labs/FLUX.1-Depth-dev` | Full model for depth conditioning |
| `flux-dev-depth-lora` | 128 | Yes | Base: `FLUX.1-dev`<br/>LoRA: `FLUX.1-Depth-dev-lora` | Adapter requiring base model |
| `flux-dev-fill` | 384 | No | `black-forest-labs/FLUX.1-Fill-dev` | Inpainting with 6× input channels |
| `flux-dev-kontext` | 64 | No | `black-forest-labs/FLUX.1-Kontext-dev` | Context-aware editing |
| `flux-dev-redux` | 64 | No | `black-forest-labs/FLUX.1-Redux-dev` | Image variation adapter |

**Sources:** [src/flux/util.py:392-612]()

---

## Checkpoint Management

### Checkpoint Path Resolution

The `get_checkpoint_path` function [src/flux/util.py:64-105]() implements a three-tier fallback strategy for locating model files:

```mermaid
flowchart TD
    Start["get_checkpoint_path(repo_id, filename, env_var)"]
    
    CheckEnv{{"Check environment<br/>variable {env_var}"}}
    EnvExists{{"File exists<br/>at env_var path?"}}
    UseEnv["Return environment<br/>variable path"]
    
    CheckLocal{{"Check local cache:<br/>checkpoints/{safe_repo_name}/{filename}"}}
    LocalExists{{"File exists<br/>locally?"}}
    UseLocal["Return local path"]
    
    Download["Download from HuggingFace:<br/>hf_hub_download(repo_id, filename)"]
    CheckAuth{{"Authentication<br/>required?"}}
    HasAuth{{"HF_TOKEN set or<br/>~/.cache/huggingface/token<br/>exists?"}}
    PromptAuth["prompt_for_hf_auth():<br/>Interactive token entry"]
    AuthSuccess{{"Authentication<br/>successful?"}}
    RetryDownload["Retry download"]
    AuthFail["Raise RuntimeError:<br/>Authentication required"]
    
    SaveLocal["Save to checkpoints/<br/>{safe_repo_name}/{filename}"]
    Return["Return local path"]
    
    Start --> CheckEnv
    CheckEnv -->|"set"| EnvExists
    CheckEnv -->|"not set"| CheckLocal
    EnvExists -->|"yes"| UseEnv
    EnvExists -->|"no"| CheckLocal
    
    CheckLocal --> LocalExists
    LocalExists -->|"yes"| UseLocal
    LocalExists -->|"no"| Download
    
    Download --> CheckAuth
    CheckAuth -->|"gated repo"| HasAuth
    CheckAuth -->|"no auth needed"| SaveLocal
    
    HasAuth -->|"yes"| SaveLocal
    HasAuth -->|"no"| PromptAuth
    
    PromptAuth --> AuthSuccess
    AuthSuccess -->|"yes"| RetryDownload
    AuthSuccess -->|"no"| AuthFail
    RetryDownload --> SaveLocal
    
    SaveLocal --> Return
```

**Caption:** Checkpoint path resolution follows a priority order: environment variable override, local cache, HuggingFace download with authentication handling.

**Sources:** [src/flux/util.py:64-105](), [src/flux/util.py:27-62]()

### Environment Variable Overrides

The system supports the following environment variables for manual checkpoint path specification:

| Environment Variable | Purpose | Used By |
|---------------------|---------|---------|
| `FLUX_MODEL` | Override path for Flux transformer weights | `load_flow_model` |
| `FLUX_AE` | Override path for autoencoder weights | `load_ae` |
| `FLUX_LORA` | Override path for LoRA adapter weights | `load_flow_model` (LoRA variants) |
| `FLUX_REDUX` | Override path for Redux adapter weights | Redux loading |
| `HF_TOKEN` | HuggingFace authentication token | All downloads |

**Sources:** [src/flux/util.py:64-76]()

### Local Cache Directory Structure

Models are cached in the `checkpoints/` directory with the following structure:

```
checkpoints/
├── black-forest-labs_FLUX.1-dev/
│   ├── flux1-dev.safetensors
│   └── ae.safetensors
├── black-forest-labs_FLUX.1-schnell/
│   ├── flux1-schnell.safetensors
│   └── ae.safetensors
├── black-forest-labs_FLUX.1-Canny-dev-lora/
│   └── flux1-canny-dev-lora.safetensors
└── trt_engines/
    └── [TensorRT engine files]
```

The directory name is created by replacing "/" with "_" in the repository ID [src/flux/util.py:78-80]().

**Sources:** [src/flux/util.py:19-24](), [src/flux/util.py:77-82]()

### HuggingFace Authentication

Authentication is handled automatically for gated repositories:

1. **Automatic**: Check for `HF_TOKEN` environment variable [src/flux/util.py:28-36]()
2. **Cached**: Check for existing token at `~/.cache/huggingface/token` [src/flux/util.py:38-42]()
3. **Interactive**: Prompt user for token if download fails due to gating [src/flux/util.py:45-61](), [src/flux/util.py:90-101]()

**Sources:** [src/flux/util.py:27-62](), [src/flux/util.py:84-103]()

---

## Model Loading Functions

### Transformer Model Loading

The `load_flow_model` function [src/flux/util.py:657-686]() loads the main Flux transformer:

```mermaid
flowchart TD
    Start["load_flow_model(name, device, verbose)"]
    
    GetConfig["config = configs[name]"]
    GetPath["ckpt_path = get_checkpoint_path(<br/>config.repo_id,<br/>config.repo_flow,<br/>'FLUX_MODEL')"]
    
    CheckLoRA{{"config.lora_repo_id<br/>is not None?"}}
    
    MetaDevice["with torch.device('meta'):<br/>Allocate model on meta device<br/>(no memory allocation)"]
    
    CreateLoRA["model = FluxLoraWrapper(<br/>params=config.params)<br/>.to(torch.bfloat16)"]
    CreateFlux["model = Flux(<br/>config.params)<br/>.to(torch.bfloat16)"]
    
    LoadSD["sd = load_sft(ckpt_path, device)"]
    ExpandSD["sd = optionally_expand_state_dict(<br/>model, sd)"]
    LoadState["model.load_state_dict(<br/>sd, strict=False, assign=True)"]
    
    CheckLoRAWeights{{"LoRA weights<br/>to load?"}}
    GetLoRAPath["lora_path = get_checkpoint_path(<br/>config.lora_repo_id,<br/>config.lora_filename,<br/>'FLUX_LORA')"]
    LoadLoRASD["lora_sd = load_sft(lora_path, device)"]
    LoadLoRAState["model.load_state_dict(<br/>lora_sd, strict=False, assign=True)"]
    
    Return["Return model"]
    
    Start --> GetConfig
    GetConfig --> GetPath
    GetPath --> MetaDevice
    MetaDevice --> CheckLoRA
    
    CheckLoRA -->|"yes"| CreateLoRA
    CheckLoRA -->|"no"| CreateFlux
    
    CreateLoRA --> LoadSD
    CreateFlux --> LoadSD
    
    LoadSD --> ExpandSD
    ExpandSD --> LoadState
    LoadState --> CheckLoRAWeights
    
    CheckLoRAWeights -->|"yes"| GetLoRAPath
    CheckLoRAWeights -->|"no"| Return
    
    GetLoRAPath --> LoadLoRASD
    LoadLoRASD --> LoadLoRAState
    LoadLoRAState --> Return
```

**Caption:** Transformer loading creates the model on meta device (avoiding memory allocation), loads base weights, optionally expands state dict for models with different input channels, and loads LoRA weights if configured.

**Sources:** [src/flux/util.py:657-686]()

#### Model Instantiation on Meta Device

Models are created using `torch.device("meta")` [src/flux/util.py:664]() to avoid allocating memory during initialization. The `load_state_dict` call with `assign=True` [src/flux/util.py:674]() then directly assigns the loaded tensors to model parameters, moving them to the target device.

This pattern is critical for loading large models (12B parameters) efficiently.

**Sources:** [src/flux/util.py:664-674]()

### State Dict Expansion

The `optionally_expand_state_dict` function [src/flux/util.py:714-730]() handles models with different input channel counts:

```python
# Example: flux-dev (64 channels) vs flux-dev-canny (128 channels)
# 
# When loading flux-dev-canny:
# - Model expects in_channels=128
# - But we're loading weights that were originally in_channels=64
# - Expansion adds zeros for the additional 64 channels
```

The function compares each parameter's shape in the state dict against the model's expected shape [src/flux/util.py:718-728](). If they differ, it creates a zero-initialized tensor of the correct shape and copies the loaded weights into the appropriate slice.

This enables control models (Canny, Depth, Fill) to initialize from base model weights while adding capacity for conditioning inputs.

**Sources:** [src/flux/util.py:714-730]()

### Autoencoder Loading

The `load_ae` function [src/flux/util.py:698-711]() loads the autoencoder:

```mermaid
flowchart LR
    Start["load_ae(name, device)"]
    GetConfig["config = configs[name]"]
    GetPath["ckpt_path = get_checkpoint_path(<br/>config.repo_id,<br/>config.repo_ae,<br/>'FLUX_AE')"]
    MetaDevice["with torch.device('meta'):<br/>ae = AutoEncoder(config.ae_params)"]
    LoadSD["sd = load_sft(ckpt_path, device)"]
    LoadState["ae.load_state_dict(sd, assign=True)"]
    Return["Return ae"]
    
    Start --> GetConfig --> GetPath --> MetaDevice --> LoadSD --> LoadState --> Return
```

**Caption:** Autoencoder loading follows the same meta device pattern as transformer loading.

**Note:** All FLUX model variants currently use the same autoencoder architecture (defined in `AutoEncoderParams`) with identical hyperparameters [src/flux/util.py:318-328](), but may use different checkpoint files.

**Sources:** [src/flux/util.py:698-711]()

### Text Encoder Loading

Text encoders are loaded via the `HFEmbedder` class [src/flux/modules/conditioner.py](). The utility functions provide convenient wrappers:

| Function | Model | Max Length | Device | Return Type |
|----------|-------|------------|--------|-------------|
| `load_t5` | `google/t5-v1_1-xxl` | 256 or 512 | Configurable | `HFEmbedder` |
| `load_clip` | `openai/clip-vit-large-patch14` | 77 | Configurable | `HFEmbedder` |

```python
# src/flux/util.py:689-695
def load_t5(device: str | torch.device = "cuda", max_length: int = 512) -> HFEmbedder:
    return HFEmbedder("google/t5-v1_1-xxl", max_length=max_length, torch_dtype=torch.bfloat16).to(device)

def load_clip(device: str | torch.device = "cuda") -> HFEmbedder:
    return HFEmbedder("openai/clip-vit-large-patch14", max_length=77, torch_dtype=torch.bfloat16).to(device)
```

The `max_length` parameter for T5 varies by model:
- `flux-schnell`: 256 tokens [src/flux/cli.py:183]()
- All other models: 512 tokens [src/flux/cli.py:183]()

**Sources:** [src/flux/util.py:689-695](), [src/flux/cli.py:183]()

---

## TensorRT Model Loading

### ONNX Model Downloads

TensorRT inference requires ONNX-exported models. The `download_onnx_models_for_trt` function [src/flux/util.py:108-198]() manages these downloads:

```mermaid
flowchart TD
    Start["download_onnx_models_for_trt(<br/>model_name, trt_transformer_precision)"]
    
    CheckSupport{{"model_name in<br/>onnx_repo_map?"}}
    ReturnNone["Return None:<br/>No ONNX available"]
    
    GetRepo["repo_id = onnx_repo_map[model_name]<br/>e.g., 'black-forest-labs/FLUX.1-dev-onnx'"]
    
    BuildFileMap["Build onnx_file_map:<br/>- clip: clip.opt/model.onnx<br/>- transformer: transformer.opt/{precision}/model.onnx<br/>- t5: t5.opt/model.onnx<br/>- vae: vae.opt/model.onnx"]
    
    CheckCache{{"All ONNX files<br/>exist in cache?"}}
    ReturnPaths["Return custom_onnx_paths:<br/>'clip:path1,transformer:path2,...'"]
    
    Download["For each ONNX file:<br/>hf_hub_download(repo_id, filename)"]
    CheckAuth{{"Download failed<br/>with gated error?"}}
    ShowInstructions["Print license acceptance instructions:<br/>Visit https://huggingface.co/{repo_id}<br/>Accept license terms"]
    RaiseError["Raise RuntimeError:<br/>License acceptance required"]
    
    BuildPaths["Build custom_onnx_paths string"]
    ReturnPathsAfterDL["Return custom_onnx_paths"]
    
    Start --> CheckSupport
    CheckSupport -->|"no"| ReturnNone
    CheckSupport -->|"yes"| GetRepo
    
    GetRepo --> BuildFileMap
    BuildFileMap --> CheckCache
    
    CheckCache -->|"yes"| ReturnPaths
    CheckCache -->|"no"| Download
    
    Download --> CheckAuth
    CheckAuth -->|"yes"| ShowInstructions
    CheckAuth -->|"no"| BuildPaths
    
    ShowInstructions --> RaiseError
    BuildPaths --> ReturnPathsAfterDL
```

**Caption:** ONNX model downloads check local cache first, then download from HuggingFace. Gated repositories require license acceptance via the web interface.

**Sources:** [src/flux/util.py:108-198]()

#### ONNX Repository Mapping

```python
# src/flux/util.py:110-118
onnx_repo_map = {
    "flux-dev": "black-forest-labs/FLUX.1-dev-onnx",
    "flux-schnell": "black-forest-labs/FLUX.1-schnell-onnx",
    "flux-dev-canny": "black-forest-labs/FLUX.1-Canny-dev-onnx",
    "flux-dev-depth": "black-forest-labs/FLUX.1-Depth-dev-onnx",
    "flux-dev-redux": "black-forest-labs/FLUX.1-Redux-dev-onnx",
    "flux-dev-fill": "black-forest-labs/FLUX.1-Fill-dev-onnx",
    "flux-dev-kontext": "black-forest-labs/FLUX.1-Kontext-dev-onnx",
}
```

Each ONNX repository contains optimized exports for each model component in separate directories [src/flux/util.py:128-135]().

**Sources:** [src/flux/util.py:108-135]()

### TensorRT Engine Loading

When TensorRT mode is enabled (`--trt` flag), model loading uses a different path [src/flux/cli.py:187-219]():

```mermaid
flowchart TD
    Start["TensorRT Loading Path"]
    
    CheckONNX["onnx_dir = check_onnx_access_for_trt(<br/>name, trt_transformer_precision)"]
    
    CreateManager["trt_ctx_manager = TRTManager(<br/>trt_transformer_precision,<br/>trt_t5_precision)"]
    
    LoadEngines["engines = trt_ctx_manager.load_engines(<br/>model_name=name,<br/>module_names={CLIP, TRANSFORMER, T5, VAE},<br/>engine_dir='./engines',<br/>custom_onnx_paths=onnx_dir,<br/>image dimensions,<br/>batch size,<br/>timing cache)"]
    
    ExtractEngines["ae = engines[ModuleName.VAE]<br/>model = engines[ModuleName.TRANSFORMER]<br/>clip = engines[ModuleName.CLIP]<br/>t5 = engines[ModuleName.T5]"]
    
    MoveDevices["For each engine:<br/>engine.to(device)"]
    
    UseEngines["Use engines in sampling pipeline<br/>Same interface as PyTorch models"]
    
    Start --> CheckONNX
    CheckONNX --> CreateManager
    CreateManager --> LoadEngines
    LoadEngines --> ExtractEngines
    ExtractEngines --> MoveDevices
    MoveDevices --> UseEngines
```

**Caption:** TensorRT loading creates a `TRTManager` that builds or loads compiled engines from ONNX models. Engines expose the same interface as PyTorch models for seamless integration.

**Sources:** [src/flux/cli.py:187-219]()

The `TRTManager` handles:
- Building TensorRT engines from ONNX (if not cached)
- Loading pre-built engines (if cached in `engine_dir`)
- Managing engine contexts and execution streams
- Coordinating shared memory across engines

For detailed information on TensorRT optimization, see [TensorRT Optimization](#4.5).

**Sources:** [src/flux/cli.py:189-214]()

---

## Model Loading in Context

### CLI Integration Example

The CLI's model loading sequence [src/flux/cli.py:159-220]():

```mermaid
sequenceDiagram
    participant CLI as CLI Main
    participant Config as configs Dict
    participant GetPath as get_checkpoint_path
    participant HF as HuggingFace Hub
    participant LoadFn as load_* Functions
    participant Model as Model Instance
    
    CLI->>Config: Check name in configs
    Config-->>CLI: Return ModelSpec or raise ValueError
    
    Note over CLI: Standard PyTorch Path
    CLI->>LoadFn: load_t5(device, max_length)
    LoadFn->>Model: Create HFEmbedder
    Model-->>CLI: t5 encoder
    
    CLI->>LoadFn: load_clip(device)
    LoadFn->>Model: Create HFEmbedder
    Model-->>CLI: clip encoder
    
    CLI->>LoadFn: load_flow_model(name, device)
    LoadFn->>GetPath: get_checkpoint_path(repo_id, repo_flow, "FLUX_MODEL")
    GetPath->>HF: Download if needed
    HF-->>GetPath: Checkpoint path
    GetPath-->>LoadFn: Path to weights
    LoadFn->>Model: Instantiate Flux or FluxLoraWrapper
    LoadFn->>Model: load_state_dict(sd)
    Model-->>CLI: model
    
    CLI->>LoadFn: load_ae(name, device)
    LoadFn->>GetPath: get_checkpoint_path(repo_id, repo_ae, "FLUX_AE")
    GetPath->>HF: Download if needed
    HF-->>GetPath: Checkpoint path
    GetPath-->>LoadFn: Path to weights
    LoadFn->>Model: Instantiate AutoEncoder
    LoadFn->>Model: load_state_dict(sd)
    Model-->>CLI: ae
    
    Note over CLI: Ready for sampling
```

**Caption:** The CLI validates the model name against `configs`, then sequentially loads text encoders, the transformer, and the autoencoder. Each component uses `get_checkpoint_path` for automatic downloading.

**Sources:** [src/flux/cli.py:159-186]()

### Memory Management During Loading

Models support offloading to CPU during inference [src/flux/cli.py:250-270]():

```python
# Pattern used in CLI
if offload:
    # Load text encoders to GPU
    t5, clip = t5.to(torch_device), clip.to(torch_device)
    
# After text encoding
if offload:
    # Move text encoders to CPU, free GPU memory
    t5, clip = t5.cpu(), clip.cpu()
    torch.cuda.empty_cache()
    
    # Move transformer to GPU for denoising
    model = model.to(torch_device)

# After denoising
if offload:
    # Move transformer to CPU
    model.cpu()
    torch.cuda.empty_cache()
    
    # Move decoder to GPU for final decoding
    ae.decoder.to(x.device)
```

The `--offload` flag enables this pattern, allowing inference on GPUs with limited memory by keeping only the active component in VRAM [src/flux/cli.py:116](), [src/flux/cli.py:186]().

**Sources:** [src/flux/cli.py:116](), [src/flux/cli.py:186](), [src/flux/cli.py:250-270]()

---

## Key Takeaways

1. **`ModelSpec` centralizes configuration**: All model variants are defined in the `configs` dictionary with their architectural parameters, repository locations, and optional LoRA configurations.

2. **Three-tier checkpoint resolution**: Environment variables override local cache, which overrides automatic HuggingFace downloads.

3. **Meta device optimization**: Models are instantiated on meta device to avoid memory allocation, then weights are loaded with `assign=True` for efficient memory usage.

4. **State dict expansion**: Models with increased input channels (control, Fill) can initialize from base model weights via automatic zero-padding.

5. **LoRA integration**: LoRA variants load base model weights first, then apply adapter weights in a second `load_state_dict` call.

6. **TensorRT requires ONNX**: TensorRT inference path downloads pre-exported ONNX models from separate repositories and compiles them to engines.

7. **Shared autoencoder**: All variants use the same autoencoder architecture, though checkpoint files may differ between repositories.

8. **Authentication handling**: The system automatically prompts for HuggingFace authentication when accessing gated repositories.

**Sources:** [src/flux/util.py:1-775](), [src/flux/cli.py:1-302]()

---

# Page: AutoEncoder and Text Encoders

# AutoEncoder and Text Encoders

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [model_licenses/LICENSE-FLUX1-dev](model_licenses/LICENSE-FLUX1-dev)
- [src/flux/modules/autoencoder.py](src/flux/modules/autoencoder.py)
- [src/flux/sampling.py](src/flux/sampling.py)
- [src/flux/trt/__init__.py](src/flux/trt/__init__.py)
- [src/flux/trt/engine/base_engine.py](src/flux/trt/engine/base_engine.py)
- [src/flux/trt/engine/clip_engine.py](src/flux/trt/engine/clip_engine.py)
- [src/flux/trt/engine/t5_engine.py](src/flux/trt/engine/t5_engine.py)
- [src/flux/trt/engine/transformer_engine.py](src/flux/trt/engine/transformer_engine.py)

</details>



This page documents the `AutoEncoder` and text encoder components in the FLUX system. The `AutoEncoder` class [src/flux/modules/autoencoder.py:282-319]() provides encoder/decoder functionality for converting between pixel space and latent space. Text encoders (`T5EncoderModel` and `CLIPTextModel`) are accessed through the `HFEmbedder` wrapper [src/flux/modules/conditioner.py:5-38]() to generate text conditioning embeddings.

These components are fundamental to the image generation pipeline: the `AutoEncoder` compresses images into latent representations for efficient processing, while text encoders transform prompts into embeddings that guide the FLUX transformer during denoising.

Related pages: [FLUX Model Architecture](#4.1), [Sampling and Denoising Pipeline](#4.2), [Model Loading and Configuration](#4.3).

**Sources:** [src/flux/modules/autoencoder.py:282-319](), [src/flux/modules/conditioner.py:5-38]()

## AutoEncoder Architecture

The `AutoEncoder` class [src/flux/modules/autoencoder.py:282-319]() implements a variational autoencoder that compresses RGB images into 16-channel latent representations with 8x spatial downsampling. It consists of three main components: `Encoder`, `Decoder`, and `DiagonalGaussian` regularization.

**Sources:** [src/flux/modules/autoencoder.py:282-319]()

### AutoEncoder Class Structure
</thinking>

The `AutoEncoder` class combines the encoder, decoder, and regularization components:

**AutoEncoder Component Hierarchy**

```mermaid
graph TB
    AutoEncoder["AutoEncoder<br/>src/flux/modules/autoencoder.py:282-319"]
    Encoder["Encoder<br/>src/flux/modules/autoencoder.py:109-181"]
    Decoder["Decoder<br/>src/flux/modules/autoencoder.py:183-265"]
    DiagonalGaussian["DiagonalGaussian<br/>src/flux/modules/autoencoder.py:267-280"]
    AutoEncoderParams["AutoEncoderParams<br/>src/flux/modules/autoencoder.py:8-19"]
    
    subgraph EncoderBlocks["Encoder Building Blocks"]
        ResnetBlock1["ResnetBlock<br/>src/flux/modules/autoencoder.py:55-83"]
        AttnBlock1["AttnBlock<br/>src/flux/modules/autoencoder.py:25-53"]
        Downsample["Downsample<br/>src/flux/modules/autoencoder.py:85-96"]
    end
    
    subgraph DecoderBlocks["Decoder Building Blocks"]
        ResnetBlock2["ResnetBlock"]
        AttnBlock2["AttnBlock"]
        Upsample["Upsample<br/>src/flux/modules/autoencoder.py:98-107"]
    end
    
    AutoEncoder --> Encoder
    AutoEncoder --> Decoder
    AutoEncoder --> DiagonalGaussian
    AutoEncoder --> AutoEncoderParams
    
    Encoder --> EncoderBlocks
    Decoder --> DecoderBlocks
```

**Sources:** [src/flux/modules/autoencoder.py:8-19](), [src/flux/modules/autoencoder.py:25-83](), [src/flux/modules/autoencoder.py:85-107](), [src/flux/modules/autoencoder.py:109-181](), [src/flux/modules/autoencoder.py:183-265](), [src/flux/modules/autoencoder.py:267-280](), [src/flux/modules/autoencoder.py:282-319]()

### AutoEncoderParams Configuration

The `AutoEncoderParams` dataclass [src/flux/modules/autoencoder.py:8-19]() defines the architecture configuration:

| Parameter | Type | Purpose |
|-----------|------|---------|
| `resolution` | `int` | Base resolution for the model |
| `in_channels` | `int` | Input image channels (3 for RGB) |
| `ch` | `int` | Base channel count for convolutions |
| `out_ch` | `int` | Output image channels |
| `ch_mult` | `list[int]` | Channel multipliers per resolution level |
| `num_res_blocks` | `int` | Number of residual blocks per level |
| `z_channels` | `int` | Latent space channel count (16 for FLUX) |
| `scale_factor` | `float` | Scaling applied to latent codes |
| `shift_factor` | `float` | Shift applied to latent codes |

**Sources:** [src/flux/modules/autoencoder.py:8-19]()

### Encoder Implementation

The `Encoder` class [src/flux/modules/autoencoder.py:109-181]() compresses images into latent representations through downsampling blocks:

**Encoder Architecture**

```mermaid
graph LR
    Input["RGB Image<br/>3 channels"] --> conv_in["conv_in<br/>3 → ch channels"]
    conv_in --> down0["down[0]<br/>ResnetBlocks"]
    down0 --> downsample0["Downsample<br/>÷2 spatial"]
    downsample0 --> down1["down[1]<br/>ResnetBlocks"]
    down1 --> downsample1["Downsample<br/>÷2 spatial"]
    downsample1 --> down2["down[...]"]
    down2 --> mid_block1["mid.block_1<br/>ResnetBlock"]
    mid_block1 --> mid_attn["mid.attn_1<br/>AttnBlock"]
    mid_attn --> mid_block2["mid.block_2<br/>ResnetBlock"]
    mid_block2 --> conv_out["conv_out<br/>→ 2×z_channels"]
    conv_out --> Output["Mean & LogVar<br/>2×z_channels"]
```

**Sources:** [src/flux/modules/autoencoder.py:109-181]()

**Encoder Component Details**

| Component | Line Range | Function |
|-----------|------------|----------|
| `conv_in` | [src/flux/modules/autoencoder.py:126]() | Initial convolution mapping `in_channels` to `ch` |
| `down` blocks | [src/flux/modules/autoencoder.py:131-147]() | ModuleList of downsampling stages |
| `mid` blocks | [src/flux/modules/autoencoder.py:149-153]() | Middle processing with attention |
| `conv_out` | [src/flux/modules/autoencoder.py:157]() | Final convolution outputting `2 * z_channels` |

The encoder forward pass [src/flux/modules/autoencoder.py:159-180]() processes images through progressive downsampling stages, applies middle-layer attention, and outputs parameters for the latent distribution.

**Sources:** [src/flux/modules/autoencoder.py:109-181]()

### Building Blocks

**ResnetBlock** [src/flux/modules/autoencoder.py:55-83]()

The `ResnetBlock` implements residual connections with group normalization and swish activation:
- Two convolution layers with group normalization
- Residual connection (identity shortcut or learned projection)
- Swish activation function [src/flux/modules/autoencoder.py:21-22]()

**AttnBlock** [src/flux/modules/autoencoder.py:25-53]()

The `AttnBlock` applies spatial self-attention:
- Query, key, value projections via 1x1 convolutions
- Scaled dot-product attention using `torch.nn.functional.scaled_dot_product_attention`
- Residual connection around attention

**Downsample** [src/flux/modules/autoencoder.py:85-96]()

Downsamples spatial dimensions by factor of 2 using strided convolution with manual padding.

**Sources:** [src/flux/modules/autoencoder.py:21-22](), [src/flux/modules/autoencoder.py:25-53](), [src/flux/modules/autoencoder.py:55-83](), [src/flux/modules/autoencoder.py:85-96]()

### Decoder Implementation

The `Decoder` class [src/flux/modules/autoencoder.py:183-265]() reconstructs images from latent codes through upsampling blocks:

**Decoder Architecture**

```mermaid
graph LR
    Input["Latent z<br/>z_channels"] --> conv_in["conv_in<br/>z_channels → block_in"]
    conv_in --> mid_block1["mid.block_1<br/>ResnetBlock"]
    mid_block1 --> mid_attn["mid.attn_1<br/>AttnBlock"]
    mid_attn --> mid_block2["mid.block_2<br/>ResnetBlock"]
    mid_block2 --> up0["up[0]<br/>ResnetBlocks"]
    up0 --> upsample0["Upsample<br/>×2 spatial"]
    upsample0 --> up1["up[1]<br/>ResnetBlocks"]
    up1 --> upsample1["Upsample<br/>×2 spatial"]
    upsample1 --> up2["up[...]"]
    up2 --> norm_out["norm_out<br/>GroupNorm"]
    norm_out --> conv_out["conv_out<br/>→ out_ch"]
    conv_out --> Output["RGB Image<br/>3 channels"]
```

**Sources:** [src/flux/modules/autoencoder.py:183-265]()

**Decoder Component Details**

| Component | Line Range | Function |
|-----------|------------|----------|
| `conv_in` | [src/flux/modules/autoencoder.py:208]() | Maps latent channels to decoder channels |
| `mid` blocks | [src/flux/modules/autoencoder.py:210-214]() | Middle processing with attention |
| `up` blocks | [src/flux/modules/autoencoder.py:217-231]() | ModuleList of upsampling stages |
| `conv_out` | [src/flux/modules/autoencoder.py:235]() | Final convolution to RGB channels |

The decoder forward pass [src/flux/modules/autoencoder.py:237-264]() applies middle blocks, progressively upsamples through reversed stages, and outputs reconstructed images.

**Upsample** [src/flux/modules/autoencoder.py:98-107]()

Upsamples spatial dimensions by factor of 2:
- Nearest-neighbor interpolation with `scale_factor=2.0`
- 3x3 convolution to refine upsampled features

**Sources:** [src/flux/modules/autoencoder.py:98-107](), [src/flux/modules/autoencoder.py:183-265]()

### DiagonalGaussian Regularization

The `DiagonalGaussian` class [src/flux/modules/autoencoder.py:267-280]() implements VAE regularization:

```python
# Encoder output: 2 * z_channels
mean, logvar = torch.chunk(z, 2, dim=chunk_dim)

# Sampling mode (sample=True):
std = torch.exp(0.5 * logvar)
z_sampled = mean + std * torch.randn_like(mean)

# Deterministic mode (sample=False):
z_deterministic = mean
```

The class splits encoder output into mean and log-variance, then applies the reparameterization trick during sampling or returns the mean deterministically.

**Sources:** [src/flux/modules/autoencoder.py:267-280]()

### AutoEncoder Encode/Decode Methods

The `AutoEncoder` class provides two main methods:

**encode()** [src/flux/modules/autoencoder.py:308-311]()
```python
def encode(self, x: Tensor) -> Tensor:
    z = self.reg(self.encoder(x))
    z = self.scale_factor * (z - self.shift_factor)
    return z
```

**decode()** [src/flux/modules/autoencoder.py:313-315]()
```python
def decode(self, z: Tensor) -> Tensor:
    z = z / self.scale_factor + self.shift_factor
    return self.decoder(z)
```

The `scale_factor` and `shift_factor` normalize latent codes to a consistent range for the FLUX transformer.

**Sources:** [src/flux/modules/autoencoder.py:308-315]()

## Text Encoder Components

FLUX uses dual text encoders accessed through the `HFEmbedder` wrapper: T5 for sequence embeddings and CLIP for pooled embeddings.

### HFEmbedder Architecture

The `HFEmbedder` class [src/flux/modules/conditioner.py:5-38]() provides a unified interface for loading and executing text encoders from HuggingFace:

**HFEmbedder Text Encoding Flow**

```mermaid
graph LR
    Prompt["Text Prompt"] --> HFEmbedder["HFEmbedder<br/>src/flux/modules/conditioner.py:5-38"]
    HFEmbedder --> VersionCheck{"Version<br/>Detection"}
    
    VersionCheck -->|"starts with 'openai'"| CLIP["CLIP Branch"]
    VersionCheck -->|"other"| T5["T5 Branch"]
    
    CLIP --> CLIPTokenizer["CLIPTokenizer"]
    CLIPTokenizer --> CLIPModel["CLIPTextModel"]
    CLIPModel --> pooler_output["pooler_output<br/>Pooled embeddings"]
    
    T5 --> T5Tokenizer["T5Tokenizer"]
    T5Tokenizer --> T5Model["T5EncoderModel"]
    T5Model --> last_hidden_state["last_hidden_state<br/>Sequence embeddings"]
```

**Sources:** [src/flux/modules/conditioner.py:5-38]()

### Text Encoder Specifications

FLUX uses specific models for text conditioning:

| Encoder | Model ID | Output Key | Shape | Purpose |
|---------|----------|------------|-------|---------|
| T5 | `google/t5-v1_1-xxl` | `last_hidden_state` | `[batch, seq_len, 4096]` | Detailed text features for context |
| CLIP | `openai/clip-vit-large-patch14` | `pooler_output` | `[batch, 768]` | Global text representation |

**Sources:** [src/flux/modules/conditioner.py:5-38]()

### HFEmbedder Implementation

The `HFEmbedder.__init__()` method [src/flux/modules/conditioner.py:6-19]() loads the appropriate model:
- Detects encoder type from version string
- Loads tokenizer and model from HuggingFace
- Stores output key for extraction

The `forward()` method [src/flux/modules/conditioner.py:21-37]() performs tokenization and encoding:

```python
def forward(self, text: list[str]) -> Tensor:
    # Tokenize with consistent settings
    batch_encoding = self.tokenizer(
        text,
        truncation=True,
        max_length=self.max_length,
        return_length=False,
        return_overflowing_tokens=False,
        padding="max_length",
        return_tensors="pt",
    )
    
    # Run model and extract embeddings
    outputs = self.hf_module(**batch_encoding)
    return outputs[self.output_key]
```

**Sources:** [src/flux/modules/conditioner.py:6-37]()

## Usage in Sampling Pipeline

The `AutoEncoder` and text encoders integrate into the FLUX sampling pipeline through the `prepare()` function and its variants.

### Basic Text-to-Image Flow

The `prepare()` function [src/flux/sampling.py:36-68]() prepares inputs for the FLUX transformer:

**prepare() Data Flow**

```mermaid
graph TB
    subgraph Inputs["Input Data"]
        img_input["img: Tensor<br/>Initial noise"]
        prompt_input["prompt: str | list[str]<br/>Text descriptions"]
    end
    
    subgraph TextEncoding["Text Encoding"]
        t5_call["t5(prompt)<br/>HFEmbedder call"]
        clip_call["clip(prompt)<br/>HFEmbedder call"]
        t5_output["txt: Tensor<br/>[bs, seq_len, 4096]"]
        clip_output["vec: Tensor<br/>[bs, 768]"]
    end
    
    subgraph ImagePrep["Image Preparation"]
        rearrange_img["rearrange()<br/>Pack 2x2 patches"]
        img_output["img: Tensor<br/>Packed latents"]
        img_ids["img_ids: Tensor<br/>Position IDs"]
    end
    
    subgraph TextPrep["Text Preparation"]
        txt_ids["txt_ids: Tensor<br/>Text position IDs"]
    end
    
    subgraph Output["prepare() Output Dict"]
        output_dict["{'img': img,<br/>'img_ids': img_ids,<br/>'txt': txt,<br/>'txt_ids': txt_ids,<br/>'vec': vec}"]
    end
    
    prompt_input --> t5_call
    prompt_input --> clip_call
    t5_call --> t5_output
    clip_call --> clip_output
    
    img_input --> rearrange_img
    rearrange_img --> img_output
    rearrange_img --> img_ids
    
    t5_output --> output_dict
    clip_output --> output_dict
    img_output --> output_dict
    img_ids --> output_dict
    txt_ids --> output_dict
```

**Sources:** [src/flux/sampling.py:36-68]()

### Conditioning Variants

Different `prepare_*` functions handle various conditioning modes:

| Function | File Location | Conditioning Type | Additional Inputs |
|----------|---------------|-------------------|-------------------|
| `prepare()` | [src/flux/sampling.py:36-68]() | Text only | None |
| `prepare_control()` | [src/flux/sampling.py:70-105]() | Structural (Canny/Depth) | `img_cond_path`, `encoder` |
| `prepare_fill()` | [src/flux/sampling.py:107-158]() | Inpainting | `img_cond_path`, `mask_path` |
| `prepare_redux()` | [src/flux/sampling.py:160-208]() | Image variation | `img_cond_path`, `encoder` |
| `prepare_kontext()` | [src/flux/sampling.py:210-275]() | Image editing | `img_cond_path` |

**Sources:** [src/flux/sampling.py:36-275]()

### prepare_control() Example

The `prepare_control()` function [src/flux/sampling.py:70-105]() demonstrates AutoEncoder usage:

```python
# Load conditioning image
img_cond = Image.open(img_cond_path).convert("RGB")
img_cond = img_cond.resize((width, height), Image.Resampling.LANCZOS)

# Encode through both image encoder and AutoEncoder
with torch.no_grad():
    img_cond = encoder(img_cond)  # Canny/Depth encoder
    img_cond = ae.encode(img_cond)  # AutoEncoder.encode()

# Pack into patches
img_cond = rearrange(img_cond, "b c (h ph) (w pw) -> b (h w) (c ph pw)", ph=2, pw=2)

# Combine with text embeddings
return_dict = prepare(t5, clip, img, prompt)
return_dict["img_cond"] = img_cond  # Channel-wise conditioning
```

This demonstrates how `AutoEncoder.encode()` transforms pixel-space conditioning images into latent space for concatenation with the main latent.

**Sources:** [src/flux/sampling.py:70-105]()

### prepare_fill() AutoEncoder Usage

The `prepare_fill()` function [src/flux/sampling.py:107-158]() shows AutoEncoder encoding with masking:

```python
# Load and preprocess image and mask
img_cond = Image.open(img_cond_path).convert("RGB")
mask = Image.open(mask_path).convert("L")

# Apply mask before encoding
img_cond = img_cond * (1 - mask)  # Zero out masked regions

# Encode masked image
img_cond = ae.encode(img_cond)

# Process and concatenate mask
mask = rearrange(mask, "b (h ph) (w pw) -> b (ph pw) h w", ph=8, pw=8)
mask = rearrange(mask, "b c (h ph) (w pw) -> b (h w) (c ph pw)", ph=2, pw=2)

# Concatenate encoded image and mask
img_cond = torch.cat((img_cond, mask), dim=-1)  # 384 channels total
```

The Fill model receives 384 input channels (16 from latent + 64 from mask) for inpainting tasks.

**Sources:** [src/flux/sampling.py:107-158]()

## TensorRT Optimization

FLUX provides TensorRT-optimized versions of the text processing components for enhanced performance:

### Optimized Text Engines

```mermaid
graph TB
    subgraph "TensorRT Text Processing"
        CLIP_ENG["CLIPEngine"]
        T5_ENG["T5Engine"]
        BASE_ENG["BaseEngine"]
    end
    
    subgraph "CLIP Engine Components"
        CLIP_TOK_TRT["CLIPTokenizer"]
        CLIP_INFER["TensorRT Inference"]
        CLIP_POOL["pooled_embeddings"]
    end
    
    subgraph "T5 Engine Components"
        T5_TOK_TRT["T5Tokenizer"]
        T5_INFER["TensorRT Inference"]
        T5_EMB["text_embeddings"]
    end
    
    CLIP_ENG --> BASE_ENG
    T5_ENG --> BASE_ENG
    
    CLIP_ENG --> CLIP_TOK_TRT
    CLIP_ENG --> CLIP_INFER
    CLIP_INFER --> CLIP_POOL
    
    T5_ENG --> T5_TOK_TRT
    T5_ENG --> T5_INFER
    T5_INFER --> T5_EMB
```

The `CLIPEngine` [src/flux/trt/engine/clip_engine.py:24-52]() and `T5Engine` [src/flux/trt/engine/t5_engine.py:24-52]() classes extend the base `Engine` class to provide optimized text processing. They maintain the same tokenization logic while leveraging TensorRT for accelerated inference.

**Sources:** [src/flux/trt/engine/clip_engine.py:24-52](), [src/flux/trt/engine/t5_engine.py:24-52]()

### Memory Management

The TensorRT engines incorporate sophisticated memory management through the `SharedMemory` class [src/flux/trt/engine/base_engine.py:32-93]():

| Feature | Purpose |
|---------|---------|
| Singleton Pattern | Ensures single shared memory instance |
| Dynamic Allocation | Resizes buffers based on current needs |
| Memory Tracking | Monitors allocations per engine |
| Garbage Collection | Cleans up unused memory |

The engines support CPU offloading for memory-constrained environments, automatically moving models between CPU and GPU as needed.

**Sources:** [src/flux/trt/engine/base_engine.py:32-93](), [src/flux/trt/engine/base_engine.py:160-192]()

---

# Page: TensorRT Optimization

# TensorRT Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/structural-conditioning.md](docs/structural-conditioning.md)
- [src/flux/cli.py](src/flux/cli.py)
- [src/flux/modules/autoencoder.py](src/flux/modules/autoencoder.py)
- [src/flux/trt/__init__.py](src/flux/trt/__init__.py)
- [src/flux/trt/engine/base_engine.py](src/flux/trt/engine/base_engine.py)
- [src/flux/trt/engine/clip_engine.py](src/flux/trt/engine/clip_engine.py)
- [src/flux/trt/engine/t5_engine.py](src/flux/trt/engine/t5_engine.py)
- [src/flux/trt/engine/transformer_engine.py](src/flux/trt/engine/transformer_engine.py)

</details>



## Purpose and Scope

This document describes the TensorRT optimization layer in the FLUX codebase, including the engine architecture, precision options, memory management, and integration with the sampling pipeline. TensorRT provides optimized inference by building specialized execution engines from ONNX models, offering significant speed improvements at the cost of additional setup complexity.

For general system architecture, see [System Architecture](#1.1). For standard PyTorch inference without TensorRT, see [FLUX Model Architecture](#4.1) and [Sampling and Denoising Pipeline](#4.2).

---

## Overview

TensorRT is an optional inference backend that provides optimized execution for FLUX models through NVIDIA's TensorRT framework. When enabled, the system replaces standard PyTorch modules (text encoders, transformer, autoencoder) with TensorRT engines built from pre-converted ONNX models.

**Key Benefits:**
- 2-3x faster inference compared to standard PyTorch
- Multiple precision options (BF16, FP8, FP4) for speed/quality tradeoffs
- Shared memory pool across engines reduces total memory footprint

**Tradeoffs:**
- Requires NVIDIA GPU with TensorRT support
- Complex setup via enroot container and NVIDIA PyTorch image
- Requires pre-converted ONNX models from separate HuggingFace repositories
- Fixed or dynamic shape compilation strategies

**Invocation:**
TensorRT mode is activated via the `--trt` flag in the CLI [src/flux/cli.py:119](), with precision controlled by `--trt_transformer_precision` [src/flux/cli.py:120]().

**Sources:** [src/flux/cli.py:119-220](), [docs/structural-conditioning.md:38-45]()

---

## Engine Architecture

The TensorRT integration uses a three-tier architecture: a base engine class defining the interface, specialized engine implementations for each model component, and a shared memory singleton for memory pooling.

### Class Hierarchy

```mermaid
classDiagram
    class BaseEngine {
        <<abstract>>
        +cpu() BaseEngine
        +cuda() BaseEngine
        +to(device) BaseEngine
        +trt_datatype_to_torch(datatype)$
    }
    
    class Engine {
        -TRTBaseConfig trt_config
        -torch.cuda.Stream stream
        -trt.ICudaEngine engine
        -IExecutionContext context
        -OrderedDict tensors
        -SharedMemory context_memory
        -str allocation_policy
        +__call__()
        +allocate_buffers(shape_dict)
        +override_shapes(feed_dict)
        +infer(feed_dict)
        +deactivate()
        +device_memory_size
    }
    
    class CLIPEngine {
        -CLIPTokenizer tokenizer
        +__call__(prompt)
    }
    
    class T5Engine {
        -T5Tokenizer tokenizer
        +__call__(prompt)
    }
    
    class TransformerEngine {
        -dict dd_to_flux
        -dict flux_to_dd
        +__call__(**kwargs)
    }
    
    class SharedMemory {
        <<singleton>>
        -dict allocations
        -torch.Tensor _buffer
        +resize(name, size)
        +reset(name)
        +deallocate()
        +shared_device_memory
    }
    
    BaseEngine <|-- Engine
    Engine <|-- CLIPEngine
    Engine <|-- T5Engine
    Engine <|-- TransformerEngine
    Engine o-- SharedMemory : uses
```

**Sources:** [src/flux/trt/engine/base_engine.py:99-308](), [src/flux/trt/engine/clip_engine.py:24-51](), [src/flux/trt/engine/t5_engine.py:24-51](), [src/flux/trt/engine/transformer_engine.py:23-80]()

---

### Base Engine Class

The `Engine` class [src/flux/trt/engine/base_engine.py:130-308]() provides core TensorRT functionality:

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| `engine` | TensorRT execution engine (ICudaEngine or serialized bytes) | Created from ONNX via Polygraphy |
| `context` | Execution context for inference | `create_execution_context_without_device_memory()` |
| `tensors` | OrderedDict of input/output buffers | Allocated per binding |
| `context_memory` | Shared memory pool reference | Points to singleton instance |
| `stream` | CUDA stream for async execution | Passed from TRTManager |

**Device Migration:**
The engine supports CPU/GPU migration via `cpu()`, `cuda()`, and `to(device)` methods [src/flux/trt/engine/base_engine.py:160-192](). When offloaded to CPU:
- Execution context is deleted via `deactivate()` [src/flux/trt/engine/base_engine.py:194-196]()
- Engine is stored as serialized bytes (if `TRT_OFFLOAD_POLICY == "cpu_buffer"`) [src/flux/trt/engine/base_engine.py:145-149]()
- Memory is freed from GPU

**Sources:** [src/flux/trt/engine/base_engine.py:130-308]()

---

### Specialized Engine Implementations

Four specialized engines wrap specific model components:

#### CLIPEngine
Handles CLIP text encoding with tokenization [src/flux/trt/engine/clip_engine.py:24-51]():
- Tokenizes prompts with `CLIPTokenizer` from `openai/clip-vit-large-patch14`
- Max length: 77 tokens (standard CLIP limit)
- Returns `pooled_embeddings` tensor

#### T5Engine
Handles T5 text encoding [src/flux/trt/engine/t5_engine.py:24-51]():
- Tokenizes prompts with `T5Tokenizer` from `google/t5-v1_1-xxl`
- Max length: 256 (schnell) or 512 (dev) tokens [src/flux/cli.py:183]()
- Returns `text_embeddings` tensor

#### TransformerEngine
Handles the main Flux transformer [src/flux/trt/engine/transformer_engine.py:23-80]():
- Maps between Flux naming convention and demo-diffusion ONNX naming via `flux_to_dd` dict [src/flux/trt/engine/transformer_engine.py:35-44]()
- Removes guidance parameter for schnell model [src/flux/trt/engine/transformer_engine.py:64-66]()
- Removes batch dimension from `img_ids` and `txt_ids` to match ONNX format [src/flux/trt/engine/transformer_engine.py:75-76]()

#### VAE Engine
Handles autoencoder encode/decode (implementation not shown in provided files, but referenced in CLI).

**Sources:** [src/flux/trt/engine/clip_engine.py:24-51](), [src/flux/trt/engine/t5_engine.py:24-51](), [src/flux/trt/engine/transformer_engine.py:23-80]()

---

### SharedMemory Singleton

The `SharedMemory` class [src/flux/trt/engine/base_engine.py:32-93]() implements a singleton pattern to share device memory across all TensorRT engines:

```mermaid
graph TB
    subgraph "SharedMemory Singleton"
        Buffer["torch.Tensor _buffer<br/>(uint8, contiguous)"]
        Allocations["dict allocations<br/>{engine_name: size_bytes}"]
    end
    
    subgraph "Engines"
        CLIP["CLIPEngine<br/>context.device_memory"]
        T5["T5Engine<br/>context.device_memory"]
        Transformer["TransformerEngine<br/>context.device_memory"]
        VAE["VAEEngine<br/>context.device_memory"]
    end
    
    CLIP -.points to.-> Buffer
    T5 -.points to.-> Buffer
    Transformer -.points to.-> Buffer
    VAE -.points to.-> Buffer
    
    Buffer -.tracked by.-> Allocations
```

**Memory Management:**

| Method | Purpose | Behavior |
|--------|---------|----------|
| `resize(name, size)` | Grow buffer for engine | Resizes if new max > current size [src/flux/trt/engine/base_engine.py:48-52]() |
| `reset(name)` | Release engine allocation | Shrinks buffer if new max < current [src/flux/trt/engine/base_engine.py:54-59]() |
| `deallocate()` | Full deallocation | Resets to minimal 1KB buffer [src/flux/trt/engine/base_engine.py:61-69]() |

**Singleton Pattern:**
The `__new__` method ensures only one instance exists [src/flux/trt/engine/base_engine.py:33-37]():
```python
def __new__(cls, *args, **kwargs):
    if not hasattr(cls, "instance"):
        cls.instance = super(SharedMemory, cls).__new__(cls)
        cls.instance.__init__(*args, **kwargs)
    return cls.instance
```

**Sources:** [src/flux/trt/engine/base_engine.py:32-93]()

---

## Precision Options

TensorRT supports three precision modes controlled by `--trt_transformer_precision`:

| Precision | Data Type | Speed | Quality | Memory | Use Case |
|-----------|-----------|-------|---------|--------|----------|
| `bf16` | bfloat16 | Baseline | Best | Highest | Balanced performance/quality |
| `fp8` | float8 | ~1.5x faster | Good | Medium | Production inference |
| `fp4` | 4-bit float | ~2x faster | Reduced | Lowest | Maximum throughput |

**Quantization Tradeoffs:**
- BF16: Full model precision, closest to PyTorch reference
- FP8: Aggressive quantization with minimal quality loss for most prompts
- FP4: Maximum speed but may show artifacts in fine details

**Configuration:**
Precision is set at engine build time and cannot be changed without rebuilding. The transformer precision can be different from text encoder precision (controlled separately via `TRT_T5_PRECISION` environment variable) [src/flux/cli.py:196]().

**ONNX Availability:**
Pre-converted ONNX models are distributed in separate HuggingFace repositories for each precision. The system automatically downloads the correct ONNX files based on the selected precision via `check_onnx_access_for_trt()` [src/flux/cli.py:192]().

**Sources:** [src/flux/cli.py:119-220](), [docs/structural-conditioning.md:40-45]()

---

## Engine Lifecycle and Loading

The engine lifecycle involves downloading ONNX models, building TensorRT engines, and activating them on the GPU.

### Loading Flow

```mermaid
graph TB
    Start["TRTManager.load_engines()"]
    
    CheckONNX["check_onnx_access_for_trt()<br/>Verify ONNX model access"]
    
    CreateManager["TRTManager constructor<br/>Set precision configs"]
    
    LoadEngines["For each ModuleName:<br/>CLIP, T5, TRANSFORMER, VAE"]
    
    CheckExists{"Engine<br/>exists?"}
    
    BuildEngine["Build from ONNX<br/>trtexec or Python API"]
    
    LoadEngine["Load engine from file<br/>engine_from_bytes()"]
    
    CreateContext["Create execution context<br/>without device memory"]
    
    SetMemory["Assign SharedMemory<br/>to context"]
    
    Activate["Engine.cuda()<br/>Activate on GPU"]
    
    Start --> CheckONNX
    CheckONNX --> CreateManager
    CreateManager --> LoadEngines
    LoadEngines --> CheckExists
    CheckExists -->|No| BuildEngine
    CheckExists -->|Yes| LoadEngine
    BuildEngine --> LoadEngine
    LoadEngine --> CreateContext
    CreateContext --> SetMemory
    SetMemory --> Activate
```

**Key Parameters:**

| Parameter | Purpose | Default |
|-----------|---------|---------|
| `engine_dir` | Directory for cached engine files | `./engines` |
| `custom_onnx_paths` | Override ONNX model paths | From `check_onnx_access_for_trt()` |
| `trt_image_height/width` | Image dimensions for engine | Required at load time |
| `trt_static_batch` | Fixed batch size | `False` (dynamic) |
| `trt_static_shape` | Fixed spatial dimensions | `False` (dynamic) |
| `trt_timing_cache` | Path to timing cache file | `None` |

**Sources:** [src/flux/cli.py:188-220]()

---

### Allocation Policies

Engines support two memory allocation policies [src/flux/trt/engine/base_engine.py:95-96]():

**Global Allocation:**
- Memory allocated based on maximum possible size (`engine.device_memory_size`) [src/flux/trt/engine/base_engine.py:259-260]()
- Single allocation survives across all inference calls
- Faster for repeated inference with similar shapes
- Higher memory footprint

**Dynamic Allocation:**
- Memory allocated based on actual shapes (`context.update_device_memory_size_for_shapes()`) [src/flux/trt/engine/base_engine.py:261-264]()
- Reallocates when input shapes change via `override_shapes()` [src/flux/trt/engine/base_engine.py:245-246]()
- Lower memory footprint for variable shapes
- Small overhead on shape changes

**Sources:** [src/flux/trt/engine/base_engine.py:95-265]()

---

## Inference Pipeline Integration

TensorRT engines integrate into the sampling pipeline by replacing PyTorch modules while maintaining the same interface.

### Module Replacement

```mermaid
graph LR
    subgraph "Standard PyTorch"
        PT_T5["load_t5()<br/>T5EncoderModel"]
        PT_CLIP["load_clip()<br/>CLIPTextModel"]
        PT_Model["load_flow_model()<br/>Flux"]
        PT_AE["load_ae()<br/>AutoEncoder"]
    end
    
    subgraph "TensorRT Backend"
        TRT_T5["T5Engine<br/>engines[ModuleName.T5]"]
        TRT_CLIP["CLIPEngine<br/>engines[ModuleName.CLIP]"]
        TRT_Model["TransformerEngine<br/>engines[ModuleName.TRANSFORMER]"]
        TRT_AE["VAEEngine<br/>engines[ModuleName.VAE]"]
    end
    
    subgraph "Sampling Functions"
        Prepare["prepare()<br/>Text encoding"]
        Denoise["denoise()<br/>Diffusion loop"]
        Unpack["unpack()<br/>Reshape latents"]
        Decode["ae.decode()<br/>Latent to pixel"]
    end
    
    PT_T5 -.if not trt.-> Prepare
    PT_CLIP -.if not trt.-> Prepare
    TRT_T5 -.if trt.-> Prepare
    TRT_CLIP -.if trt.-> Prepare
    
    PT_Model -.if not trt.-> Denoise
    TRT_Model -.if trt.-> Denoise
    
    PT_AE -.if not trt.-> Decode
    TRT_AE -.if trt.-> Decode
```

**Conditional Loading:**
The CLI checks the `--trt` flag to determine which backend to load [src/flux/cli.py:182-220]():

```python
if not trt:
    t5 = load_t5(torch_device, max_length=256 if name == "flux-schnell" else 512)
    clip = load_clip(torch_device)
    model = load_flow_model(name, device="cpu" if offload else torch_device)
    ae = load_ae(name, device="cpu" if offload else torch_device)
else:
    from flux.trt.trt_manager import ModuleName, TRTManager
    # ... TRT loading
```

**Interface Compatibility:**
TensorRT engines expose the same callable interface as PyTorch modules:
- `clip(prompt)` → `pooled_embeddings`
- `t5(prompt)` → `text_embeddings`
- `model(**kwargs)` → `latent`
- `ae.decode(z)` → `image`

**Sources:** [src/flux/cli.py:182-276]()

---

### Offloading with TensorRT

CPU offloading works differently with TensorRT [src/flux/cli.py:216-220](), [src/flux/cli.py:250-270]():

**Standard Offloading:**
```python
if offload:
    ae = ae.cpu()
    t5, clip = t5.to(torch_device), clip.to(torch_device)
    # ... prepare
    t5, clip = t5.cpu(), clip.cpu()
    model = model.to(torch_device)
    # ... denoise
    model.cpu()
    ae.decoder.to(x.device)
```

**Key Differences:**
- Engines use `cpu()` and `cuda()` methods that handle context deactivation
- SharedMemory singleton persists across device migrations
- Engine serialization/deserialization overhead on each move
- Offloading still reduces peak memory by keeping only active components on GPU

**Sources:** [src/flux/cli.py:250-270](), [src/flux/trt/engine/base_engine.py:160-192]()

---

## Memory Management Strategies

### Buffer Allocation

Input/output tensors are allocated in `allocate_buffers()` [src/flux/trt/engine/base_engine.py:198-218]():

```python
def allocate_buffers(self, shape_dict: dict[str, tuple], device: str | torch.device = "cuda"):
    for binding in range(self.engine.num_io_tensors):
        tensor_name = self.engine.get_tensor_name(binding)
        tensor_shape = shape_dict[tensor_name]
        
        if tensor_name in self.tensors and self.tensors[tensor_name].shape == tensor_shape:
            continue  # Skip if already allocated with correct shape
        
        if self.engine.get_tensor_mode(tensor_name) == trt.TensorIOMode.INPUT:
            self.context.set_input_shape(tensor_name, tensor_shape)
        
        tensor_dtype = self.trt_datatype_to_torch(self.engine.get_tensor_dtype(tensor_name))
        tensor = torch.empty(size=tensor_shape, dtype=tensor_dtype).to(device=device)
        self.tensors[tensor_name] = tensor
```

**Sources:** [src/flux/trt/engine/base_engine.py:198-218]()

---

### Dynamic Shape Handling

The `override_shapes()` method handles variable input sizes [src/flux/trt/engine/base_engine.py:223-247]():

1. **Shape Validation:** Checks that tensor dtypes match expected types [src/flux/trt/engine/base_engine.py:226-231]()
2. **Context Update:** Sets input shapes on execution context [src/flux/trt/engine/base_engine.py:232]()
3. **Inference:** Computes output shapes via `infer_shapes()` [src/flux/trt/engine/base_engine.py:235]()
4. **Reallocation:** Creates new tensors with correct shapes [src/flux/trt/engine/base_engine.py:236-243]()
5. **Hash Caching:** Stores input hash to avoid redundant reallocations [src/flux/trt/engine/base_engine.py:247]()

**Shape Constraints:**
- `-1` in shape indicates unspecified dimension (error condition) [src/flux/trt/engine/base_engine.py:240-241]()
- All binding shapes must be specified before inference [src/flux/trt/engine/base_engine.py:234]()

**Sources:** [src/flux/trt/engine/base_engine.py:223-268]()

---

### Deallocation and Cleanup

**Engine Cleanup:**
```python
def deactivate(self):
    del self.context
    self.context = None
```
[src/flux/trt/engine/base_engine.py:194-196]()

**Buffer Cleanup:**
```python
def deallocate_buffers(self):
    if len(self.tensors) == 0:
        return
    del self.tensors
    self.tensors = OrderedDict()
    torch.cuda.empty_cache()
```
[src/flux/trt/engine/base_engine.py:249-255]()

**Runtime Shutdown:**
The TRTManager exposes a `stop_runtime()` method called at the end of the CLI [src/flux/cli.py:297-298]() to clean up all engines and release resources.

**Sources:** [src/flux/trt/engine/base_engine.py:194-196](), [src/flux/trt/engine/base_engine.py:249-255](), [src/flux/cli.py:297-298]()

---

## Configuration and Environment

### TensorRT-Specific Environment Variables

| Variable | Purpose | Default |
|----------|---------|---------|
| `TRT_ENGINE_DIR` | Directory for cached engines | `./engines` |
| `CUSTOM_ONNX_PATHS` | Override ONNX model paths | Auto-detected |
| `TRT_T5_PRECISION` | T5 encoder precision | `bf16` |
| `TRT_TIMING_CACHE_FILE` | Path to timing cache | None |

**Sources:** [src/flux/cli.py:196-211]()

---

## Usage Example

Complete TensorRT invocation from the CLI:

```bash
# Basic TensorRT usage with BF16
python -m flux t2i --trt --trt_transformer_precision bf16

# FP8 for faster inference
python -m flux t2i --trt --trt_transformer_precision fp8 \
  --width 1024 --height 1024

# FP4 for maximum speed
python -m flux control --name flux-dev-canny --trt \
  --trt_transformer_precision fp4 --img_cond_path assets/robot.webp

# With CPU offloading
python -m flux t2i --trt --trt_transformer_precision bf16 --offload
```

**Build Considerations:**
- First run builds engines (5-15 minutes depending on precision)
- Engines are cached in `TRT_ENGINE_DIR` for subsequent runs
- Engines are specific to image dimensions (height/width)
- Static shape (`--static_shape=True`) builds faster but cannot change dimensions

**Sources:** [src/flux/cli.py:103-298](), [docs/structural-conditioning.md:38-45]()

---

# Page: Commercial Usage and Licensing

# Commercial Usage and Licensing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [model_cards/FLUX.1-dev.md](model_cards/FLUX.1-dev.md)
- [model_licenses/LICENSE-FLUX1-dev](model_licenses/LICENSE-FLUX1-dev)
- [src/flux/sampling.py](src/flux/sampling.py)

</details>



This document provides an overview of the licensing models, commercial usage requirements, and compliance mechanisms for FLUX models. FLUX models are distributed under two primary licensing schemes: Apache 2.0 (permissive, commercial-friendly) and FLUX.1-dev Non-Commercial License (requires paid licensing for commercial use).

For detailed license terms and restrictions, see [Model Licenses and Restrictions](#5.1). For usage tracking implementation, see [Usage Tracking and API Integration](#5.2).

## License Overview

FLUX models are distributed under two primary licensing schemes:

| Model Variant | License | Commercial Use | Usage Tracking | License File |
|---------------|---------|----------------|----------------|--------------|
| FLUX.1 [schnell] | Apache 2.0 | ✅ Permitted | Not required | model_licenses/LICENSE-FLUX1-schnell |
| FLUX.1 [dev] | FLUX.1-dev Non-Commercial v1.1.1 | ❌ Requires paid license | Required | model_licenses/LICENSE-FLUX1-dev |
| FLUX.1 Fill [dev] | FLUX.1-dev Non-Commercial v1.1.1 | ❌ Requires paid license | Required | model_licenses/LICENSE-FLUX1-dev |
| FLUX.1 Canny [dev] | FLUX.1-dev Non-Commercial v1.1.1 | ❌ Requires paid license | Required | model_licenses/LICENSE-FLUX1-dev |
| FLUX.1 Depth [dev] | FLUX.1-dev Non-Commercial v1.1.1 | ❌ Requires paid license | Required | model_licenses/LICENSE-FLUX1-dev |
| FLUX.1 Canny [dev] LoRA | FLUX.1-dev Non-Commercial v1.1.1 | ❌ Requires paid license | Required | model_licenses/LICENSE-FLUX1-dev |
| FLUX.1 Depth [dev] LoRA | FLUX.1-dev Non-Commercial v1.1.1 | ❌ Requires paid license | Required | model_licenses/LICENSE-FLUX1-dev |
| FLUX.1 Redux [dev] | FLUX.1-dev Non-Commercial v1.1.1 | ❌ Requires paid license | Required | model_licenses/LICENSE-FLUX1-dev |
| FLUX.1 Kontext [dev] | FLUX.1-dev Non-Commercial v1.1.1 | ❌ Requires paid license | Required | model_licenses/LICENSE-FLUX1-dev |
| FLUX.1 Krea [dev] | FLUX.1-dev Non-Commercial v1.1.1 | ❌ Requires paid license | Required | model_licenses/LICENSE-FLUX1-dev |
| AutoEncoder | Apache 2.0 | ✅ Permitted | Not required | apache-2.0 |

### Apache 2.0 Licensed Components

**FLUX.1 [schnell]** and the **AutoEncoder** are released under the permissive Apache 2.0 license, allowing:
- Commercial use without licensing fees
- Modification and redistribution
- Use in proprietary software
- No usage tracking requirements

### FLUX.1-dev Non-Commercial Licensed Models

All models with the `[dev]` designation require commercial licensing for business use. The license is formally titled **"FLUX.1 [dev] Non-Commercial License v1.1.1"** and is maintained by Black Forest Labs Inc.

The license defines "Non-Commercial Purpose" as uses where you do not receive direct or indirect payment, including:
- Personal research, experimentation, and testing
- Testing and evaluation by commercial entities in non-production environments
- Charitable organization use for charitable purposes

Commercial use includes:
- Revenue-generating activities
- Direct interactions with or impact on end users
- Training, fine-tuning, or distilling models for commercial use

Sources: [README.md:37-49](), [model_licenses/LICENSE-FLUX1-dev:1-3](), [model_licenses/LICENSE-FLUX1-dev:10]()

## Commercial Licensing Architecture

### License and Usage Tracking Architecture

```mermaid
graph TB
    subgraph LicenseTypes["License Types"]
        ApacheModels["Apache 2.0 Models<br/>FLUX.1 schnell<br/>AutoEncoder"]
        DevModels["FLUX.1-dev Models<br/>All [dev] variants<br/>Non-Commercial License"]
    end
    
    subgraph CommercialPath["Commercial Usage Path"]
        DirectCommercial["Direct Commercial Use<br/>Apache 2.0 models"]
        LicenseRequired["Commercial License Required<br/>Contact bfl.ai/pricing/licensing"]
    end
    
    subgraph TrackingImpl["Usage Tracking Implementation"]
        BFLAPIKey["BFL_API_KEY<br/>Environment variable"]
        TrackUsageFlag["--track_usage<br/>CLI flag"]
        GradioCheckbox["track_usage checkbox<br/>demo_gr.py"]
        StreamlitCheckbox["track_usage checkbox<br/>demo_st.py"]
    end
    
    subgraph ReportingSystem["Usage Reporting System"]
        TrackUsageAPI["track_usage_via_api()<br/>src/flux/util.py"]
        BFLEndpoint["BFL API Endpoint<br/>docs.bfl.ai"]
        MonthlyBilling["Monthly Usage-Based Billing"]
    end
    
    ApacheModels --> DirectCommercial
    DevModels --> LicenseRequired
    
    LicenseRequired --> BFLAPIKey
    BFLAPIKey --> TrackUsageFlag
    BFLAPIKey --> GradioCheckbox
    BFLAPIKey --> StreamlitCheckbox
    
    TrackUsageFlag --> TrackUsageAPI
    GradioCheckbox --> TrackUsageAPI
    StreamlitCheckbox --> TrackUsageAPI
    
    TrackUsageAPI --> BFLEndpoint
    BFLEndpoint --> MonthlyBilling
```

### Obtaining Commercial License

To use FLUX.1 [dev] models commercially:

1. **Request License**: Visit `https://bfl.ai/pricing/licensing` to request a commercial license
2. **Receive API Key**: Upon approval, you receive a `BFL_API_KEY` for usage tracking
3. **Configure Environment**: Set `BFL_API_KEY` as an environment variable
4. **Enable Tracking**: Use `--track_usage` flag or enable tracking in demo interfaces
5. **Monthly Billing**: Usage fees are calculated based on tracked generations

The licensing is usage-based with monthly billing. All commercial generations must be accurately reported through the BFL API.

Sources: [README.md:56-58](), [README.md:66-69](), [README.md:83-85]()

## Usage Tracking for Commercial Licensing

Commercial use of FLUX.1 [dev] models requires accurate usage tracking through the BFL API. The repository provides reference implementations for tracking in CLI and demo interfaces.

### Usage Tracking Flow Diagram

```mermaid
graph TB
    subgraph UserInterfaces["User Interface Entry Points"]
        CLIMain["python -m flux<br/>src/flux/cli.py"]
        GradioUI["demo_gr.py<br/>Gradio interface"]
        StreamlitT2I["demo_st.py<br/>Streamlit T2I"]
        StreamlitFill["demo_st_fill.py<br/>Streamlit Fill"]
    end
    
    subgraph TrackingConfig["Tracking Configuration"]
        TrackUsageArg["--track_usage<br/>SamplingOptions.track_usage"]
        TrackCheckbox["track_usage checkbox<br/>UI component"]
        BFLAPIKeyEnv["os.environ['BFL_API_KEY']"]
    end
    
    subgraph CoreLogic["Core Generation Logic"]
        SamplingPrepare["prepare() / prepare_*()<br/>src/flux/sampling.py"]
        DenoiseLoop["denoise()<br/>src/flux/sampling.py:308-353"]
        UnpackResult["unpack()<br/>src/flux/sampling.py:356-364"]
    end
    
    subgraph TrackingAPI["Usage Tracking API"]
        TrackFunction["track_usage_via_api()<br/>src/flux/util.py"]
        BFLAPICall["HTTP POST to BFL API<br/>Authorization: Bearer {BFL_API_KEY}"]
        UsageDatabase["BFL Usage Database<br/>Monthly billing calculation"]
    end
    
    CLIMain --> TrackUsageArg
    GradioUI --> TrackCheckbox
    StreamlitT2I --> TrackCheckbox
    StreamlitFill --> TrackCheckbox
    
    TrackUsageArg --> BFLAPIKeyEnv
    TrackCheckbox --> BFLAPIKeyEnv
    
    BFLAPIKeyEnv --> SamplingPrepare
    SamplingPrepare --> DenoiseLoop
    DenoiseLoop --> UnpackResult
    
    UnpackResult --> TrackFunction
    TrackFunction --> BFLAPICall
    BFLAPICall --> UsageDatabase
```

### Enabling Usage Tracking

#### Environment Configuration

Set the `BFL_API_KEY` environment variable before running any commercial generation:

```bash
export BFL_API_KEY="your_api_key_here"
```

This API key is required for the `track_usage_via_api()` function in `src/flux/util.py` to authenticate with the BFL API.

#### CLI Usage Examples

Enable tracking using the `--track_usage` flag:

```bash
# Interactive loop with tracking (Kontext example)
python -m flux kontext --track_usage --loop

# Single generation with tracking
python -m flux kontext --track_usage --prompt "replace the logo with the text 'Black Forest Labs'"

# Text-to-image with tracking
python -m flux t2i --track_usage --prompt "a cat" --width 1024 --height 1024

# Fill (inpainting) with tracking
python -m flux fill --track_usage --prompt "fill the masked area"
```

The `--track_usage` flag is part of the `SamplingOptions` class defined in `src/flux/cli.py`.

#### Demo Interface Usage

Both Gradio and Streamlit demos include a checkbox for enabling usage tracking:
- **demo_gr.py**: Checkbox in the Gradio interface
- **demo_st.py**: Checkbox in the Streamlit text-to-image interface
- **demo_st_fill.py**: Checkbox in the Streamlit fill interface

Select the tracking checkbox for all commercial generations to ensure compliance.

### Implementation Notes

The usage tracking is implemented as a reference implementation that can be customized as needed, provided that:
- All commercial usage is accurately reported
- The reporting mechanism maintains integrity
- The BFL API key is kept secure

Sources: [README.md:59-61](), [README.md:64-81](), [README.md:83-85]()

## Alternative Access Methods

### BFL API and Third-Party Services

For users who prefer not to run models locally or need access to FLUX.1 [pro] models, several API services are available:

| Service | Endpoint | Models Available | Notes |
|---------|----------|------------------|-------|
| BFL Direct API | docs.bfl.ai | FLUX.1 [pro], [dev] | Official API, includes pro tier |
| Replicate | replicate.com/collections/flux | Multiple variants | Third-party hosting |
| Fal.ai | fal.ai/models/fal-ai/flux/dev | FLUX.1 [dev] variants | Production-optimized API |

#### BFL API (docs.bfl.ai)

The official BFL API provides access to all FLUX models including the proprietary FLUX.1 [pro] model, which is not available for local inference. The API includes:
- Highest quality FLUX.1 [pro] model
- All public [dev] and [schnell] variants
- Integrated billing and usage tracking
- Enterprise support options

#### Third-Party API Providers

**Replicate** (`replicate.com/collections/flux`):
- Hosted inference for multiple FLUX variants
- Pay-per-generation pricing
- Easy integration with existing workflows

**Fal.ai** (`fal.ai/models/fal-ai/flux/dev`):
- Production-grade API infrastructure
- Optimized for low latency
- RESTful API interface

### Local vs API Comparison

| Aspect | Local Inference (This Repo) | BFL API | Third-Party APIs |
|--------|---------------------------|---------|------------------|
| Setup | Requires model downloads (~50-100GB) | No setup | No setup |
| Cost | Free (non-commercial) or licensed | Per-generation fee | Per-generation fee |
| Models | schnell, dev variants | schnell, dev, pro | Varies by provider |
| Latency | Depends on hardware | Network dependent | Network dependent |
| Privacy | Complete data privacy | API provider SLA | API provider SLA |
| Customization | Full control | Limited | Limited |

### ComfyUI Integration

FLUX models are also available in ComfyUI for node-based workflow design:
- Local inference with GUI workflow editor
- Support for all open-weight models
- Custom node ecosystem
- Visual programming interface

Sources: [README.md:52-54](), [model_cards/FLUX.1-dev.md:18-24]()

## Compliance Requirements

### Mandatory Content Filtering

The FLUX.1-dev Non-Commercial License requires implementation of content filtering measures for all usage. From [model_licenses/LICENSE-FLUX1-dev:19]():

**Content Filter Requirements**: You must either:
1. Implement and maintain content filtering measures ("Content Filters") to prevent creation, display, transmission, generation, or dissemination of unlawful or infringing content, OR
2. Ensure outputs undergo review for unlawful or infringing content before distribution

The license provides FLUX Content Filters that may be used with the FLUX.1 [dev] models. The NSFW classifier in `src/flux/util.py` serves this purpose for the reference implementation.

### Commercial Usage Compliance

For commercial use of FLUX.1 [dev] models, you must:

| Requirement | Implementation | Reference |
|-------------|----------------|-----------|
| Valid commercial license | Obtain from bfl.ai/pricing/licensing | [README.md:56-58]() |
| BFL_API_KEY configuration | Set as environment variable | [README.md:67-69]() |
| Usage tracking enabled | Use `--track_usage` flag or checkbox | [README.md:74-81]() |
| Content filtering | Implement NSFW/content filters | [model_licenses/LICENSE-FLUX1-dev:19]() |
| AI disclosure | Disclose AI-generated content per applicable law | [model_licenses/LICENSE-FLUX1-dev:19]() |

### Prohibited Uses

According to [model_licenses/LICENSE-FLUX1-dev:30-36](), you may not use FLUX.1 [dev] models for:

#### Explicitly Prohibited Activities

1. **Commercial/production purposes** without a paid license
2. **Military purposes**
3. **Surveillance** or surveillance research/development
4. **Biometric processing**
5. **Violations of third-party rights** including:
   - Rights of publicity
   - Digital replica rights
   - Intellectual property infringement
6. **Unlawful activities**:
   - Fraudulent activities
   - Defamatory content
   - Abusive activities
7. **Harmful content generation**:
   - Child sexual abuse material (CSAM)
   - Non-consensual intimate images
8. **Privacy violations**:
   - Violations of GDPR (Regulation EU 2016/679)
   - California Consumer Privacy Act violations
   - Biometric information laws
   - EU AI Act (Regulation EU 2024/1689) violations
9. **Export control violations**:
   - Distribution to sanctioned countries
   - Distribution to restricted parties lists
   - Nuclear, chemical, biological weapons applications

### Use Case Compliance Matrix

| Use Case | FLUX.1 [schnell] | FLUX.1 [dev] Models | Requirements |
|----------|------------------|---------------------|--------------|
| Personal research | ✅ Permitted | ✅ Permitted | Content filtering recommended |
| Academic research | ✅ Permitted | ✅ Permitted | Content filtering recommended |
| Non-profit/charity | ✅ Permitted | ✅ Permitted | Content filtering required |
| Commercial testing (non-production) | ✅ Permitted | ✅ Permitted | Content filtering required |
| Commercial production | ✅ Permitted | ❌ License required | License + tracking + filtering |
| SaaS/API service | ✅ Permitted | ❌ License required | License + tracking + filtering |
| Training other models | ✅ Check license | ❌ Prohibited | Cannot use outputs for competitive models |
| Open source projects | ✅ Permitted | ✅ Permitted | Maintain license notices |

### Output Usage Rights

Per [model_licenses/LICENSE-FLUX1-dev:18]():

- **No ownership claimed**: Black Forest Labs claims no ownership rights in outputs
- **User responsibility**: You are solely responsible for outputs and their uses
- **Commercial use of outputs**: Outputs may be used commercially (except for training competitive models)
- **Prohibition on competitive training**: Outputs cannot be used to train, fine-tune, or distill models competitive with FLUX.1 [dev] or FLUX.1 Kontext [dev]

### High-Risk Use Warning

Per [model_licenses/LICENSE-FLUX1-dev:40](), the license explicitly warns against "High-Risk Use" defined as applications where failure could lead to:
- Serious injury
- Discrimination or privacy rights violations
- Severe physical, property, or environmental damage

If you use FLUX models for high-risk applications, you must implement appropriate decision-making and risk-mitigation procedures.

Sources: [model_licenses/LICENSE-FLUX1-dev:19](), [model_licenses/LICENSE-FLUX1-dev:30-36](), [model_licenses/LICENSE-FLUX1-dev:18](), [model_licenses/LICENSE-FLUX1-dev:40]()

## License Support and Resources

### Support Channels

- **BFL Helpdesk**: `https://help.bfl.ai/collections/6939000511-licensing`
- **API Documentation**: `https://docs.bfl.ai/`
- **Licensing Portal**: `https://bfl.ai/pricing/licensing`

### Model Cards and Documentation

Each model includes comprehensive documentation:
- Usage guidelines and examples
- License terms and restrictions
- Technical specifications
- API endpoint information

Sources: [README.md:85](), [model_cards/FLUX.1-dev.md:14-15]()

---

# Page: Model Licenses and Restrictions

# Model Licenses and Restrictions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/flux-1-krea-dev-grid.png](assets/flux-1-krea-dev-grid.png)
- [model_cards/FLUX.1-Krea-dev.md](model_cards/FLUX.1-Krea-dev.md)
- [model_cards/FLUX.1-dev.md](model_cards/FLUX.1-dev.md)
- [model_licenses/LICENSE-FLUX1-dev](model_licenses/LICENSE-FLUX1-dev)
- [src/flux/sampling.py](src/flux/sampling.py)

</details>



This document details the licensing terms and usage restrictions for FLUX model variants. It covers the two primary license types (Apache 2.0 and FLUX.1 [dev] Non-Commercial License), defines permitted and prohibited uses, explains content filtering requirements, and outlines model-specific restrictions.

For information about commercial usage tracking and API integration, see [Usage Tracking and API Integration](#5.2). For practical usage of different model variants, see [Model Variants and Capabilities](#3).

---

## Overview of FLUX Licensing Structure

The FLUX model family uses a tiered licensing approach that balances open research access with commercial interests. Each model variant falls under one of three licensing categories.

### License Taxonomy by Model Variant

```mermaid
graph TB
    subgraph Apache2["Apache 2.0 License - Commercial Permitted"]
        Schnell["FLUX.1 schnell<br/>Text-to-Image<br/>4-step fast inference"]
    end
    
    subgraph NonCommercial["FLUX.1 [dev] Non-Commercial License"]
        BaseDev["FLUX.1 dev<br/>Text-to-Image<br/>50-step high quality"]
        Krea["FLUX.1 Krea dev<br/>Aesthetic photography<br/>Text-to-Image"]
        
        subgraph ControlVariants["Control Model Variants"]
            CannyFull["FLUX.1 Canny dev<br/>Full Model"]
            DepthFull["FLUX.1 Depth dev<br/>Full Model"]
            CannyLora["FLUX.1 Canny dev LoRA<br/>Adapter"]
            DepthLora["FLUX.1 Depth dev LoRA<br/>Adapter"]
        end
        
        subgraph SpecializedVariants["Specialized Task Variants"]
            Fill["FLUX.1 Fill dev<br/>Inpainting/Outpainting"]
            Kontext["FLUX.1 Kontext dev<br/>Context-aware editing"]
            Redux["FLUX.1 Redux dev<br/>Image variation adapter"]
        end
    end
    
    subgraph ProTier["Pro Tier - Commercial API Only"]
        Pro["FLUX.1 pro<br/>Highest quality<br/>API access via bfl.ml"]
    end
    
    BaseDev --> ControlVariants
    BaseDev --> SpecializedVariants
    
    Note1["All dev variants require<br/>same license terms"]
    Note2["Commercial use requires<br/>separate licensing"]
    
    NonCommercial -.-> Note1
    NonCommercial -.-> Note2
```

**Sources:** [model_licenses/LICENSE-FLUX1-dev:1-3](), [model_cards/FLUX.1-dev.md:45-46](), [model_cards/FLUX.1-Krea-dev.md:58-59]()

---

## Apache 2.0 License: FLUX.1 schnell

### Permitted Uses

The **FLUX.1 schnell** model is released under the Apache License 2.0, which permits:

| Use Case | Permitted |
|----------|-----------|
| Commercial use | ✓ Yes |
| Modification and derivatives | ✓ Yes |
| Distribution | ✓ Yes |
| Patent use | ✓ Yes |
| Private use | ✓ Yes |

### Key Characteristics

- **No usage restrictions** beyond standard Apache 2.0 terms
- **No content filtering requirements** (though recommended)
- **No revenue limitations** or commercial licensing fees
- **No tracking requirements** for usage

### Model Identification in Code

```mermaid
graph LR
    SchnellModel["ModelSpec:<br/>name='flux-schnell'<br/>repo_id='black-forest-labs/FLUX.1-schnell'"]
    ConfigDict["configs dictionary<br/>in flux.util"]
    LoadFunc["load_flow_model()<br/>returns Flux instance"]
    
    ConfigDict -->|"configs['flux-schnell']"| SchnellModel
    SchnellModel --> LoadFunc
    
    CLI["CLI: --name flux-schnell<br/>or FLUX_MODEL env var"]
    CLI --> ConfigDict
```

**Sources:** [src/flux/util.py]() (configs dictionary), Diagram 2 from context

---

## FLUX.1 [dev] Non-Commercial License

### Covered Models

The FLUX.1 [dev] Non-Commercial License v1.1.1 applies to all "dev" variants of the model family. The license explicitly defines the **"FLUX.1 [dev] Model"** to include:

- FLUX.1 dev (base text-to-image)
- FLUX.1 Fill dev (inpainting/outpainting)
- FLUX.1 Depth dev (depth conditioning)
- FLUX.1 Canny dev (edge conditioning)
- FLUX.1 Redux dev (image variation adapter)
- FLUX.1 Canny dev LoRA (adapter)
- FLUX.1 Depth dev LoRA (adapter)
- FLUX.1 Kontext dev (image editing)
- FLUX.1 Krea dev (aesthetic photography)

This includes "algorithms, software, checkpoints, parameters, source code (inference code, evaluation code, and if applicable, fine-tuning code) and any other materials associated with the FLUX.1 [dev] AI models."

**Sources:** [model_licenses/LICENSE-FLUX1-dev:3]()

### License Grant Structure

```mermaid
graph TB
    User["User/Developer"]
    
    subgraph LicenseGrant["License Grant - Section 2"]
        Access["Access & Use<br/>Non-exclusive, worldwide<br/>Non-transferable<br/>Revocable, royalty-free"]
        Create["Create Derivatives<br/>Modified versions<br/>Fine-tuned variants"]
        Distribute["Distribute Models<br/>Share with others<br/>Subject to conditions"]
    end
    
    subgraph Condition["Condition: Non-Commercial Purpose Only"]
        Definition["Non-Commercial Purpose<br/>Personal research<br/>Testing & evaluation<br/>Non-production environment<br/>Charitable purposes"]
    end
    
    subgraph Requirements["Additional Requirements"]
        ContentFilter["Content Filters<br/>Prevent unlawful content<br/>OR manual review"]
        AIDisclosure["AI Disclosure<br/>Outputs marked as AI-generated<br/>where required by law"]
    end
    
    User -->|"Subject to compliance"| LicenseGrant
    LicenseGrant -->|"Must meet"| Condition
    LicenseGrant -->|"Must implement"| Requirements
```

**Sources:** [model_licenses/LICENSE-FLUX1-dev:14-19]()

---

## Definition: Non-Commercial Purpose

The license provides a precise definition of **"Non-Commercial Purpose"** that determines permissible usage:

### Permitted Non-Commercial Uses

```mermaid
graph TB
    NonCommercial["Non-Commercial Purpose<br/>No direct or indirect payment"]
    
    subgraph Personal["Personal Use Category"]
        Research["Research & Experimentation<br/>For public knowledge"]
        Study["Personal Study<br/>Private entertainment<br/>Hobby projects"]
        NoConnection["Not connected to<br/>commercial activities or<br/>employment responsibilities"]
    end
    
    subgraph Commercial["Commercial Entity Use"]
        Testing["Testing & Evaluation<br/>Non-production environment"]
        RnD["Non-commercial R&D<br/>Research & development"]
    end
    
    subgraph Charity["Charitable Use"]
        CharOrg["Charitable organizations<br/>For charitable purposes<br/>Testing or evaluation"]
    end
    
    NonCommercial --> Personal
    NonCommercial --> Commercial
    NonCommercial --> Charity
```

### Prohibited Uses (Commercial)

The following are **explicitly NOT** Non-Commercial Purposes:

| Activity | Why Prohibited |
|----------|----------------|
| Revenue-generating activity | Any use that generates revenue |
| Direct end-user interactions | Impact on end users in production |
| Training other commercial models | Fine-tuning/distilling for commercial use |
| Production environments | Any production deployment |
| Employment-related work | Work connected to business operations |

**Sources:** [model_licenses/LICENSE-FLUX1-dev:10]()

---

## Prohibited Uses and Restrictions

### Section 4: Comprehensive Restrictions

The license enumerates specific prohibited uses that apply regardless of commercial/non-commercial status:

```mermaid
graph TB
    Restrictions["Section 4: Restrictions<br/>Apply to ALL uses"]
    
    subgraph UseCases["Prohibited Use Cases"]
        Commercial["Commercial/Production<br/>purposes"]
        Military["Military purposes"]
        Surveillance["Surveillance<br/>including R&D"]
        Biometric["Biometric processing"]
    end
    
    subgraph UnlawfulContent["Prohibited Content Generation"]
        Rights["Infringes third-party rights<br/>Publicity rights<br/>Digital replica rights"]
        Unlawful["Unlawful, fraudulent<br/>defamatory, abusive"]
        CSAM["Child sexual abuse material"]
        NCII["Non-consensual intimate images"]
    end
    
    subgraph LegalCompliance["Legal Compliance"]
        Privacy["Privacy & security laws<br/>GDPR, CCPA, biometric laws"]
        AI["EU AI Act<br/>Regulation 2024/1689"]
        Export["Export control laws<br/>Trade sanctions"]
    end
    
    Restrictions --> UseCases
    Restrictions --> UnlawfulContent
    Restrictions --> LegalCompliance
```

### Complete List from Section 4(a)

Users **will not** and **will not permit** others to:

1. Use for **commercial or production purposes**
2. Use for **military purposes**
3. Use for **surveillance purposes** (including any research or development relating to surveillance)
4. Use for **biometric processing**
5. Infringe, misappropriate, or violate **third party legal rights** (including publicity or "digital replica" rights)
6. Engage in **unlawful, fraudulent, defamatory, or abusive activity**
7. Generate **unlawful content**, including child sexual abuse material or non-consensual intimate images
8. Violate **applicable laws**, including:
   - General Data Privacy Regulation (GDPR - EU 2016/679)
   - California Consumer Privacy Act (CCPA)
   - Biometric information processing laws
   - EU Artificial Intelligence Act (EU 2024/1689)

**Sources:** [model_licenses/LICENSE-FLUX1-dev:30-31]()

---

## Content Filtering Requirements

### Mandatory Content Filters

Section 2(e) of the license establishes **mandatory content filtering** as a condition for use:

```mermaid
graph TB
    UseModel["Access, Use, Distribute,<br/>or Create Output"]
    
    subgraph Option1["Option 1: Content Filters"]
        Implement["Implement & maintain<br/>content filtering measures"]
        FLUX["May use FLUX Content Filters<br/>provided by Black Forest Labs"]
        Prevent["Prevent creation of:<br/>Unlawful content<br/>Infringing content"]
    end
    
    subgraph Option2["Option 2: Manual Review"]
        Review["Manual review process"]
        Before["Review outputs BEFORE<br/>public or non-public distribution"]
        Check["Check for unlawful or<br/>infringing content"]
    end
    
    subgraph Additional["Additional Requirement"]
        Disclosure["AI Disclosure<br/>Mark outputs as AI-generated<br/>if required by applicable law"]
    end
    
    UseModel -->|"Must choose one"| Option1
    UseModel -->|"Must choose one"| Option2
    UseModel -->|"Always required"| Additional
```

### Content Filter Implementation in Code

The FLUX codebase provides reference content filters that implement these requirements:

```mermaid
graph LR
    NSFWClassifier["NSFWClassifier class<br/>in content_filters.py"]
    LoadFunc["load_nsfw_classifier()<br/>Returns classifier instance"]
    CheckFunc["check_nsfw_score()<br/>Returns: tuple[bool, dict]"]
    
    SaveImage["save_image() in util.py"]
    TrackUsage["track_usage_via_api()<br/>optional tracking"]
    
    NSFWClassifier --> LoadFunc
    LoadFunc --> CheckFunc
    CheckFunc --> SaveImage
    SaveImage --> TrackUsage
    
    CheckFunc -.->|"Returns (is_nsfw, scores)"| Decision["User decision:<br/>Block or allow output"]
```

**Key Functions:**
- `load_nsfw_classifier()` - Loads the Falconsai/nsfw_image_detection model
- `check_nsfw_score(pil_image)` - Returns (is_nsfw: bool, scores: dict)
- Integration in `save_image()` - Can optionally perform NSFW checks before saving

**Sources:** [model_licenses/LICENSE-FLUX1-dev:19](), [src/flux/content_filters.py](), [src/flux/util.py]()

---

## Distribution Requirements

When distributing FLUX.1 [dev] models or derivatives, Section 3 imposes specific conditions:

### Required Distribution Elements

| Requirement | Description |
|-------------|-------------|
| **License Copy** | Must provide copy of license to recipients |
| **Direct Grant** | Specify that rights are granted directly by Black Forest Labs to recipients |
| **Attribution Notice** | Must prominently display the required notice (see below) |

### Attribution Notice Text

When distributing the model or derivatives, the following notice must be displayed:

```
The FLUX.1 [dev] Model is licensed by Black Forest Labs Inc. 
under the FLUX.1 [dev] Non-Commercial License. 
Copyright Black Forest Labs Inc.

IN NO EVENT SHALL BLACK FOREST LABS INC. BE LIABLE FOR ANY 
CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF 
CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN 
CONNECTION WITH USE OF THIS MODEL.
```

### Additional Requirements for Derivatives

When distributing **derivatives** (modified versions, fine-tuned models):

1. **Modification Statement**: Include statement that you have modified the FLUX.1 [dev] Model
2. **Compatible Terms**: Your terms must not limit recipients' use of the original model or conflict with the license
3. **Disclaimer Requirements**: Include disclaimer of warranties and limitation of liability at least as protective as the original license
4. **No Misrepresentation**: Must not imply the derivative is an official Black Forest Labs product without written authorization

**Sources:** [model_licenses/LICENSE-FLUX1-dev:21-28]()

---

## Output Ownership and Usage Rights

### Output Rights Structure

```mermaid
graph TB
    Outputs["Outputs - Section 2(d)<br/>Content generated by model<br/>from text prompts or image inputs"]
    
    subgraph Ownership["Ownership"]
        BFL["Black Forest Labs<br/>Claims NO ownership rights"]
        User["User has full rights<br/>Solely responsible for outputs"]
    end
    
    subgraph PermittedUse["Permitted Uses of Outputs"]
        Commercial["Commercial purposes<br/>Monetization allowed"]
        Personal["Personal use"]
        Any["Any purpose<br/>except prohibited below"]
    end
    
    subgraph Prohibited["Prohibited Uses of Outputs"]
        Training["Train, fine-tune, or distill<br/>competitive models"]
        Specific["Specifically: Cannot compete with<br/>FLUX.1 [dev] Model or<br/>FLUX.1 Kontext [dev] Model"]
    end
    
    Outputs --> Ownership
    Outputs --> PermittedUse
    Outputs --> Prohibited
```

### Key Points on Outputs

1. **No Ownership Claims**: Black Forest Labs claims no ownership rights in outputs
2. **User Responsibility**: Users are solely responsible for outputs and their subsequent uses
3. **Commercial Output Use**: Outputs may be used for commercial purposes (unlike the model itself)
4. **Training Restriction**: Cannot use outputs to train competing models
5. **Not Considered Derivatives**: Outputs are explicitly not considered "Derivatives" under the license

**Important Distinction**: While the **model** is restricted to non-commercial use, the **outputs** generated by the model can be used commercially, with the exception that outputs cannot be used to train competitive models.

**Sources:** [model_licenses/LICENSE-FLUX1-dev:11,18]()

---

## Derivative Works

### Definition of Derivatives

The license defines **"Derivative"** as:
1. Any **modified version** of the FLUX.1 [dev] Model (including customized or fine-tuned versions)
2. Any **work based on** the FLUX.1 [dev] Model
3. Any **other derivative work** thereof

**Important**: Outputs are explicitly **NOT** considered Derivatives.

### Derivatives Apply Same Restrictions

```mermaid
graph LR
    BaseModel["FLUX.1 [dev] Model<br/>Subject to license terms"]
    
    CreateDerivative["Create Derivative<br/>Fine-tune, modify,<br/>customize model"]
    
    Derivative["Derivative Model<br/>Same restrictions apply"]
    
    UseDerivative["Use Derivative<br/>Non-commercial only<br/>Content filters required<br/>All Section 4 restrictions"]
    
    BaseModel --> CreateDerivative
    CreateDerivative --> Derivative
    Derivative --> UseDerivative
    
    Note["Any restrictions on base model<br/>also apply to derivatives"]
    Derivative -.-> Note
```

### Creating and Distributing Derivatives

Derivatives may be created and distributed under the following conditions:

1. **License Propagation**: Derivatives inherit all restrictions from the base license
2. **Non-Commercial Only**: Derivatives can only be used for Non-Commercial Purposes
3. **Personal License**: The license is personal and non-transferable; cannot sublicense
4. **Attribution Required**: Must include attribution notice when distributing
5. **No Implied Endorsement**: Cannot misrepresent derivative as official Black Forest Labs product

**Sources:** [model_licenses/LICENSE-FLUX1-dev:8,15]()

---

## Model-Specific Restrictions

### Restrictions by Model Variant

Different model variants have architecture-specific requirements that enforce certain usage patterns:

```mermaid
graph TB
    subgraph ControlModels["Control Models - Channel Concatenation"]
        ControlReq["Require img_cond input<br/>384 channels for Fill<br/>Additional channels for Canny/Depth"]
        PrepControl["prepare_control() function"]
        PrepFill["prepare_fill() function"]
    end
    
    subgraph SequenceModels["Sequence Conditioning Models"]
        KontextReq["Require img_cond_seq input<br/>Additional image sequence"]
        PrepKontext["prepare_kontext() function"]
        Resolution["Trained on specific resolutions<br/>PREFERED_KONTEXT_RESOLUTIONS"]
    end
    
    subgraph AdapterModels["Adapter Models - LoRA & Redux"]
        LoraReq["Require base model<br/>flux-dev as foundation"]
        ReduxReq["Redux requires base model<br/>flux-dev or flux-schnell"]
        PrepRedux["prepare_redux() function"]
    end
    
    AllDevModels["All [dev] Model Variants<br/>Subject to Non-Commercial License"]
    
    AllDevModels --> ControlModels
    AllDevModels --> SequenceModels
    AllDevModels --> AdapterModels
```

### Technical Enforcement in Sampling Pipeline

The sampling pipeline enforces model-specific requirements through specialized prepare functions:

| Model Type | Prepare Function | Special Requirements | License |
|------------|------------------|---------------------|---------|
| Base dev | `prepare()` | Text encoders only | Non-commercial |
| Canny/Depth full | `prepare_control()` | Edge/depth encoder + AE | Non-commercial |
| Canny/Depth LoRA | `prepare_control()` | Requires dev base model | Non-commercial |
| Fill dev | `prepare_fill()` | Mask input (384 channels) | Non-commercial |
| Kontext dev | `prepare_kontext()` | Sequence conditioning | Non-commercial |
| Redux dev | `prepare_redux()` | Image encoder, requires base | Non-commercial |
| Krea dev | `prepare()` | Same as base dev | Non-commercial |
| Schnell | `prepare()` | Text encoders only | Apache 2.0 |

**Sources:** [src/flux/sampling.py:36-274]()

---

## Export Control and Sanctions Compliance

### Section 4(e-f): Export Laws

The license includes comprehensive export control requirements:

```mermaid
graph TB
    User["User/Distributor"]
    
    subgraph Prohibited["Prohibited Distributions"]
        Sanctioned["Comprehensively sanctioned<br/>jurisdictions"]
        Restricted["U.S. or non-U.S.<br/>restricted parties lists"]
        Weapons["Nuclear, chemical, biological<br/>weapons or missile technology"]
    end
    
    subgraph Requirements["Compliance Requirements"]
        NoProxy["Cannot disguise location<br/>via IP proxying or other methods"]
        VerifyLocation["Verify entity location"]
        CheckLists["Check restricted parties lists"]
    end
    
    User -->|"Must NOT distribute to"| Prohibited
    User -->|"Must comply with"| Requirements
```

### Export Control Provisions

1. **Must comply** with all U.S. and non-U.S. export control and trade sanctions laws
2. **Cannot distribute** to:
   - Individuals, entities, or countries prohibited by Export Laws
   - Anyone on U.S. or non-U.S. government restricted parties lists
   - For purposes prohibited by Export Laws (nuclear, chemical, biological weapons, missile technology)
3. **Cannot use** if user is:
   - Located in a comprehensively sanctioned jurisdiction
   - Currently listed on restricted parties lists
   - Using for purposes prohibited by Export Laws
4. **Cannot disguise** location through IP proxying or other methods

**Sources:** [model_licenses/LICENSE-FLUX1-dev:35-36]()

---

## License Termination

### Automatic Termination Conditions

```mermaid
graph TB
    License["Active License"]
    
    subgraph AutoTerm["Automatic Termination"]
        Breach["Any breach of license terms<br/>Immediate automatic termination"]
    end
    
    subgraph DiscTerm["Discretionary Termination"]
        BFLTerm["Black Forest Labs<br/>may terminate at any time<br/>with notice"]
    end
    
    subgraph LegalTerm["Legal Action Termination"]
        Lawsuit["User initiates legal action<br/>against BFL or others"]
        Claims["Alleging IP infringement<br/>by FLUX.1 [dev] Model"]
        Immediate["Immediate termination<br/>of all licenses"]
    end
    
    License --> AutoTerm
    License --> DiscTerm
    License --> LegalTerm
    
    subgraph PostTerm["After Termination"]
        Cease["Must cease all use, access,<br/>or distribution"]
        Models["Applies to model,<br/>derivatives, and content filters"]
        Survive["Sections 2c, 2d, 4-11 survive"]
    end
    
    AutoTerm --> PostTerm
    DiscTerm --> PostTerm
    LegalTerm --> PostTerm
```

### Termination Provisions (Section 8)

1. **Automatic Termination**: License terminates immediately upon any breach
2. **BFL Termination Right**: Black Forest Labs may terminate at any time with notice
3. **Legal Action Termination**: If user initiates legal action alleging IP infringement, licenses terminate immediately
4. **Post-Termination Obligations**: Must cease all use, access, and distribution
5. **Surviving Sections**: Reserved rights, output ownership, restrictions, disclaimers, limitations, indemnification, termination, third-party materials, trademarks, and general provisions survive termination

**Sources:** [model_licenses/LICENSE-FLUX1-dev:44-48]()

---

## Obtaining Commercial Licenses

### Commercial Licensing Path

```mermaid
graph LR
    NonCommercial["FLUX.1 [dev] Models<br/>Non-Commercial License"]
    
    NeedCommercial["Need commercial use?<br/>Revenue generation<br/>Production deployment<br/>End-user facing"]
    
    Request["Request commercial license<br/>from Black Forest Labs"]
    
    Portal["www.bfl.ai<br/>Licensing & Pricing"]
    
    Review["BFL reviews request<br/>Sole discretion"]
    
    Terms["Commercial license granted<br/>May include:<br/>- Fees<br/>- Royalties<br/>- Revenue share"]
    
    NonCommercial --> NeedCommercial
    NeedCommercial -->|"Yes"| Request
    Request --> Portal
    Portal --> Review
    Review --> Terms
```

### Commercial License Process

1. **Assessment**: Determine if use case qualifies as commercial (see Non-Commercial Purpose definition)
2. **Request**: Contact Black Forest Labs via www.bfl.ai
3. **Review**: Black Forest Labs evaluates request at sole discretion
4. **Terms**: Commercial license may be subject to fees, royalties, or revenue share
5. **Grant**: License granted separately from non-commercial license

### Alternative: Use FLUX.1 schnell

For commercial applications not requiring the quality of dev models, **FLUX.1 schnell** provides an Apache 2.0 licensed alternative with no commercial restrictions.

### Pro Tier API Access

For highest quality commercial use, **FLUX.1 pro** is available via API:
- Commercial API access via bfl.ml (currently docs.bfl.ml)
- Also available through third-party providers (Replicate, fal.ai)
- See [Usage Tracking and API Integration](#5.2) for details

**Sources:** [model_licenses/LICENSE-FLUX1-dev:16](), [model_cards/FLUX.1-dev.md:18-21]()

---

## Disclaimers and Liability Limitations

### Section 5: Disclaimers

The license includes comprehensive disclaimers:

- Models and content filters provided **"AS IS"** and **"WITH ALL FAULTS"**
- **No warranty** of any kind, express or implied
- No warranties of:
  - Merchantability
  - Fitness for particular purpose
  - Title
  - Satisfactory quality
  - Non-infringement
- No guarantee that models will be:
  - Error-free
  - Free of viruses or harmful components
  - Produce any particular results

### Section 6: Limitation of Liability

```mermaid
graph TB
    BFL["Black Forest Labs Inc."]
    
    subgraph NoLiability["NO LIABILITY FOR"]
        Theory["Any theory of liability<br/>Contract, tort, negligence,<br/>strict liability, warranty"]
        Indirect["Indirect, consequential,<br/>exemplary, incidental,<br/>punitive, special damages"]
        Lost["Lost profits"]
    end
    
    subgraph HighRisk["High-Risk Use Warning"]
        NotDesigned["Models NOT DESIGNED for<br/>high-risk applications"]
        Examples["Applications where failure could:<br/>- Cause serious injury<br/>- Violate privacy rights<br/>- Cause severe physical/property/environmental damage"]
        UserRisk["User assumes ALL risk<br/>for high-risk uses"]
    end
    
    BFL --> NoLiability
    BFL --> HighRisk
```

### High-Risk Use Provisions

The license explicitly states models are **NOT DESIGNED OR INTENDED** for:
- Applications where failure could lead to serious injury
- Potential discrimination
- Violation of privacy rights
- Severe physical, property, or environmental damage

If users elect high-risk use:
- Do so **at own risk**
- Must implement **appropriate decision-making and risk-mitigation procedures**
- Must ensure **safety remains reasonable, appropriate, and lawful** even if models fail

**Sources:** [model_licenses/LICENSE-FLUX1-dev:38-40]()

---

## Summary: License Comparison

### Quick Reference Table

| Aspect | FLUX.1 schnell | FLUX.1 [dev] & variants | FLUX.1 pro |
|--------|----------------|-------------------------|------------|
| **License** | Apache 2.0 | Non-Commercial v1.1.1 | Commercial API |
| **Commercial Use** | ✓ Permitted | ✗ Prohibited | ✓ Via API only |
| **Modifications** | ✓ Permitted | ✓ Non-commercial only | N/A |
| **Distribution** | ✓ Permitted | ✓ With conditions | N/A |
| **Content Filters** | Recommended | ✓ Required | Enforced |
| **Output Commercial Use** | ✓ Yes | ✓ Yes (outputs only) | ✓ Yes |
| **Tracking Required** | No | Optional | Yes (API) |
| **Cost** | Free | Free (non-commercial) | API fees |

### Upgrade Path

```mermaid
graph LR
    Schnell["FLUX.1 schnell<br/>Apache 2.0<br/>Free commercial use<br/>4-step inference"]
    
    Dev["FLUX.1 [dev]<br/>Non-commercial<br/>Research & testing<br/>50-step high quality"]
    
    Commercial["Commercial License<br/>Contact BFL<br/>May include fees<br/>Full commercial rights"]
    
    Pro["FLUX.1 pro<br/>API access<br/>Highest quality<br/>Production ready"]
    
    Schnell -->|"Need higher quality<br/>for research"| Dev
    Dev -->|"Need commercial<br/>deployment"| Commercial
    Schnell -->|"Need highest<br/>quality + commercial"| Pro
```

**Sources:** [model_licenses/LICENSE-FLUX1-dev:1-54](), Diagram 2 from context

---

# Page: Usage Tracking and API Integration

# Usage Tracking and API Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/flux/cli.py](src/flux/cli.py)
- [src/flux/util.py](src/flux/util.py)

</details>



This document describes the commercial usage tracking system integrated into FLUX for licensing compliance. When using FLUX models commercially under a paid license, the codebase provides automated reporting of generation counts to the BFL API for monthly billing purposes.

For information about the specific license terms and restrictions that require tracking, see [Model Licenses and Restrictions](#5.1). For general commercial licensing information, see [Commercial Usage and Licensing](#5).

**Note:** Usage tracking is only required when using dev models (FLUX.1-dev and FLUX.1 Tools variants) commercially. FLUX.1 schnell is licensed under Apache 2.0 and does not require tracking.

## Overview

The usage tracking system enables automatic compliance with commercial licensing agreements by reporting the number of successful image generations to the BFL API. This tracking is optional and must be explicitly enabled by the user.

### When Tracking is Required

| Model | License | Tracking Required |
|-------|---------|-------------------|
| `flux-schnell` | Apache 2.0 | No |
| `flux-dev` | FLUX.1-dev Non-Commercial | Yes (if commercial use) |
| `flux-dev-krea` | FLUX.1-dev Non-Commercial | Yes (if commercial use) |
| `flux-dev-canny` | FLUX.1-dev Non-Commercial | Yes (if commercial use) |
| `flux-dev-depth` | FLUX.1-dev Non-Commercial | Yes (if commercial use) |
| `flux-dev-fill` | FLUX.1-dev Non-Commercial | Yes (if commercial use) |
| `flux-dev-kontext` | FLUX.1-dev Non-Commercial | Yes (if commercial use) |
| `flux-dev-redux` | FLUX.1-dev Non-Commercial | Yes (if commercial use) |

Sources: [README.md:56-87](), [src/flux/util.py:206-241]()

## Configuration

### BFL API Key Setup

Usage tracking requires a valid BFL API key obtained from the licensing portal. The key must be set as an environment variable before running generation commands.

```bash
export BFL_API_KEY="your_api_key_here"
```

The API key is loaded at module initialization time:

[src/flux/util.py:21]()

```python
BFL_API_KEY = os.getenv("BFL_API_KEY")
```

If tracking is enabled but `BFL_API_KEY` is not set, the system will raise an assertion error when attempting to report usage.

Sources: [README.md:68-70](), [src/flux/util.py:21](), [src/flux/util.py:213]()

## Enabling Usage Tracking

### CLI Usage

The `--track_usage` flag enables tracking for any CLI command:

```bash
# Single generation with tracking
python -m flux kontext --track_usage --prompt "replace the logo with text"

# Interactive mode with tracking
python -m flux kontext --track_usage --loop

# Text-to-image with tracking
python -m flux t2i --track_usage --name flux-dev --prompt "a forest scene"
```

The CLI parameter is defined in [src/flux/cli.py:121]():

```python
track_usage: bool = False
```

Sources: [README.md:72-84](), [src/flux/cli.py:121]()

### Gradio and Streamlit Demos

Web UI demos include a checkbox to enable tracking. When checked, each successful generation is reported to the API.

The tracking parameter flows through the generation pipeline and is passed to `save_image()` where the actual API call occurs.

Sources: [README.md:60]()

## Usage Tracking Architecture

```mermaid
graph TB
    User["User enables --track_usage"]
    CLI["CLI main() function<br/>track_usage parameter"]
    Generate["Image Generation<br/>denoise, unpack, decode"]
    SaveImage["save_image() function<br/>src/flux/util.py:243-284"]
    NSFWCheck{"NSFW Score<br/>< 0.85?"}
    TrackAPI["track_usage_via_api()<br/>src/flux/util.py:206-241"]
    BFLAPI["BFL API Endpoint<br/>POST /v1/licenses/models/{slug}/usage"]
    ImageSaved["Image Saved<br/>idx incremented"]
    ImageRejected["Image Rejected<br/>NSFW content"]
    
    User --> CLI
    CLI --> Generate
    Generate --> SaveImage
    SaveImage --> NSFWCheck
    NSFWCheck -->|"Yes"| ImageSaved
    NSFWCheck -->|"No"| ImageRejected
    ImageSaved --> TrackAPI
    TrackAPI --> BFLAPI
    
    style SaveImage fill:#f9f9f9
    style TrackAPI fill:#f9f9f9
    style BFLAPI fill:#e8e8e8
```

**Usage Tracking Flow**

The tracking occurs only after successful image generation and NSFW validation. This ensures that rejected images (e.g., those flagged as NSFW) do not count toward usage.

Sources: [src/flux/cli.py:284-286](), [src/flux/util.py:243-284]()

## Core API Function

### track_usage_via_api()

The `track_usage_via_api()` function handles all communication with the BFL licensing API:

[src/flux/util.py:206-241]()

```python
def track_usage_via_api(name: str, n=1) -> None:
    """
    Track usage of licensed models via the BFL API for commercial licensing compliance.
    
    For more information on licensing BFL's models for commercial use and usage reporting,
    see the README.md or visit: https://dashboard.bfl.ai/licensing/subscriptions?showInstructions=true
    """
```

#### Model Name Mapping

The function maintains a mapping from internal model names to API model slugs:

| Internal Model Name | API Model Slug |
|---------------------|----------------|
| `flux-dev` | `flux-1-dev` |
| `flux-dev-kontext` | `flux-1-kontext-dev` |
| `flux-dev-fill` | `flux-tools` |
| `flux-dev-depth` | `flux-tools` |
| `flux-dev-canny` | `flux-tools` |
| `flux-dev-canny-lora` | `flux-tools` |
| `flux-dev-depth-lora` | `flux-tools` |
| `flux-dev-redux` | `flux-tools` |
| `flux-dev-krea` | `flux-1-krea-dev` |

Note that all control models (Canny, Depth) and specialized tools (Fill, Redux) map to the single `flux-tools` slug for billing purposes.

Sources: [src/flux/util.py:215-225]()

#### API Request Details

```mermaid
sequenceDiagram
    participant Code as track_usage_via_api()
    participant API as BFL API
    participant Portal as BFL Dashboard
    
    Note over Code: Check BFL_API_KEY exists
    Code->>API: POST /v1/licenses/models/{slug}/usage
    Note over Code,API: Headers: x-key, Content-Type
    Note over Code,API: Body: {"number_of_generations": n}
    API-->>Code: 200 OK (success)
    Code->>Code: Print success message
    
    Note over Code,Portal: Usage recorded for monthly billing
```

**API Communication Flow**

The function constructs and sends the following HTTP request:

- **Endpoint:** `https://api.bfl.ai/v1/licenses/models/{model_slug}/usage`
- **Method:** POST
- **Headers:**
  - `x-key`: BFL_API_KEY environment variable
  - `Content-Type`: application/json
- **Payload:**
  ```json
  {
    "number_of_generations": 1
  }
  ```

[src/flux/util.py:232-238]()

```python
url = f"https://api.bfl.ai/v1/licenses/models/{model_slug}/usage"
headers = {"x-key": BFL_API_KEY, "Content-Type": "application/json"}
payload = {"number_of_generations": n}

response = requests.post(url, headers=headers, json=payload)
```

Sources: [src/flux/util.py:232-240]()

### Error Handling

The function includes basic error handling:

1. **Missing API Key:** Raises `AssertionError` if `BFL_API_KEY` is not set
2. **Unknown Model:** Prints warning and returns early if model name is not in the mapping
3. **API Failure:** Raises `Exception` with status code and response text if API returns non-200 status

[src/flux/util.py:213]()
[src/flux/util.py:227-229]()
[src/flux/util.py:237-240]()

Sources: [src/flux/util.py:206-241]()

## Integration with Image Saving

Usage tracking is tightly integrated with the image saving process to ensure accurate counting:

```mermaid
graph LR
    SaveImageFunc["save_image()<br/>src/flux/util.py:243"]
    FormatImage["Format & Watermark<br/>clamp, embed_watermark"]
    NSFWCheck["NSFW Classifier<br/>nsfw_score < threshold?"]
    SaveFile["Save with EXIF<br/>metadata & quality=95"]
    TrackUsage{"track_usage<br/>parameter?"}
    CallAPI["track_usage_via_api(name, 1)"]
    IncrementIdx["Increment idx<br/>return idx + 1"]
    
    SaveImageFunc --> FormatImage
    FormatImage --> NSFWCheck
    NSFWCheck -->|"Pass"| SaveFile
    NSFWCheck -->|"Fail"| ReturnIdx["Return idx unchanged"]
    SaveFile --> TrackUsage
    TrackUsage -->|"True"| CallAPI
    TrackUsage -->|"False"| IncrementIdx
    CallAPI --> IncrementIdx
```

**save_image() Flow with Usage Tracking**

The `save_image()` function signature includes the tracking parameter:

[src/flux/util.py:243-253]()

```python
def save_image(
    nsfw_classifier,
    name: str,
    output_name: str,
    idx: int,
    x: torch.Tensor,
    add_sampling_metadata: bool,
    prompt: str,
    nsfw_threshold: float = 0.85,
    track_usage: bool = False,
) -> int:
```

### Tracking Logic

The tracking call is conditional on three factors:

1. Image passes NSFW check (`nsfw_score < nsfw_threshold`)
2. `track_usage` parameter is `True`
3. `BFL_API_KEY` is set

[src/flux/util.py:267-280]()

```python
if nsfw_score < nsfw_threshold:
    # ... EXIF metadata setup ...
    img.save(fn, exif=exif_data, quality=95, subsampling=0)
    if track_usage:
        track_usage_via_api(name, 1)
    idx += 1
else:
    print("Your generated image may contain NSFW content.")

return idx
```

This ensures that:
- Only successful generations are counted
- NSFW-flagged images do not consume license quota
- Tracking happens immediately after successful save
- Each image increments the generation count by exactly 1

Sources: [src/flux/util.py:243-284]()

## Monthly Licensing Model

The usage tracking system supports a monthly licensing model where fees are based on the number of generations produced. The BFL dashboard aggregates reported usage across all API calls for billing purposes.

### Commercial Licensing Portal

Users can access their licensing dashboard and view usage reports at:
- **Licensing Portal:** https://bfl.ai/pricing/licensing
- **Subscription Management:** https://dashboard.bfl.ai/licensing/subscriptions?showInstructions=true
- **Help Resources:** https://help.bfl.ai/collections/6939000511-licensing

Sources: [README.md:58](), [src/flux/util.py:210-211]()

## Implementation Reference

The complete usage tracking implementation involves three key components:

```mermaid
graph TB
    subgraph "CLI Layer"
        CLIMain["main() function<br/>src/flux/cli.py:103-299"]
        TrackParam["track_usage: bool = False<br/>Line 121"]
    end
    
    subgraph "Utility Layer"
        SaveImage["save_image()<br/>src/flux/util.py:243-284"]
        TrackAPI["track_usage_via_api()<br/>src/flux/util.py:206-241"]
        APIKey["BFL_API_KEY<br/>Line 21"]
    end
    
    subgraph "External"
        BFLAPI["BFL API<br/>api.bfl.ai"]
        EnvVar["Environment Variable<br/>export BFL_API_KEY=..."]
    end
    
    CLIMain --> TrackParam
    TrackParam --> SaveImage
    SaveImage --> TrackAPI
    TrackAPI --> APIKey
    TrackAPI --> BFLAPI
    EnvVar --> APIKey
    
    style SaveImage fill:#f9f9f9
    style TrackAPI fill:#f9f9f9
```

**Component Relationships**

### Key Code Entities

| Entity | Location | Purpose |
|--------|----------|---------|
| `main()` | [src/flux/cli.py:103-299]() | CLI entry point with `track_usage` parameter |
| `SamplingOptions` | [src/flux/cli.py:26-33]() | Dataclass for generation parameters |
| `save_image()` | [src/flux/util.py:243-284]() | Image saving with conditional tracking |
| `track_usage_via_api()` | [src/flux/util.py:206-241]() | API communication function |
| `BFL_API_KEY` | [src/flux/util.py:21]() | Global variable for API authentication |
| `model_slug_map` | [src/flux/util.py:215-225]() | Internal name to API slug mapping |

Sources: [src/flux/cli.py:103-299](), [src/flux/util.py:206-284]()

## Usage Examples

### Example 1: Single Generation with Tracking

```bash
export BFL_API_KEY="your_api_key_here"
python -m flux kontext --track_usage --prompt "replace logo with text 'BFL'"
```

Output includes tracking confirmation:
```
Successfully tracked usage for flux-dev-kontext with 1 generations
```

### Example 2: Interactive Mode with Tracking

```bash
export BFL_API_KEY="your_api_key_here"
python -m flux t2i --track_usage --loop --name flux-dev
```

Each successful generation in interactive mode is tracked separately.

### Example 3: Batch Processing with Tracking

Multiple prompts can be provided with the pipe delimiter:

```bash
python -m flux t2i --track_usage --prompt "prompt1|prompt2|prompt3"
```

Each prompt generates one image and reports one generation to the API.

Sources: [README.md:62-86](), [src/flux/cli.py:145-156]()

## Best Practices

1. **Set API Key Once:** Export `BFL_API_KEY` in your shell profile or environment setup to avoid setting it repeatedly
2. **Enable Tracking for Commercial Use:** Always use `--track_usage` when generating images under a commercial license
3. **Monitor Your Usage:** Check the BFL dashboard regularly to track generation counts and billing
4. **Test Without Tracking:** During development, omit `--track_usage` to avoid consuming license quota for test images
5. **Handle NSFW Content:** Understand that NSFW-flagged images do not count toward usage, so your quota is only consumed for deliverable images

Sources: [README.md:56-87](), [src/flux/util.py:206-241]()

## Troubleshooting

### "BFL_API_KEY is not set" Error

**Problem:** Assertion error when attempting to track usage.

**Solution:** Set the environment variable before running:
```bash
export BFL_API_KEY="your_key"
```

Source: [src/flux/util.py:213]()

### API Request Failures

**Problem:** Exception raised with status code and error message.

**Solution:** 
- Verify API key is valid and has not expired
- Check network connectivity
- Confirm the model name is supported (see model slug mapping)
- Visit BFL dashboard to verify licensing status

Source: [src/flux/util.py:237-238]()

### Model Not Tracked

**Problem:** Message "Skipping tracking usage for {name}, as it cannot be tracked"

**Solution:** This occurs when using an unsupported model name or `flux-schnell` (which doesn't require tracking). Verify you're using a supported dev model variant.

Source: [src/flux/util.py:227-229]()