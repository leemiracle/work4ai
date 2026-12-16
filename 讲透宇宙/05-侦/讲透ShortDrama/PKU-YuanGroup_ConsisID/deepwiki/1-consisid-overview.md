<!-- source: DeepWiki mcp.deepwiki.com · repo PKU-YuanGroup/ConsisID · page 1 ConsisID Overview · fetched 2026-11-12 -->

# ConsisID Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- data_preprocess/README.md

</details>



## Purpose and Scope

ConsisID is a tuning-free, DiT-based framework for identity-preserving text-to-video generation (IPT2V). It allows users to generate videos where a person's identity remains consistent throughout the sequence while adhering to textual descriptions. This document provides a high-level overview of the ConsisID system architecture, components, and workflows. For detailed information about specific components, refer to their respective wiki pages linked throughout this document.

Sources: [README.md:1-28]()

## Key Features

- Identity preservation throughout generated video sequences
- High-quality text-to-video generation with detailed prompt control
- Multiple interface options (Diffusers API, Gradio Web UI, CLI)
- Frequency decomposition for identity consistency
- Optimization techniques for faster inference
- Support for training from scratch or fine-tuning existing models

Sources: [README.md:26-28](), [README.md:126-138]()

## High-Level System Architecture

```mermaid
graph TD
    subgraph "User Interfaces"
        A["app.py: Gradio Web UI"]
        B["infer.py: CLI"]
        C["diffusers_api: ConsisIDPipeline"]
    end
    
    subgraph "Core Architecture"
        D["ConsisIDPipeline"]
        E["ConsisIDTransformer3DModel"]
        F["Face Processing Modules"]
    end
    
    subgraph "Training Infrastructure"
        G["train.py"]
        H["train_single_rank.sh"]
        I["train_multi_rank.sh"]
        J["ConsisID_Dataset"]
    end
    
    subgraph "Data Preprocessing"
        K["step0_split_transition.py"]
        L["step1_get_bbox_pose.py"]
        M["step2_split_bbox_pose.py"]
        N["step3_get_refine_track.py"]
        O["step4_get_mask.py"]
        P["step5_get_caption.py"]
        Q["step6_get_video_info.py"]
    end
    
    subgraph "Optimization Tools"
        R["TeaCache: cache_inference"]
        S["xDiT: parallel_inference"]
    end
    
    A --> D
    B --> D
    C --> D
    G --> E
    J --> G
    D --> E
    D --> F
    K --> L --> M --> N --> O --> P --> Q
    R --> D
    S --> D
```

The architecture includes user interfaces for interaction, core components for video generation, training infrastructure, a comprehensive data preprocessing pipeline, and optimization tools for inference.

Sources: [README.md:32-62](), [README.md:176-194]()

## Video Generation Process

```mermaid
sequenceDiagram
    participant User
    participant Pipeline as "ConsisIDPipeline"
    participant Face as "Face Processing"
    participant Text as "Text Encoder"
    participant Model as "ConsisIDTransformer3DModel"
    participant VAE as "AutoencoderKL"
    
    User->>Pipeline: image, prompt
    Pipeline->>Face: prepare_face_models()
    Face-->>Pipeline: face_models
    Pipeline->>Face: process_face_embeddings_infer()
    Face-->>Pipeline: id_vit_hidden, id_cond, kps_cond
    Pipeline->>Text: encode_prompt()
    Text-->>Pipeline: text_embeddings
    Pipeline->>VAE: encode(image)
    VAE-->>Pipeline: latents
    loop Each diffusion step
        Pipeline->>Model: forward(latents, text_embeddings, id_cond, id_vit_hidden)
        Model-->>Pipeline: denoised_latents
        Pipeline->>Pipeline: scheduler.step()
    end
    Pipeline->>VAE: decode(latents)
    VAE-->>Pipeline: video_frames
    Pipeline-->>User: generated video
```

This diagram illustrates the complete flow of video generation, from user inputs to final video output, showing the interaction between different components of the ConsisID system.

Sources: [README.md:80-124]()

## Core Components

### ConsisIDTransformer3DModel

The heart of the system is the `ConsisIDTransformer3DModel`, a specialized 3D diffusion transformer designed for identity-preserving video generation. Its architecture includes:

```mermaid
graph TD
    subgraph "ConsisIDTransformer3DModel"
        A["patch_embed: PatchEmbed"]
        B["time_embed: TimeEmbed"]
        C["transformer_blocks: TransformerBlock[]"]
        D["output_projection: Linear"]
        E["identity_modules"]
        
        A --> C
        B --> C
        E --> C
        C --> D
    end
    
    subgraph "identity_modules"
        E1["local_facial_extractor"]
        E2["perceiver_cross_attention"]
        
        E1 --> E2
    end
```

The model leverages specialized identity modules that extract and maintain facial features throughout the generation process. The key innovation is the frequency decomposition approach that enables consistent identity preservation.

