<!-- source: DeepWiki mcp.deepwiki.com · repo Lightricks/LTX-Video · page 4 Advanced Topics · fetched 2026-11-19 -->

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ltx_video/models/transformers/attention.py](ltx_video/models/transformers/attention.py)
- [ltx_video/utils/skip_layer_strategy.py](ltx_video/utils/skip_layer_strategy.py)

</details>



This page covers advanced configurations, optimizations, and techniques for the LTX-Video system. It's intended for users who are already familiar with the basic usage and want to achieve better quality, performance, or customization. For basic setup and usage, see [Overview](#1) and [Usage Guide](#3).

## Spatiotemporal Guidance

Spatiotemporal Guidance (STG) is a technique that significantly improves temporal consistency and motion quality in generated videos. It works by controlling information flow through specific layers of the model to maintain coherence across frames.

```mermaid
flowchart TD
    subgraph "STG_Implementation"
        InputLatents["Input Latents"] --> Transformer3DModel["Transformer3DModel"]
        
        subgraph "BasicTransformerBlock"
            BasicTB["BasicTransformerBlock"] --> Attention["Attention"]
            Attention --> AttnProcessor2_0["AttnProcessor2_0"]
        end
        
        subgraph "SkipLayerStrategy_Enum"
            SkipLayerStrategy["SkipLayerStrategy"] --> AttentionSkip["AttentionSkip"]
            SkipLayerStrategy --> AttentionValues["AttentionValues"] 
            SkipLayerStrategy --> Residual["Residual"]
            SkipLayerStrategy --> TransformerBlock["TransformerBlock"]
        end
        
        Transformer3DModel --> BasicTB
        AttnProcessor2_0 --> |"skip_layer_strategy"| SkipLayerStrategy
        AttnProcessor2_0 --> |"skip_layer_mask"| OutputLatents["Output Latents"]
    end
```

### STG Implementation in Code

The STG system is implemented through the `SkipLayerStrategy` enum and applied in the attention mechanisms:

| Strategy | Code Location | Behavior |
|----------|---------------|----------|
| `AttentionSkip` | [ltx_video/models/transformers/attention.py:1074-1077]() | Blends attention output with input hidden states |
| `AttentionValues` | [ltx_video/models/transformers/attention.py:1080-1084]() | Blends attention output with raw attention values |
| `Residual` | [ltx_video/models/transformers/attention.py:1105-1109]() | Applied at residual connection level |
| `TransformerBlock` | [ltx_video/models/transformers/attention.py:314-319]() | Applied at the full transformer block level |

### STG Configuration Options

STG has several parameters that can be tuned for optimal results:

| Parameter | Description | Recommended Values |
|-----------|-------------|-------------------|
| `stg_scale` | Controls the strength of STG. Higher values enforce stronger temporal consistency | 1.0 for standard, 0-2.0 range |
| `stg_rescale` | Rescaling factor that fine-tunes the STG effect | 0.7 (default), 0.5-1.0 range |
| `stg_mode` | Strategy for applying STG | `attention_values` (default) |
| `stg_skip_layers` | Comma-separated list of transformer layers where STG is applied | "19" (default) |

### Implementing STG in Your Workflow

You can enable and configure STG through the inference script:

```bash
python inference.py --stg_scale 1.0 --stg_rescale 0.7 --stg_mode attention_values --stg_skip_layers 19
```

To disable STG completely, set `--stg_scale 0.0`.

Note that the distilled model (`ltxv-2b-0.9.6-distilled-04-25.safetensors`) does not require STG as it has internalized these optimizations through training.

Sources: [ltx_video/utils/skip_layer_strategy.py:1-9](), [ltx_video/models/transformers/attention.py:1072-1086](), [ltx_video/models/transformers/attention.py:314-319]()

## Performance Optimization

LTX-Video offers several methods to optimize performance based on your hardware capabilities.

```mermaid
flowchart LR
    subgraph "Performance_Optimization"
        direction TB
        User["User"] --> OptimizationChoice["Optimization Choice"]
        
        OptimizationChoice --> DistilledModel["Distilled Model"]
        OptimizationChoice --> Q8Quantization["8-bit Quantization\n(LTX-VideoQ8)"]
        OptimizationChoice --> PrecisionControl["Precision Control"]
        OptimizationChoice --> TeaCache["TeaCache"]
        OptimizationChoice --> CPUOffloading["CPU Offloading"]
        
        DistilledModel --> |"15x speedup"| Performance["Performance"]
        Q8Quantization --> |"3x speedup on ADA GPUs"| Performance
        PrecisionControl --> |"Memory efficiency"| Performance 
        TeaCache --> |"Up to 2x speedup"| Performance
        CPUOffloading --> |"Larger models on\nlimited VRAM"| Performance
    end
```

