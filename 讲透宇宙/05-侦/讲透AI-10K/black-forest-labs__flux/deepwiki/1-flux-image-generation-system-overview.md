<!-- source: DeepWiki mcp.deepwiki.com · repo black-forest-labs/flux · page 1 FLUX Image Generation System Overview · fetched 2026-11-19 -->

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