Sources: [README.md:26-28]()

### ConsisIDPipeline

The `ConsisIDPipeline` orchestrates the entire generation process:

| Component | Role |
|-----------|------|
| Face processing | Extracts identity embeddings from reference images |
| Text encoder | Converts text prompts into embeddings |
| Transformer model | Generates video frames with identity preservation |
| VAE | Handles encoding/decoding between pixel and latent space |
| Scheduler | Controls the diffusion process |

The pipeline provides a clean interface for generating videos from reference images and text prompts.

Sources: [README.md:80-124]()

## Data Preprocessing Pipeline

ConsisID requires carefully processed training data. The preprocessing pipeline includes:

```mermaid
flowchart TD
    A["Raw Videos"] --> B["step0_split_transition.py: Scene Detection"]
    B --> C["step1_get_bbox_pose.py: Face/Head/Person Detection"]
    C --> D["step2_split_bbox_pose.py: Video Segmentation"]
    D --> E["step3_get_refine_track.py: Track ID Assignment"]
    E --> F["step4_get_mask.py: SAM2 Mask Generation"]
    F --> G["step5_get_caption.py: Qwen2-VL Captioning"]
    G --> H["step6_get_video_info.py: Metadata Collection"]
    H --> I["Processed Training Data"]
```

This pipeline transforms raw videos into structured datasets with identity tracking, segmentation masks, and detailed captions for training the model.

Sources: [data_preprocess/README.md:1-127]()

## Training System

ConsisID supports both single-GPU and multi-GPU training:

```mermaid
flowchart TD
    A["train.py"] --> B{"Training Configuration"}
    B --> C["train_single_rank.sh: Single GPU"]
    B --> D["train_multi_rank.sh: Multi-GPU"]
    
    C & D --> E["ConsisID_Dataset"]
    E --> F["Data Loading Pipeline"]
    
    C & D --> G["Model Initialization"]
    G --> H["ConsisIDTransformer3DModel"]
    G --> I["Face Models"]
    G --> J["Text Encoder"]
    G --> K["VAE"]
    
    C & D --> L["Optimization"]
    L --> M["AdamW Optimizer"]
    L --> N["Cosine LR Scheduler"]
    L --> O["Gradient Checkpointing"]
    L --> P["EMA"]
    L --> Q["LoRA"]
```

The training system supports various optimization techniques and can be configured for different hardware setups.

Sources: [README.md:282-298]()

## Inference Optimization

ConsisID provides two major optimization techniques for faster inference:

### TeaCache

TeaCache is a training-free caching approach that leverages the fluctuating differences among model outputs across timesteps. It provides a 1.6-2.7x speedup without requiring model modifications.

### xDiT Parallel Inference

xDiT enables parallel inference across multiple GPUs using techniques like:
- Multi-GPU distribution
- Ulysses Attention
- Ring Attention
- CFG Parallelism

This approach can achieve up to 3.2x speedup by efficiently distributing computation across available hardware.

Sources: [README.md:176-194]()

## Memory Requirements and Optimization

ConsisID has significant memory requirements for generating high-quality videos:

| Feature (overlay the previous) | Max Memory Allocated | Max Memory Reserved |
| ------------------------------ | -------------------- | ------------------- |
| Base configuration             | 37 GB                | 44 GB               |
| enable_model_cpu_offload       | 22 GB                | 25 GB               |
| enable_sequential_cpu_offload  | 16 GB                | 22 GB               |
| vae.enable_slicing             | 16 GB                | 22 GB               |
| vae.enable_tiling              | 5 GB                 | 7 GB                |

Various memory optimization techniques can be applied to run the model on lower-memory hardware, though they may impact generation speed and quality.

Sources: [README.md:157-174]()

## User Interfaces

ConsisID offers multiple interfaces for different use cases:

1. **Diffusers API**: Integration with the HuggingFace Diffusers library for programmatic usage
2. **Gradio Web UI** (`app.py`): User-friendly web interface with visual controls
3. **Command-Line Interface** (`infer.py`): For batch processing and automation

Sources: [README.md:80-138]()

## Related Wiki Pages

For more detailed information about specific components, refer to:
- [Core Architecture](#2) - Detailed explanation of the main components
- [ConsisIDTransformer3DModel](#2.1) - In-depth coverage of the transformer model
- [ConsisIDPipeline](#2.2) - Detailed explanation of the pipeline architecture
- [Face Processing](#2.3) - Overview of the face detection and embedding process
- [Data Preprocessing](#3) - Comprehensive guide to the data preprocessing pipeline
- [Training System](#4) - Instructions for training and fine-tuning
- [Inference](#5) - Guide for generating videos using the trained model
- [Optimization Techniques](#6) - Methods for accelerating inference

Sources: [README.md:1-357]()

---