### Attention Optimization

The attention mechanism provides several optimization features:

```mermaid
flowchart TD
    subgraph "Attention_Optimization"
        Attention["Attention"] --> AttnProcessor2_0["AttnProcessor2_0"]
        
        subgraph "Flash_Attention"
            AttnProcessor2_0 --> use_tpu_flash_attention["use_tpu_flash_attention"]
            use_tpu_flash_attention --> flash_attention["flash_attention()"]
        end
        
        subgraph "Standard_Attention"
            AttnProcessor2_0 --> scaled_dot_product_attention["F.scaled_dot_product_attention"]
        end
        
        subgraph "Memory_Optimization"
            AttnProcessor2_0 --> chunked_feed_forward["_chunked_feed_forward"]
            chunked_feed_forward --> chunk_size["_chunk_size"]
        end
    end
```

### Distilled Model

The distilled model (`ltxv-2b-0.9.6-distilled-04-25.safetensors`) offers:
- 15x faster inference than the non-distilled model
- No requirement for classifier-free guidance or STG
- Support for as few as 1-8 diffusion steps (8 recommended)
- Real-time performance at 1216×704 pixels, 30 FPS on H100 GPUs

To use:
```bash
python inference.py --ckpt_path "path/to/ltxv-2b-0.9.6-distilled-04-25.safetensors" --num_inference_steps 8
```

### Precision Control

Control model precision to optimize for your hardware:

| Option | Description | When to Use |
|--------|-------------|------------|
| `bfloat16` | Default precision, good balance of speed and quality | Most use cases |
| `mixed_precision` | Uses lower precision where possible | When memory is limited |

```bash
python inference.py --precision mixed_precision
```

### CPU Offloading

For systems with limited GPU memory, inactive model components can be offloaded to CPU:

```bash
python inference.py --offload_to_cpu
```

This is automatically enabled when GPU memory is less than 30GB but can be explicitly controlled.

### Flash Attention Optimization

The system supports TPU Flash Attention for optimized performance:

| Method | Implementation | Requirements |
|--------|----------------|--------------|
| `use_tpu_flash_attention` | [ltx_video/models/transformers/attention.py:1026-1055]() | Query/key shapes divisible by 128 |
| `set_use_tpu_flash_attention()` | [ltx_video/models/transformers/attention.py:184-191]() | Propagates flag through attention layers |

### Feed-Forward Chunking

Memory usage can be optimized through chunked feed-forward processing:

```python
# Implemented in BasicTransformerBlock
self.set_chunk_feed_forward(chunk_size, dim)
```

This uses `_chunked_feed_forward` to process large sequences in smaller chunks, reducing memory requirements.

### 8-bit Model (LTX-VideoQ8)

The community-contributed LTX-VideoQ8 provides:
- Up to 3x speedup with no accuracy loss on NVIDIA ADA GPUs
- Generation of 720x480x121 videos in under a minute on RTX 4060 (8GB VRAM)
- Available via Diffusers integration

### TeaCache

TeaCache is a training-free caching approach that:
- Accelerates inference by up to 2x
- Works by leveraging timestep differences across model outputs
- Offers adjustable trade-offs between speed and quality

Sources: [ltx_video/models/transformers/attention.py:184-191](), [ltx_video/models/transformers/attention.py:1026-1055](), [ltx_video/models/transformers/attention.py:193-196]()

## Stochastic Sampling

Stochastic sampling can improve visual quality, particularly when using the distilled model. This introduces controlled randomness during the denoising process to produce more natural-looking results.

To enable:
```bash
python inference.py --stochastic_sampling
```

This can help avoid deterministic artifacts and improve detail variety in generated videos.

Sources: [inference.py:359-362](), [README.md:59]()

## VAE Noise Control

The Video Autoencoder (VAE) component has advanced controls for fine-tuning the decoding process:

