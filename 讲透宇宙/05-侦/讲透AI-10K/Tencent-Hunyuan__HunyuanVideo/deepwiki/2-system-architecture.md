<!-- source: DeepWiki mcp.deepwiki.com · repo Tencent-Hunyuan/HunyuanVideo · page 2 System Architecture · fetched 2026-11-19 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [hyvideo/inference.py](hyvideo/inference.py)
- [hyvideo/modules/attenion.py](hyvideo/modules/attenion.py)
- [hyvideo/modules/models.py](hyvideo/modules/models.py)

</details>



This document provides a detailed overview of the HunyuanVideo system architecture, explaining how the core components interact to generate high-quality videos from text prompts. It covers the main architectural components, data flow during inference, component relationships, and integration points. For information about the installation and setup process, see [Installation and Setup](#3).

## Core Architecture Overview

HunyuanVideo uses a modular architecture with several specialized components that work together to transform text prompts into high-quality videos. The system employs a spatial-temporally compressed latent space approach with a diffusion model at its core.

```mermaid
graph TD
    subgraph "User Interfaces"
        CLI["Command Line Interface<br/>(sample_video.py)"]
        GradioUI["Web Interface<br/>(gradio_server.py)"]
        HF["HuggingFace Integration"]
    end
    
    subgraph "Core Pipeline Component"
        Pipeline["HunyuanVideoPipeline"]
    end
    
    subgraph "Model Components"
        TextEncoder["Text Encoders<br/>(MLLM + CLIP)"]
        VAE["3D Causal VAE"]
        DiT["HYVideoDiffusionTransformer"]
        Scheduler["FlowMatchScheduler"]
    end
    
    subgraph "Optimization Features"
        FP8["FP8 Quantization"]
        MultiGPU["xDiT Multi-GPU Inference"]
        CPUOffload["CPU Offloading"]
    end
    
    CLI --> Pipeline
    GradioUI --> Pipeline
    HF --> Pipeline
    
    TextEncoder --> Pipeline
    VAE --> Pipeline
    DiT --> Pipeline
    Scheduler --> Pipeline
    
    FP8 -.-> DiT
    MultiGPU -.-> DiT
    CPUOffload -.-> Pipeline
```

Sources: [README.md:135-145](), [hyvideo/inference.py:356-447]()

The diagram above shows the main components of HunyuanVideo and their relationships. The system can be accessed through multiple interfaces: a command-line interface, a Gradio web UI, or HuggingFace integration. The HunyuanVideoPipeline ties together all the model components, including text encoders, the diffusion transformer, and the VAE. Various optimization features can be enabled to improve performance or reduce memory usage.

## Data Flow During Inference

The following sequence diagram illustrates the data flow during video generation:

```mermaid
sequenceDiagram
    participant User
    participant Interface as "Interface (CLI/Web/HF)"
    participant HVSampler as "HunyuanVideoSampler"
    participant TextEnc as "TextEncoder"
    participant DiT as "HYVideoDiffusionTransformer"
    participant Scheduler as "FlowMatchScheduler"
    participant VAE as "3D Causal VAE"
    
    User->>Interface: Text Prompt
    Interface->>HVSampler: predict(prompt, height, width, video_length, etc.)
    
    HVSampler->>TextEnc: Encode Text
    TextEnc-->>HVSampler: Text Embeddings
    
    HVSampler->>Scheduler: Initialize Schedule (flow_shift, reverse)
    
    HVSampler->>DiT: Generate Latent Representation
    
    loop For each denoising step
        DiT->>DiT: Denoising with text condition
        Scheduler->>DiT: Next timestep
    end
    
    DiT-->>HVSampler: Latent Representation
    
    HVSampler->>VAE: Decode Latents
    VAE-->>HVSampler: Video Frames
    
    HVSampler-->>Interface: Generated Video
    Interface-->>User: Video Output
```

Sources: [hyvideo/inference.py:497-673](), [README.md:136-142]()

This sequence diagram shows how user input is processed through the system:

1. A user provides a text prompt through one of the interfaces
2. The prompt is encoded into embeddings using text encoders
3. The transformer model iteratively denoises a latent representation, guided by the text embeddings
4. The final latent representation is decoded by the VAE into video frames
5. The generated video is returned to the user

## Core Components in Detail

### HunyuanVideoPipeline

The `HunyuanVideoPipeline` is the central component that orchestrates the video generation process. It coordinates between the various model components and manages the inference workflow.

```mermaid
graph TD
    subgraph "HunyuanVideoPipeline"
        init["__init__(vae, text_encoder, transformer, etc.)"]
        callFn["__call__(prompt, height, width, etc.)"]
        preprocess["_preprocess_prompt()"]
        encode["_encode_prompt()"]
        prepare["_prepare_latents()"]
        denoise["_denoise_loop()"]
        decode["_decode_latents()"]
    end
    
    subgraph "External Components"
        vae["VAE Model"]
        textEnc["Text Encoders"]
        transformer["Diffusion Transformer"]
        scheduler["Scheduler"]
    end
    
    init --> vae
    init --> textEnc
    init --> transformer
    init --> scheduler
    
    callFn --> preprocess
    preprocess --> encode
    encode --> textEnc
    encode --> prepare
    prepare --> denoise
    denoise --> transformer
    denoise --> scheduler
    denoise --> decode
    decode --> vae
```

Sources: [hyvideo/inference.py:434-446](), [README.md:136-142]()

The `HunyuanVideoPipeline` handles the entire process from preprocessing the text prompt to generating the final video. It manages model interactions, batch processing, and optimization features like CPU offloading.

### Text Encoders

HunyuanVideo utilizes two text encoders for robust text understanding:

1. **MLLM Text Encoder**: A pre-trained Multimodal Large Language Model with a decoder-only structure
2. **CLIP Text Encoder**: Provides complementary text understanding capabilities

```mermaid
graph TD
    subgraph "TextEncoder"
        encode["encode(prompt)"]
        process["process_text(tokens)"]
        hidden["get_hidden_states()"]
    end
    
    subgraph "MLLM Encoder"
        mllmTokenize["tokenize()"]
        mllmEmbed["embeddings()"]
        mllmRefiner["bidirectional_token_refiner()"]
    end
    
    subgraph "CLIP Encoder"
        clipTokenize["tokenize()"]
        clipEmbed["embeddings()"]
    end
    
    encode --> process
    process --> mllmTokenize
    process --> clipTokenize
    mllmTokenize --> mllmEmbed
    clipTokenize --> clipEmbed
    mllmEmbed --> mllmRefiner
    mllmRefiner --> hidden
    clipEmbed --> hidden
```

Sources: [README.md:160-174](), [hyvideo/inference.py:241-264]()

The text encoders convert the user's text prompt into embeddings that guide the diffusion process. The MLLM text encoder offers superior image-text alignment and complex reasoning capabilities, while CLIP provides complementary understanding.

### HYVideoDiffusionTransformer (DiT)

The transformer model is the core generative component that creates the latent representation of the video:

```mermaid
graph TD
    subgraph "HYVideoDiffusionTransformer"
        input["Input: Noise + Timestep + Text Embedding"]
        dualStream["Dual-Stream Blocks"]
        singleStream["Single-Stream Blocks"]
        output["Output: Denoised Latent"]
    end
    
    subgraph "Dual-Stream"
        videoTokens["Video Tokens"]
        textTokens["Text Tokens"]
        videoAttn["Video Self-Attention"]
        textAttn["Text Self-Attention"]
    end
    
    subgraph "Single-Stream"
        concat["Concatenated Tokens"]
        crossAttn["Cross-Modal Attention"]
    end
    
    input --> dualStream
    dualStream --> videoTokens
    dualStream --> textTokens
    videoTokens --> videoAttn
    textTokens --> textAttn
    videoAttn --> singleStream
    textAttn --> singleStream
    singleStream --> concat
    concat --> crossAttn
    crossAttn --> output
```

Sources: [README.md:158-163](), [hyvideo/inference.py:63-100]()

The HYVideoDiffusionTransformer employs a "Dual-stream to Single-stream" architecture:

1. In the dual-stream phase, video and text tokens are processed independently through multiple Transformer blocks
2. In the single-stream phase, the tokens are concatenated and processed together, allowing for effective multimodal information fusion
3. This design captures complex interactions between visual and semantic information

### 3D Causal VAE

The 3D Variational Autoencoder (VAE) compresses and decompresses video data:

```mermaid
graph LR
    subgraph "3D Causal VAE"
        encoder["Encoder (for training)"]
        decoder["Decoder (for inference)"]
    end
    
    subgraph "Input/Output"
        pixels["Pixel Space<br/>(h × w × frames × channels)"]
        latents["Latent Space<br/>(h/8 × w/8 × frames/4 × 16)"]
    end
    
    pixels --> encoder
    encoder --> latents
    latents --> decoder
    decoder --> pixels
```

Sources: [README.md:168-172](), [hyvideo/inference.py:207-214]()

The 3D VAE uses CausalConv3D to compress videos in both spatial and temporal dimensions:
- Temporal compression: 4x
- Spatial compression: 8x
- Channel compression: 16x

During inference, only the decoder part is used to convert the latent representation generated by the diffusion model back into pixel-space video frames.

### FlowMatchScheduler

The scheduler manages the denoising process:

```mermaid
graph TD
    subgraph "FlowMatchScheduler"
        init["__init__(shift, reverse, solver)"]
        setTimesteps["set_timesteps(num_steps)"]
        step["step(model_output, timestep, sample)"]
    end
    
    init --> setTimesteps
    setTimesteps --> step
```

Sources: [hyvideo/inference.py:423-432](), [hyvideo/inference.py:611-616]()

The `FlowMatchScheduler` implements a flow-matching algorithm for the diffusion process. It controls parameters like:
- `flow_shift`: Controls the distribution of sampling steps
- `reverse`: Whether to reverse the sampling direction
- `solver`: The numerical solver to use for ODE solution

## Optimization Techniques

HunyuanVideo incorporates several optimization techniques to improve performance and reduce memory requirements:

### FP8 Quantization

FP8 quantization reduces memory usage by converting model weights to 8-bit floating-point format:

```mermaid
graph TD
    original["Original FP16/FP32 Weights"]
    fp8["FP8 Quantized Weights"]
    mapping["Weight Scale Map"]
    
    convert["convert_fp8_linear()"]
    inference["Inference with FP8"]
    
    original --> convert
    convert --> fp8
    convert --> mapping
    fp8 --> inference
    mapping --> inference
```

Sources: [README.md:444-471](), [hyvideo/inference.py:200-201]()

FP8 quantization saves approximately 10GB of GPU memory with minimal impact on generation quality.

### Multi-GPU Inference with xDiT

HunyuanVideo supports parallel inference across multiple GPUs using xDiT:

```mermaid
graph TD
    subgraph "Parallel Configuration"
        ulysses["ulysses_degree (Sequence Parallelism)"]
        ring["ring_degree (Ring Parallelism)"]
    end
    
    subgraph "Parallel Implementation"
        init["initialize_model_parallel()"]
        parallelize["parallelize_transformer()"]
        forward["new_forward() with Parallel Processing"]
        gather["all_gather() Results"]
    end
    
    subgraph "Performance"
        oneGPU["1 GPU: 1904s"]
        twoGPU["2 GPUs: 934s (2.04x)"]
        fourGPU["4 GPUs: 514s (3.70x)"]
        eightGPU["8 GPUs: 338s (5.64x)"]
    end
    
    ulysses --> init
    ring --> init
    init --> parallelize
    parallelize --> forward
    forward --> gather
    
    gather --> oneGPU
    gather --> twoGPU
    gather --> fourGPU
    gather --> eightGPU
```

Sources: [README.md:360-440](), [hyvideo/inference.py:40-105](), [hyvideo/inference.py:156-181]()

The multi-GPU implementation:
1. Uses Unified Sequence Parallelism (USP) to distribute computation
2. Splits the video sequence across GPUs for parallel processing
3. Gathers results from all GPUs for the final output
4. Provides significant speedups, with up to 5.64x faster inference on 8 GPUs

### CPU Offloading

CPU offloading moves model components to CPU when not in use to reduce GPU memory usage:

```mermaid
graph TD
    enable["enable_sequential_cpu_offload()"]
    load["Load Component to GPU"]
    process["Process Data"]
    offload["Offload Component to CPU"]
    next["Move to Next Component"]
    
    enable --> load
    load --> process
    process --> offload
    offload --> next
    next --> load
```

Sources: [hyvideo/inference.py:443-446]()

This technique is particularly useful for high-resolution video generation, as it reduces peak GPU memory usage.

## User Interface Integration

HunyuanVideo provides multiple interfaces for users to interact with the system:

### Command Line Interface

```mermaid
graph TD
    sample["sample_video.py"]
    args["Parse Arguments"]
    load["Load Models & Initialize HunyuanVideoSampler"]
    predict["predict(prompt, height, width, etc.)"]
    save["Save Result"]
    
    sample --> args
    args --> load
    load --> predict
    predict --> save
```

Sources: [README.md:319-340]()

The command-line interface provides flexibility and control over all generation parameters.

### Gradio Web Interface

```mermaid
graph TD
    gradio["gradio_server.py"]
    ui["Create Gradio UI"]
    inference["Initialize HunyuanVideoSampler"]
    process["Process User Inputs"]
    generate["Generate Video"]
    display["Display Results"]
    
    gradio --> ui
    ui --> inference
    ui --> process
    process --> generate
    generate --> display
```

Sources: [README.md:335-340]()

The Gradio web interface provides a user-friendly way to interact with the model through a browser.

## Memory Requirements and Scaling

Different configurations of HunyuanVideo require different amounts of GPU memory:

| Resolution | Video Length | Frames | GPU Memory (Single GPU) | GPU Memory (FP8) |
|------------|--------------|--------|-------------------------|------------------|
| 720x1280   | 5.4s         | 129    | ~60GB                   | ~50GB            |
| 544x960    | 5.4s         | 129    | ~45GB                   | ~35GB            |

Sources: [README.md:218-235]()

For multi-GPU inference, the memory requirement per GPU is approximately reduced by a factor of N, where N is the number of GPUs used.

## Supported Resolution Configurations

HunyuanVideo supports various aspect ratios and resolutions:

| Resolution Class | 9:16 Aspect Ratio | 16:9 Aspect Ratio | 4:3 Aspect Ratio | 3:4 Aspect Ratio | 1:1 Aspect Ratio |
|------------------|-------------------|-------------------|------------------|------------------|------------------|
| 540p             | 544x960x129f      | 960x544x129f      | 624x832x129f     | 832x624x129f     | 720x720x129f     |
| 720p (recommended) | 720x1280x129f     | 1280x720x129f     | 1104x832x129f    | 832x1104x129f    | 960x960x129f     |

Sources: [README.md:310-318]()

The system uses dimension alignment to ensure optimal processing by the underlying models.

## Conclusion

HunyuanVideo's architecture provides a robust framework for high-quality video generation from text prompts. Its modular design allows for flexible deployment across different hardware configurations and use cases. The system effectively balances generation quality with practical performance considerations through various optimization techniques.

For more details on how to use the system, see [Basic Usage](#4).

---

