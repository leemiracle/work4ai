<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/fastcomposer · page 5 Inference & Generation · fetched 2026-11-22 -->

# Inference & Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [fastcomposer/inference.py](fastcomposer/inference.py)
- [fastcomposer/pipeline.py](fastcomposer/pipeline.py)

</details>



## Purpose and Scope

This page provides an overview of the inference and generation system in FastComposer, which enables text-to-image generation with personalized subject identities. Inference is the process of using a trained FastComposer model to generate images from text prompts augmented with reference subject images.

This overview covers:
- The inference workflow from model loading to image output
- Key components involved in the generation process
- Different interfaces for running inference
- Core concepts like delayed conditioning and prompt augmentation

For detailed information about specific aspects of inference:
- For the internal mechanics of the inference pipeline, see [Inference Pipeline](#5.1)
- For command-line usage and batch inference, see [Running Inference](#5.2)
- For tuning generation parameters, see [Generation Parameters](#5.3)
- For user interfaces including Gradio and Cog, see [User Interfaces](#6)

**Sources:** [README.md:1-87](), [fastcomposer/inference.py:1-173](), [fastcomposer/pipeline.py:1-545]()

---

## Inference Overview

FastComposer inference generates images from text prompts containing special `<|image|>` tokens that reference subject images. Unlike traditional text-to-image models, FastComposer performs **tuning-free multi-subject generation**, meaning it can incorporate multiple personalized subjects without fine-tuning on those specific subjects.

### Key Characteristics

| Characteristic | Description |
|---------------|-------------|
| **Tuning-Free** | No subject-specific fine-tuning required; only forward passes |
| **Multi-Subject** | Can handle multiple reference subjects in a single generation |
| **Delayed Conditioning** | Two-phase denoising: text-only → text+image conditioning |
| **Identity Preservation** | Maintains subject identity while allowing creative variations |
| **Fast** | 300x-2500x speedup compared to fine-tuning-based methods |

**Sources:** [README.md:5-7](), [fastcomposer/pipeline.py:16-22]()

---

## High-Level Inference Workflow

The following diagram illustrates the complete inference process from inputs to generated images:

```mermaid
graph TB
    subgraph Input["Input Preparation"]
        PROMPT["Text Prompt<br/>'a <|image|> and <|image|> sitting'"]
        REF_IMGS["Reference Images<br/>subject1.jpg, subject2.jpg"]
    end
    
    subgraph Loading["Model Loading"]
        CKPT["Checkpoint File<br/>pytorch_model.bin"]
        PIPE_INIT["Pipeline Initialization<br/>StableDiffusionFastCompposerPipeline"]
        COMPONENTS["Load Components:<br/>text_encoder, image_encoder,<br/>postfuse_module, unet, vae"]
    end
    
    subgraph Encoding["Encoding Phase"]
        TOK["Tokenize Prompt<br/>_tokenize_and_mask_noun_phrases_ends()"]
        IMG_ENC["Encode Reference Images<br/>image_encoder()"]
        TXT_ENC["Encode Text<br/>text_encoder()"]
        POSTFUSE["Fuse Embeddings<br/>postfuse_module()"]
    end
    
    subgraph Generation["Generation Phase"]
        INIT_NOISE["Initialize Latent Noise<br/>prepare_latents()"]
        DENOISE["Denoising Loop<br/>50 steps default"]
        DELAYED["Delayed Conditioning:<br/>Steps 0-15: text-only<br/>Steps 16-50: text+image"]
        VAE_DEC["VAE Decode<br/>decode_latents()"]
    end
    
    subgraph Output["Output"]
        IMGS["Generated Images<br/>512x512 RGB PIL Images"]
    end
    
    PROMPT --> TOK
    REF_IMGS --> IMG_ENC
    
    CKPT --> PIPE_INIT
    PIPE_INIT --> COMPONENTS
    COMPONENTS --> TOK
    COMPONENTS --> IMG_ENC
    
    TOK --> TXT_ENC
    IMG_ENC --> POSTFUSE
    TXT_ENC --> POSTFUSE
    
    POSTFUSE --> INIT_NOISE
    INIT_NOISE --> DENOISE
    DENOISE --> DELAYED
    DELAYED --> VAE_DEC
    VAE_DEC --> IMGS
```

**Sources:** [fastcomposer/inference.py:22-173](), [fastcomposer/pipeline.py:112-371]()

---

## Core Components

### FastComposerModel Loading

Inference begins by loading a trained model checkpoint. The model consists of multiple components that must be initialized and configured:

[fastcomposer/inference.py:45-75]()

```python
# Load base Stable Diffusion pipeline
pipe = StableDiffusionPipeline.from_pretrained(
    args.pretrained_model_name_or_path, torch_dtype=weight_dtype
)

# Load FastComposer model with trained weights
model = FastComposerModel.from_pretrained(args)
model.load_state_dict(
    torch.load(Path(args.finetuned_model_path) / ckpt_name, map_location="cpu")
)

# Replace pipeline components with FastComposer components
pipe.unet = model.unet
pipe.text_encoder = model.text_encoder
pipe.image_encoder = model.image_encoder
pipe.postfuse_module = model.postfuse_module
```

**Components loaded:**

| Component | Type | Purpose |
|-----------|------|---------|
| `text_encoder` | `FastComposerTextEncoder` | Encodes text tokens with object fusion capability |
| `image_encoder` | `FastComposerCLIPImageEncoder` | Extracts visual features from reference images |
| `postfuse_module` | `FastComposerPostfuseModule` | Fuses text and image embeddings |
| `unet` | `UNet2DConditionModel` | Denoising network for generation |
| `vae` | `AutoencoderKL` | Encodes/decodes between pixel and latent space |

**Sources:** [fastcomposer/inference.py:45-75](), [fastcomposer/model.py:1-10]()

### StableDiffusionFastCompposerPipeline

The `StableDiffusionFastCompposerPipeline` class extends the standard Stable Diffusion pipeline with FastComposer-specific functionality:

[fastcomposer/pipeline.py:16-46]()

Key additions:
- **Prompt augmentation** via `_encode_augmented_prompt()` [fastcomposer/pipeline.py:83-108]()
- **Token masking** via `_tokenize_and_mask_noun_phrases_ends()` [fastcomposer/pipeline.py:49-80]()
- **Delayed conditioning** in the `__call__()` method [fastcomposer/pipeline.py:300-307]()

**Sources:** [fastcomposer/pipeline.py:16-371]()

---

## Inference Modes

FastComposer supports multiple inference modes optimized for different use cases:

```mermaid
graph LR
    subgraph Modes["Inference Modes"]
        CLI["Command-Line Inference<br/>fastcomposer/inference.py<br/>Batch processing"]
        GRADIO["Gradio Web Demo<br/>demo/run_gradio.py<br/>Interactive exploration"]
        COG["Cog API<br/>predict.py<br/>Production deployment"]
    end
    
    subgraph Core["Shared Core"]
        PIPELINE["StableDiffusionFastCompposerPipeline<br/>pipeline.py"]
        DELAYED["stable_diffusion_call_with_references_delayed_conditioning<br/>pipeline.py:374-544"]
    end
    
    CLI --> PIPELINE
    GRADIO --> PIPELINE
    COG --> PIPELINE
    
    PIPELINE --> DELAYED
```

### Mode Comparison

| Mode | Entry Point | Use Case | Key Features |
|------|-------------|----------|--------------|
| **CLI** | `fastcomposer/inference.py` | Batch generation, evaluation | Full parameter control, scriptable |
| **Gradio** | `demo/run_gradio.py` | Interactive demo | Web UI, image upload, real-time preview |
| **Cog** | `predict.py` | Production API | Containerized, versioned, reproducible |

**Sources:** [README.md:30-50](), [fastcomposer/inference.py:1-173]()

---

## The Prompt System

FastComposer uses a special token-based prompting system to reference subjects:

### Special Token Format

The `<|image|>` token marks positions where subject identities should be injected:

```
"a <|image|> and <|image|> sitting on a couch"
         ^              ^
    subject 1      subject 2
```

### Token Processing Flow

```mermaid
graph TB
    INPUT["Input Prompt:<br/>'a &lt;|image|&gt; and &lt;|image|&gt; on beach'"]
    
    TOKENIZE["Tokenize with Special Handler<br/>_tokenize_and_mask_noun_phrases_ends()"]
    
    MASK["Create Token Mask:<br/>[F,F,T,F,F,T,F,F]<br/>T = position before &lt;|image|&gt;"]
    
    CLEAN["Clean Token IDs:<br/>Remove &lt;|image|&gt; tokens<br/>'a and on beach'"]
    
    ENCODE["Text Encoding:<br/>text_encoder(input_ids)"]
    
    FUSION["Object Fusion:<br/>postfuse_module inserts<br/>image embeddings at mask positions"]
    
    AUGMENTED["Augmented Embeddings:<br/>Text + image features combined"]
    
    INPUT --> TOKENIZE
    TOKENIZE --> MASK
    TOKENIZE --> CLEAN
    CLEAN --> ENCODE
    MASK --> FUSION
    ENCODE --> FUSION
    FUSION --> AUGMENTED
```

The mask identifies positions where image embeddings should be fused with text embeddings, enabling seamless integration of subject identity information.

**Sources:** [fastcomposer/pipeline.py:49-80](), [fastcomposer/pipeline.py:83-108]()

---

## Delayed Conditioning Strategy

A key innovation in FastComposer is **delayed conditioning**, which addresses the identity-editability tradeoff:

### Two-Phase Denoising

[fastcomposer/pipeline.py:282-307]()

```python
start_subject_conditioning_step = (1 - alpha_) * num_inference_steps

for i, t in enumerate(timesteps):
    if i <= start_subject_conditioning_step:
        # Phase 1: Text-only conditioning (layout establishment)
        current_prompt_embeds = torch.cat([null_prompt_embeds, text_prompt_embeds], dim=0)
    else:
        # Phase 2: Text+image conditioning (identity preservation)
        current_prompt_embeds = torch.cat([null_prompt_embeds, augmented_prompt_embeds], dim=0)
```

### Phase Characteristics

| Phase | Steps | Conditioning | Purpose |
|-------|-------|--------------|---------|
| **Phase 1** | 0 to `(1-alpha) * num_steps` | Text-only embeddings | Establish composition, layout, scene |
| **Phase 2** | `(1-alpha) * num_steps` to end | Text + image embeddings | Inject subject identity, preserve features |

**Parameter `alpha_`** (default: 0.7):
- Controls the merge point between phases
- Higher values (e.g., 0.8) → more identity preservation
- Lower values (e.g., 0.5) → more prompt consistency

**Sources:** [fastcomposer/pipeline.py:282-307](), [fastcomposer/pipeline.py:194-196]()

---

## Inference Workflow Detail

### Step-by-Step Execution

The following diagram maps the inference process to specific code locations:

```mermaid
graph TD
    START["Inference Start<br/>main() or __call__()"]
    
    LOAD["Load Checkpoint<br/>inference.py:49-56"]
    
    SETUP["Setup Pipeline<br/>inference.py:59-75"]
    
    PREP_DATA["Prepare Input Data<br/>inference.py:86-106"]
    
    ENC_IMG["Encode Reference Images<br/>inference.py:125-128<br/>image_encoder()"]
    
    ENC_TXT["Encode Text<br/>inference.py:130-132<br/>text_encoder()"]
    
    FUSE["Fuse Embeddings<br/>inference.py:141-146<br/>postfuse_module()"]
    
    INIT_LAT["Initialize Latents<br/>pipeline.py:271-280<br/>prepare_latents()"]
    
    LOOP["Denoising Loop<br/>pipeline.py:294-337<br/>50 iterations"]
    
    SWITCH["Check Step<br/>i <= start_subject_conditioning_step"]
    
    TEXT_ONLY["Use Text-Only Embeds<br/>pipeline.py:301-303"]
    
    AUGMENTED["Use Augmented Embeds<br/>pipeline.py:305-307"]
    
    UNET["UNet Forward<br/>pipeline.py:310-315<br/>unet()"]
    
    GUIDANCE["Apply CFG<br/>pipeline.py:318-322<br/>guidance_scale"]
    
    STEP["Scheduler Step<br/>pipeline.py:327-329<br/>scheduler.step()"]
    
    DECODE["VAE Decode<br/>pipeline.py:344<br/>decode_latents()"]
    
    OUTPUT["Output Images<br/>pipeline.py:352<br/>PIL Images"]
    
    START --> LOAD
    LOAD --> SETUP
    SETUP --> PREP_DATA
    PREP_DATA --> ENC_IMG
    PREP_DATA --> ENC_TXT
    ENC_IMG --> FUSE
    ENC_TXT --> FUSE
    FUSE --> INIT_LAT
    INIT_LAT --> LOOP
    LOOP --> SWITCH
    SWITCH -->|"Early steps"| TEXT_ONLY
    SWITCH -->|"Later steps"| AUGMENTED
    TEXT_ONLY --> UNET
    AUGMENTED --> UNET
    UNET --> GUIDANCE
    GUIDANCE --> STEP
    STEP -->|"Next iteration"| LOOP
    STEP -->|"Done"| DECODE
    DECODE --> OUTPUT
```

**Sources:** [fastcomposer/inference.py:22-173](), [fastcomposer/pipeline.py:112-371]()

---

## Key Inference Parameters

The following table summarizes critical parameters that control generation behavior:

| Parameter | Type | Default | Purpose | Defined In |
|-----------|------|---------|---------|-----------|
| `prompt` | str | Required | Text with `<|image|>` tokens | [pipeline.py:114]() |
| `reference_subject_images` | List[Image] | Required | Subject photos | [pipeline.py:132]() |
| `num_inference_steps` | int | 50 | Denoising iterations | [pipeline.py:117]() |
| `guidance_scale` | float | 7.5 | CFG strength | [pipeline.py:118]() |
| `alpha_` | float | 0.7 | Subject conditioning ratio | [pipeline.py:131]() |
| `height` / `width` | int | 512 | Output resolution | [pipeline.py:115-116]() |
| `num_images_per_prompt` | int | 1 | Batch size | [pipeline.py:120]() |
| `seed` | int | None | Random seed | [inference.py:37]() |

For comprehensive parameter documentation, see [Generation Parameters](#5.3).

**Sources:** [fastcomposer/pipeline.py:112-134](), [fastcomposer/inference.py:24-44]()

---

## Example Usage Patterns

### Basic Command-Line Inference

[README.md:38-42]()

```bash
bash scripts/run_inference.sh
```

This script executes [fastcomposer/inference.py]() with predefined arguments.

### Gradio Demo

[README.md:30-36]()

```bash
python demo/run_gradio.py \
    --finetuned_model_path model/fastcomposer/pytorch_model.bin \
    --mixed_precision "fp16"
```

Launches an interactive web interface on port 8080.

### Programmatic Usage

```python
# Load pipeline
pipe = StableDiffusionFastCompposerPipeline(...)

# Generate with delayed conditioning
images = pipe(
    prompt="a <|image|> wearing sunglasses",
    reference_subject_images=[subject_img],
    alpha_=0.7,
    guidance_scale=7.5,
    num_inference_steps=50
).images
```

**Sources:** [README.md:30-50](), [fastcomposer/pipeline.py:112-371]()

---

## Inference Data Flow

The following diagram shows how data flows through the inference pipeline:

```mermaid
graph LR
    subgraph Inputs["Input Data"]
        P["Text Prompt<br/>str"]
        R["Reference Images<br/>List[PIL.Image]"]
    end
    
    subgraph Preprocessing["Preprocessing"]
        PT["PadToSquare<br/>transforms.py"]
        TOK["CLIPTokenizer<br/>tokenizer"]
    end
    
    subgraph Encoders["Encoding Stage"]
        TE["FastComposerTextEncoder<br/>text_encoder"]
        IE["FastComposerCLIPImageEncoder<br/>image_encoder"]
        PF["FastComposerPostfuseModule<br/>postfuse_module"]
    end
    
    subgraph Denoising["Denoising Stage"]
        UN["UNet2DConditionModel<br/>unet"]
        SCH["DDPMScheduler<br/>scheduler"]
    end
    
    subgraph Decoding["Decoding Stage"]
        VAE["AutoencoderKL<br/>vae.decoder"]
    end
    
    subgraph Outputs["Output Data"]
        OUT["PIL Images<br/>512x512 RGB"]
    end
    
    P --> TOK
    R --> PT
    
    TOK --> TE
    PT --> IE
    
    TE --> PF
    IE --> PF
    
    PF --> UN
    UN --> SCH
    SCH --> UN
    
    UN --> VAE
    VAE --> OUT
```

**Sources:** [fastcomposer/inference.py:22-173](), [fastcomposer/pipeline.py:83-371]()

---

## Performance Considerations

### Memory Usage

| Configuration | Memory | Speed |
|--------------|--------|-------|
| Full precision (fp32) | ~12GB | Baseline |
| Half precision (fp16) | ~8GB | 1.5x faster |
| bfloat16 (bf16) | ~8GB | 1.5x faster |
| xformers enabled | ~6GB | 2x faster |

[fastcomposer/inference.py:61-62]()

```python
if args.enable_xformers_memory_efficient_attention:
    pipe.unet.enable_xformers_memory_efficient_attention()
```

### Speedup vs Fine-Tuning Methods

FastComposer achieves **300x-2500x speedup** compared to subject-specific fine-tuning approaches because:
- No optimization loops per subject
- No gradient computation
- Only forward passes required
- Zero extra storage for new subjects

**Sources:** [README.md:7](), [fastcomposer/inference.py:61-62]()

---

## Common Inference Patterns

### Single-Subject Generation

```
Prompt: "a <|image|> standing in a garden"
References: [subject1.jpg]
```

### Multi-Subject Generation

```
Prompt: "a <|image|> and <|image|> shaking hands"
References: [subject1.jpg, subject2.jpg]
```

The number of `<|image|>` tokens must match the number of reference images.

**Sources:** [README.md:1-7](), [fastcomposer/inference.py:99-118]()

---

## Error Handling

Common validation checks in the pipeline:

[fastcomposer/pipeline.py:227-228]()

```python
assert (prompt != None and reference_subject_images != None) or \
       (prompt_embeds != None and augmented_prompt_embeds != None), \
       "Prompt and reference subject images or prompt_embeds and augmented_prompt_embeds must be provided."
```

[fastcomposer/pipeline.py:242-244]()

```python
assert do_classifier_free_guidance
```

Classifier-free guidance must be enabled (guidance_scale > 1.0).

**Sources:** [fastcomposer/pipeline.py:216-244]()

---

## Next Steps

For more detailed information:
- **[Inference Pipeline](#5.1)**: Deep dive into the denoising loop, embedding fusion, and delayed conditioning mechanics
- **[Running Inference](#5.2)**: Command-line usage, shell scripts, and batch processing
- **[Generation Parameters](#5.3)**: Comprehensive parameter tuning guide
- **[Gradio Web Demo](#6.1)**: Interactive web interface usage
- **[Cog API Interface](#6.2)**: Production API deployment

**Sources:** [README.md:1-87](), [fastcomposer/inference.py:1-173](), [fastcomposer/pipeline.py:1-545]()

---