```mermaid
flowchart LR
    subgraph "VAE Noise Control System"
        L["Latent Representation"] --> TD["Timestep Decoder"]
        TD --> NS["Noise Scale Application"]
        NS --> D["Decoder"]
        D --> V["Video Output"]
        
        subgraph "Configuration Parameters"
            DT["decode_timestep"] --> TD
            DNS["decode_noise_scale"] --> NS
        end
    end
```

| Parameter | Description | Default | Range |
|-----------|-------------|---------|-------|
| `decode_timestep` | Controls the timestep condition for the VAE decoder | 0.05 | 0.0-1.0 |
| `decode_noise_scale` | Amount of noise to add during decoding | 0.025 | 0.0-0.1 |

Higher values of both parameters can increase visual variety but may reduce coherence or quality.

```bash
python inference.py --decode_timestep 0.05 --decode_noise_scale 0.025
```

Sources: [inference.py:273-284](), [README.md:86-87]()

## Advanced Conditioning

LTX-Video supports sophisticated conditioning methods that allow for fine-grained control over the generation process.

```mermaid
flowchart TD
    subgraph "Conditioning System"
        P["Pipeline"]
        
        subgraph "Conditioning Items"
            direction LR
            CI1["ConditioningItem 1"] --> |"Strength, Start Frame"| M["Merged\nConditioning"]
            CI2["ConditioningItem 2"] --> |"Strength, Start Frame"| M
            CI3["ConditioningItem N"] --> |"Strength, Start Frame"| M
        end
        
        subgraph "Input Sources"
            direction TB
            I["Images"] --> CI1 & CI2
            V["Video Segments"] --> CI3
        end
        
        M --> P
        P --> O["Generated Video"]
    end
```

### Multiple Conditioning Types

You can combine different conditioning types in a single generation:

1. **Image-to-Video**: Condition on a single image at a specific frame
2. **Video Extension**: Condition on a video segment 
3. **Keyframe Animation**: Condition on multiple images at different frames
4. **Mixed Conditioning**: Combine images and video segments

### Conditioning Parameters

For each conditioning item, you can control:

| Parameter | Description |
|-----------|-------------|
| `conditioning_media_paths` | Paths to images or videos |
| `conditioning_start_frames` | Frame index where each item should be applied |
| `conditioning_strengths` | Influence strength (0.0-1.0) for each item |
| `image_cond_noise_scale` | Amount of noise to add to conditioned images (0.15 default) |

### Example: Multiple Keyframe Animation

```bash
python inference.py --prompt "A dog running in a park" \
  --conditioning_media_paths dog1.jpg dog2.jpg dog3.jpg \
  --conditioning_start_frames 0 40 80 \
  --conditioning_strengths 1.0 0.9 0.8
```

Notes:
- Input video segments must contain a multiple of 8 frames plus 1 (e.g., 9, 17, 25)
- Videos will be automatically trimmed if needed

Sources: [inference.py:688-758](), [README.md:156-166]()

## Prompt Enhancement

LTX-Video can automatically enhance brief prompts using a combination of LLM and image captioning models:

```mermaid
flowchart LR
    subgraph "Prompt Enhancement System"
        UP["User Prompt"] --> WC["Word Count Check"]
        
        WC --> |"Below threshold"| PE["Prompt Enhancement"]
        WC --> |"Above threshold"| P["Pipeline"]
        
        subgraph "Enhancement Process"
            direction TB
            IC["Image Captioning\n(For image-to-video)"] --> LM["LLM Processing"]
            UP2["User Prompt"] --> LM
            LM --> EP["Enhanced Prompt"]
        end
        
        PE --> P
        EP --> P
        
        P --> V["Generated Video"]
    end
```

### Configuration Options

| Parameter | Description | Default |
|-----------|-------------|---------|
| `prompt_enhancement_words_threshold` | Word count below which enhancement is triggered | 50 |
| `prompt_enhancer_image_caption_model_name_or_path` | Model for image captioning | "MiaoshouAI/Florence-2-large-PromptGen-v2.0" |
| `prompt_enhancer_llm_model_name_or_path` | LLM used for prompt enhancement | "unsloth/Llama-3.2-3B-Instruct" |

### How It Works

1. If your prompt is shorter than the threshold, enhancement is triggered
2. For image-to-video, the first frame is captioned using the image caption model
3. The LLM combines your prompt with the caption (if available) to generate a detailed description
4. The enhanced prompt is used for generation

To disable prompt enhancement completely, set `--prompt_enhancement_words_threshold 0`.

Sources: [inference.py:340-357](), [README.md:69](), [inference.py:413-431]()

## Custom Schedulers and Samplers

LTX-Video allows customization of the diffusion process through different schedulers and sampling strategies.

```mermaid
flowchart TD
    subgraph "LTXVideoPipeline_Scheduling"
        LTXVideoPipeline["LTXVideoPipeline"] --> RectifiedFlowScheduler["RectifiedFlowScheduler"]
        
        subgraph "RectifiedFlowScheduler_Options"
            RectifiedFlowScheduler --> Sampler["Sampler"]
            Sampler --> |"Options"| Uniform["Uniform"]
            Sampler --> |"Options"| LinearQuadratic["LinearQuadratic"]
        end
        
        RectifiedFlowScheduler --> |"Controls"| num_inference_steps["num_inference_steps"]
        RectifiedFlowScheduler --> |"Controls"| timesteps["timesteps"]
        
        subgraph "Inference_Steps_Control"
            num_inference_steps --> |"Full Model"| FullModel[">= 20 steps"]
            num_inference_steps --> |"Distilled Model"| DistilledModel["1-8 steps"]
        end
    end
```

### Scheduler Implementation

The scheduling system uses resolution-dependent shifting for optimal results:

```mermaid
flowchart LR
    subgraph "Scheduler_Architecture"
        RectifiedFlowScheduler["RectifiedFlowScheduler"] --> ResolutionShifting["Resolution-Dependent Shifting"]
        ResolutionShifting --> SD3Shifting["SD3 Shifting"]
        ResolutionShifting --> SimpleDiffusionShifting["SimpleDiffusion Shifting"]
    end
```

### Scheduler Options

The default scheduler is `RectifiedFlowScheduler`, which supports two sampling methods:

1. **Uniform**: Simple uniform noise sampling
2. **Linear-Quadratic**: More sophisticated sampling that typically yields better results

To specify a sampler:
```bash
python inference.py --sampler linear-quadratic
```

### Allowed Inference Steps

The distilled model supports specific numbers of inference steps:
- Recommended: 8 steps
- Also supported: 1, 2, 4 steps (faster but potentially lower quality)

The full model works best with 20-40 steps, with higher values generally producing better quality at the cost of longer generation time.

### Loading Custom Models

You can use custom checkpoints by specifying the path:
```bash
python inference.py --ckpt_path "/path/to/custom_model.safetensors"
```

The system will automatically load the correct configurations from the model's metadata.

Sources: [ltx_video/models/transformers/attention.py:935-1114](), [ltx_video/models/transformers/attention.py:1117-1201]()

## Integration with External Tools

### ComfyUI Integration

LTX-Video can be used with ComfyUI through the [ComfyUI-LTXVideo](https://github.com/Lightricks/ComfyUI-LTXVideo/) extension, providing a visual node-based interface for video generation workflows.

Additional functionality is available through community extensions:

#### ComfyUI-LTXTricks

This extension provides advanced techniques:
- RF-Inversion for more precise control
- RF-Edit for selective video editing
- FlowEdit for motion-aware editing
- Enhanced STG implementation
- Interpolation and precise frame controls

### Diffusers Integration

LTX-Video is integrated with Hugging Face's Diffusers library, providing a Python API for video generation:

```python
from diffusers import LTXVideoPipeline

pipeline = LTXVideoPipeline.from_pretrained("Lightricks/LTX-Video")
video = pipeline(prompt="A scenic mountain landscape").videos
```

This integration also supports the 8-bit version of the model for improved performance on compatible hardware.

Sources: [README.md:168-176](), [README.md:207-218]()

## Training and Fine-tuning

While LTX-Video comes with pre-trained models, advanced users may want to fine-tune for specific domains or styles.

### Fine-tuning Options

1. **Diffusers Integration**: The Diffusers library supports LoRA fine-tuning for LTX-Video

2. **Diffusion-Pipe**: A community-contributed training framework offering:
   - Pipeline parallelism for training across multiple GPUs
   - LoRA support for efficient fine-tuning
   - Pre-caching of latents and text embeddings
   - Training state checkpointing and resumption

These options allow for customization while requiring less computational resources than full model training.

Sources: [README.md:249-267]()

---

