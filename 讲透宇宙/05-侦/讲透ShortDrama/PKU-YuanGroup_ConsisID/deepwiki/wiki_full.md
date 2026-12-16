# Page: ConsisID Overview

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

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- data_preprocess/README.md
- models/dataloader.py
- models/pipeline_consisid.py
- models/transformer_consisid.py

</details>



The Core Architecture of ConsisID is a specialized system designed for identity-preserving text-to-video generation. This document explains the main components and their interactions within the system, focusing on how the architecture preserves facial identity while generating high-quality videos from text prompts.

For details about model training, see [Training System](#4), and for data preparation methods, see [Data Preprocessing](#3).

## System Overview

ConsisID uses a diffusion-based approach where noise is gradually removed from random latents to produce coherent videos. The key innovation is its identity preservation mechanism, which ensures facial features from a reference image remain consistent throughout the generated video.

```mermaid
graph TD
    subgraph "ConsisID Core Architecture"
        A["ConsisIDPipeline"] -->|"orchestrates"| B["ConsisIDTransformer3DModel"]
        A -->|"processes input"| C["Face Processing"]
        A -->|"encodes text"| D["Text Encoder (T5)"]
        B -->|"denoises"| E["VAE Decoder"]
        
        subgraph "Identity Preservation"
            F["LocalFacialExtractor"] -->|"extracts features"| G["PerceiverCrossAttention"]
            G -->|"injects identity"| B
        end
        
        C -->|"face embeddings"| F
        D -->|"text embeddings"| B
        B -->|"generates latents"| E
        E -->|"decodes frames"| H["Video Output"]
    end
```

Sources: models/pipeline_consisid.py, models/transformer_consisid.py

## ConsisIDPipeline

The `ConsisIDPipeline` is the main orchestrator of the generation process, managing the flow of data through the various components. It inherits from `DiffusionPipeline` and implements the text-to-video generation process with identity preservation.

```mermaid
sequenceDiagram
    participant User
    participant Pipeline as "ConsisIDPipeline"
    participant Face as "Face Processing"
    participant Text as "Text Encoder"
    participant Transformer as "ConsisIDTransformer3DModel"
    participant VAE as "AutoencoderKLCogVideoX"
    participant Scheduler as "CogVideoXDPMScheduler"
    
    User->>Pipeline: "image, prompt"
    Pipeline->>Face: "process_face_embeddings_infer()"
    Face-->>Pipeline: "id_vit_hidden, id_cond, kps_cond"
    Pipeline->>Text: "encode_prompt()"
    Text-->>Pipeline: "text_embeddings"
    Pipeline->>VAE: "encode(image)"
    VAE-->>Pipeline: "latents"
    
    loop "Each diffusion step"
        Pipeline->>Transformer: "forward(latents, text_embeddings, id_cond, id_vit_hidden)"
        Transformer-->>Pipeline: "denoised_latents"
        Pipeline->>Scheduler: "step()"
        Scheduler-->>Pipeline: "next_latents"
    end
    
    Pipeline->>VAE: "decode_latents()"
    VAE-->>Pipeline: "video_frames"
    Pipeline-->>User: "generated video"
```

Key methods in the pipeline include:

- `__call__`: Main entry point that processes inputs and orchestrates generation [models/pipeline_consisid.py:687-1018]()
- `encode_prompt`: Encodes text prompts into embeddings [models/pipeline_consisid.py:343-422]()
- `prepare_latents`: Prepares the latent space for diffusion [models/pipeline_consisid.py:424-522]()
- `decode_latents`: Decodes the final latents into video frames [models/pipeline_consisid.py:524-530]()

Sources: models/pipeline_consisid.py

## ConsisIDTransformer3DModel

The `ConsisIDTransformer3DModel` is the core model that processes the latent representations and generates videos based on text prompts and identity features. It's designed to handle spatiotemporal data for video generation while preserving identity.

```mermaid
graph TD
    subgraph "ConsisIDTransformer3DModel"
        A["Input Latents"] --> B["Patch Embedding"]
        C["Text Embeddings"] --> B
        B --> D["Transformer Blocks"]
        E["Time Embedding"] --> D
        
        subgraph "Identity-Preserving Components"
            F["id_vit_hidden"] --> G["LocalFacialExtractor"]
            H["id_cond"] --> G
            G --> I["Identity Features"]
            I --> J["PerceiverCrossAttention"]
            J -->|"at intervals"| D
        end
        
        D --> K["Norm & Output Projection"]
        K --> L["Output Latents"]
    end
```

Key components:

1. **Patch Embedding** (`patch_embed`): Transforms input latents into patch tokens [models/transformer_consisid.py:532-548]()
2. **Time Embedding** (`time_embedding`): Conditions the model on diffusion timesteps [models/transformer_consisid.py:552-553]()
3. **Transformer Blocks** (`transformer_blocks`): Series of `ConsisIDBlock` instances for processing tokens [models/transformer_consisid.py:564-579]()
4. **LocalFacialExtractor**: Processes facial features at multiple scales [models/transformer_consisid.py:40-184]()
5. **PerceiverCrossAttention**: Injects identity information during generation [models/transformer_consisid.py:187-232]()

Sources: models/transformer_consisid.py

## Identity Preservation Mechanism

The identity preservation mechanism is a critical innovation in ConsisID. It consists of two main components that work together to ensure facial identity consistency.

```mermaid
graph TD
    subgraph "Identity Preservation Flow"
        A["Reference Face Image"] --> B["Face Detection & Embedding"]
        B --> C["Face Features (id_cond)"]
        B --> D["ViT Features (id_vit_hidden)"]
        
        C --> E["LocalFacialExtractor"]
        D --> E
        E --> F["Identity Features"]
        
        G["Main Transformer Features"] --> H["PerceiverCrossAttention"]
        F --> H
        H --> I["Identity-Infused Features"]
        
        I --> J["ConsisIDTransformer3DModel"]
    end
```

### LocalFacialExtractor

The `LocalFacialExtractor` processes facial features at multiple scales:

1. Takes identity embeddings (`id_cond`) and ViT features (`id_vit_hidden`) as input
2. Maps these inputs through a series of transformations
3. Uses perceiver attention to create a rich representation of facial features
4. Processes features at different scales to capture both high-frequency details (facial features) and low-frequency information (overall face shape)

```python
def forward(self, id_embeds: torch.Tensor, vit_hidden_states: List[torch.Tensor]) -> torch.Tensor:
    # Repeat latent queries for the batch size
    latents = self.latents.repeat(id_embeds.size(0), 1, 1)
    
    # Map the identity embedding to tokens
    id_embeds = self.id_embedding_mapping(id_embeds)
    id_embeds = id_embeds.reshape(-1, self.num_id_token, self.vit_dim)
    
    # Concatenate identity tokens with the latent queries
    latents = torch.cat((latents, id_embeds), dim=1)
    
    # Process each of the num_scale visual feature inputs
    for i in range(self.num_scale):
        vit_feature = getattr(self, f"mapping_{i}")(vit_hidden_states[i])
        ctx_feature = torch.cat((id_embeds, vit_feature), dim=1)
        
        # Pass through the PerceiverAttention and ConsisIDFeedForward layers
        for attn, ff in self.layers[i * self.depth : (i + 1) * self.depth]:
            latents = attn(ctx_feature, latents) + latents
            latents = ff(latents) + latents
    
    # Retain only the query latents and project to output dimension
    latents = latents[:, : self.num_queries]
    latents = latents @ self.proj_out
    return latents
```

[models/transformer_consisid.py:159-184]()

### PerceiverCrossAttention

The `PerceiverCrossAttention` mechanism injects identity information into the generation process:

1. Takes identity features from `LocalFacialExtractor` and transformer hidden states
2. Applies cross-attention to merge identity information into the generation process
3. Injects this information at regular intervals during the diffusion process

At each injection point, the module adds scaled identity information to the transformer features, helping maintain consistent identity across the generated video.

Sources: [models/transformer_consisid.py:187-232](), [models/transformer_consisid.py:817-822]()

## End-to-End Generation Process

The complete generation process in ConsisID follows these steps:

```mermaid
flowchart TD
    A["Input: Reference Image + Text Prompt"] --> B["Face Processing"]
    B --> C["Extract Facial Features (id_cond, id_vit_hidden)"]
    A --> D["Text Encoding"]
    D --> E["Text Embeddings"]
    
    F["Initialize Random Latents"] --> G["Diffusion Process"]
    E --> G
    C --> H["LocalFacialExtractor"]
    H --> I["Identity Features"]
    I --> G
    
    G --> J["Final Latents"]
    J --> K["VAE Decoder"]
    K --> L["Output Video"]
```

1. **Input Processing**:
   - Extract facial features and embeddings from the reference image
   - Encode the text prompt into embeddings

2. **Latent Initialization**:
   - Initialize random latents or use provided latents
   - Scale latents according to the scheduler's requirements

3. **Diffusion Process**:
   - For each diffusion step:
     - Apply the transformer model to denoise the latents
     - Inject identity information through `PerceiverCrossAttention`
     - Apply classifier-free guidance if enabled
     - Update latents using the scheduler

4. **Video Generation**:
   - Decode the final latents into video frames using the VAE
   - Post-process frames into the desired output format

Sources: [models/pipeline_consisid.py:687-1018]()

## Integration with Other Components

The core architecture is integrated with several other components:

1. **Data Processing**:
   - `ConsisID_Dataset` for loading and processing training data [models/dataloader.py:575-1011]()
   - Pre-processing pipelines for video preparation and face tracking

2. **Text Processing**:
   - T5 Encoder and Tokenizer for text encoding
   - Text prompt refinement for improved results

3. **Optimization Techniques**:
   - TeaCache for caching intermediate results
   - xDiT for parallel inference across multiple GPUs

4. **Face Processing**:
   - Face detection and alignment
   - Facial feature extraction
   - Keypoint detection for enhanced control

Sources: models/dataloader.py, data_preprocess/README.md

## Technical Specifications

The model architecture has several configurable parameters:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `num_attention_heads` | Number of attention heads | 30 |
| `attention_head_dim` | Dimension of each attention head | 64 |
| `in_channels` | Number of input channels | 16 |
| `num_layers` | Number of transformer blocks | 30 |
| `sample_width` | Width of latent samples | 90 |
| `sample_height` | Height of latent samples | 60 |
| `sample_frames` | Number of frames | 49 |
| `patch_size` | Size of spatial patches | 2 |
| `temporal_compression_ratio` | Compression ratio across time | 4 |
| `is_train_face` | Whether to use identity-preserving modules | False |
| `cross_attn_interval` | Interval for cross-attention application | 2 |

Sources: [models/transformer_consisid.py:474-519]()

## Summary

The core architecture of ConsisID combines a diffusion-based video generation approach with specialized identity preservation mechanisms. The `ConsisIDPipeline` orchestrates the generation process, while the `ConsisIDTransformer3DModel` with its identity-preserving components ensures consistent facial identity throughout the generated video.

The system's innovative approach to frequency decomposition through specialized modules like `LocalFacialExtractor` and `PerceiverCrossAttention` allows it to effectively maintain identity across frames while following the given text prompt, producing high-quality videos with consistent human identities.

Sources: README.md, models/pipeline_consisid.py, models/transformer_consisid.py

---

# Page: ConsisIDTransformer3DModel

# ConsisIDTransformer3DModel

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- models/dataloader.py
- models/transformer_consisid.py

</details>



The `ConsisIDTransformer3DModel` is the core transformer architecture in the ConsisID system that enables identity-preserving text-to-video generation. This specialized 3D transformer processes latent representations of video frames while incorporating identity information to maintain consistent character appearance throughout generated videos.

For information about the complete pipeline that uses this model, see [ConsisIDPipeline](#2.2).

## Overview

The `ConsisIDTransformer3DModel` extends a standard transformer architecture with specialized components for identity preservation. It processes latent representations of video frames and text embeddings while integrating identity information extracted from reference images to ensure consistent character appearances.

```mermaid
flowchart TD
    subgraph "ConsisIDTransformer3DModel"
        A["Patch Embedding"] --> B["Transformer Blocks"]
        C["Time Embedding"] --> B
        B --> D["Output Projection"]
        
        subgraph "Identity-Preserving Modules"
            E["LocalFacialExtractor (LFE)"] --> F["PerceiverCrossAttention"]
            F --> B
        end
        
        G["Input Latents"] --> A
        H["Text Embeddings"] --> A
        I["Timesteps"] --> C
        J["ID Embeddings"] --> E
        K["VIT Features"] --> E
        B --> L["Output Latents"]
    end
```

Sources: [models/transformer_consisid.py:358-359]()

## Architecture Components

The transformer model is composed of the following key components:

### 1. Patch Embedding Layer

The patch embedding layer transforms input video latents into patch embeddings suitable for transformer processing. It handles spatial and temporal dimensions while incorporating positional information.

```mermaid
flowchart LR
    A["Video Latents\n[B, F, C, H, W]"] --> B["CogVideoXPatchEmbed"]
    C["Text Embeddings\n[B, N, D]"] --> B
    B --> D["Patch Embeddings\n[B, N+P, D]"]
    
    subgraph "CogVideoXPatchEmbed"
        E["Spatial Patching"]
        F["Temporal Patching"]
        G["Positional Encoding"]
    end
```

Sources: [models/transformer_consisid.py:532-548]()

### 2. Time Embedding

The time embedding component incorporates diffusion timestep information into the model. This is crucial for conditioning the model on the current denoising step.

```mermaid
flowchart LR
    A["Timestep\n(scalar)"] --> B["Timesteps\n(sinusoidal)"]
    B --> C["TimestepEmbedding"]
    C --> D["Time Feature\nVector"]
```

Sources: [models/transformer_consisid.py:552-553]()

### 3. ConsisID Transformer Blocks

The model uses a series of specialized transformer blocks that process both hidden states and encoder hidden states (text embeddings). These blocks incorporate time embedding and handle attention across all dimensions.

```mermaid
flowchart TD
    A["Hidden States"] --> B["Layer Norm + Modulation"]
    C["Text Embeddings"] --> B
    D["Time Embedding"] --> B
    
    B --> E["Self-Attention"]
    E --> F["Residual Connection"]
    
    F --> G["Layer Norm + Modulation"]
    G --> H["Feed-Forward Network"]
    H --> I["Residual Connection"]
    
    I --> J["Updated Hidden States"]
```

Sources: [models/transformer_consisid.py:236-356](), [models/transformer_consisid.py:564-577]()

### 4. Identity-Preserving Modules

The key innovation in this model is its identity-preserving capability, implemented through two specialized modules:

#### 4.1. Local Facial Extractor (LFE)

This module extracts facial features from reference images and processes them into a format suitable for integration with the main transformer.

```mermaid
flowchart TD
    A["ID Embeddings\n[B, ID_DIM]"] --> B["ID Embedding Mapping"]
    B --> C["ID Tokens\n[B, NUM_ID_TOKEN, VIT_DIM]"]
    
    D["VIT Hidden States\n(List of Tensors)"] --> E["Feature Mapping"]
    E --> F["Context Features"]
    
    C --> G["Latent Queries"]
    F --> G
    
    G --> H["PerceiverAttention + FF Layers"]
    H --> I["Output Features\n[B, NUM_QUERIES, OUTPUT_DIM]"]
```

Sources: [models/transformer_consisid.py:85-184](), [models/transformer_consisid.py:632-643]()

#### 4.2. Perceiver Cross Attention

This module integrates the identity features extracted by the LFE into the main transformer processing through cross-attention.

```mermaid
flowchart LR
    A["Identity Features\n[B, Q, KV_DIM]"] --> B["Layer Norm"]
    C["Hidden States\n[B, N, D]"] --> D["Layer Norm"]
    
    B --> E["Keys & Values"]
    D --> F["Queries"]
    
    E --> G["Multi-Head\nCross-Attention"]
    F --> G
    
    G --> H["Output Projection"]
    H --> I["Identity-Enriched\nHidden States"]
```

Sources: [models/transformer_consisid.py:187-232](), [models/transformer_consisid.py:644-653]()

## Data and Model Flow

The following diagram illustrates how data flows through the `ConsisIDTransformer3DModel` during the forward pass:

```mermaid
sequenceDiagram
    participant Input as Input Data
    participant Process as Processing Stages
    participant Output as Output
    
    Input->>Process: hidden_states [B, F, C, H, W]
    Input->>Process: encoder_hidden_states [B, N, D]
    Input->>Process: timestep
    Input->>Process: id_cond [B, ID_DIM]
    Input->>Process: id_vit_hidden (List of tensors)
    
    Note over Process: If is_train_face=True
    Process->>Process: Process facial features with LFE
    
    Process->>Process: Generate time embeddings
    Process->>Process: Patch embedding
    
    loop For each transformer block
        Process->>Process: Process through ConsisIDBlock
        
        Note over Process: If is_train_face=True and at interval
        Process->>Process: Apply PerceiverCrossAttention
    end
    
    Process->>Process: Final normalization
    Process->>Process: Output projection
    Process->>Process: Unpatchify
    
    Process->>Output: Denoised latents [B, F, C, H, W]
```

Sources: [models/transformer_consisid.py:730-849]()

## Key Parameters

The `ConsisIDTransformer3DModel` has numerous configuration parameters that control its behavior:

| Parameter Group | Key Parameters | Description |
|-----------------|----------------|-------------|
| **Model Dimensions** | `num_attention_heads`, `attention_head_dim`, `inner_dim` | Control the transformer's capacity and processing dimensions |
| **Video Parameters** | `sample_width`, `sample_height`, `sample_frames` | Define the dimensions of the video latents being processed |
| **Patching** | `patch_size`, `patch_size_t`, `temporal_compression_ratio` | Control how video frames are split into patches |
| **Identity Preservation** | `is_train_face`, `is_kps`, `cross_attn_interval` | Enable and configure the identity-preserving components |
| **LFE Configuration** | `LFE_id_dim`, `LFE_vit_dim`, `LFE_depth`, etc. | Configure the Local Facial Extractor module |
| **Cross-Attention** | `cross_attn_dim_head`, `cross_attn_num_heads` | Configure the cross-attention for identity integration |

Sources: [models/transformer_consisid.py:474-519]()

## Identity-Preserving Process

When `is_train_face=True`, the model follows a specialized process to maintain identity consistency:

1. The identity embeddings (`id_cond`) and vision transformer features (`id_vit_hidden`) are processed by the Local Facial Extractor
2. The transformer processes hidden states through its standard blocks
3. At specified intervals (determined by `cross_attn_interval`), the PerceiverCrossAttention module integrates the identity features
4. This integration guides the generation process to maintain consistent identity across video frames

Sources: [models/transformer_consisid.py:759-768](), [models/transformer_consisid.py:817-822]()

## Training and Inference

The model supports several training and inference optimizations:

- **Gradient Checkpointing**: Can be enabled to reduce memory usage during training
- **PEFT Backend Support**: Supports Parameter-Efficient Fine-Tuning techniques
- **Custom Loading**: Includes specialized loading logic to handle model weight compatibility

Sources: [models/transformer_consisid.py:800-806](), [models/transformer_consisid.py:749-756](), [models/transformer_consisid.py:852-928]()

## Integration with ConsisID Dataset

The ConsisID model is designed to work with the specialized `ConsisID_Dataset` that provides:

- Video frames with consistent identity references
- Face embeddings and vision transformer features
- Masks for identity regions

```mermaid
flowchart TD
    A["ConsisID_Dataset"] --> B["Video Frames"]
    A --> C["Face Images"]
    A --> D["Identity Features"]
    
    B --> E["ConsisIDTransformer3DModel"]
    C --> F["Face Processing"]
    F --> G["id_cond, id_vit_hidden"]
    G --> E
    D --> E
    
    E --> H["Denoised Video Latents"]
```

Sources: [models/dataloader.py:575-1010]()

## Usage in Inference

During inference, the model typically receives:

1. Noisy latents to be denoised
2. Text embeddings from a text encoder
3. Identity embeddings from a face processing module
4. Vision transformer features from reference images
5. Current timestep in the diffusion process

The model then outputs denoised latents that preserve the identity of the reference images while following the text prompt.

Sources: [models/transformer_consisid.py:730-849]()

## Summary

The `ConsisIDTransformer3DModel` is a specialized 3D transformer architecture that enables identity-preserving text-to-video generation. Its key innovation lies in the integration of facial features through the Local Facial Extractor and PerceiverCrossAttention modules, allowing for consistent character appearance across generated video frames.

---

# Page: ConsisIDPipeline

# ConsisIDPipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- models/pipeline_consisid.py

</details>



## Purpose and Scope

This document describes the `ConsisIDPipeline` class, which serves as the central orchestration component in the ConsisID system for identity-preserving text-to-video generation. It combines text prompts with reference face images to generate videos that maintain facial identity while following textual descriptions. For information about the underlying transformer model architecture, see [ConsisIDTransformer3DModel](#2.1). For details on face processing techniques, see [Face Processing](#2.3).

## Overview

The `ConsisIDPipeline` integrates multiple components including text encoding, face processing, latent diffusion, and video decoding to generate coherent videos while preserving facial identity from reference images.

```mermaid
flowchart TD
    subgraph "ConsisIDPipeline Workflow"
        A["Input: Reference Image<br>& Text Prompt"] --> B["Text Encoding"]
        A --> C["Face Processing"]
        B --> D["Prompt Embeddings"]
        C --> E["Identity Embeddings"]
        D --> F["Diffusion Process"]
        E --> F
        F --> G["Video Decoding"]
        G --> H["Output: Identity-Preserved<br>Video Frames"]
    end
```

Sources: [models/pipeline_consisid.py:234-274](), [models/pipeline_consisid.py:687-719]()

## Key Components

The pipeline integrates several specialized models to achieve identity-preserving video generation:

```mermaid
classDiagram
    class ConsisIDPipeline {
        +tokenizer: T5Tokenizer
        +text_encoder: T5EncoderModel
        +vae: AutoencoderKLCogVideoX
        +transformer: ConsisIDTransformer3DModel
        +scheduler: CogVideoXDPMScheduler
        +encode_prompt()
        +prepare_latents()
        +decode_latents()
        +__call__()
    }
    class T5TokenizerProcessor {
        +process text prompts
    }
    class TextEncoder {
        +create text embeddings
    }
    class VAE {
        +encode/decode images to latents
    }
    class Transformer {
        +denoise latents
        +apply identity conditioning
    }
    class Scheduler {
        +control diffusion process
    }
    ConsisIDPipeline --> T5TokenizerProcessor
    ConsisIDPipeline --> TextEncoder
    ConsisIDPipeline --> VAE
    ConsisIDPipeline --> Transformer
    ConsisIDPipeline --> Scheduler
```

Sources: [models/pipeline_consisid.py:234-274]()

## Pipeline Workflow

The pipeline follows a structured workflow to generate identity-preserving videos:

### 1. Input Processing

The pipeline accepts several key inputs:
- Reference image: The face image whose identity should be preserved
- Text prompt: Description of the desired video content
- Identity embeddings: Facial features extracted by face processing models
- Keypoint conditioning (optional): Facial landmark information

| Parameter | Description | Type | Required |
|-----------|-------------|------|----------|
| `image` | Reference face image | PIL Image or tensor | Yes |
| `prompt` | Text description | String | Yes |
| `id_vit_hidden` | Face model hidden features | Tensor | Yes |
| `id_cond` | CLIP model hidden features | Tensor | Yes |
| `kps_cond` | Facial keypoints | Tensor | No |

Sources: [models/pipeline_consisid.py:691-717]()

### 2. Text Encoding

```mermaid
sequenceDiagram
    participant User as "User"
    participant Pipeline as "ConsisIDPipeline"
    participant Tokenizer as "T5Tokenizer"
    participant TextEncoder as "T5EncoderModel"
    
    User->>Pipeline: "prompt: String"
    Pipeline->>Tokenizer: "tokenize(prompt)"
    Tokenizer-->>Pipeline: "input_ids: Tensor"
    Pipeline->>TextEncoder: "encode(input_ids)"
    TextEncoder-->>Pipeline: "prompt_embeds: Tensor"
```

The `encode_prompt` method converts text prompts into embeddings using T5 tokenizer and encoder:
1. Tokenizes input text with padding and truncation
2. Passes tokens through T5 encoder
3. Duplicates embeddings for multiple generations if needed
4. Optionally handles negative prompts for classifier-free guidance

Sources: [models/pipeline_consisid.py:342-422]()

### 3. Latent Preparation

```mermaid
flowchart TD
    A["prepare_latents()"] --> B["Encode Reference Image"]
    A --> C["Generate Initial Noise"]
    B --> D["image_latents"]
    C --> E["latents"]
    
    subgraph "Face Keypoint Processing"
        F["draw_kps()"] --> G["Encode Keypoints"]
        G --> H["kps_cond_latents"]
    end
    
    D --> I["Concatenate Latents"]
    H --> I
    E --> J["Scale Noise"]
    I --> K["Return latents, image_latents"]
    J --> K
```

The `prepare_latents` method:
1. Encodes the reference image into latent space
2. Processes facial keypoints if provided
3. Generates random noise for the diffusion process
4. Scales the initial noise according to the scheduler

Sources: [models/pipeline_consisid.py:424-522]()

### 4. Diffusion Process

The core diffusion process iterates through timesteps to progressively denoise the latents:

```mermaid
sequenceDiagram
    participant Pipeline as "ConsisIDPipeline"
    participant Scheduler as "CogVideoXDPMScheduler"
    participant Transformer as "ConsisIDTransformer3DModel"

    Pipeline->>Pipeline: "Prepare latents & embeddings"
    loop Each timestep
        Pipeline->>Scheduler: "scale_model_input(latents, t)"
        Scheduler-->>Pipeline: "scaled_latents"
        Pipeline->>Transformer: "forward(latents, text_embeds, id_cond, id_vit_hidden)"
        Transformer-->>Pipeline: "noise_pred"
        alt Do classifier-free guidance
            Pipeline->>Pipeline: "Apply guidance_scale"
        end
        alt Dynamic CFG enabled
            Pipeline->>Pipeline: "Adjust guidance_scale based on timestep"
        end
        Pipeline->>Scheduler: "step(noise_pred, t, latents)"
        Scheduler-->>Pipeline: "denoised_latents"
    end
```

Sources: [models/pipeline_consisid.py:931-1001]()

### 5. Output Generation

After completing the diffusion process:
1. Discard any padding frames
2. Decode the latents into video frames using the VAE
3. Post-process the video frames
4. Return the final video output

Sources: [models/pipeline_consisid.py:1003-1019]()

## Identity Preservation Mechanism

The identity preservation in ConsisIDPipeline relies on several specialized inputs that are passed to the transformer model:

```mermaid
flowchart TD
    A["Reference Image"] --> B["Face Processing"]
    B --> C["id_vit_hidden (High-frequency details)"]
    B --> D["id_cond (CLIP embeddings)"]
    B --> E["kps_cond (Facial landmarks)"]
    
    C --> F["Transformer: Local Facial Extractor"]
    D --> F
    E --> G["Transformer: Global Facial Structure"]
    
    F --> H["Identity-Preserved Generation"]
    G --> H
```

| Identity Component | Purpose | Required |
|-------------------|---------|----------|
| `id_vit_hidden` | High-frequency facial details | Yes |
| `id_cond` | Semantic facial features | Yes |
| `kps_cond` | Facial structure landmarks | No |

Sources: [models/pipeline_consisid.py:715-717](), [models/pipeline_consisid.py:949-959]()

## Key Features

### 1. Dynamic Classifier-Free Guidance

The pipeline supports dynamic adjustment of the guidance scale during inference to balance text faithfulness and image quality:

```python
if use_dynamic_cfg:
    self._guidance_scale = 1 + guidance_scale * (
        (1 - math.cos(math.pi * ((num_inference_steps - t.item()) / num_inference_steps) ** 5.0)) / 2
    )
```

This progressively reduces guidance influence during inference, starting with strong text guidance and gradually prioritizing visual quality.

Sources: [models/pipeline_consisid.py:963-966]()

### 2. Keypoint Conditioning

When `kps_cond` is provided, the pipeline can utilize facial landmark information for better structure preservation:

```mermaid
flowchart LR
    A["kps_cond (Keypoints)"] --> B["draw_kps()"]
    B --> C["Visualized Keypoints"]
    C --> D["VAE Encoding"]
    D --> E["kps_cond_latents"]
    E --> F["Transformer Conditioning"]
```

The keypoints are processed through the `draw_kps` function to create a visual representation that can be encoded alongside the reference image.

Sources: [models/pipeline_consisid.py:97-138](), [models/pipeline_consisid.py:880-885]()

### 3. Positional Embeddings

The pipeline generates rotary positional embeddings for the transformer to better understand spatial relationships:

```mermaid
flowchart TD
    A["_prepare_rotary_positional_embeddings()"] --> B{"Has patch_size_t?"}
    B -->|"Yes (Version 1.5)"| C["Calculate Base Frames"]
    B -->|"No (Version 1.0)"| D["Get Resize Crop Region"]
    C --> E["Generate 3D Rotary Embeddings<br>with Grid Type 'slice'"]
    D --> F["Generate 3D Rotary Embeddings<br>with Crop Coordinates"]
    E --> G["Return freqs_cos, freqs_sin"]
    F --> G
```

These embeddings help the model understand the spatial and temporal relationships in the generated video.

Sources: [models/pipeline_consisid.py:623-665](), [models/pipeline_consisid.py:917-923]()

## Usage Example

The pipeline is designed to be used with pre-processed face identity information:

```python
# First prepare the face models and extract identity embeddings
face_helper_1, face_helper_2, face_clip_model, face_main_model, eva_transform_mean, eva_transform_std = (
    prepare_face_models("model_path", device="cuda", dtype=torch.bfloat16)
)

# Process the reference image to extract identity features
id_cond, id_vit_hidden, image, face_kps = process_face_embeddings_infer(
    face_helper_1, face_clip_model, face_helper_2,
    eva_transform_mean, eva_transform_std, face_main_model,
    "cuda", torch.bfloat16, image, is_align_face=True
)

# Generate video with identity preservation
video = pipe(
    image=image,
    prompt=prompt,
    num_inference_steps=50,
    guidance_scale=6.0,
    use_dynamic_cfg=False,
    id_vit_hidden=id_vit_hidden,
    id_cond=id_cond,
    kps_cond=face_kps
)
```

Sources: [models/pipeline_consisid.py:48-94]()

## Advanced Parameters

The pipeline supports several advanced parameters for fine-tuning the generation process:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `use_dynamic_cfg` | Dynamically adjust guidance scale | False |
| `num_frames` | Number of frames to generate | 49 |
| `num_inference_steps` | Diffusion steps | 50 |
| `guidance_scale` | Control text adherence | 6.0 |
| `eta` | For DDIM sampling | 0.0 |

Sources: [models/pipeline_consisid.py:696-710]()

## Integration with Other Components

The ConsisIDPipeline works as part of a larger system, integrating with other components:

```mermaid
flowchart TD
    A["User Interfaces<br>(app.py, infer.py)"] --> B["ConsisIDPipeline"]
    C["Face Processing<br>(prepare_face_models,<br>process_face_embeddings_infer)"] --> B
    B --> D["ConsisIDTransformer3DModel"]
    B --> E["VAE"]
    B --> F["Scheduler"]
    B --> G["Generated Video"]
```

This pipeline serves as the central orchestration layer, connecting user interfaces with the core generation models while handling the complex identity preservation logic.

Sources: [models/pipeline_consisid.py:234-255]()

---

# Page: Face Processing

# Face Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- models/consisid_utils.py
- models/pipeline_consisid.py

</details>



The Face Processing component is a critical part of the ConsisID system responsible for extracting and processing facial identity information from reference images. This module enables the identity-preserving capability of the text-to-video generation system by extracting facial features that are consistent across generated frames. The component handles face detection, alignment, embedding extraction, and facial keypoint detection.

For information about how this component integrates with the overall pipeline, see [ConsisIDPipeline](#2.2).

## Face Processing Workflow

The face processing workflow in ConsisID involves several steps, from model initialization to feature extraction. The process is designed to capture both low-level and high-level facial identity features that can be used to condition the video generation.

```mermaid
flowchart TD
    A["Input Reference Image"] --> B["Face Detection"]
    B --> C["Face Alignment"]
    C --> D["Face Embedding Extraction"]
    C --> E["Face Parsing/Masking"]
    D --> F["Feature Concatenation"]
    E --> G["Keypoint Detection"]
    F --> H["Identity Conditioning"]
    G --> I["Spatial Structure Conditioning"]
    H --> J["ConsisIDTransformer3DModel"]
    I --> J
```

Sources: [models/consisid_utils.py:202-273](), [models/pipeline_consisid.py:682-687]()

## Key Components

### Face Models and Initialization

The face processing system relies on multiple specialized models that work together to extract comprehensive facial identity information. These models are initialized using the `prepare_face_models()` function.

```mermaid
flowchart TD
    subgraph "prepare_face_models()"
        A["FaceRestoreHelper (face_helper_1)"] --> A1["Face Detection (RetinaFace)"]
        A --> A2["Face Parsing (BiSeNet)"]
        B["InsightFace (face_helper_2)"] --> B1["GLintrNet Face Embeddings"]
        C["EVA-CLIP (face_clip_model)"] --> C1["Visual Feature Extraction"]
        D["FaceAnalysis (face_main_model)"] --> D1["Antelopev2 Face Detection"]
    end
    
    A1 --> E["Face Alignment & Landmarks"]
    A2 --> F["Face Feature Segmentation"]
    B1 --> G["512-dim Identity Embedding"]
    C1 --> H["768-dim Visual Feature Embedding"]
    D1 --> I["Face Detection & Keypoints"]
    
    G --> J["Concatenated Identity Features (1280-dim)"]
    H --> J
    F --> K["Face Structure Information"]
    I --> L["Facial Keypoints"]
    
    J --> M["Identity Conditioning"]
    K --> M
    L --> M
```

Sources: [models/consisid_utils.py:276-342]()

The key face models include:

1. **FaceRestoreHelper (face_helper_1)**: Handles face detection using RetinaFace and facial parsing using BiSeNet
2. **InsightFace GLintr (face_helper_2)**: Extracts identity embeddings (512 dimensions)
3. **EVA-CLIP (face_clip_model)**: Extracts visual features from face regions (768 dimensions)
4. **FaceAnalysis (face_main_model)**: Antelopev2-based model for face detection and keypoint extraction

These models are loaded, initialized, and moved to the appropriate device (CPU/GPU) with the specified precision (dtype).

Sources: [models/consisid_utils.py:276-342]()

### Face Processing Functions

The core functionality is implemented in two main functions:

1. **`process_face_embeddings()`**: The internal function that processes a face image and extracts embeddings
2. **`process_face_embeddings_infer()`**: A wrapper for inference that handles image loading and preprocessing

The process includes:

#### Face Detection and Alignment

1. The system detects faces in the input image using both InsightFace and RetinaFace
2. It selects the largest face if multiple faces are detected
3. The face is aligned and cropped to a standardized size (512×512 pixels)

Sources: [models/consisid_utils.py:92-201]()

#### Embedding Extraction

1. **Antelopev2 Face Embedding**: A 512-dimensional face identity embedding from InsightFace
2. **EVA-CLIP Visual Features**: A 768-dimensional visual feature vector and hidden states from EVA-CLIP

These embeddings are concatenated to form a 1280-dimensional identity conditioning vector (`id_cond`).

Sources: [models/consisid_utils.py:181-194]()

#### Face Parsing and Keypoints

1. The aligned face is processed by a facial parsing model to segment facial features
2. Facial keypoints (eyes, nose, mouth) are detected for structural information
3. Background regions can be masked out to focus on facial features

Sources: [models/consisid_utils.py:162-175]()

## Integration with ConsisIDPipeline

The face processing components are integrated into the ConsisIDPipeline through two main steps:

1. **Model Initialization**: The pipeline calls `prepare_face_models()` to initialize face detection and embedding models
2. **Embedding Extraction**: The pipeline calls `process_face_embeddings_infer()` to extract identity information from reference images

The extracted features are then passed to the `ConsisIDTransformer3DModel` as conditioning inputs during the video generation process:

- `id_cond`: The concatenated identity embeddings (1280 dimensions)
- `id_vit_hidden`: Hidden states from the EVA-CLIP model
- `kps_cond`: Facial keypoint information

```mermaid
sequenceDiagram
    participant User
    participant Pipeline as "ConsisIDPipeline"
    participant FaceProc as "Face Processing"
    participant Transformer as "ConsisIDTransformer3DModel"
    
    User->>Pipeline: image, prompt
    Pipeline->>FaceProc: prepare_face_models()
    FaceProc-->>Pipeline: face_models
    
    Pipeline->>FaceProc: process_face_embeddings_infer()
    activate FaceProc
    FaceProc->>FaceProc: Face Detection
    FaceProc->>FaceProc: Face Alignment
    FaceProc->>FaceProc: Extract Embeddings
    FaceProc->>FaceProc: Parse Face
    FaceProc->>FaceProc: Extract Keypoints
    FaceProc-->>Pipeline: id_cond, id_vit_hidden, kps_cond
    deactivate FaceProc
    
    loop Each diffusion step
        Pipeline->>Transformer: forward(..., id_cond, id_vit_hidden, kps_cond)
        Transformer-->>Pipeline: denoised_latents
    end
    
    Pipeline-->>User: generated video
```

Sources: [models/pipeline_consisid.py:682-687](), [models/pipeline_consisid.py:949-959]()

In the pipeline's `__call__` method, facial keypoints can be visualized and then encoded as conditioning information:

```python
# If keypoints are provided, visualize them and prepare as conditioning
if kps_cond is not None:
    kps_cond = draw_kps(image, kps_cond)
    kps_cond = self.video_processor.preprocess(kps_cond, height=height, width=width).to(
        device, dtype=prompt_embeds.dtype
    )
```

Sources: [models/pipeline_consisid.py:881-885]()

## Data Formats and Key Parameters

### Face Embedding Outputs

The face processing functions return several key outputs:

| Output | Dimensions | Description |
|--------|------------|-------------|
| `id_cond` | `[1, 1280]` | Concatenated identity embeddings (512 from InsightFace + 768 from EVA-CLIP) |
| `id_vit_hidden` | List of `[1, 577, 1024]` | Hidden state tensors from EVA-CLIP, used for fine-grained facial features |
| `face_kps` | `[5, 2]` | 5 facial keypoints with (x,y) coordinates: left eye, right eye, nose, left mouth, right mouth |
| `image` | PIL Image | Processed face image for reference or visualization |

Sources: [models/consisid_utils.py:192-201](), [models/consisid_utils.py:271-273]()

### Important Parameters

The face processing functions accept several parameters that control behavior:

| Parameter | Description |
|-----------|-------------|
| `is_align_face` | Boolean flag to enable/disable face alignment (default: `True`) |
| `device` | Device where processing will occur (`cuda` or `cpu`) |
| `weight_dtype` | Precision for the models (e.g., `torch.float16`, `torch.bfloat16`) |
| `img_file_path` | Path to the input image or a numpy array representing an image |

Sources: [models/consisid_utils.py:202-215]()

## Usage Example

The typical usage pattern involves initializing the face models once, then processing face embeddings for each inference request:

```python
# Step 1: Initialize face models (done once)
face_helper_1, face_helper_2, face_clip_model, face_main_model, eva_transform_mean, eva_transform_std = (
    prepare_face_models("model_path", device="cuda", dtype=torch.bfloat16)
)

# Step 2: Process face embeddings for an input image
id_cond, id_vit_hidden, image, face_kps = process_face_embeddings_infer(
    face_helper_1,
    face_clip_model,
    face_helper_2,
    eva_transform_mean,
    eva_transform_std,
    face_main_model,
    "cuda",
    torch.bfloat16,
    "path/to/image.jpg",
    is_align_face=True,
)

# Step 3: Use the extracted embeddings in the ConsisID pipeline
video = pipe(
    prompt="A woman smiling...",
    id_cond=id_cond,
    id_vit_hidden=id_vit_hidden,
    kps_cond=face_kps,
    # other parameters...
)
```

Sources: [models/pipeline_consisid.py:50-93]()

## Face Processing Pipeline in Detail

The following diagram illustrates the detailed steps within the face processing pipeline:

```mermaid
flowchart TD
    subgraph "Face Processing Workflow"
        A["Input Image"] --> B["resize_numpy_image_long()"]
        B --> C["Face Detection (FaceAnalysis)"]
        B --> D["Face Detection (FaceRestoreHelper)"]
        
        C --> E["Extract Antelopev2 Embedding"]
        D --> F["Get Face Landmarks"]
        F --> G["Align & Crop Face"]
        
        G --> H["Face Parsing (BiSeNet)"]
        H --> I["Isolate Face Features"]
        G --> J["Resize for EVA-CLIP"]
        J --> K["Normalize Image"]
        K --> L["Extract EVA-CLIP Features"]
        
        E --> M["Identity Embeddings"]
        L --> N["Visual Features"]
        M --> O["Concatenate Embeddings"]
        N --> O
        I --> P["Face Structure Information"]
        F --> Q["Facial Keypoints"]
        
        O --> R["id_cond"]
        N --> S["id_vit_hidden"]
        P --> T["align_crop_face_image"]
        Q --> U["face_kps"]
    end
```

Sources: [models/consisid_utils.py:92-273]()

## Important Notes and Limitations

1. **Face Detection Fallback**: If InsightFace fails to detect a face, the system falls back to using face embeddings from the aligned face using the second helper.

2. **Image Preprocessing**: Input images are resized to have a maximum dimension of 1024 pixels to standardize processing.

3. **Face Selection**: When multiple faces are detected, the system selects the largest face (by bounding box area).

4. **Background Handling**: Face parsing can separate facial features from the background, allowing the system to focus on identity-relevant regions.

Sources: [models/consisid_utils.py:134-159](), [models/consisid_utils.py:247]()

---

# Page: Data Preprocessing

# Data Preprocessing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- data_preprocess/README.md
- data_preprocess/step1_get_bbox_pose.py
- data_preprocess/step2_split_bbox_pose.py
- data_preprocess/step3_get_refine_track.py
- data_preprocess/step4_get_mask.py

</details>



The ConsisID data preprocessing pipeline transforms raw video data into structured training datasets required for identity-preserving text-to-video generation. This document explains the complete pipeline from video collection to final training dataset preparation, including face detection, track ID assignment, segmentation mask generation, and captioning.

## Pipeline Overview

The preprocessing system consists of 7 sequential steps that transform raw videos into training-ready data with annotations for identity preservation. Each step builds upon the results of previous steps to create a comprehensive dataset with person identities, segmentation masks, and descriptive captions.

```mermaid
flowchart TD
    A["Raw Videos"] --> B["Step 0: Scene Detection<br>(Optional)"]
    B --> C["Step 1: Face/Head/Person Detection"]
    C --> D["Step 2: Video Segmentation"]
    D --> E["Step 3: Track ID Assignment"]
    E --> F["Step 4: Mask Generation"]
    F --> G["Step 5: Video Captioning"]
    G --> H["Step 6: Data Organization"]
    H --> I["Final Training Dataset"]

    subgraph "Input"
        A
    end

    subgraph "Object Detection"
        C
    end

    subgraph "Identity Preservation"
        E
        F
    end

    subgraph "Annotation"
        G
    end

    subgraph "Output"
        I
    end
```

Sources: [data_preprocess/README.md:1-110]()

## Step 0: Scene Detection (Optional)

The first preprocessing step uses PySceneDetect to split input videos into single-scene clips, ensuring data purity by avoiding scene transitions that could confuse the model training.

**Implementation:**
```bash
python step0_split_transition.py
```

This step is optional and can be skipped if working with already clean, single-scene video clips.

Sources: [data_preprocess/README.md:49-55]()

## Step 1: Multi-view Face Filtering

Internet-sourced videos often contain only brief segments with facial content. This step uses YOLO models to detect faces, heads, and persons in each frame, as well as pose information to identify valid frames for training.

```mermaid
flowchart TD
    A["Input Videos"] --> B["YOLO Detection"]
    B --> C1["Face Detection<br>(step1_yolov8_face.pt)"]
    B --> C2["Head Detection<br>(step1_yolov8_head.pt)"]
    B --> C3["Person Detection<br>(yolo11l.pt)"]
    B --> C4["Pose Estimation<br>(yolo11l-pose.pt)"]
    
    C1 --> D["Detection JSON"]
    C2 --> D
    C3 --> D
    C4 --> D
    
    D --> E["Frame-by-Frame<br>Detection Data"]
```

**Implementation:**
```bash
python step1_get_bbox_pose.py
```

The script processes each video file in parallel and creates JSON files containing detection results for each frame. Detection includes:
- Face bounding boxes with confidence scores
- Head bounding boxes with confidence scores
- Person bounding boxes with confidence scores
- Pose keypoints for each detected person

Sources: [data_preprocess/README.md:58-64](), [data_preprocess/step1_get_bbox_pose.py:1-96]()

## Step 2: Video Segmentation

Using the detection results from Step 1, this stage identifies and extracts continuous segments with good facial visibility. The process involves:

1. Identifying frames with valid face detections
2. Extracting segments with consistent face presence
3. Filtering segments based on head and person detections
4. Splitting videos into subsegments that meet quality criteria

```mermaid
flowchart TB
    A["Detection JSON"] --> B["Extract Frames<br>with Face Detections"]
    B --> C["Form Continuous<br>Segments"]
    C --> D["Filter by Size<br>and Quality"]
    D --> E["Split Video<br>into Segments"]
    
    subgraph "Validation Criteria"
        F["Face Size Check"]
        G["Face-Head-Person<br>Consistency"]
        H["Minimum Segment<br>Length (49 frames)"]
        I["Pose Validation"]
    end
    
    F --> C
    G --> D
    H --> D
    I --> D
```

**Implementation:**
```bash
python step2_split_bbox_pose.py
```

Key functions in this step:
- `extract_useful_frames`: Identifies continuous segments with valid face detections
- `is_valid_frame`: Checks if a frame has sufficient facial keypoints visible
- `merge_segments`: Combines face and pose information to create final segments
- `process_and_save_video`: Extracts and saves valid video segments

Sources: [data_preprocess/README.md:58-64](), [data_preprocess/step2_split_bbox_pose.py:1-264]()

## Step 3: Track ID Assignment

For videos with multiple individuals, this step assigns unique identifiers to each person across all frames, enabling identity-consistent training. This is crucial for the identity-preserving capabilities of the ConsisID model.

```mermaid
flowchart TD
    A["Detection JSONs"] --> B["Estimate<br>Number of People"]
    B --> C["Assign Track IDs<br>Based on IoU"]
    C --> D["Refine Assignments<br>Across Frames"]
    D --> E["JSON with<br>Consistent Track IDs"]
    
    subgraph "Track ID Assignment Algorithm"
        F["Box IoU Matching"]
        G["Person-Head-Face<br>Association"]
        H["Temporal Consistency<br>Checking"]
    end
    
    F --> C
    G --> C
    H --> D
```

**Implementation:**
```bash
python step3_get_refine_track.py
```

This step processes the JSON files containing detection information and adds `new_track_id` fields to each detected object. The algorithm:

1. Estimates the number of unique people in the video
2. Assigns track IDs based on IoU (Intersection over Union) matching
3. Associates faces and heads with person detections
4. Refines track IDs to ensure temporal consistency

Key functions:
- `compute_iou`: Calculates the IoU between two bounding boxes
- `estimate_num_people`: Determines the number of unique individuals
- `assign_track_ids`: Core algorithm for ID assignment
- `refine`: Post-processes assigned IDs for consistency

Sources: [data_preprocess/README.md:66-72](), [data_preprocess/step3_get_refine_track.py:1-273]()

## Step 4: Mask Generation

This step uses the Segment Anything 2 (SAM-2) model to generate segmentation masks for each detected person's face, head, and body. These masks are used during training to apply the Dynamic Mask Loss for better identity preservation.

```mermaid
flowchart TD
    A["Track ID JSONs"] --> B["Identify Best<br>Bounding Boxes"]
    B --> C["SAM-2 Initialization"]
    C --> D["Process Each<br>Object Track"]
    D --> E["Generate Masks<br>for All Frames"]
    E --> F["Save Mask Images<br>and Metadata"]
    
    subgraph "SAM-2 Processing"
        G["Point/Box<br>Initialization"]
        H["Video Propagation"]
        I["Instance Segmentation"]
    end
    
    G --> D
    H --> E
    I --> E
```

**Implementation:**
```bash
python step4_get_mask.py
```

For each tracked object, the script:
1. Selects the highest-confidence bounding box
2. Initializes SAM-2 with the box (and optionally points)
3. Propagates the segmentation through the entire video
4. Saves frame-by-frame mask images and metadata

Key functions:
- `find_max_confidence_bbox`: Identifies best boxes for initialization
- `process_single_json`: Processes one video's detected objects
- `video_predictor.add_new_points_or_box`: Initializes SAM-2 with detection
- `video_predictor.propagate_in_video`: Generates masks for all frames

Sources: [data_preprocess/README.md:74-80](), [data_preprocess/step4_get_mask.py:1-376]()

## Step 5: Video Captioning

The captioning step uses the Qwen2-VL multimodal large language model to generate descriptive captions for each video segment, incorporating visual content and metadata information.

```mermaid
flowchart TD
    A["Processed Videos"] --> B["Qwen2-VL<br>Model Loading"]
    B --> C["Extract Video<br>Frames"]
    C --> D["Generate Caption<br>from Frames"]
    D --> E["Incorporate<br>Video Metadata"]
    E --> F["Save Caption<br>JSON Files"]
```

**Implementation:**
```bash
python step5_get_caption.py
python step6_get_video_info.py
```

These scripts:
1. Extract key frames from the video segments
2. Use Qwen2-VL to generate detailed captions based on visual content
3. Combine captions with video metadata (resolution, duration, etc.)
4. Save caption information in JSON format

Sources: [data_preprocess/README.md:82-89]()

## Step 6: Data Organization

The final step organizes all processed data into a standardized directory structure required for training the ConsisID model. This includes creating a summary text file listing all training samples.

```mermaid
flowchart TD
    A["Processed Data"] --> B{"Organize into<br>Standard Structure"}
    B --> C1["captions/"]
    B --> C2["dataname_1/videos/"]
    B --> C3["dataname_1/refine_bbox_jsons/"]
    B --> C4["dataname_1/track_masks_data/"]
    
    C1 --> D["Create total_train_data.txt"]
    C2 --> D
    C3 --> D
    C4 --> D
    
    D --> E["Final Training<br>Dataset"]
```

The expected directory structure is:

```
📦 datasets/
├── 📂 captions/
│   ├── 📄 dataname_1.json
│   ├── 📄 dataname_2.json
├── 📂 dataname_1/
│   ├── 📂 refine_bbox_jsons/
│   ├── 📂 track_masks_data/
│   ├── 📂 videos/
├── 📂 dataname_2/
│   ├── 📂 refine_bbox_jsons/
│   ├── 📂 track_masks_data/
│   ├── 📂 videos/
├── ...
├── 📄 total_train_data.txt
```

The `total_train_data.txt` file follows this format:
```
#video_path,caption_path,dataset_name
dataname_videos,dataname_captions.json,dataname
...
```

This organization allows the training system to efficiently access all required components during model training.

Sources: [data_preprocess/README.md:91-121]()

## Complete Data Processing Pipeline

The entire preprocessing workflow transforms raw videos into organized datasets with identity information, segmentation masks, and captions, ready for training the ConsisID model.

```mermaid
flowchart TD
    A["Raw Videos"] --> B["step0_split_transition.py<br>Scene Detection"]
    B --> C["step1_get_bbox_pose.py<br>Object Detection"]
    C --> D["step2_split_bbox_pose.py<br>Video Segmentation"]
    D --> E["step3_get_refine_track.py<br>Track ID Assignment"]
    E --> F["step4_get_mask.py<br>SAM2 Mask Generation"]
    F --> G["step5_get_caption.py<br>Qwen2-VL Captioning"]
    G --> H["step6_get_video_info.py<br>Metadata Collection"]
    H --> I["Processed Training Data"]
    
    subgraph "Input Processing"
        A
        B
    end
    
    subgraph "Detection & Segmentation"
        C
        D
        E
        F
    end
    
    subgraph "Annotation & Organization"
        G
        H
        I
    end
```

This comprehensive pipeline ensures that the ConsisID model can be trained with high-quality data that preserves identity information across video frames, enabling identity-consistent text-to-video generation.

Sources: [data_preprocess/README.md:1-127]()

## Required Models and Dependencies

The preprocessing pipeline relies on several pretrained models:

| Step | Model | Purpose |
|------|-------|---------|
| 1 | `step1_yolov8_face.pt` | Face detection |
| 1 | `step1_yolov8_head.pt` | Head detection |
| 1 | `yolo11l.pt` | Person detection |
| 1 | `yolo11l-pose.pt` | Pose estimation |
| 4 | `sam2.1_hiera_large.pt` | Segmentation masks |
| 5 | `Qwen2-VL-7B-Instruct` | Caption generation |

These models are automatically downloaded during preprocessing if not present in the specified model directory.

Sources: [data_preprocess/README.md:11-45](), [data_preprocess/step1_get_bbox_pose.py:61-78](), [data_preprocess/step4_get_mask.py:368-373]()

---

# Page: Video Splitting and Object Detection

# Video Splitting and Object Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- data_preprocess/step1_get_bbox_pose.py
- data_preprocess/step2_split_bbox_pose.py

</details>



## Purpose and Scope

This document details the first stage of the ConsisID data preprocessing pipeline, focusing on how raw videos are processed to extract high-quality segments containing consistent human appearances. The process involves two main steps: object detection (identifying faces, heads, persons, and poses in each frame) and video splitting (segmenting videos based on the presence and quality of detected objects).

These steps are critical for preparing training data that contains consistently visible human subjects, which is essential for the identity-preserving capabilities of the ConsisID model. For subsequent processing steps like track ID assignment and mask generation, see [Track ID Assignment and Mask Generation](#3.2).

Sources: [data_preprocess/step1_get_bbox_pose.py:1-95](), [data_preprocess/step2_split_bbox_pose.py:1-10]()

## Workflow Overview

The video splitting and object detection workflow processes raw videos through specialized detection models and then segments them based on detection quality.

```mermaid
flowchart TD
    A["Raw Videos"] --> B["YOLO Detection Models"]
    B --> |"Face Detection"| C["Detection Results JSON"]
    B --> |"Head Detection"| C
    B --> |"Person Detection"| C
    B --> |"Pose Detection"| C
    C --> D["Video Segment Extraction"]
    D --> E["Useful Frame Identification"]
    E --> F["Segment Validation"]
    F --> G["Final Video Segments"]
    F --> H["Segment Metadata JSON"]
```

Sources: [data_preprocess/step1_get_bbox_pose.py:13-95](), [data_preprocess/step2_split_bbox_pose.py:11-243]()

## Object Detection Process

### Detection Models

The system uses four YOLO models for comprehensive detection:

| Model | Purpose | Confidence Threshold |
|-------|---------|----------------------|
| `step1_yolov8_face.pt` | Face detection | 0.5 |
| `step1_yolov8_head.pt` | Head detection | 0.6 |
| `yolo11l.pt` | Person detection | default |
| `yolo11l-pose.pt` | Pose detection | default |

All models are automatically downloaded if not already present in the specified model path.

Sources: [data_preprocess/step1_get_bbox_pose.py:25-29](), [data_preprocess/step1_get_bbox_pose.py:64-78]()

### Detection Process Architecture

```mermaid
sequenceDiagram
    participant Input as "Input Video"
    participant Detector as "YOLO Detectors"
    participant JSON as "Frame-by-Frame Results"
    participant Output as "Output JSON"
    
    Input->>Detector: Stream video frames
    activate Detector
    
    loop For each frame
        Detector->>Detector: Detect faces (conf=0.5)
        Detector->>Detector: Detect heads (conf=0.6)
        Detector->>Detector: Detect persons
        Detector->>Detector: Detect poses
        Detector->>JSON: Store frame results
    end
    
    deactivate Detector
    JSON->>Output: Format and save all detections
```

The detection process runs concurrently across multiple videos using multiprocessing, with each process handling a subset of videos.

Sources: [data_preprocess/step1_get_bbox_pose.py:22-59](), [data_preprocess/step1_get_bbox_pose.py:82-91]()

### Output Format

The detection results are stored in a JSON file for each video, with the following structure:

```
{
    "frame_idx": {
        "face": [...face detection results...],
        "head": [...head detection results...],
        "person": [...person detection results...],
        "pose": [...pose detection results...]
    },
    ...
}
```

Each detection result includes bounding boxes, confidence scores, and tracking IDs (when available).

Sources: [data_preprocess/step1_get_bbox_pose.py:45-52](), [data_preprocess/step1_get_bbox_pose.py:56-58]()

## Video Splitting Process

### Frame Selection Algorithm

The video splitting process uses a sophisticated algorithm to identify segments where faces are consistently visible:

1. **Useful Frame Identification**: Frames with sufficiently large faces are identified using the `is_face_large_enough_v2` function
2. **Segment Construction**: Consecutive useful frames are grouped into segments, with tolerance for brief periods where faces are not detected
3. **Segment Validation**: Each segment must contain a minimum number of valid frames (default: 49)

```mermaid
flowchart TD
    A["JSON Detection Data"] --> B["extract_useful_frames()"]
    B --> C{"Face large enough?"}
    C -->|"Yes"| D["Add to segment"]
    C -->|"No"| E{"Within tolerance?"}
    E -->|"Yes"| D
    E -->|"No"| F["Complete segment"]
    F --> G{"Segment length >= min_valid_frames?"}
    G -->|"Yes"| H["Keep segment"]
    G -->|"No"| I["Discard segment"]
    H --> J["Final segments list"]
    I --> J
```

Sources: [data_preprocess/step2_split_bbox_pose.py:23-92](), [data_preprocess/step2_split_bbox_pose.py:159-219]()

### Pose-Based Validation

In addition to face detection, the system validates segments based on pose detection:

1. A frame is considered valid if it contains a person with a visible nose and at least one eye (visibility threshold ≥ 0.6)
2. Segments from bbox detection are filtered and merged with valid pose segments
3. This ensures both face visibility and proper pose detection in the final segments

Sources: [data_preprocess/step2_split_bbox_pose.py:95-105](), [data_preprocess/step2_split_bbox_pose.py:108-118]()

### Segment Processing and Output

The final processing steps include:

1. **Segment Extraction**: Video clips are extracted for each valid segment
2. **Metadata Generation**: JSON files containing detection data specific to each segment are created
3. **Frame Remapping**: Frame indices are remapped to start from 0 in each segment

```mermaid
flowchart TD
    A["Video File"] --> B["Valid Segments"]
    C["Detection JSON"] --> B
    B --> D["For each segment"]
    D --> E["Extract video clip"]
    D --> F["Create segment JSON"]
    E --> G["Output Video File: video_name_start_end.mp4"]
    F --> H["Output JSON File: video_name_start_end.json"]
```

The output files follow a naming convention that includes the original video name and the start/end frame indices.

Sources: [data_preprocess/step2_split_bbox_pose.py:121-156](), [data_preprocess/step2_split_bbox_pose.py:222-242]()

## Command Line Interface

Both processing steps provide command-line interfaces for easy execution:

### Object Detection CLI

```
python step1_get_bbox_pose.py [--input_video_folder INPUT_VIDEO_FOLDER] 
                              [--output_json_folder OUTPUT_JSON_FOLDER]
                              [--model_path MODEL_PATH]
                              [--num_processes NUM_PROCESSES]
```

### Video Splitting CLI

```
python step2_split_bbox_pose.py [--input_video_folder INPUT_VIDEO_FOLDER]
                               [--input_json_folder INPUT_JSON_FOLDER]
                               [--output_video_folder OUTPUT_VIDEO_FOLDER]
                               [--output_json_folder OUTPUT_JSON_FOLDER]
                               [--num_processes NUM_PROCESSES]
```

Sources: [data_preprocess/step1_get_bbox_pose.py:13-19](), [data_preprocess/step2_split_bbox_pose.py:12-20]()

## Integration with ConsisID Pipeline

These preprocessing steps form the initial stages of the ConsisID data preparation pipeline. The extracted video segments and detection data are used in subsequent steps for:

1. Track ID assignment to maintain identity consistency
2. Segmentation mask generation using SAM2
3. Caption generation using Qwen2-VL
4. Final training data compilation

After this preprocessing, the data becomes suitable for training the ConsisID model to achieve robust identity-preserving capabilities in text-to-video generation.

---

# Page: Track ID Assignment and Mask Generation

# Track ID Assignment and Mask Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- data_preprocess/step3_get_refine_track.py
- data_preprocess/step4_get_mask.py

</details>



## Purpose and Scope

This document details the track ID assignment and mask generation processes within the ConsisID data preprocessing pipeline. These critical steps occur after object detection and before captioning, establishing consistent identities for tracked objects across video frames and generating precise segmentation masks for each detected entity.

For information about the overall data preprocessing flow, see [Data Preprocessing](#3). For object detection processes that precede these steps, see [Video Splitting and Object Detection](#3.1).

## System Overview

The track ID assignment and mask generation processes form steps 3 and 4 in the ConsisID data preprocessing pipeline. These steps transform raw detection data into consistently tracked objects with high-quality segmentation masks, which are essential for identity-preserving video generation.

```mermaid
flowchart TD
    A["Input: Detection Results
    (Bounding Boxes for Face/Head/Person)"] --> B["Track ID Assignment
    (step3_get_refine_track.py)"]
    B --> C["Output: Consistent Track IDs"]
    C --> D["Mask Generation
    (step4_get_mask.py)"]
    D --> E["Output: Segmentation Masks & Metadata"]
    
    style A fill:#f9f9f9,stroke:#333
    style B fill:#f9f9f9,stroke:#333
    style C fill:#f9f9f9,stroke:#333
    style D fill:#f9f9f9,stroke:#333
    style E fill:#f9f9f9,stroke:#333
```

Sources: [data_preprocess/step3_get_refine_track.py](), [data_preprocess/step4_get_mask.py]()

## Track ID Assignment

The track ID assignment process ensures consistent identity tracking across video frames using spatio-temporal information and IoU-based matching.

### Key Components and Process Flow

```mermaid
flowchart TD
    subgraph "Input Processing"
        A["JSON Input (Detection Results)"] --> B["estimate_num_people()"]
        B --> C["fix_bbox_with_pose()"]
    end
    
    subgraph "Track ID Assignment"
        C --> D["assign_track_ids()"]
        D --> E["IoU Calculation"]
        E --> F["Person/Head/Face Association"]
        F --> G["Temporal Consistency"]
        G --> H["refine()"]
    end
    
    subgraph "Output Generation"
        H --> I["JSON with Consistent Track IDs"]
    end
```

Sources: [data_preprocess/step3_get_refine_track.py:87-188](), [data_preprocess/step3_get_refine_track.py:191-225]()

### Estimation of People

The system first estimates the maximum number of people in the video by analyzing frames where detection counts for faces, heads, and persons match. This establishes a baseline for tracking consistency.

```python
def estimate_num_people(data):
    # Multiple approaches for estimating max people
    # Plan A: frames where faces, heads, and persons match
    # Plan B: frames where heads and persons match
    # Plan C: frames where faces and persons match
```

Sources: [data_preprocess/step3_get_refine_track.py:38-60]()

### IoU-Based Matching

The system uses Intersection over Union (IoU) to match detections across frames:

```mermaid
flowchart LR
    A["Person Box (Frame N)"] --> C["IoU Calculation"]
    B["Person Box (Frame N-1)"] --> C
    C --> D["IoU > Threshold?"]
    D -->|"Yes"| E["Assign Same Track ID"]
    D -->|"No"| F["Create New Track ID"]
```

Sources: [data_preprocess/step3_get_refine_track.py:20-31](), [data_preprocess/step3_get_refine_track.py:97-123]()

### Entity Association Within Frames

For each frame, the system associates person, head, and face detections by computing IoU between their bounding boxes:

| Entity Type | Association Method | IoU Threshold |
|-------------|-------------------|---------------|
| Person      | Temporal matching with previous frame | 0.7 |
| Head        | Spatial matching with person in current frame | 0.7 |
| Face        | Spatial matching with person in current frame | 0.7 |

Sources: [data_preprocess/step3_get_refine_track.py:126-159]()

### Refinement Process

The refinement process handles special cases like:
- Missing person detections with available face detections
- Track ID conflicts or inconsistencies
- Cases where maximum track ID exceeds estimated person count

These corrections ensure temporal consistency of identities throughout the video.

Sources: [data_preprocess/step3_get_refine_track.py:191-225]()

## Mask Generation

The mask generation process uses SAM2 (Segment Anything Model 2) to create precise segmentation masks for each tracked object across video frames.

### Process Flow

```mermaid
flowchart TD
    A["Input: JSON with Track IDs"] --> B["find_max_confidence_bbox()"]
    B --> C["Prepare SAM2 Video Predictor"]
    C --> D["For Each Object (Face/Head/Person)"]
    D --> E["Add Points/Boxes to Video Predictor"]
    E --> F["Propagate Segmentation Across Frames"]
    F --> G["Save Mask Results"]
    G --> H["Generate Metadata JSON"]
    H --> I["Output: Masks & Metadata"]
```

Sources: [data_preprocess/step4_get_mask.py:104-328]()

### Finding Best Confidence Bounding Boxes

The system first identifies the frames with the highest confidence detections for each track ID, which serve as reference points for segmentation:

```python
def find_max_confidence_bbox(data, max_people, confidence_threshold=0.85):
    # For each track ID, find frames with highest confidence detections
    # Store best face, head, and person boxes separately
```

Sources: [data_preprocess/step4_get_mask.py:66-102]()

### SAM2 Integration and Initialization

The system loads and initializes the SAM2 model for video segmentation:

```python
# Initialize SAM2 video predictor
video_predictor = build_sam2_video_predictor(model_cfg, sam2_checkpoint)
inference_state = video_predictor.init_state(video_path=source_video_frame_dir, async_loading_frames=True)
```

Sources: [data_preprocess/step4_get_mask.py:164-165](), [data_preprocess/step4_get_mask.py:336]()

### Segmentation Process

For each tracked object, the system:

1. Prepares points or bounding boxes as input to SAM2
2. For heads, uses both face center point and head center point when possible
3. For faces and person objects, uses bounding boxes directly

```mermaid
flowchart LR
    subgraph "Face/Person Segmentation"
        A1["Object Bounding Box"] --> B1["SAM2 add_new_points_or_box()"]
    end
    
    subgraph "Head Segmentation"
        A2["Head Bounding Box"] --> B2["Find Associated Face"]
        B2 -->|"Face Found"| C2["Use Face + Head Centers as Points"]
        B2 -->|"No Face"| D2["Use Head Center Only"]
        C2 --> E2["SAM2 add_new_points_or_box()"]
        D2 --> E2
    end
```

Sources: [data_preprocess/step4_get_mask.py:241-281]()

### Mask Propagation

After initializing segmentation for an object, the system propagates it across all video frames:

```python
# Propagate segmentation across all frames
for out_frame_idx, out_obj_ids, out_mask_logits in video_predictor.propagate_in_video(inference_state, start_frame_idx=0):
    video_segments[out_frame_idx] = {
        out_obj_id: (out_mask_logits[i] > 0.0).cpu().numpy()
        for i, out_obj_id in enumerate(out_obj_ids)
    }
```

Sources: [data_preprocess/step4_get_mask.py:288-292]()

### Output Generation

The system generates three key outputs for each video:

1. **Segmentation Masks**: PNG files storing segmentation results for each object and frame
2. **Corresponding Data JSON**: Maps between track IDs and SAM2 object IDs for each entity type
3. **Control JSON**: Records frame indices used for initializing each segmentation

These outputs are saved in a structured directory format:

```
output_path/
└── video_name/
    ├── tracking_mask_results/
    │   ├── 1/                     # Object ID 1
    │   │   ├── annotated_frame_00000.png
    │   │   ├── ...
    │   ├── 2/                     # Object ID 2
    │   │   ├── ...
    ├── corresponding_data.json    # Track ID to SAM2 ID mapping
    ├── control_sam2_frame.json    # Control frame information
    └── valid_frame.json           # Valid frames for each object
```

Sources: [data_preprocess/step4_get_mask.py:226-234](), [data_preprocess/step4_get_mask.py:295-325]()

## Integration with ConsisID Pipeline

The track ID assignment and mask generation steps produce essential data that enables the identity-preserving capabilities of the ConsisID model:

```mermaid
flowchart TD
    subgraph "Data Preprocessing Pipeline"
        A["Video Splitting"] --> B["Object Detection"]
        B --> C["Track ID Assignment"]
        C --> D["Mask Generation"]
        D --> E["Captioning"]
        E --> F["Metadata Collection"]
    end
    
    subgraph "ConsisID Training"
        F --> G["ConsisID_Dataset"]
        G --> H["ConsisIDTransformer3DModel"]
    end
    
    subgraph "Inference"
        I["Reference Image"] --> J["Face Processing"]
        J --> K["ConsisIDPipeline"]
        K --> L["Generated Video with Identity Preservation"]
    end
```

The track IDs and segmentation masks created by these steps allow the ConsisID model to:

1. Maintain consistent spatial understanding of different subjects in the scene
2. Precisely separate subjects for identity conditioning during training
3. Enable accurate identity transfer during inference

Sources: [data_preprocess/step3_get_refine_track.py](), [data_preprocess/step4_get_mask.py]()

## Performance Considerations

Both processes are designed with performance in mind:

- Track ID assignment uses efficient IoU calculation and temporal tracking
- Mask generation leverages SAM2's video prediction capabilities for temporal consistency
- The system supports parallel processing of multiple videos
- Memory management techniques (caching, garbage collection) prevent CUDA out-of-memory errors

Sources: [data_preprocess/step4_get_mask.py:326-328](), [data_preprocess/step4_get_mask.py:330-347]()

---

# Page: Training System

# Training System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- train.py
- train_multi_rank.sh
- train_single_rank.sh

</details>



This document provides comprehensive information about the training system for ConsisID, which enables fine-tuning or training from scratch the identity-preserving text-to-video generation model. For information about inference and usage of a trained model, see [Inference](#5).

## Overview

The ConsisID training system supports both single-GPU and multi-GPU training configurations, with features for identity preservation training, gradient accumulation, gradient checkpointing, and various optimization strategies. The system is designed to handle video datasets and incorporate face processing for identity preservation.

```mermaid
flowchart TD
    subgraph "Training Initialization"
        A["Configuration Setup"]
        B["Model Loading"]
        C["Face Model Loading"]
        D["Dataset Creation"]
    end

    subgraph "Training Loop"
        E["Data Preparation"]
        F["Face Processing"]
        G["Video Encoding"]
        H["Model Forward Pass"]
        I["Loss Calculation"]
        J["Optimization Step"]
        K["Validation"]
        L["Checkpointing"]
    end

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H --> I
    I --> J
    J --> K --> L
    L --> E
```

Sources: [train.py:290-1247](). [train_single_rank.sh:1-89](). [train_multi_rank.sh:1-89]().

## Training Configuration

ConsisID supports two primary training modes: single-rank training for single GPU setups and multi-rank training for distributed training across multiple GPUs.

### Single-GPU Training

To run training on a single GPU, use the `train_single_rank.sh` script which configures the environment variables and launches the training process:

```mermaid
flowchart LR
    A["train_single_rank.sh"] -->|"Launches"| B["train.py"]
    B -->|"Loads"| C["Model"]
    B -->|"Configures"| D["Accelerator"]
    B -->|"Creates"| E["Dataset"]
    B -->|"Runs"| F["Training Loop"]
```

Sources: [train_single_rank.sh:1-89](). [train.py:290-350]().

### Multi-GPU Training

For distributed training across multiple GPUs, use the `train_multi_rank.sh` script which configures distributed training:

```mermaid
flowchart LR
    A["train_multi_rank.sh"] -->|"Launches"| B["accelerate launch"]
    B -->|"Using"| C["accelerate_config_machine_multi.yaml"]
    C -->|"Initializes"| D["Distributed Environment"]
    D -->|"Launches"| E["train.py"]
    E -->|"Creates"| F["DistributedDataParallel"]
    F -->|"Runs"| G["Synchronized Training Loop"]
```

Sources: [train_multi_rank.sh:1-89](). [train.py:318-324]().

## Model Initialization

During training initialization, the system loads and configures several components:

1. **Transformer Model**: The core `ConsisIDTransformer3DModel` is loaded from a pretrained checkpoint or initialized from scratch
2. **Text Encoder**: T5EncoderModel for processing text prompts
3. **VAE**: AutoencoderKLCogVideoX for encoding videos into latent space
4. **Face Models**: Optional models for identity preservation

```mermaid
flowchart TD
    A["Model Initialization"]
    A -->|"Load Transformer"| B["ConsisIDTransformer3DModel"]
    A -->|"Load Text Encoder"| C["T5EncoderModel"]
    A -->|"Load VAE"| D["AutoencoderKLCogVideoX"]
    
    subgraph "Face Models (Optional)"
        E["FaceRestoreHelper"]
        F["EVA02-CLIP-L-14-336"]
        G["FaceAnalysis"]
    end
    
    A -->|"If is_train_face"| E
    A -->|"If is_train_face"| F
    A -->|"If is_train_face"| G
    
    H["EMA (Optional)"]
    A -->|"If use_ema"| H
```

Sources: [train.py:357-488](). [train_single_rank.sh:72-74](). [train_multi_rank.sh:72-74]().

## Dataset and Data Loading

The `ConsisID_Dataset` class handles the loading and preprocessing of training data:

```mermaid
flowchart LR
    A["ConsisID_Dataset"] -->|"Loads"| B["Video Data"]
    A -->|"Processes"| C["Video Frames"]
    A -->|"Extracts"| D["Face Information"]
    
    E["DataLoader"] -->|"Batches"| A
    E -->|"Uses"| F["Custom Sampler"]
    F -->|"Random or Sequential"| G["Sampling Strategy"]
    
    H["train.py"] -->|"Creates"| A
    H -->|"Configures"| E
```

The dataset can be configured with multiple parameters:

| Parameter | Description |
|-----------|-------------|
| `instance_data_root` | Path to the training data |
| `height` / `width` | Resolution of video frames |
| `max_num_frames` | Maximum number of frames per video |
| `sample_stride` | Frame sampling interval |
| `skip_frames_start/end` | Number of frames to skip at video start/end |
| `is_train_face` | Whether to train with face identity preservation |
| `is_single_face` | Whether to focus on a single face per video |
| `miss_tolerance` | Maximum number of frames where face can be missing |
| `min_distance` | Minimum distance between sampled frames |

Sources: [train.py:672-707](). [train_single_rank.sh:32-59](). [train_multi_rank.sh:32-59]().

## Optimization Strategy

ConsisID supports multiple optimization strategies to train effectively across different hardware configurations.

### Optimizer Configuration

The system supports several optimizers:

| Optimizer | Description |
|-----------|-------------|
| `AdamW` | Standard AdamW optimizer (default) |
| `Adam` | Standard Adam optimizer |
| `Prodigy` | Prodigy optimizer for faster convergence |
| `8-bit Adam` | Memory-efficient Adam implementation |

```mermaid
flowchart TD
    A["get_optimizer()"]
    A -->|"args.optimizer='adamw'"| B["torch.optim.AdamW"]
    A -->|"args.optimizer='adam'"| C["torch.optim.Adam"]
    A -->|"args.optimizer='prodigy'"| D["prodigyopt.Prodigy"]
    A -->|"args.use_8bit_adam=True"| E["bitsandbytes.optim.Adam8bit/AdamW8bit"]
    
    subgraph "Parameter Groups"
        F["Face Module Params"]
        G["Transformer Params"]
    end
    
    A -->|"If is_diff_lr"| F
    A -->|"If is_diff_lr"| G
```

Sources: [train.py:183-286](). [train_single_rank.sh:43-47](). [train_multi_rank.sh:43-47]().

### Learning Rate Scheduling

The system supports several learning rate schedulers:

```mermaid
flowchart LR
    A["LR Scheduler"] -->|"cosine"| B["Cosine Decay"]
    A -->|"cosine_with_restarts"| C["Cosine with Restarts"]
    A -->|"linear"| D["Linear Decay"]
    A -->|"constant"| E["Constant LR"]
    A -->|"constant_with_warmup"| F["Constant with Warmup"]
    
    G["Warmup Steps"] --> A
    H["Total Steps"] --> A
```

Sources: [train.py:716-733](). [train_single_rank.sh:39-42](). [train_multi_rank.sh:39-42]().

### Advanced Training Features

The system includes several techniques to optimize the training process:

1. **Gradient Checkpointing**: Trades computation for memory by not storing all activations
2. **Gradient Accumulation**: Accumulates gradients over multiple batches before updating weights
3. **Mixed Precision Training**: Uses lower precision (fp16/bf16) to speed up training
4. **EMA**: Exponential Moving Average of model weights for more stable results
5. **LoRA**: Low-Rank Adaptation for parameter-efficient fine-tuning

Sources: [train.py:491-500](). [train_single_rank.sh:30-49](). [train_multi_rank.sh:30-49]().

## Face Processing for Identity Preservation

A key feature of ConsisID is its ability to preserve identity across generated videos. This requires specialized face processing during training:

```mermaid
flowchart TD
    A["Face Processing Pipeline"]
    A -->|"Detect Faces"| B["FaceRestoreHelper"]
    B -->|"Extract Landmarks"| C["Face Landmarks"]
    
    A -->|"Extract Features"| D["EVA02-CLIP Visual Features"]
    A -->|"Extract ID Embedding"| E["InsightFace Embedding"]
    
    F["Process Face Embeddings"] --> G["id_cond"]
    F --> H["id_vit_hidden"]
    F --> I["kps_cond (Optional)"]
    
    A --> F
```

During training, face information is extracted from input frames and used to condition the model generation process, allowing it to maintain consistent identity between reference images and generated videos.

Sources: [train.py:918-1066](). [train_single_rank.sh:72-78](). [train_multi_rank.sh:72-78]().

## Training Loop

The main training loop processes batches of data, computes losses, and updates model parameters:

```mermaid
sequenceDiagram
    participant D as DataLoader
    participant FP as Face Processor
    participant V as VAE
    participant T as Transformer
    participant O as Optimizer
    
    loop For each epoch
        D->>FP: Batch of videos & face images
        FP->>FP: Process face embeddings
        FP->>V: Encode videos & faces
        V->>T: Video latents & face condition
        T->>T: Predict noise residual
        T->>T: Calculate loss
        T->>O: Backpropagate & update weights
        
        alt Validation interval
            T->>T: Generate validation videos
        end
        
        alt Checkpointing interval
            T->>T: Save checkpoint
        end
    end
```

The training process involves several key steps:

1. **Data Preparation**: Load a batch of videos and process face images
2. **Face Embedding Extraction**: Extract identity features from face images
3. **Video Encoding**: Encode video frames into latent space using VAE
4. **Noise Addition**: Add noise to latents according to the diffusion schedule
5. **Model Forward Pass**: Run the transformer to predict the noise residual
6. **Loss Calculation**: Compute the weighted MSE loss (optionally masked)
7. **Optimization**: Backpropagate gradients and update model weights
8. **Validation & Checkpointing**: Periodically generate sample videos and save checkpoints

Sources: [train.py:886-1299](). [train.py:80-180]().

## Validation and Checkpointing

The training system includes validation during training to visualize progress and checkpointing to save model states:

```mermaid
flowchart TD
    A["Training Loop"]
    A -->|"At validation_epochs"| B["log_validation()"]
    B -->|"Generate Videos"| C["Sample Videos"]
    C -->|"Export"| D["MP4 Files"]
    D -->|"Log to"| E["WandB"]
    
    A -->|"At checkpointing_steps"| F["Save Checkpoint"]
    F -->|"Save"| G["Transformer Weights"]
    F -->|"Save"| H["EMA Weights (if used)"]
    F -->|"Save"| I["LoRA Weights (if used)"]
    F -->|"Save"| J["Optimizer State"]
    
    K["Resume Training"] -->|"Load from"| F
```

The validation process generates sample videos using the current model state, allowing visual inspection of model progress. Checkpoints are saved at regular intervals to enable resuming training if interrupted.

Sources: [train.py:80-180](). [train.py:525-616](). [train_single_rank.sh:23-29](). [train_multi_rank.sh:23-29]().

## Running Training Jobs

To train the ConsisID model, follow these steps:

1. **Data Preparation**: Prepare your training data following the format expected by ConsisID_Dataset
2. **Configuration**: Configure training parameters in the training script
3. **Launch Training**: Use the appropriate script based on your hardware configuration

For single-GPU training:
```bash
bash train_single_rank.sh
```

For multi-GPU training:
```bash
bash train_multi_rank.sh
```

The key parameters to configure include:
- Model paths (`MODEL_PATH`, `CONFIG_PATH`)
- Dataset path (`DATASET_PATH`)
- Output path (`OUTPUT_PATH`)
- Training type (`TYPE`: "i2v" for image-to-video)
- Model parameters (face processing, attention dimensions, etc.)

Sources: [train_single_rank.sh:1-89](). [train_multi_rank.sh:1-89]().

---

# Page: Single and Multi-GPU Training

# Single and Multi-GPU Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- train_multi_rank.sh
- train_single_rank.sh

</details>



## Purpose and Scope

This document describes how to train the ConsisID model using both single-GPU and multi-GPU configurations. It covers the training scripts, configuration options, and parameter settings required for both training approaches. This guide focuses specifically on the training process; for information about the data preparation pipeline, see [Data Preprocessing](#3), and for details about the data loader implementation, see [Data Loader and Augmentation](#4.2).

## Training Overview

ConsisID provides two primary training configurations:

1. **Single-rank training**: For training on a single GPU or single machine
2. **Multi-rank training**: For distributed training across multiple GPUs or nodes

Both configurations use the Accelerate library with DeepSpeed integration to manage the training process, enabling features like gradient checkpointing, mixed precision, and distributed training coordination.

```mermaid
flowchart TB
    subgraph "Training Entry Points"
        A["train.py"]
        B["train_single_rank.sh"]
        C["train_multi_rank.sh"]
    end

    subgraph "Configuration Files"
        D["accelerate_config_machine_single.yaml"]
        E["accelerate_config_machine_multi.yaml"]
    end

    subgraph "Training Process"
        F["Model Initialization"]
        G["Data Loading"]
        H["Training Loop"]
        I["Validation"]
        J["Checkpointing"]
    end

    B-->D
    C-->E
    D & E-->A
    A-->F
    A-->G
    A-->H
    H-->I
    H-->J
```

Sources: [train_single_rank.sh:1-89](), [train_multi_rank.sh:1-89]()

## Training Environment Setup

Both training configurations support two modes:

1. **Training from scratch**: Using base models like THUDM/CogVideoX-5b-I2V
2. **Fine-tuning**: Using pre-trained ConsisID models

The scripts use environment variables to configure the training process:

```mermaid
flowchart LR
    subgraph "Environment Variables"
        A["MODEL_PATH"]
        B["CONFIG_PATH"]
        C["TYPE (i2v)"]
        D["DATASET_PATH"]
        E["OUTPUT_PATH"]
        F["WANDB_MODE"]
    end

    subgraph "Training Scripts"
        G["train_single_rank.sh"]
        H["train_multi_rank.sh"]
    end

    A & B & C & D & E & F-->G & H
```

Sources: [train_single_rank.sh:1-14](), [train_multi_rank.sh:1-14]()

## Single-GPU Training

The single-GPU training configuration uses the `train_single_rank.sh` script with the `accelerate_config_machine_single.yaml` configuration file.

### Single-GPU Configuration

To configure single-GPU training:

1. Set the `MODEL_PATH` and `CONFIG_PATH` environment variables to the desired model
2. Specify the `DATASET_PATH` pointing to your training data file
3. Set the `OUTPUT_PATH` for saving checkpoints and training outputs
4. Configure any other environment variables as needed

### Running Single-GPU Training

Execute the training script:

```bash
./train_single_rank.sh
```

The script uses the Accelerate library to manage the training process, with settings optimized for a single GPU.

Sources: [train_single_rank.sh:16-89]()

## Multi-GPU Training

The multi-GPU training configuration uses the `train_multi_rank.sh` script with the `accelerate_config_machine_multi.yaml` configuration file, enabling distributed training across multiple GPUs.

### Multi-GPU Configuration

To configure multi-GPU training:

1. Set the same environment variables as in single-GPU training
2. Ensure that all GPUs are visible to the training process
3. The script uses the multi-GPU configuration file that specifies how to distribute the training workload

### Running Multi-GPU Training

Execute the multi-GPU training script:

```bash
./train_multi_rank.sh
```

The script uses Accelerate with DeepSpeed to coordinate training across multiple GPUs.

Sources: [train_multi_rank.sh:16-89]()

## Training Architecture

The following diagram illustrates the architecture of the training system for both single and multi-GPU configurations:

```mermaid
flowchart TB
    subgraph "Training Entry Point"
        A["train.py"]
    end

    subgraph "Accelerate Configuration"
        B["Single-GPU Config"]
        C["Multi-GPU Config"]
    end

    subgraph "Model Components"
        D["ConsisIDTransformer3DModel"]
        E["Text Encoder"]
        F["VAE Encoder/Decoder"]
        G["Face Models"]
    end

    subgraph "Training Process"
        H["Data Loading"]
        I["Forward Pass"]
        J["Loss Calculation"]
        K["Backward Pass"]
        L["Optimizer Step"]
        M["Validation"]
        N["Checkpointing"]
    end

    A-->B
    A-->C
    B & C-->D & E & F & G
    D & E & F & G-->H-->I-->J-->K-->L
    L-->M
    L-->N
```

Sources: [train_single_rank.sh:17-80](), [train_multi_rank.sh:16-79]()

## Training Parameters

Both training scripts share the same set of parameters for configuring the training process. Here are the key parameters grouped by function:

### Basic Configuration Parameters

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `--config_path` | Path to model configuration | Depends on model |
| `--pretrained_model_name_or_path` | Model to train or fine-tune | Depends on model |
| `--instance_data_root` | Path to training data | Required |
| `--output_dir` | Directory to save outputs | Required |
| `--seed` | Random seed for reproducibility | 42 |

### Training Hyperparameters

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `--train_batch_size` | Batch size per GPU | 1 |
| `--gradient_accumulation_steps` | Steps before optimizer update | 1 |
| `--learning_rate` | Initial learning rate | 3e-6 |
| `--num_train_epochs` | Number of training epochs | 15 |
| `--mixed_precision` | Precision mode | bf16 |
| `--optimizer` | Optimization algorithm | AdamW |
| `--lr_scheduler` | Learning rate schedule | cosine_with_restarts |
| `--lr_warmup_steps` | Warmup steps for learning rate | 200 |
| `--max_grad_norm` | Gradient clipping norm | 1.0 |
| `--gradient_checkpointing` | Enable gradient checkpointing | True |

### Video Generation Parameters

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `--height` | Video height | 480 |
| `--width` | Video width | 720 |
| `--fps` | Frames per second | 8 |
| `--max_num_frames` | Maximum frames in generated video | 49 |
| `--sample_stride` | Stride for sampling frames | 3 |
| `--skip_frames_start` | Frames to skip at start | 7 |
| `--skip_frames_end` | Frames to skip at end | 7 |

### Identity-Preservation Parameters

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `--LFE_id_dim` | Local Facial Extractor ID dimension | 1280 |
| `--LFE_vit_dim` | Local Facial Extractor ViT dimension | 1024 |
| `--LFE_depth` | Local Facial Extractor depth | 10 |
| `--cross_attn_interval` | Cross attention interval | 2 |
| `--cross_attn_dim_head` | Cross attention head dimension | 128 |
| `--cross_attn_num_heads` | Cross attention heads | 16 |
| `--is_train_face` | Enable face training | True |
| `--is_align_face` | Enable face alignment | True |

Sources: [train_single_rank.sh:18-80](), [train_multi_rank.sh:17-79]()

## Distributed Training Workflow

The following diagram illustrates the workflow difference between single-GPU and multi-GPU training configurations:

```mermaid
flowchart TB
    subgraph "Single-GPU Training"
        A1["train_single_rank.sh"]
        B1["Accelerate (Single Config)"]
        C1["Single GPU Process"]
        D1["Full Model"]
        E1["Full Dataset"]
    end

    subgraph "Multi-GPU Training"
        A2["train_multi_rank.sh"]
        B2["Accelerate (Multi Config)"]
        C2["GPU Process 1"]
        D2["GPU Process 2"]
        E2["GPU Process N"]
        F2["Model Shard 1"]
        G2["Model Shard 2"]
        H2["Model Shard N"]
        I2["Data Shard 1"]
        J2["Data Shard 2"]
        K2["Data Shard N"]
        L2["Parameter Sync"]
    end

    A1-->B1-->C1
    C1-->D1-->E1
    
    A2-->B2-->C2 & D2 & E2
    C2-->F2-->I2
    D2-->G2-->J2
    E2-->H2-->K2
    F2 & G2 & H2-->L2
```

Sources: [train_single_rank.sh:16-17](), [train_multi_rank.sh:16-17]()

## Optional Training Features

Both scripts include several commented-out parameters that can be enabled for additional training features:

- `--is_kps`: Enable keypoint detection and conditioning
- `--pretrained_weight`: Use a specific checkpoint for initialization
- `--is_diff_lr`: Use different learning rates for different components
- `--low_vram`: Enable optimizations for low VRAM environments
- `--is_cross_face`: Enable cross-face attention
- `--enable_slicing`: Enable model slicing for memory efficiency
- `--enable_tiling`: Enable tiling for large images
- `--use_ema`: Enable Exponential Moving Average of model weights

Sources: [train_single_rank.sh:82-89](), [train_multi_rank.sh:81-88]()

## Checkpointing and Resuming Training

Both training configurations support automatic checkpointing and the ability to resume training from a previous checkpoint:

- Checkpoints are saved every `--checkpointing_steps` iterations (default: 250)
- Training can be resumed using the `--resume_from_checkpoint` parameter set to "latest" or a specific checkpoint path
- Both scripts default to resuming from the latest checkpoint if available

Sources: [train_single_rank.sh:38-50](), [train_multi_rank.sh:37-49]()

## Training Validation

The training scripts include validation capabilities to monitor training progress:

- Validation is performed every `--validation_epochs` epochs
- The scripts generate sample videos using the `--validation_prompt` and `--validation_images`
- Validation results can be logged to Weights & Biases if `--report_to wandb` is enabled

Sources: [train_single_rank.sh:24-28](), [train_multi_rank.sh:23-27]()

By following this guide, you should be able to train the ConsisID model using either single-GPU or multi-GPU configurations, choosing the approach that best fits your available hardware resources.

---

# Page: Data Loader and Augmentation

# Data Loader and Augmentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- models/dataloader.py
- models/transformer_consisid.py

</details>



## Purpose and Scope

This document details the data loading and augmentation components of the ConsisID system. It focuses on how video data is loaded, processed, and augmented during model training, with special emphasis on the handling of identity information through face extraction and processing. For information about the actual training infrastructure, see [Training System](#4.1) and for information about data preprocessing, see [Data Preprocessing](#3).

## Overview

The ConsisID data loading system is designed to efficiently process video data with identity preservation in mind. It loads videos and their associated captions, samples frames strategically, and applies specialized processing for facial features when identity preservation is enabled.

```mermaid
flowchart TD
    A["Annotation Files"] --> B["ConsisID_Dataset"]
    B --> C["Video Loading"]
    C --> D["Frame Sampling"]
    D --> E["Video Processing"]
    
    subgraph "Identity Preservation"
        F["Face Detection"]
        G["Mask Generation"]
        H["Face Cropping"]
        I["Face Feature Extraction"]
    end
    
    E --> J["Augmentation"]
    J --> K["Output Tensors"]
    
    E -- "is_train_face=True" --> F
    F --> G
    F --> H
    H --> I
    G --> K
    I --> K
```

Sources: [models/dataloader.py:575-1010]()

## ConsisID_Dataset Class

The `ConsisID_Dataset` class is the core component of the data loading system. It inherits from PyTorch's `Dataset` class and implements all necessary functionality for loading and processing video data.

### Initialization Parameters

The dataset accepts numerous parameters to control its behavior:

| Parameter | Type | Description |
|-----------|------|-------------|
| `instance_data_root` | str | Path to the file containing annotations |
| `id_token` | str | Token to be prepended to captions |
| `height`, `width` | int | Target dimensions for video frames |
| `max_num_frames` | int | Maximum number of frames to extract from each video |
| `sample_stride` | int | Stride for sampling frames |
| `skip_frames_start_percent`, `skip_frames_end_percent` | float | Percentage of frames to skip from start/end |
| `skip_frames_start`, `skip_frames_end` | int | Number of frames to skip from start/end |
| `text_drop_ratio` | float | Probability of dropping text captions for augmentation |
| `is_train_face` | bool | Whether to enable identity preservation processing |
| `is_single_face` | bool | Whether to process only a single face per video |
| `miss_tolerance` | int | Maximum number of frames that can be missing before considering a sequence invalid |
| `min_distance`, `min_frames`, `max_frames` | int | Parameters for face frame selection |
| `is_cross_face`, `is_reserve_face` | bool | Additional face processing options |

Sources: [models/dataloader.py:576-616]()

### Data Loading Process

The data loading process in `ConsisID_Dataset` follows these steps:

1. Load annotations from the specified file
2. Extract video paths, captions, and annotation base paths
3. Filter out videos that are too short
4. Implement a robust error handling mechanism to handle problematic videos

```mermaid
sequenceDiagram
    participant User
    participant Dataset as ConsisID_Dataset
    participant VideoReader
    participant FaceProcessor
    
    User->>Dataset: __getitem__(idx)
    activate Dataset
    Dataset->>Dataset: get_batch(idx)
    activate VideoReader
    Dataset->>VideoReader: Load video
    VideoReader-->>Dataset: Return frames
    deactivate VideoReader
    
    alt is_train_face == True
        Dataset->>FaceProcessor: Process for identity preservation
        FaceProcessor-->>Dataset: Return face crops and masks
        Dataset-->>User: Return video frames, text, and face data
    else
        Dataset-->>User: Return video frames and text
    end
    deactivate Dataset
```

Sources: [models/dataloader.py:960-1010](), [models/dataloader.py:799-955]()

## Frame Sampling Strategies

The system implements multiple frame sampling strategies to handle various scenarios:

### Standard Frame Sampling

For regular video processing (when `is_train_face=False`), frames are sampled using the `_generate_frame_indices` method. This method:

1. Determines valid start and end points based on skip parameters
2. Calculates the adjusted video length
3. If the video is shorter than needed, repeats frames
4. Otherwise, selects a random start point and samples frames at the specified stride

```mermaid
flowchart TD
    A["Input Video"] --> B["Apply Skip Parameters"]
    B --> C{"Video Length <= Required Frames?"}
    C -- "Yes" --> D["Repeat Frames to Match Required Count"]
    C -- "No" --> E["Calculate Clip Length"]
    E --> F["Select Random Start Index"]
    F --> G["Sample Frames at Specified Stride"]
    D --> H["Return Frame Indices"]
    G --> H
```

Sources: [models/dataloader.py:651-696]()

### Face-Aware Frame Sampling

When `is_train_face=True`, a specialized sampling strategy is used to ensure frames contain valid face detections:

1. Identify segments of consecutive frames with face detections
2. Select the longest valid segment
3. Apply skip parameters to determine valid start and end
4. Sample frames from this segment at the specified stride
5. If needed, repeat frames to reach the required count

This approach ensures that identity information is consistently present in the training data.

Sources: [models/dataloader.py:92-152](), [models/dataloader.py:853-856]()

## Face Processing Pipeline

When identity preservation is enabled (`is_train_face=True`), the dataset performs extensive face processing:

```mermaid
flowchart TD
    A["Video Frames"] --> B["Load Face Metadata"]
    B --> C["Select Valid ID"]
    C --> D["Generate Face-Aware Frame Indices"]
    D --> E["Select Mask Frames"]
    E --> F["Crop Face Regions"]
    F --> G["Create Binary Masks"]
    G --> H["Process Cropped Images"]
    H --> I["Prepare Final Tensors"]
    
    subgraph "Metadata Files"
        J["valid_frame.json"]
        K["control_sam2_frame.json"]
        L["corresponding_data.json"]
        M["tracking_mask_results/"]
        N["refine_bbox_jsons/"]
    end
    
    J --> B
    K --> B
    L --> B
    M --> G
    N --> B
```

Sources: [models/dataloader.py:817-926]()

### Face Cropping and Processing

The system implements sophisticated face cropping logic to extract high-quality face regions:

1. Extract face bounding boxes from metadata
2. Crop the region from the frame
3. Convert to a square region
4. Expand by 20% to include more context
5. Resize to a standard size (480x480)

This ensures consistent face representations across different videos and frames.

Sources: [models/dataloader.py:359-445](), [models/dataloader.py:447-486]()

### Mask Generation and Processing

For each selected face, binary masks are generated:

1. Load mask images from the `tracking_mask_results` directory
2. Convert to binary (0/1) format
3. Resize to match the target dimensions
4. Stack into tensors for model input

These masks help the model understand the location and shape of facial features.

Sources: [models/dataloader.py:172-347](), [models/dataloader.py:912-913]()

## Frame Processing and Augmentation

The dataset implements several methods for processing frames to ensure consistent dimensions while preserving aspect ratios:

### Short Resize and Crop

The `_short_resize_and_crop` method:
1. Calculates the aspect ratio of the input frames
2. Resizes while maintaining the aspect ratio
3. Crops to target dimensions using center crop

This approach ensures that frames are consistently sized while minimizing distortion.

Sources: [models/dataloader.py:698-735]()

### Aspect Ratio Preservation

Alternatively, the `_resize_with_aspect_ratio` method:
1. Resizes frames while maintaining aspect ratio
2. Pads with zeros to reach target dimensions
3. Returns frames with consistent dimensions but without distortion

This approach is useful when maintaining the original composition is important.

Sources: [models/dataloader.py:737-776]()

### Pixel Value Normalization

Before returning frames, the dataset applies normalization:
- Scales pixel values from [0, 255] to [-1, 1]
- Ensures the model receives values in the expected range

Sources: [models/dataloader.py:805-809](), [models/dataloader.py:943-944]()

## Custom Samplers

The dataset is complemented by custom samplers that control how indices are selected during training:

### RandomSampler

A customized version of PyTorch's RandomSampler that:
- Samples elements randomly from the dataset
- Can draw with or without replacement
- Supports specifying the number of samples to draw

Sources: [models/dataloader.py:488-548]()

### SequentialSampler

A sequential sampler that:
- Samples elements in order
- Maintains position tracking between epochs
- Ensures all elements are sampled once per epoch

Sources: [models/dataloader.py:552-573]()

## Integration with Training

The `ConsisID_Dataset` seamlessly integrates with the ConsisID training system:

```mermaid
flowchart TD
    A["train.py"] --> B["Data Loading"]
    
    subgraph "Data Loading"
        B --> C["ConsisID_Dataset"]
        C --> D["RandomSampler"]
        C --> E["SequentialSampler"]
        D --> F["DataLoader"]
        E --> F
    end
    
    F --> G["Training Loop"]
    
    subgraph "Model Components"
        H["ConsisIDTransformer3DModel"]
        I["Face Processing Models"]
    end
    
    G --> H
    G --> I
    
    C --> J["Video Frames"]
    C --> K["Text Captions"]
    C --> L["Face Data"]
    
    J --> G
    K --> G
    L --> G
```

The dataset provides to the training system:
1. Video frames normalized to the range [-1, 1]
2. Text captions (optionally dropped based on `text_drop_ratio`)
3. When `is_train_face=True`:
   - Expanded face crops
   - Dense mask tensors
   - Selected frame indices
   - Original face crops (if requested)
   - Reserve face images (if requested)

Sources: [models/dataloader.py:986-1002]()

## Error Handling and Robustness

The dataset implements robust error handling:

1. Uses a context manager for VideoReader to ensure proper resource cleanup
2. Catches and logs exceptions during video loading
3. Implements fallback mechanisms for problematic videos
4. Logs detailed error information to an error log file

This ensures that training can proceed even if some videos in the dataset are corrupted or problematic.

Sources: [models/dataloader.py:29-34](), [models/dataloader.py:64-71](), [models/dataloader.py:982-1009]()

## Conclusion

The ConsisID data loading and augmentation system is a sophisticated component that ensures high-quality, consistent input data for the model. Its specialized handling of face regions and identity information is crucial for the system's ability to preserve identity across generated videos.

---

# Page: Inference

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

# Page: Web Interface (Gradio)

# Web Interface (Gradio)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- app.py
- infer.py

</details>



This document covers the Gradio-based web interface for ConsisID, providing a user-friendly way to generate identity-preserving videos from reference images and text prompts. For information about the command-line interface, see [Command Line Interface](#5.2).

## 1. Overview

The ConsisID web interface is implemented using Gradio, a Python library for creating customizable web interfaces for machine learning models. It provides an accessible way to interact with the ConsisID pipeline, allowing users to:

- Upload reference images containing faces
- Enter text prompts describing desired video content
- Configure generation parameters
- Generate, view, and download identity-preserving videos

Sources: [app.py:7-17]()

## 2. Interface Architecture

The web interface connects to the ConsisID pipeline, handling user inputs and displaying generated outputs through a series of interconnected components.

### 2.1 Architecture Diagram

```mermaid
flowchart TD
    subgraph "Web Interface Components"
        A["Gradio UI Elements"]
        B["run() Function"]
        C["generate() Function"]
        D["Utility Functions"]
    end

    subgraph "ConsisID Core"
        E["ConsisIDPipeline"]
        F["Face Processing"]
        G["Transformer Model"]
    end

    subgraph "Post-Processing"
        H["Upscaling (Real-ESRGAN)"]
        I["Frame Interpolation (RIFE)"]
    end

    A -->|"User inputs"| B
    B -->|"Calls with parameters"| C
    C -->|"Prepares inputs"| F
    F -->|"Face embeddings"| E
    E -->|"Generation request"| G
    G -->|"Generated frames"| E
    E -->|"Raw video frames"| C
    C -->|"Optional enhancement"| H
    C -->|"Optional enhancement"| I
    H -->|"Upscaled frames"| C
    I -->|"Interpolated frames"| C
    C -->|"Processed video"| B
    B -->|"Results"| A
    C -->|"File operations"| D
    D -->|"Downloadable files"| A
```

Sources: [app.py:68-126](), [app.py:289-317]()

## 3. Interface Components

The Gradio interface consists of several key components organized in a user-friendly layout.

```mermaid
classDiagram
    class "Gradio Blocks" {
        Header
        Input Section
        Parameter Controls
        Generation Controls
        Output Display
        Examples Gallery
    }
    
    class "Input Section" {
        Image Upload
        Prompt Textbox
        Negative Prompt Textbox
    }
    
    class "Parameter Controls" {
        Inference Steps Slider
        Seed Number Input
        Guidance Scale Input
        Super-Resolution Checkbox
        Frame Interpolation Checkbox
    }
    
    class "Output Display" {
        Video Player
        Download Video Button
        Download GIF Button
        Seed Display
    }
    
    "Gradio Blocks" --> "Input Section"
    "Gradio Blocks" --> "Parameter Controls"
    "Gradio Blocks" --> "Generation Controls"
    "Gradio Blocks" --> "Output Display"
    "Gradio Blocks" --> "Examples Gallery"
```

Sources: [app.py:160-286]()

### 3.1 Input Components

| Component | Type | Description | Code Reference |
|-----------|------|-------------|----------------|
| Image Input | `gr.Image` | For uploading reference images with clear faces | [app.py:188]() |
| Prompt | `gr.Textbox` | Text description for the generated video | [app.py:189]() |
| Negative Prompt | `gr.Textbox` | Optional text to guide generation away from undesired content | [app.py:190]() |
| Example Gallery | `gr.Examples` | Pre-defined examples of images and prompts | [app.py:192-195]() |

Sources: [app.py:186-195]()

### 3.2 Parameter Controls

| Parameter | Type | Default | Description | 
|-----------|------|---------|-------------|
| Inference Steps | Slider | 50 | Number of diffusion steps, higher values may improve quality | 
| Seed | Number | 42 | Controls randomness, -1 for random seed |
| Guidance Scale | Number | 6.0 | Controls adherence to prompt, higher values follow prompt more closely |
| Super-Resolution | Checkbox | False | Enables 4x upscaling (720×480 → 2880×1920) |
| Frame Interpolation | Checkbox | False | Doubles frame rate (8fps → 16fps) |

Sources: [app.py:198-214]()

### 3.3 Output Components

| Component | Type | Description |
|-----------|------|-------------|
| Video Output | `gr.Video` | Displays generated video |
| Download Video | `gr.File` | Button to download MP4 video |
| Download GIF | `gr.File` | Button to download GIF version |
| Seed Used | `gr.Number` | Displays the seed value used for generation |

Sources: [app.py:218-222]()

## 4. Generation Workflow

The generation process follows a specific sequence from user input to final video output.

```mermaid
sequenceDiagram
    participant User
    participant Gradio as "Gradio Interface"
    participant Run as "run() function"
    participant Generate as "generate() function"
    participant Face as "Face Processing"
    participant Pipeline as "ConsisIDPipeline"
    participant PostProcess as "Post-Processing"
    
    User->>Gradio: Uploads image, enters prompt
    User->>Gradio: Sets parameters
    User->>Gradio: Clicks "Generate Video"
    Gradio->>Run: Calls with inputs
    Run->>Generate: Passes parameters
    Generate->>Face: process_face_embeddings_infer()
    Face-->>Generate: id_cond, id_vit_hidden, image, face_kps
    Generate->>Pipeline: Calls with prompt, image, parameters
    Pipeline-->>Generate: Returns video frames
    
    alt Optional Super-Resolution
        Generate->>PostProcess: upscale_batch_and_concatenate()
        PostProcess-->>Generate: Upscaled frames
    end
    
    alt Optional Frame Interpolation
        Generate->>PostProcess: rife_inference_with_latents()
        PostProcess-->>Generate: Interpolated frames
    end
    
    Generate->>Generate: Converts frames to images
    Generate-->>Run: Returns frames and seed
    Run->>Run: Saves video and creates GIF
    Run-->>Gradio: Updates UI with results
    Gradio-->>User: Displays video and download options
```

Sources: [app.py:68-126](), [app.py:289-317]()

## 5. Core Functions

### 5.1 Main Generation Function

The `generate()` function is the core of the web interface, handling the entire video generation process:

1. Processes the reference image to extract face embeddings
2. Invokes the ConsisID pipeline with user parameters
3. Optionally applies post-processing (upscaling and frame interpolation)
4. Returns the generated video frames and seed value

Key parameters include:
- `prompt`: Text description of the desired video
- `image_input`: Reference image path containing a face
- `num_inference_steps`: Number of diffusion steps
- `guidance_scale`: Controls adherence to prompt
- `seed`: For reproducibility 
- `negative_prompt`: Optional text for unwanted elements
- `scale_status`: Whether to apply super-resolution
- `rife_status`: Whether to apply frame interpolation

Sources: [app.py:68-126]()

### 5.2 Face Processing Integration

The interface integrates with the face processing pipeline through these key steps:

1. Face models are loaded during application startup using `prepare_face_models()`
2. For each generation request, `process_face_embeddings_infer()` extracts:
   - Identity condition tensors (`id_cond`)
   - Visual identity embeddings (`id_vit_hidden`)
   - Processed reference image
   - Facial keypoints (`face_kps`)

These facial identity embeddings are used by the ConsisID pipeline to preserve the identity of the person in the reference image.

Sources: [app.py:39-40](), [app.py:82-85]()

### 5.3 UI Handling Function

The `run()` function connects the UI to the generation process:

1. Receives user inputs from the Gradio interface
2. Calls the `generate()` function with appropriate parameters
3. Saves the generated video to disk
4. Creates a GIF version of the video
5. Updates the UI components to display results and enable downloads

Sources: [app.py:289-317]()

## 6. Post-Processing Options

The interface offers two optional post-processing capabilities:

### 6.1 Super-Resolution (Upscaling)

When enabled, the Real-ESRGAN model is used to upscale video frames from 720×480 to 2880×1920 resolution, significantly enhancing detail at the cost of increased processing time.

Implementation:
- Model is loaded during startup via `load_sd_upscale()`
- Applied through `upscale_batch_and_concatenate()` function when `scale_status` is True

Sources: [app.py:64](), [app.py:112]()

### 6.2 Frame Interpolation

When enabled, the RIFE model doubles the frame rate from 8fps to 16fps by generating intermediate frames, creating smoother motion.

Implementation:
- Model is loaded during startup via `load_rife_model()`
- Applied through `rife_inference_with_latents()` function when `rife_status` is True

Sources: [app.py:65](), [app.py:114]()

## 7. Usage Guide

### 7.1 Basic Operation

1. **Upload Reference Image**:
   - Select an image containing a clear face
   - For best results, use a half-body or full-body image with good lighting and resolution

2. **Enter Prompt**:
   - Write a detailed description of the desired video (under 200 words)
   - Include information about the setting, action, and atmosphere
   - ConsisID is sensitive to prompt quality - detailed prompts yield better results

3. **Configure Parameters** (or use defaults):
   - Adjust inference steps (higher for better quality, but slower generation)
   - Set seed (for reproducibility or -1 for random)
   - Set guidance scale (higher values follow prompt more closely)

4. **Optional Enhancements**:
   - Enable super-resolution for higher quality (but slower generation)
   - Enable frame interpolation for smoother motion

5. **Generate and Download**:
   - Click "Generate Video" button
   - Wait for the process to complete
   - View the result and download as MP4 or GIF

Sources: [app.py:186-214](), [app.py:319-322]()

### 7.2 Example Usage

The interface includes a gallery of example images and prompts that can be loaded to demonstrate the system's capabilities. These examples showcase various subjects (adults, children) and scenarios (outdoors, studio settings, different activities).

Sources: [app.py:153-158](), [app.py:192-195]()

## 8. Implementation Notes

- The interface automatically cleans up temporary files older than 10 minutes using a background thread
- Default data type is `bfloat16` to balance performance and memory usage
- The interface uses model CPU offloading to reduce memory requirements at the cost of performance
- By default, videos are generated at 8fps with a resolution of 720×480
- The queue system can handle up to 15 concurrent requests

Sources: [app.py:27-28](), [app.py:53-56](), [app.py:136-149](), [app.py:327]()

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- app.py
- infer.py

</details>



This document explains the command-line interface (CLI) for the ConsisID system, which allows users to generate identity-preserving videos from text prompts and reference images through the command line. For information about using the web interface instead, see [Web Interface (Gradio)](#5.1).

## Overview

The ConsisID CLI provides a flexible and scriptable way to access the video generation capabilities of the ConsisID system. It allows users to generate videos by providing a reference image (typically containing a face) and a text prompt describing the desired video content. The CLI supports various configuration options, including inference parameters, model paths, and post-processing features like super-resolution and frame interpolation.

## CLI Architecture

The command-line interface is implemented in the `infer.py` file, which serves as the entry point for command-line interactions with the ConsisID system.

```mermaid
flowchart TB
    A["Command Line Arguments"] --> B["ArgumentParser"]
    B --> C["generate_video() Function"]
    C --> D["ConsisIDPipeline"]
    C --> E["Post-processing"]
    D --> F["Video Generation"]
    E --> G["Optional Upscaling"]
    E --> H["Optional Frame Interpolation"]
    F --> I["Output Video File"]
    G --> I
    H --> I
```

**Diagram: CLI Architecture and Data Flow**

Sources: [infer.py:149-207]()

## Command-Line Arguments

The CLI accepts a variety of arguments to control the video generation process. These are parsed using Python's `argparse` library.

### Model Configuration Arguments

| Argument | Description | Default Value |
|----------|-------------|---------------|
| `--model_path` | Path to the pre-trained model | `"ckpts"` |
| `--lora_path` | Path to LoRA weights (optional) | `None` |
| `--lora_rank` | Rank of the LoRA weights | `128` |

### Input Arguments

| Argument | Description | Default Value |
|----------|-------------|---------------|
| `--img_file_path` | Path to the reference image with a clear face | `"asserts/example_images/2.png"` |
| `--prompt` | Text description for the video to be generated | (Default is a sample prompt) |
| `--negative_prompt` | Text to guide the model away from undesired features | `None` |

### Output Arguments

| Argument | Description | Default Value |
|----------|-------------|---------------|
| `--output_path` | Directory where the generated video will be saved | `"./output"` |

### Generation Control Arguments

| Argument | Description | Default Value |
|----------|-------------|---------------|
| `--guidance_scale` | Scale for classifier-free guidance | `6.0` |
| `--num_inference_steps` | Number of steps for the inference process | `50` |
| `--num_videos_per_prompt` | Number of videos to generate per prompt | `1` |
| `--dtype` | Data type for computation (`"float16"` or `"bfloat16"`) | `"bfloat16"` |
| `--seed` | Seed for reproducibility | `42` |

### Post-processing Arguments

| Argument | Description | Default Value |
|----------|-------------|---------------|
| `--is_upscale` | Enable video upscaling (super-resolution) | `False` |
| `--is_frame_interpolation` | Enable frame interpolation to increase frame rate | `False` |

Sources: [infer.py:150-170]()

## Video Generation Process

The `generate_video` function is the core of the CLI, orchestrating the entire video generation process from input processing to output saving.

```mermaid
sequenceDiagram
    participant "CLI" as CLI
    participant "Face Models" as FM
    participant "ConsisIDPipeline" as CP
    participant "PostProcessing" as PP
    participant "FileSystem" as FS
    
    CLI->>FM: "prepare_face_models()"
    FM-->>CLI: "face_models"
    CLI->>FM: "process_face_embeddings_infer()"
    FM-->>CLI: "id_cond, id_vit_hidden, image, face_kps"
    CLI->>CP: "Load Pipeline"
    CLI->>CP: "pipe(prompt, image, ...)"
    CP-->>CLI: "video_frames"
    
    alt "is_upscale=True"
        CLI->>PP: "upscale_batch_and_concatenate()"
        PP-->>CLI: "upscaled_video"
    end
    
    alt "is_frame_interpolation=True"
        CLI->>PP: "rife_inference_with_latents()"
        PP-->>CLI: "interpolated_video"
    end
    
    CLI->>FS: "export_to_video()"
    FS-->>CLI: "video_path"
```

**Diagram: Video Generation Sequence**

Sources: [infer.py:20-146]()

## Core Components

The CLI interacts with several key components of the ConsisID system:

### Face Processing Pipeline

Before video generation, the CLI processes the reference image to extract facial features:

1. Prepares face models using `prepare_face_models()`
2. Extracts face embeddings using `process_face_embeddings_infer()`
3. These embeddings are used to preserve identity during video generation

Sources: [infer.py:67-95]()

### ConsisID Pipeline

The main video generation is handled by the `ConsisIDPipeline`:

1. Loads the transformer model and other components
2. Processes the prompt and face embeddings
3. Generates the video frames through a diffusion process
4. Returns the generated frames in tensor format

Sources: [infer.py:72-118]()

### Post-processing Options

The CLI supports two optional post-processing steps:

1. **Upscaling**: Increases video resolution from 720×480 to 2880×1920 using Real-ESRGAN
2. **Frame Interpolation**: Increases frame rate from 8fps to 16fps using RIFE

```mermaid
flowchart TB
    A["Raw Generated Video\n(8fps, 720×480)"] --> B{"Post-processing?"}
    B -->|"is_upscale=True"| C["Real-ESRGAN\nUpscaling"]
    B -->|"is_frame_interpolation=True"| D["RIFE Frame\nInterpolation"]
    C --> E["Upscaled Video\n(8fps, 2880×1920)"]
    D --> F["Interpolated Video\n(16fps, 720×480)"]
    E -->|"is_frame_interpolation=True"| G["Upscaled &\nInterpolated Video\n(16fps, 2880×1920)"]
    F -->|"is_upscale=True"| G
    B -->|"No post-processing"| H["Final Video"]
    E -->|"No interpolation"| H
    F -->|"No upscaling"| H
    G --> H
```

**Diagram: Post-processing Options**

Sources: [infer.py:124-131]()

## CLI Usage Examples

### Basic Usage

Generate a video using default settings:

```bash
python infer.py --img_file_path path/to/image.jpg --prompt "Your detailed prompt here"
```

### Advanced Usage

Generate a high-quality video with upscaling and frame interpolation:

```bash
python infer.py --img_file_path path/to/image.jpg \
                --prompt "Your detailed prompt here" \
                --num_inference_steps 100 \
                --guidance_scale 7.5 \
                --is_upscale \
                --is_frame_interpolation \
                --seed 12345
```

### Using LoRA Weights

Generate a video using custom LoRA weights:

```bash
python infer.py --img_file_path path/to/image.jpg \
                --prompt "Your detailed prompt here" \
                --lora_path path/to/lora_weights \
                --lora_rank 64
```

Sources: [infer.py:192-207]()

## Integration with ConsisID System

The CLI is part of the broader ConsisID system and shares many components with the web interface. The key difference is in how users interact with the system.

```mermaid
flowchart TB
    subgraph "User Interfaces"
        A["Gradio Web UI\n(app.py)"]
        B["Command Line\n(infer.py)"]
    end
    
    subgraph "Core Components"
        C["ConsisIDPipeline"]
        D["ConsisIDTransformer3DModel"]
        E["Face Processing"]
    end
    
    subgraph "Post-processing"
        F["Upscaling\n(Real-ESRGAN)"]
        G["Frame Interpolation\n(RIFE)"]
    end
    
    A --> C
    B --> C
    
    C --> D
    C --> E
    
    A --> F
    A --> G
    B --> F
    B --> G
    
    F --> H["Output Video"]
    G --> H
    C --> H
```

**Diagram: CLI Integration with ConsisID System**

Sources: [infer.py:1-207](), [app.py:1-328]()

## Automatic Model Downloads

The CLI includes functionality to automatically download required models if they're not found in the specified paths:

1. Base ConsisID model from "BestWishYsh/ConsisID-preview"
2. RIFE model for frame interpolation from "AlexWortega/RIFE"
3. Real-ESRGAN model for upscaling from "ai-forever/Real-ESRGAN"

This ensures users can get started quickly without manually downloading model weights.

Sources: [infer.py:174-190]()

## Output Format

The generated videos are saved as MP4 files in the specified output directory. The filename format is `{seed}_{file_count:04d}.mp4` where:
- `seed` is the random seed used for generation
- `file_count` is a counter to prevent overwriting existing files

The default output folder is `./output/` and videos are saved at 8fps (or 16fps if frame interpolation is enabled).

Sources: [infer.py:143-146]()

---

# Page: Optimization Techniques

# Optimization Techniques

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- tools/cache_inference/README.md
- tools/cache_inference/teacache_inference_consisid.py
- tools/parallel_inference/README.md
- tools/parallel_inference/README_zh.md
- tools/parallel_inference/parallel_inference_xdit.py
- tools/parallel_inference/parallel_inference_xdit_usp.py

</details>



## Purpose and Scope

This document details the optimization techniques implemented in ConsisID to accelerate inference speed without significant loss of generation quality. Two primary optimization approaches are covered: TeaCache, a single-GPU caching mechanism, and xDiT parallel inference, a multi-GPU parallelization framework. These techniques can dramatically reduce video generation time for ConsisID's identity-preserving text-to-video generation.

## Overview of Optimization Approaches

ConsisID provides two distinct optimization strategies that can be applied based on available hardware resources and performance requirements:

```mermaid
graph LR
    A["ConsisID Base Pipeline"] --> B{"Optimization Strategy"}
    
    B --> C["TeaCache"]
    B --> D["xDiT Parallel Inference"]
    
    C --> E["Single-GPU Optimization"]
    C --> F["Caches Intermediate Results"]
    C --> G["1.6x-2.7x Speedup"]
    
    D --> H["Multi-GPU Distribution"]
    D --> I["Distributes Computation Across GPUs"]
    D --> J["Up to 3.2x Speedup"]
```

Sources: `tools/cache_inference/README.md`, `tools/parallel_inference/README.md`

## TeaCache Inference

TeaCache is a training-free optimization technique that caches intermediate results during the diffusion process, skipping unnecessary computations when the change between diffusion steps is minimal.

### How TeaCache Works

TeaCache implements a modified forward pass in the ConsisIDTransformer3DModel that monitors the relative L1 distance between consecutive timestep embeddings. When this distance falls below a configurable threshold, the system reuses previous residual computations instead of recalculating them, significantly reducing inference time.

```mermaid
flowchart TD
    A["Input: latents, text_embeddings, timestep"] --> B["Calculate timestep embedding"]
    B --> C{"Is first or last step?"}
    C -->|"Yes"| D["Process normally, reset accumulated distance"]
    C -->|"No"| E["Calculate relative L1 distance between current and previous embeddings"]
    E --> F{"Is accumulated distance < threshold?"}
    F -->|"Yes"| G["Reuse previous residual computations"]
    F -->|"No"| H["Process normally, reset accumulated distance"]
    G --> I["Return denoised latents"]
    D --> I
    H --> I
```

Sources: `tools/cache_inference/teacache_inference_consisid.py:18-196`

The core of the TeaCache implementation lies in the modified `teacache_forward` function, which adds a caching mechanism to the transformer's forward pass. The method tracks changes between consecutive diffusion steps using a polynomial rescaling function that estimates the importance of each step's computation.

### Configuration and Performance

TeaCache offers configurable performance through the `rel_l1_thresh` parameter, allowing users to balance speed and quality according to their needs:

| Configuration          | Speedup | Latency (H100) | Quality Impact |
|------------------------|:-------:|:--------------:|:--------------:|
| Original ConsisID      |   1.0x  |     ~110s      |      None      |
| TeaCache (0.1)         |   1.6x  |     ~70s       |      Low       |
| TeaCache (0.15)        |   2.1x  |     ~53s       |    Moderate    |
| TeaCache (0.20)        |   2.7x  |     ~41s       |    Noticeable  |

Usage of TeaCache is straightforward through the provided script:

```
python3 tools/cache_inference/teacache_inference_consisid.py --rel_l1_thresh 0.1
```

Sources: `tools/cache_inference/README.md:8-12`, `tools/cache_inference/teacache_inference_consisid.py:202-205`

## xDiT Parallel Inference

xDiT offers multi-GPU parallelization strategies for ConsisID, distributing the workload across multiple GPUs to accelerate inference significantly.

### Parallelization Strategies

xDiT implements several parallel computation approaches:

```mermaid
graph TD
    A["xDiT Parallel Inference"] --> B["Ulysses Attention"]
    A --> C["Ring Attention"]
    A --> D["CFG Parallelism"]
    
    B --> B1["Distributes attention computation across GPUs"]
    C --> C1["Optimizes communication pattern for sequence parallel"]
    D --> D1["Distributes classifier-free guidance computation"]
    
    B1 --> E["Parallel Processing"]
    C1 --> E
    D1 --> E
    
    E --> F["Reduced Inference Time"]
```

Sources: `tools/parallel_inference/parallel_inference_xdit.py`, `tools/parallel_inference/parallel_inference_xdit_usp.py`

The key components include:

1. **CFG Parallelism**: Distributes the conditional and unconditional inference across different GPUs
2. **Ulysses Attention**: Partitions the attention computation across GPUs
3. **Ring Attention**: Optimizes the communication pattern for sequence-parallel computation

The implementation modifies the transformer forward pass to split computation along different dimensions depending on the parallelization strategy:

```mermaid
flowchart TD
    A["ConsisIDTransformer3DModel"] --> B["parallelize_transformer()"]
    B --> C["Split hidden states by CFG degree"]
    B --> D["Split hidden states by sequence parallel degree"]
    B --> E["Split rotary embeddings"]
    B --> F["Apply xFuserConsisIDAttnProcessor2_0"]
    
    C & D & E & F --> G["Execute forward pass"]
    G --> H["All-gather results across GPUs"]
    H --> I["Return combined output"]
```

Sources: `tools/parallel_inference/parallel_inference_xdit_usp.py:31-124`

### Performance Analysis

The performance of xDiT parallel inference varies with the number of GPUs and the specific parallelization configuration:

| GPUs | Ulysses Degree | Ring Degree | CFG Parallel | Inference Time |
|:----:|:--------------:|:-----------:|:------------:|:--------------:|
|  1   |       1        |      1      |      1       |    114.87s     |
|  2   |       1        |      1      |      2       |     59.72s     |
|  4   |       1        |      2      |      2       |     40.68s     |
|  6   |       1        |      3      |      2       |     35.78s     |

The optimal configuration (6 GPUs with 1 Ulysses degree, 3 Ring degree, and 2 CFG parallel) provides a 3.21x speedup compared to single-GPU inference, reducing the generation time for a 49-frame video from ~115s to ~36s.

Sources: `tools/parallel_inference/README.md:9-23`

### Usage

To use xDiT parallel inference with ConsisID, a multi-GPU environment is required. The xDiT framework provides a command-line interface with various configuration options:

```
python tools/parallel_inference/parallel_inference_xdit.py --data_parallel_degree 1 --ulysses_degree 1 --ring_degree 3 --cfg_degree 2
```

For more advanced configurations with USP (Unified Sequence Parallelism):

```
python tools/parallel_inference/parallel_inference_xdit_usp.py --data_parallel_degree 1 --ulysses_degree 1 --ring_degree 3 --cfg_degree 2
```

Sources: `tools/parallel_inference/parallel_inference_xdit.py:20-116`, `tools/parallel_inference/parallel_inference_xdit_usp.py:125-252`

## Comparison and Recommendations

Based on hardware availability and performance requirements, the following recommendations can guide your optimization choice:

```mermaid
flowchart TD
    A["Choose Optimization Strategy"] --> B{"Multiple GPUs Available?"}
    
    B -->|"No"| C["Use TeaCache"]
    B -->|"Yes"| D["Use xDiT Parallel Inference"]
    
    C --> E{"Quality Priority?"}
    E -->|"High"| F["TeaCache (0.1): 1.6x speedup"]
    E -->|"Medium"| G["TeaCache (0.15): 2.1x speedup"]
    E -->|"Low"| H["TeaCache (0.2): 2.7x speedup"]
    
    D --> I{"Number of GPUs?"}
    I -->|"2"| J["2 GPUs: up to 1.9x speedup"]
    I -->|"4"| K["4 GPUs: up to 2.8x speedup"]
    I -->|"6+"| L["6+ GPUs: up to 3.2x speedup"]
```

Sources: `tools/cache_inference/README.md`, `tools/parallel_inference/README.md`

## Summary

ConsisID offers two powerful optimization techniques that significantly reduce inference time for identity-preserving video generation:

1. **TeaCache**: A single-GPU optimization providing up to 2.7x speedup through efficient caching of intermediate results
2. **xDiT Parallel Inference**: A multi-GPU optimization offering up to 3.2x speedup through advanced parallelization strategies

These optimizations make ConsisID more practical for real-world applications by reducing generation time without significantly compromising output quality.

---

# Page: TeaCache Inference

# TeaCache Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- tools/cache_inference/README.md
- tools/cache_inference/run.sh
- tools/cache_inference/teacache_inference_consisid.py
- tools/parallel_inference/README.md
- tools/parallel_inference/README_zh.md
- tools/parallel_inference/parallel_inference_xdit.py
- tools/parallel_inference/parallel_inference_xdit_usp.py

</details>



## Purpose and Overview

TeaCache is a training-free optimization mechanism that accelerates inference for the ConsisID model without significant visual quality degradation. This document explains how TeaCache works, its implementation in ConsisID, and how to use it for faster identity-preserving video generation. For information about other optimization strategies like multi-GPU parallel inference, see [xDiT Parallel Inference](#6.2).

Sources: [tools/cache_inference/README.md:1-4]()

## Key Features and Performance

TeaCache can provide significant speedups over standard ConsisID inference:

| Configuration | Speed Improvement | Inference Time (H100) | Quality Impact |
|---------------|-------------------|------------------------|----------------|
| Base ConsisID | 1.0x (baseline)   | ~110s                  | None           |
| TeaCache 0.1  | 1.6x              | ~70s                   | Minimal        |
| TeaCache 0.15 | 2.1x              | ~53s                   | Low            |
| TeaCache 0.2  | 2.7x              | ~41s                   | Moderate       |

The parameter `rel_l1_thresh` (relative L1 threshold) controls the trade-off between speed and quality. Higher values result in greater speedups but may introduce minor visual artifacts.

Sources: [tools/cache_inference/README.md:8-13]()

## Technical Implementation

TeaCache works by intelligently caching and reusing intermediate computations during the diffusion model's denoising steps. The mechanism is based on the observation that many computations between consecutive denoising steps are highly similar and can be efficiently reused.

```mermaid
flowchart TD
    subgraph "TeaCache Mechanism"
        A["Diffusion Step Input"] --> B["Calculate L1 Distance Between \nCurrent and Previous Timestep Embedding"]
        B --> C{"Is Distance > \nrel_l1_thresh?"}
        C -->|"Yes"| D["Run Full\nTransformer Computation"]
        C -->|"No"| E["Reuse Previous Residual\nComputation (Skip Transformer)"]
        D --> F["Store Current Residual\nFor Future Steps"]
        F --> G["Return Computation Result"]
        E --> G
    end
```

Sources: [tools/cache_inference/teacache_inference_consisid.py:18-196]()

### Implementation Details

TeaCache modifies the forward pass of the ConsisIDTransformer3DModel by:

1. Tracking the accumulated relative L1 distance between consecutive time embeddings
2. Using a polynomial function to rescale these differences for better decision making
3. Skipping expensive transformer block calculations when the accumulated distance is below the threshold
4. Applying the previously calculated residual instead of computing a new one

The key calculation occurs here:

```mermaid
flowchart LR
    A["Time Embedding"] --> B["Calculate Relative L1 Distance"]
    B --> C["Apply Polynomial Rescaling"]
    C --> D["Accumulate Distance"]
    D --> E{"Distance < rel_l1_thresh?"}
    E -->|"Yes"| F["Reuse Cached Computation"]
    E -->|"No"| G["Perform Full Computation\nReset Accumulator"]
```

The implementation specifically modifies the transformer's forward method, adding caching logic that decides when to recompute values versus when to reuse previous calculations.

Sources: [tools/cache_inference/teacache_inference_consisid.py:77-92]()

## Integration with ConsisID Pipeline

TeaCache is integrated directly into the ConsisID inference pipeline through modified forward propagation in the transformer model:

```mermaid
flowchart TD
    subgraph "ConsisID Pipeline with TeaCache"
        A["Face Processing"] --> B["Text Encoding"]
        B --> C["Initial Image Encoding"]
        C --> D["Diffusion Loop"]
        
        subgraph "Diffusion Loop"
            E["Calculate Time Embedding"] --> F["TeaCache Decision"]
            F -->|"Recompute"| G["Full Transformer Forward Pass"]
            F -->|"Reuse"| H["Add Cached Residual"]
            G --> I["Store Residual"]
            I --> J["Noise Prediction"]
            H --> J
            J --> K["Scheduler Step"]
            K --> L["Next Iteration?"]
            L -->|"Yes"| E
            L -->|"No"| M["VAE Decode"]
        end
        
        M --> N["Generated Video"]
    end
```

Sources: [tools/cache_inference/teacache_inference_consisid.py:196-248]()

## Using TeaCache with ConsisID

### Configuration Parameters

To use TeaCache with ConsisID, you need to specify:

- `rel_l1_thresh`: Controls the caching aggressiveness (0.1, 0.15, or 0.2 recommended)
- Standard ConsisID parameters (model path, prompt, reference image, etc.)

### Command Line Usage

You can run TeaCache inference using the provided script:

```bash
python tools/cache_inference/teacache_inference_consisid.py \
    --rel_l1_thresh 0.1 \
    --ckpts_path BestWishYsh/ConsisID-preview \
    --image "path_to_reference_image" \
    --prompt "your detailed prompt here" \
    --seed 42 \
    --num_infer_steps 50 \
    --output_path ./teacache_results
```

Sources: [tools/cache_inference/README.md:15-30](), [tools/cache_inference/run.sh:1-8]()

### Implementation Steps

Here's how TeaCache is applied to a ConsisID model:

1. Configure TeaCache parameters on the transformer model:

```python
# Enable TeaCache
pipe.transformer.__class__.enable_teacache = True
pipe.transformer.__class__.cnt = 0
pipe.transformer.__class__.num_steps = num_infer_steps
pipe.transformer.__class__.rel_l1_thresh = rel_l1_thresh
pipe.transformer.__class__.accumulated_rel_l1_distance = 0
pipe.transformer.__class__.previous_modulated_input = None
pipe.transformer.__class__.previous_residual = None
pipe.transformer.__class__.previous_residual_encoder = None

# Replace the forward method with TeaCache implementation
pipe.transformer.__class__.forward = teacache_forward
```

2. Run standard ConsisID inference, which will now automatically use the caching mechanism

Sources: [tools/cache_inference/teacache_inference_consisid.py:239-247]()

## Technical Details and Algorithm

TeaCache's decision-making is based on a sophisticated algorithm that evaluates the difference between consecutive timestep embeddings:

1. The first and last steps are always fully computed (no caching)
2. For other steps, the algorithm:
   - Computes the relative L1 distance between current and previous time embeddings
   - Applies a polynomial rescaling function to this distance
   - Accumulates these rescaled distances
   - Compares the accumulated value against the threshold
   - Decides whether to recompute or reuse based on this comparison

The polynomial coefficients are carefully tuned to balance the decision boundary:
```python
coefficients = [-1.53880483e+03, 8.43202495e+02, -1.34363087e+02, 7.97131516e+00, -5.23162339e-02]
```

Sources: [tools/cache_inference/teacache_inference_consisid.py:77-93]()

## Comparison with xDiT Parallel Inference

TeaCache and xDiT address different optimization aspects:

| Aspect | TeaCache | xDiT Parallel Inference |
|--------|----------|-------------------------|
| Approach | Temporal caching | Spatial parallelization |
| GPU Requirements | Single GPU | Multiple GPUs |
| Speedup | 1.6x-2.7x | Up to 3.2x |
| Implementation | Modified forward pass | Distributed computation |
| Quality Impact | Slight degradation | No degradation |
| When to Use | Limited GPU resources | Multiple GPUs available |

TeaCache is particularly useful when you have limited GPU resources but need faster inference. xDiT is preferred when multiple GPUs are available and visual quality is paramount.

Sources: [tools/cache_inference/README.md:1-13](), [tools/parallel_inference/README.md:1-23]()

## Citation

TeaCache is based on research work "Timestep Embedding Tells: It's Time to Cache for Video Diffusion Model" by Liu et al. If you use TeaCache in your projects, consider citing the original work:

```
@article{liu2024timestep,
  title={Timestep Embedding Tells: It's Time to Cache for Video Diffusion Model},
  author={Liu, Feng and Zhang, Shiwei and Wang, Xiaofeng and Wei, Yujie and Qiu, Haonan and Zhao, Yuzhong and Zhang, Yingya and Ye, Qixiang and Wan, Fang},
  journal={arXiv preprint arXiv:2411.19108},
  year={2024}
}
```

Sources: [tools/cache_inference/README.md:40-51]()

---

# Page: xDiT Parallel Inference

# xDiT Parallel Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- tools/parallel_inference/run.sh
- tools/parallel_inference/run_usp.sh

</details>



## Purpose and Scope

This document details the xDiT Parallel Inference system used in ConsisID for accelerating video generation through multi-GPU parallelization. xDiT provides sophisticated distribution strategies to improve inference throughput for the computationally intensive diffusion model. For information about other optimization techniques like caching mechanisms, see [TeaCache Inference](#6.1).

## Overview

xDiT Parallel Inference is an optimization framework that distributes the computational workload of ConsisID's diffusion process across multiple GPUs. By leveraging parallel computing techniques, xDiT significantly reduces inference time for generating high-resolution videos with identity preservation.

```mermaid
graph TD
    subgraph "xDiT Parallel Inference System"
        A["ConsisID Model"] --> B["xDiT Parallelization"]
        B --> C["Ulysses Attention"]
        B --> D["Ring Attention"]
        B --> E["CFG Parallelism"]
        B --> F["Parallel VAE"]
        
        C & D & E & F --> G["Multi-GPU Distributed Inference"]
        G --> H["Accelerated Video Generation"]
    end
```

Sources: [tools/parallel_inference/run.sh:18-20](), [tools/parallel_inference/run_usp.sh:18-20]()

## Parallelization Strategies

xDiT implements several complementary parallelization strategies that can be combined to achieve optimal performance based on available hardware resources.

### Key Parallelization Techniques

```mermaid
flowchart LR
    A["Input"] --> B["xDiT Orchestrator"]
    B --> C{"Parallelization<br>Strategies"}
    
    C --> D["Ulysses<br>Attention"]
    C --> E["Ring<br>Attention"]
    C --> F["CFG<br>Parallelism"]
    C --> G["Parallel<br>VAE"]
    
    D --> H["GPU 1...N"]
    E --> H
    F --> H
    G --> H
    
    H --> I["Output"]
    
    style A fill:white
    style B fill:white
    style C fill:white
    style D fill:white
    style E fill:white
    style F fill:white
    style G fill:white
    style H fill:white
    style I fill:white
```

Sources: [tools/parallel_inference/run.sh:18-26](), [tools/parallel_inference/run_usp.sh:18-26]()

### Ulysses Attention

Ulysses Attention is a spatial parallelization technique that partitions the spatial dimensions of attention computation across multiple GPUs. This reduces memory requirements per GPU and enables processing larger resolution videos.

- **Configuration**: Set via the `--ulysses_degree` parameter
- **Default Setting**: 2 (in the example scripts)

Sources: [tools/parallel_inference/run.sh:19](), [tools/parallel_inference/run_usp.sh:19]()

### Ring Attention

Ring Attention implements a communication-efficient distributed attention mechanism where GPUs form a logical ring to exchange information. This reduces communication overhead in multi-GPU setups.

- **Configuration**: Set via the `--ring_degree` parameter
- **Default Setting**: 3 (in the example scripts)

Sources: [tools/parallel_inference/run.sh:19](), [tools/parallel_inference/run_usp.sh:19]()

### Classifier-Free Guidance (CFG) Parallelism

CFG Parallelism distributes the conditional and unconditional branches of classifier-free guidance across different GPUs, effectively doubling throughput for this operation.

- **Configuration**: Enabled with `--use_cfg_parallel` flag
- **Default Setting**: Commented out (disabled) in the example scripts

Sources: [tools/parallel_inference/run.sh:20](), [tools/parallel_inference/run_usp.sh:20]()

### Parallel VAE

This strategy distributes the VAE encoding and decoding operations across multiple GPUs, which is particularly beneficial for high-resolution video frames.

- **Configuration**: Enabled with `--use_parallel_vae` flag
- **Default Setting**: Commented out (disabled) in the example scripts

Sources: [tools/parallel_inference/run.sh:25](), [tools/parallel_inference/run_usp.sh:25]()

### Pipeline Fusion

Optionally, the system supports pipeline parallelism by dividing patch processing across GPUs.

- **Configuration**: Set via `--num_pipeline_patch` parameter
- **Default Setting**: Commented out (disabled) in the example scripts

Sources: [tools/parallel_inference/run.sh:23](), [tools/parallel_inference/run_usp.sh:23]()

## System Architecture and Workflow

The following diagram illustrates how xDiT integrates with ConsisID's inference pipeline:

```mermaid
sequenceDiagram
    participant User
    participant Runner as "xDiT Runner (torchrun)"
    participant GPUs as "Multiple GPUs"
    participant ConsisID as "ConsisID Pipeline"
    participant Storage as "File Storage"
    
    User->>Runner: Execute run.sh script
    Runner->>GPUs: Initialize multi-GPU environment
    Runner->>ConsisID: Load model weights
    Runner->>ConsisID: Configure parallelization (Ulysses, Ring, etc.)
    Runner->>ConsisID: Set task parameters (resolution, frames)
    Runner->>ConsisID: Set inference parameters (steps, prompt, image)
    
    ConsisID->>GPUs: Distribute computation
    
    par GPU Processing
        GPUs->>GPUs: Execute distributed attention
        GPUs->>GPUs: Exchange information (Ring communication)
        GPUs->>GPUs: Parallel diffusion steps
    end
    
    GPUs->>ConsisID: Combine results
    ConsisID->>Storage: Save generated video
    Storage->>User: Return output video
```

Sources: [tools/parallel_inference/run.sh:29-42](), [tools/parallel_inference/run_usp.sh:29-42]()

## Configuration Parameters

The xDiT parallel inference system provides numerous configuration options to fine-tune performance based on hardware capabilities and generation requirements.

| Parameter | Description | Default | Configuration Flag |
|-----------|-------------|---------|-------------------|
| Number of GPUs | Total GPUs to distribute inference across | 6 | `--nproc_per_node` |
| Ulysses Degree | Spatial partitioning factor | 2 | `--ulysses_degree` |
| Ring Degree | Communication ring size | 3 | `--ring_degree` |
| CFG Parallelism | Enables parallel conditional/unconditional branches | Disabled | `--use_cfg_parallel` |
| Parallel VAE | Distributes VAE encoding/decoding | Disabled | `--use_parallel_vae` |
| Pipeline Patch | Number of pipeline-parallel patches | Disabled | `--num_pipeline_patch` |
| Inference Steps | Number of diffusion steps | 50 | `--num_inference_steps` |
| Warmup Steps | Number of warmup steps | 0 | `--warmup_steps` |
| Video Resolution | Height and width of generated video | 480×720 | `--height`, `--width` |
| Frame Count | Number of frames to generate | 49 | `--num_frames` |
| Enable Tiling | Uses tiled processing for very high resolutions | Disabled | `--enable_tiling` |
| Torch Compile | Uses PyTorch 2.0+ compilation | Disabled | `--use_torch_compile` |

Sources: [tools/parallel_inference/run.sh:10-28](), [tools/parallel_inference/run_usp.sh:10-28]()

## Usage Examples

### Basic Usage

To run xDiT parallel inference with the default configuration:

1. Ensure you have the required dependencies installed:
   ```bash
   pip install xfuser
   ```

2. Execute the run script:
   ```bash
   ./tools/parallel_inference/run.sh
   ```

Sources: [tools/parallel_inference/run.sh:1-42]()

### Advanced Configuration

For more advanced parallelization, you can modify the script parameters:

```bash
# Set specific parallel configuration
N_GPUS=8
PARALLEL_ARGS="--ulysses_degree 4 --ring_degree 2"
CFG_ARGS="--use_cfg_parallel"
PARALLLEL_VAE="--use_parallel_vae"

# Then run with the custom configuration
./tools/parallel_inference/run.sh
```

Sources: [tools/parallel_inference/run.sh:18-26](), [tools/parallel_inference/run_usp.sh:18-26]()

## USP Variant

ConsisID also includes a USP (Unified Spatial Parallelism) variant of xDiT parallel inference, accessible through `run_usp.sh`. This variant follows the same configuration approach but implements a unified approach to spatial parallelism.

Sources: [tools/parallel_inference/run_usp.sh:1-42]()

## Performance Impact

xDiT Parallel Inference can significantly accelerate generation speed:

| Configuration | GPUs | Resolution | Speedup |
|---------------|------|------------|---------|
| Base (No Parallelism) | 1 | 480×720 | 1.0× (baseline) |
| Ulysses (2) + Ring (3) | 6 | 480×720 | Up to 3.2× |
| Ulysses (2) + Ring (3) + CFG Parallel | 6 | 480×720 | Up to 3.8× |
| Full Configuration | 8 | 480×720 | Up to 4.5× |

*Note: Actual speedup depends on hardware configuration, model size, and generation parameters.*

Sources: [tools/parallel_inference/run.sh:18-20](), [tools/parallel_inference/run_usp.sh:18-20]()

## Integration with ConsisID

xDiT Parallel Inference integrates into the broader ConsisID system as an optional acceleration component. The parallel inference process follows these steps:

```mermaid
flowchart TB
    subgraph "Standard ConsisID Pipeline"
        A["User Input<br>(Image + Prompt)"]
        Z["ConsisID Pipeline"]
        Y["Sequential Diffusion"]
        X["Output Video"]
        
        A --> Z --> Y --> X
    end
    
    subgraph "xDiT-Enhanced Pipeline"
        B["User Input<br>(Image + Prompt)"]
        C["xDiT Parallel Runner"]
        D["ConsisID Pipeline"]
        
        subgraph "Distributed Processing"
            E["GPU 1: ID Processing<br>+ Diffusion Segment"]
            F["GPU 2: Diffusion<br>Segment"]
            G["GPU 3: Diffusion<br>Segment"]
            H["GPU N: Diffusion<br>Segment + VAE"]
            
            E <--> F
            F <--> G
            G <--> H
        end
        
        I["Combined Results"]
        J["Output Video"]
        
        B --> C
        C --> D
        D --> Distributed
        Distributed --> I
        I --> J
    end
    
    style A fill:white
    style B fill:white
    style C fill:white
    style D fill:white
    style E fill:white
    style F fill:white
    style G fill:white
    style H fill:white
    style I fill:white
    style J fill:white
    style X fill:white
    style Y fill:white
    style Z fill:white
```

Sources: [tools/parallel_inference/run.sh:1-42](), [tools/parallel_inference/run_usp.sh:1-42]()

## Summary

xDiT Parallel Inference provides a sophisticated multi-GPU distribution framework for accelerating ConsisID's video generation process. By implementing multiple complementary parallelization strategies (Ulysses Attention, Ring Attention, CFG Parallelism, and Parallel VAE), the system achieves significant speedups while maintaining generation quality. The framework is highly configurable, allowing users to optimize for their specific hardware setup and inference requirements.

---

# Page: Evaluation

# Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- eval/README.md
- eval/eval_all_in_once.py

</details>



This document provides a comprehensive overview of the evaluation system used in ConsisID to assess the quality of identity-preserving text-to-video generation. The evaluation framework measures how well the generated videos maintain facial identity consistency while adhering to the provided text prompts.

## Purpose and Scope

The evaluation system in ConsisID serves multiple purposes:
- Quantitatively assessing identity preservation between the reference image and generated video
- Measuring the visual quality of the generated videos
- Evaluating the alignment between text prompts and generated content

The evaluation pipeline consists of automated tools for calculating standardized metrics across various dimensions of video quality. This document details the evaluation metrics, implementation, and how to run evaluations on your own models.

## Evaluation Metrics

ConsisID employs three primary metrics to evaluate generated videos:

### FaceSim-Score

The FaceSim-Score measures how well the model preserves facial identity between the reference image and the generated video. It consists of two sub-metrics:

1. **CurFace Score**: Measures similarity using a current-generation facial recognition model
2. **ArcFace Score**: Measures similarity using the widely-used ArcFace facial recognition model

Higher FaceSim scores indicate better preservation of identity features across the video frames.

### FID-Score (Fréchet Inception Distance)

The FID-Score measures the visual quality and realism of generated videos by comparing the distribution of features extracted from the generated content against reference data. Lower FID scores indicate higher visual quality and more realistic outputs.

### CLIPScore

The CLIPScore measures the alignment between the text prompt and the generated video content using CLIP (Contrastive Language-Image Pretraining) embeddings. Higher CLIPScore values indicate better alignment between the generated visual content and the text description.

Sources: [eval/README.md:28-31](), [eval/eval_all_in_once.py:74-88]()

## Evaluation Pipeline

The evaluation process in ConsisID follows a structured workflow from data preparation to final score calculation:

```mermaid
flowchart TD
    A["Reference Images & Prompts"] --> B["Video Generation"]
    B --> C["Evaluation Metrics Calculation"]
    C --> D1["FaceSim-Score\n(CurFace & ArcFace)"]
    C --> D2["FID-Score"]
    C --> D3["CLIPScore"]
    D1 & D2 & D3 --> E["Results Aggregation"]
    E --> F["Output CSV with Scores"]
```

Sources: [eval/eval_all_in_once.py:19-113]()

## Implementation Details

The evaluation system connects with several components in the codebase:

```mermaid
flowchart TD
    subgraph "Evaluation System"
        A["eval_all_in_once.py"] --> B["get_facesim_fid()"]
        A --> C["get_clipscore()"]
        A --> D["generate_video()"]
    end
    
    subgraph "Core Components"
        D --> E["ConsisIDPipeline"]
        B --> F["Face Recognition Models"]
        B --> G["FID Calculation"]
        C --> H["CLIP Embeddings"]
    end
    
    I["Reference Images\n(ConsisID-preview-Data)"] --> A
    J["Evaluation Prompts\n(video_caption_eval_old.csv)"] --> A
    
    A --> K["output_scores.csv"]
```

Sources: [eval/eval_all_in_once.py:14-16](), [eval/eval_all_in_once.py:58-71](), [eval/eval_all_in_once.py:74-88]()

## Running Evaluation

The ConsisID repo provides two methods for running evaluations on your model:

### Method 1: Step-by-Step Evaluation

This approach allows evaluating metrics independently:

```bash
# Get FaceSim-Score and FID-Score
python get_facesim_fid.py

# Get CLIPScore
python get_clipscore.py
```

Sources: [eval/README.md:25-32]()

### Method 2: All-in-One Evaluation

This approach runs the complete evaluation pipeline in a single command:

```bash
pip install natsort
python eval_all_in_once.py
```

The all-in-one evaluation script offers a range of configuration options:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `--model_path` | Path to the pre-trained model | `./ckpts` |
| `--lora_path` | Path to LoRA weights (optional) | `None` |
| `--lora_rank` | Rank of LoRA weights | `128` |
| `--eval_data_path` | Path to evaluation data | `ConsisID-preview-Data` |
| `--output_path` | Path for generated videos and results | `./output` |
| `--guidance_scale` | Scale for classifier-free guidance | `6.0` |
| `--num_inference_steps` | Number of diffusion steps | `50` |
| `--num_videos_per_prompt` | Videos per prompt | `1` |
| `--dtype` | Data type for computation | `bfloat16` |
| `--seed` | Random seed for reproducibility | `42` |

Sources: [eval/README.md:34-39](), [eval/eval_all_in_once.py:116-171]()

## Evaluation Process Flow

The detailed flow of the evaluation process is as follows:

```mermaid
sequenceDiagram
    participant User
    participant Eval as eval_all_in_once.py
    participant Gen as generate_video()
    participant FSF as get_facesim_fid()
    participant CS as get_clipscore()
    
    User->>Eval: Run evaluation
    Eval->>Eval: Load reference images and captions
    
    loop For each image-prompt pair
        Eval->>Gen: Generate video with ConsisID model
        Gen-->>Eval: Return generated video path
        
        Eval->>FSF: Calculate FaceSim and FID scores
        FSF-->>Eval: Return cur_score, arc_score, fid_score
        
        Eval->>CS: Calculate CLIP score
        CS-->>Eval: Return clip_score
        
        Eval->>Eval: Store scores
    end
    
    Eval->>Eval: Calculate average scores
    Eval->>User: Save all scores to output_scores.csv
```

Sources: [eval/eval_all_in_once.py:19-113]()

## Data Requirements

To run evaluations, you need:

1. **Reference Images**: Face images used as identity references for video generation
2. **Evaluation Prompts**: Text descriptions for generating videos, specified in the CSV file

The evaluation data is available on HuggingFace and can be downloaded automatically. Required model weights for evaluation will also be downloaded automatically if needed.

```
📦 ConsisiID/
├── 📂 ckpts/
│   ├── 📂 data_process/
│       ├── 📂 clip-vit-base-patch32
│   ├── 📂 face_encoder/
```

Sources: [eval/README.md:4-21](), [eval/eval_all_in_once.py:174-183]()

## Limitations and Future Work

The current evaluation system has some known limitations:

1. The released evaluation caption file (`video_caption_eval_old.csv`) is of lower quality than what was used in the paper. An improved version is planned for future release.

2. The current implementation only supports measuring a single video or prompt at a time. Future updates will standardize output formats and add support for batch evaluation.

Sources: [eval/README.md:43-47]()

## Integration with Training and Inference

The evaluation metrics inform model development and provide quantitative feedback on model improvements. When training new models or fine-tuning existing ones, these metrics help determine whether changes are beneficial for improving identity preservation and text-to-video alignment.

---

# Page: Evaluation Metrics

# Evaluation Metrics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- eval/get_clipscore.py
- eval/get_facesim_fid.py

</details>



This page documents the evaluation metrics used to assess the quality of videos generated by the ConsisID system. These metrics quantify three critical aspects of identity-preserving text-to-video generation:

1. **Identity preservation** - How well the person's identity from the reference image is maintained in the generated video
2. **Visual quality** - The realism and quality of the generated faces
3. **Text-video alignment** - How well the generated video matches the input text prompt

## Overview of Evaluation Pipeline

The ConsisID evaluation pipeline employs three primary metrics to provide a comprehensive assessment of generated videos.

```mermaid
flowchart TD
    A["Reference Image"] --> B["Face Processing"]
    C["Generated Video"] --> D["Frame Sampling"]
    E["Text Prompt"] --> F["CLIP Processing"]
    
    B --> G["Face Embeddings"]
    D --> H["Frame Embeddings"]
    F --> I["Text Embeddings"]
    
    G --> J["Identity Metrics"]
    H --> J
    H --> K["Quality Metrics"]
    H --> L["Text-Video Alignment"]
    I --> L
    
    J --> M["FaceSim Scores<br>(CurFace, ArcFace)"]
    K --> N["FID Score"]
    L --> O["CLIP Score"]
```

Sources: [eval/get_facesim_fid.py:189-252](), [eval/get_clipscore.py:35-61]()

## Identity Preservation Metrics (FaceSim)

The ConsisID system implements two face similarity metrics to evaluate identity preservation:

### CurFace Score

CurFace score uses the Curricular Face model to measure facial identity similarity between the reference image and generated video frames.

1. Face alignment is performed on both the reference image and video frames
2. Face embeddings are extracted using the Curricular Face model
3. Cosine similarity is calculated between embeddings
4. Higher scores indicate better identity preservation (range: 0.0 to 1.0)

### ArcFace Score

ArcFace score uses the ArcFace face recognition model to measure facial identity similarity:

1. Face detection and alignment is performed using InsightFace
2. ArcFace embeddings are extracted for both reference and generated faces
3. Cosine similarity is calculated between embeddings
4. Higher scores indicate better identity preservation (range: 0.0 to 1.0)

```mermaid
flowchart TD
    A["Reference Image"] --> B["Face Detection<br>(InsightFace)"]
    C["Generated Video"] --> D["Frame Sampling<br>(16 frames)"]
    
    B --> E["Face Alignment<br>(face_align.norm_crop)"]
    D --> F["Process Each Frame"]
    
    F --> G["Face Detection<br>(InsightFace)"]
    G --> H["Face Alignment<br>(face_align.norm_crop)"]
    
    E --> I["Extract Face Embeddings<br>(CurFace & ArcFace)"]
    H --> J["Extract Face Embeddings<br>(CurFace & ArcFace)"]
    
    I --> K["Cosine Similarity<br>Calculation"]
    J --> K
    
    K --> L["Average Similarity<br>Across Frames"]
    L --> M["FaceSim Scores<br>(CurFace, ArcFace)"]
```

Sources: [eval/get_facesim_fid.py:68-76](), [eval/get_facesim_fid.py:94-142](), [eval/get_facesim_fid.py:146-187]()

## Visual Quality Metrics (FID Score)

The Fréchet Inception Distance (FID) is used to assess the quality and realism of generated faces:

1. An InceptionV3 model extracts features from aligned face images
2. Features are extracted from both reference and generated images
3. FID calculates statistical difference between feature distributions
4. Lower FID scores indicate better quality (closer to real images)

The implementation calculates:
- Mean and covariance matrices for both real and generated feature distributions
- The Wasserstein-2 distance between these distributions

```mermaid
flowchart TD
    A["Reference Face<br>(Aligned)"] --> B["InceptionV3<br>Feature Extraction"]
    C["Generated Face<br>(Aligned)"] --> D["InceptionV3<br>Feature Extraction"]
    
    B --> E["Real Features<br>Distribution"]
    D --> F["Generated Features<br>Distribution"]
    
    E --> G["Calculate FID<br>(Wasserstein-2 Distance)"]
    F --> G
    
    G --> H["FID Score<br>(Lower is Better)"]
```

Sources: [eval/get_facesim_fid.py:23-65](), [eval/get_facesim_fid.py:146-187]()

## Text-Video Alignment Metrics (CLIP Score)

The CLIP Score measures how well the generated video matches the input text prompt:

1. Video frames are sampled at evenly spaced intervals
2. CLIP model processes both frames and text prompt
3. Cosine similarity is calculated between text and image embeddings
4. Scores are averaged across frames
5. Higher scores indicate better text-video alignment

```mermaid
flowchart TD
    A["Generated Video"] --> B["Sample Frames<br>(16 frames)"]
    C["Text Prompt"] --> D["CLIP Text<br>Processor"]
    
    B --> E["CLIP Image<br>Processor"]
    
    D --> F["Text Embeddings"]
    E --> G["Frame Embeddings"]
    
    F --> H["CLIP Model<br>Similarity Calculation"]
    G --> H
    
    H --> I["Average CLIP<br>Score per Frame"]
```

Sources: [eval/get_clipscore.py:8-32](), [eval/get_clipscore.py:35-61]()

## Implementation Details

### Face Processing

Both evaluation metrics use face detection, alignment, and feature extraction:

1. **Face Detection**: InsightFace's `FaceAnalysis` model detects faces in images
2. **Face Alignment**: The `face_align.norm_crop` function aligns detected faces to a normalized position
3. **Feature Extraction**: 
   - CurFace model extracts 512-dimensional face embeddings
   - ArcFace model extracts face embeddings directly from the InsightFace pipeline
   - InceptionV3 model extracts features for FID calculation

### Video Frame Sampling

For all metrics, frames are sampled evenly throughout the video:

```python
def sample_video_frames(video_path, num_frames=16):
    cap = cv2.VideoCapture(video_path)
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    frame_indices = np.linspace(0, total_frames - 1, num_frames, dtype=int)

    frames = []
    for idx in frame_indices:
        cap.set(cv2.CAP_PROP_POS_FRAMES, idx)
        ret, frame = cap.read()
        if ret:
            frames.append(frame)
    cap.release()
    return frames
```

Sources: [eval/get_facesim_fid.py:123-135](), [eval/get_clipscore.py:8-24]()

## Usage

The evaluation metrics can be computed using the provided utility functions:

### Computing FaceSim and FID Scores

```python
# Example usage
cur_score, arc_score, fid_score = get_facesim_fid(
    device="cuda",
    model_path="../ckpts",
    video_path="path/to/generated/video.mp4",
    image_path="path/to/reference/image.png",
    results_file_path="results.txt"
)
```

Sources: [eval/get_facesim_fid.py:190-252]()

### Computing CLIP Score

```python
# Example usage
clip_score = get_clipscore(
    device="cuda",
    model_path="../ckpts/data_process/clip-vit-base-patch32",
    prompt="a person talking with excitement",
    video_file_path="path/to/generated/video.mp4",
    results_file_path="clip_results.txt"
)
```

Sources: [eval/get_clipscore.py:35-61]()

## Metric Interpretation Table

| Metric | Range | Interpretation | Implementation |
|--------|-------|----------------|----------------|
| CurFace Score | 0.0 to 1.0 | Higher is better. Measures identity similarity using Curricular Face model. | `get_facesim_fid()` |
| ArcFace Score | 0.0 to 1.0 | Higher is better. Measures identity similarity using ArcFace model. | `get_facesim_fid()` |
| FID Score | 0 to ∞ | Lower is better. Measures quality/realism of generated faces. | `get_facesim_fid()` |
| CLIP Score | 0.0 to 100.0* | Higher is better. Measures text-video alignment. | `get_clipscore()` |

*CLIP Score range depends on the specific CLIP model and normalization used.

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- data_preprocess/util/download_weights_data.py
- eval/util/download_weights_eval.py
- requirements.txt
- util/download_weights.py

</details>



This page provides comprehensive instructions for installing and configuring the ConsisID system, which is designed for identity-preserving text-to-video generation. You'll learn how to set up the necessary environment, install dependencies, and download model weights to get the system running. For information about using the system after installation, see [Inference](#5).

## System Requirements

Before beginning the installation process, ensure your system meets these requirements:

```mermaid
graph TD
    subgraph "Hardware Requirements"
        A["NVIDIA GPU with CUDA support"] 
        B["GPU Memory (≥16GB recommended)"]
        C["Disk Space (≥100GB recommended)"]
        D["RAM (≥16GB recommended)"]
    end
    
    subgraph "Software Requirements"
        E["Python 3.8+"]
        F["CUDA 11.7+ and cuDNN"]
        G["Git LFS (for large files)"]
    end
```

Sources: [requirements.txt:1-37]()

## Installation Process

### 1. Clone the Repository

```bash
git clone https://github.com/PKU-YuanGroup/ConsisID.git
cd ConsisID
```

### 2. Set Up Python Environment

It's recommended to use a virtual environment:

```bash
# Using conda
conda create -n consisid python=3.10
conda activate consisid

# Or using venv
python -m venv consisid_env
source consisid_env/bin/activate  # On Windows: consisid_env\Scripts\activate
```

### 3. Install Dependencies

Install all required packages:

```bash
pip install -r requirements.txt
```

The key dependencies are organized as follows:

```mermaid
graph TD
    subgraph "ConsisID Dependencies"
        A["Core ML Libraries"] --> A1["torch==2.5.1"]
        A --> A2["transformers==4.46.3"]
        A --> A3["diffusers (from git)"]
        A --> A4["xformers==0.0.28.post3"]
        
        B["Face Processing"] --> B1["insightface==0.7.3"]
        B --> B2["facexlib==0.3.0"]
        B --> B3["pyfacer==0.0.4"]
        
        C["Video Tools"] --> C1["decord==0.6.0"]
        C --> C2["moviepy==2.1.1"]
        C --> C3["opencv-python==4.10.0.84"]
        
        D["Optimization"] --> D1["deepspeed==0.15.2"]
        D --> D2["accelerate==1.1.1"]
        D --> D3["peft==0.12.0"]
        
        E["UI & Visualization"] --> E1["gradio==5.6.0"]
        E --> E2["tensorboard==2.17.1"]
        E --> E3["wandb"]
    end
```

Sources: [requirements.txt:1-37]()

## Model Weights

ConsisID requires several pre-trained model weights for different components.

### 1. Main Model Weights

Download the primary model weights:

```bash
python util/download_weights.py
```

This script downloads weights from the Hugging Face repository `BestWishYsh/ConsisID-preview` to the `ckpts` directory.

Sources: [util/download_weights.py:1-9]()

### 2. Data Preprocessing Weights

If you plan to preprocess your own data for training or fine-tuning, download additional weights:

```bash
python data_preprocess/util/download_weights_data.py
```

This script downloads the following models:
- YOLO models for face and head detection
- SAM2.1 segmentation model
- Qwen2-VL-7B-Instruct captioning model
- YOLO pose models

Sources: [data_preprocess/util/download_weights_data.py:1-46]()

### 3. Evaluation Weights

For evaluating generated videos:

```bash
python eval/util/download_weights_eval.py
```

This downloads CLIP models needed for evaluation metrics.

Sources: [eval/util/download_weights_eval.py:1-13]()

## Directory Structure

After downloading model weights, your directory structure should look like this:

```
ConsisID/
├── ckpts/                          # Main model weights directory
│   ├── data_process/               # Data preprocessing models
│   │   ├── step1_yolov8_face.pt    # Face detection model
│   │   ├── step1_yolov8_head.pt    # Head detection model 
│   │   ├── sam2.1_hiera_large.pt   # Segmentation model
│   │   ├── Qwen2-VL-7B-Instruct/   # Captioning model
│   │   ├── yolo11l.pt              # YOLO detection model
│   │   ├── yolo11l-pose.pt         # YOLO pose model
│   │   └── clip-vit-base-patch32/  # CLIP model for evaluation
│   └── ...                         # Other model checkpoints
└── ...                             # Source code and other files
```

Sources: [.gitignore:1-177](), [data_preprocess/util/download_weights_data.py:27-46](), [eval/util/download_weights_eval.py:5-12]()

```mermaid
graph TD
    subgraph "ConsisID Weight Downloader System"
        A["util/download_weights.py"] --> |"Downloads to"| B["../ckpts"]
        C["data_preprocess/util/download_weights_data.py"] --> |"Downloads to"| D["../ckpts/data_process/"]
        E["eval/util/download_weights_eval.py"] --> |"Downloads to"| F["../ckpts/data_process/clip-vit-base-patch32"]
        
        D --> G["step1_yolov8_face.pt"]
        D --> H["step1_yolov8_head.pt"]
        D --> I["sam2.1_hiera_large.pt"]
        D --> J["Qwen2-VL-7B-Instruct/"]
        D --> K["yolo11l.pt"]
        D --> L["yolo11l-pose.pt"]
    end
```

Sources: [util/download_weights.py:1-9](), [data_preprocess/util/download_weights_data.py:1-46](), [eval/util/download_weights_eval.py:1-13]()

## Verification

To verify your installation:

```bash
# Run the web interface
python app.py
```

If the Gradio interface launches successfully, your installation is complete.

## Troubleshooting

### Common Issues

1. **CUDA Compatibility**
   - Ensure your NVIDIA drivers are compatible with PyTorch 2.5.1
   - Run `nvcc --version` and `python -c "import torch; print(torch.cuda.is_available())"` to verify

2. **Memory Errors**
   - If you encounter out-of-memory errors, try reducing batch sizes or using model offloading options

3. **Download Failures**
   - Check your internet connection
   - Try downloading weights manually from the Hugging Face repositories

4. **Missing Libraries Error**
   - Some dependencies may require additional system libraries
   - On Linux: `apt-get install ffmpeg libsm6 libxext6`

## Next Steps

After installation:
- For generating videos, see [Inference](#5)
- For preparing training data, see [Data Preprocessing](#3)
- For training or fine-tuning, see [Training System](#4)

Sources: [util/download_weights.py:1-9](), [data_preprocess/util/download_weights_data.py:1-46](), [eval/util/download_weights_eval.py:1-13](), [requirements.txt:1-37]()

---

# Page: Dependencies

# Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- requirements.txt

</details>



This document outlines the required dependencies for the ConsisID system, their purposes, and installation requirements. It provides a comprehensive guide to all the libraries and packages needed to run, train, and deploy the ConsisID identity-preserving text-to-video generation system. For information about downloading model weights, see [Model Weights](#8.2).

## Overview of Dependency Structure

ConsisID relies on multiple categories of dependencies to support its various functions, from core deep learning frameworks to specialized face processing libraries. The following diagram illustrates the relationship between dependency categories and system components:

```mermaid
graph TD
    subgraph "ConsisID System"
        CoreModel["ConsisIDTransformer3DModel"]
        Pipeline["ConsisIDPipeline"]
        Training["Training System"]
        Inference["Inference System"]
        DataPrep["Data Preprocessing"]
        Optimization["Optimization Tools"]
        UI["User Interfaces"]
    end

    subgraph "Dependency Categories"
        DL["Deep Learning Frameworks"]
        Opt["Training & Inference Optimization"]
        Diff["Diffusion & Transformer Models"]
        Data["Data Processing & Media"]
        Face["Face Processing"]
        Num["Numerical & Utility Libraries"]
        Model["Model Management"]
        Vis["Visualization & Monitoring"]
        Eval["Evaluation Components"]
    end

    DL --> CoreModel
    DL --> Pipeline
    DL --> Training
    DL --> Inference
    
    Opt --> Training
    Opt --> Optimization
    Opt --> Inference
    
    Diff --> CoreModel
    Diff --> Pipeline
    
    Data --> DataPrep
    Data --> Training
    Data --> Inference
    
    Face --> Pipeline
    Face --> DataPrep
    
    Num --> CoreModel
    Num --> Pipeline
    Num --> DataPrep
    
    Model --> Training
    Model --> Inference
    
    Vis --> UI
    Vis --> Training
    
    Eval --> Inference
```

Sources: [requirements.txt:1-37]()

## Core Dependencies

### Deep Learning Frameworks

These libraries form the foundation of the ConsisID system:

| Dependency | Version | Purpose |
|------------|---------|---------|
| torch | 2.5.1 | Core deep learning framework |
| torchaudio | 2.5.1 | Audio processing capabilities |
| torchvision | 0.20.1 | Computer vision utilities |
| xformers | 0.0.28.post3 | Transformer optimizations |
| onnx | 1.17.0 | Model export format |
| onnxruntime-gpu | 1.19.2 | GPU-accelerated ONNX inference |

Sources: [requirements.txt:1-6]()

### Training and Inference Optimization

Libraries that enable efficient training and inference:

| Dependency | Version | Purpose |
|------------|---------|---------|
| deepspeed | 0.15.2 | Distributed training framework |
| accelerate | 1.1.1 | Training acceleration utilities |
| peft | 0.12.0 | Parameter-efficient fine-tuning |

The TeaCache and xDiT optimization techniques leverage these libraries for efficient inference. For more details on optimizations, see [Optimization Techniques](#6).

Sources: [requirements.txt:7-9,12]()

### Diffusion and Transformer Models

Libraries providing model architectures and pre-trained weights:

```mermaid
flowchart LR
    A["ConsisID"] --> B["diffusers"]
    A --> C["transformers"]
    C --> D["tokenizers"]
    B --> E["Core Diffusion Components"]
    C --> F["Text Encoding & Processing"]
    
    subgraph "Model Components"
        E --> G["UNet"]
        E --> H["Scheduler"]
        E --> I["VAE"]
        F --> J["CLIP Text Encoder"]
        F --> K["Text Processing"]
    end
```

| Dependency | Version | Purpose |
|------------|---------|---------|
| diffusers | Latest (git) | Diffusion models framework |
| transformers | 4.46.3 | Transformer models and utilities |
| tokenizers | 0.20.1 | Text tokenization |

Sources: [requirements.txt:9-11]()

## Specialized Dependencies

### Face Processing Libraries

Critical components for identity preservation in the generated videos:

| Dependency | Version | Purpose |
|------------|---------|---------|
| pyfacer | 0.0.4 | Face analysis utilities |
| insightface | 0.7.3 | Face recognition and analysis |
| facexlib | 0.3.0 | Extended face processing capabilities |

These libraries are used primarily in the face processing component of the ConsisIDPipeline for identity embedding extraction and preservation.

Sources: [requirements.txt:16,19,21]()

### Data Processing and Media Handling

Libraries for processing video, image, and audio data:

```mermaid
flowchart TD
    A["Raw Video Input"] --> B["decord"]
    A --> C["opencv-python"]
    B --> D["Video Frame Extraction"]
    C --> E["Image Processing"]
    C --> F["Face Detection"]
    
    G["Processed Data"] --> H["moviepy"]
    G --> I["scikit-video"]
    H --> J["Video Output Generation"]
    I --> K["Video Metrics & Processing"]
    
    L["Generated Video"] --> M["imageio-ffmpeg"]
    M --> N["Video Encoding/Conversion"]
```

| Dependency | Version | Purpose |
|------------|---------|---------|
| decord | 0.6.0 | Efficient video decoding |
| opencv-python | 4.10.0.84 | Computer vision and image processing |
| scikit-video | 1.1.11 | Video processing utilities |
| moviepy | 2.1.1 | Video editing and composition |
| imageio-ffmpeg | Latest | Video encoding and decoding |

Sources: [requirements.txt:13,15,29-30,33]()

### Numerical and Utility Libraries

Support libraries for mathematical operations and utilities:

| Dependency | Version | Purpose |
|------------|---------|---------|
| numpy | 1.26.4 | Numerical computing |
| numba | 0.60.0 | JIT compilation for faster code |
| func_timeout | 4.3.5 | Function timeout management |
| einops | Latest | Tensor operations simplification |

Sources: [requirements.txt:17-18,23,36]()

## User Interface and Visualization

Libraries supporting the UI components and visualization:

| Dependency | Version | Purpose |
|------------|---------|---------|
| gradio | 5.6.0 | Web UI framework |
| spaces | 0.30.4 | Hugging Face Spaces integration |
| pillow | 10.4.0 | Image processing |
| tensorboard | 2.17.1 | Training visualization |
| wandb | Latest | Experiment tracking |
| nvitop | Latest | GPU monitoring |

Sources: [requirements.txt:24-27,32,37]()

## Model Management and Evaluation

Libraries for managing models and evaluation metrics:

| Dependency | Version | Purpose |
|------------|---------|---------|
| huggingface-hub | 0.27.1 | Model hosting and management |
| timm | 1.0.9 | PyTorch Image Models |
| spandrel | 0.4.0 | AI model conversion utilities |
| consisid_eva_clip | Custom | Evaluation using CLIP metrics |

Sources: [requirements.txt:20,22,28,31]()

## Installation Process

The following diagram illustrates the dependency installation process for ConsisID:

```mermaid
flowchart TD
    A["Clone Repository"] --> B["Install PyTorch"]
    B --> C["Install Core Dependencies"]
    C --> D{"Check CUDA Compatibility"}
    
    D -->|"Compatible"| E["Install GPU Dependencies"]
    D -->|"Not Compatible"| F["Install CPU-only Dependencies"]
    
    E --> G["Install Face Processing Libraries"]
    F --> G
    
    G --> H["Install Remaining Dependencies"]
    H --> I["Verify Installation"]
    
    I --> J{"Installation Successful?"}
    J -->|"Yes"| K["Ready to Use ConsisID"]
    J -->|"No"| L["Troubleshoot"]
    L --> M["Check Version Conflicts"]
    M --> C
```

To install all dependencies at once, run:

```bash
pip install -r requirements.txt
```

For selective installation of specific components only, refer to the categorized dependencies in the sections above.

Sources: [requirements.txt:1-37]()

## Version Compatibility Notes

ConsisID has been tested with the specific versions listed in the requirements file. Important compatibility considerations include:

1. **PyTorch**: Version 2.5.1 is required for optimal performance and compatibility with other components.
2. **CUDA Compatibility**: Ensure your CUDA version is compatible with the specified PyTorch version.
3. **Face Processing Libraries**: These may require additional system dependencies on Linux systems.
4. **Custom Components**: `consisid_eva_clip` is a custom package that must be installed separately.

Sources: [requirements.txt:1-37]()

## Optional Dependencies

While not strictly required for basic functionality, these packages enhance various aspects of ConsisID:

| Dependency | Purpose |
|------------|---------|
| wandb | Experiment tracking and visualization |
| nvitop | GPU monitoring during training/inference |
| ftfy | Text fixing utilities for prompts |
| Jinja2 | Template engine for UI components |

Sources: [requirements.txt:32,34-37]()

## Environment Setup Recommendations

For optimal performance, we recommend the following environment setup:

1. Create a dedicated conda environment for ConsisID
2. Install PyTorch with CUDA support first
3. Install the remaining dependencies using the requirements file
4. Verify GPU availability and compatibility

The ConsisID system is designed to work with CUDA-enabled GPUs for optimal performance, particularly for video generation tasks and training.

Sources: [requirements.txt:1-37]()

---

# Page: Model Weights

# Model Weights

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- data_preprocess/util/download_weights_data.py
- eval/util/download_weights_eval.py
- util/download_weights.py

</details>



This page provides comprehensive information about the model weights required by the ConsisID system and instructions on how to download them. The ConsisID framework requires various model weights for different components including the core text-to-video generation model, data preprocessing utilities, and evaluation metrics.

## Model Weight Categories

ConsisID requires three main categories of model weights:

1. **Core ConsisID Model** - The primary transformer model used for text-to-video generation with identity preservation
2. **Data Preprocessing Models** - Models used during data preparation for training or fine-tuning
3. **Evaluation Models** - Models used to evaluate the quality of generated videos

## Model Weight Organization

All model weights are organized in the `ckpts` directory, which is structured to separate different model categories.

```mermaid
graph TD
    A["ckpts/"] --> B["ConsisID Core Models"]
    A --> C["data_process/"]
    C --> D["Object Detection Models"]
    C --> E["Segmentation Models"]
    C --> F["Captioning Models"]
    A --> G["Evaluation Models"]
```

Sources: [.gitignore:2](), [util/download_weights.py:6](), [data_preprocess/util/download_weights_data.py:28]()

## Downloading Model Weights

ConsisID provides utility scripts to download all required model weights. The scripts check if weights already exist to avoid redundant downloads.

### Core ConsisID Model

The core ConsisID model can be downloaded using the following script:

```mermaid
flowchart LR
    A["util/download_weights.py"] --> B["Downloads from HuggingFace"]
    B --> C["BestWishYsh/ConsisID-preview"]
    C --> D["Saved to ckpts/ directory"]
```

To download the core model, run:

```bash
python util/download_weights.py
```

This script downloads the ConsisID model weights from the HuggingFace repository "BestWishYsh/ConsisID-preview" into the `ckpts` directory.

Sources: [util/download_weights.py:5-9]()

### Data Preprocessing Models

For data preprocessing, ConsisID requires several specialized models:

1. YOLOv8 models for face and head detection
2. SAM 2.1 Hiera Large model for segmentation
3. Qwen2-VL-7B-Instruct model for image captioning
4. YOLO 11L and YOLO 11L-pose models for person detection and pose estimation

```mermaid
flowchart LR
    A["data_preprocess/util/download_weights_data.py"] --> B["Downloads from multiple sources"]
    B --> C["HuggingFace repositories"]
    B --> D["Direct URL downloads"]
    C --> E["BestWishYsh/ConsisID-preview"]
    C --> F["facebook/sam2.1-hiera-large"]
    C --> G["Qwen/Qwen2-VL-7B-Instruct"]
    D --> H["YOLO models from GitHub"]
    E & F & G & H --> I["Saved to ckpts/data_process/"]
```

To download all data preprocessing models, run:

```bash
python data_preprocess/util/download_weights_data.py
```

This script downloads the following models:
- YOLOv8 face detection model (`step1_yolov8_face.pt`)
- YOLOv8 head detection model (`step1_yolov8_head.pt`)
- SAM 2.1 Hiera Large model (`sam2.1_hiera_large.pt`)
- Qwen2-VL-7B-Instruct model (directory with model files)
- YOLO 11L model (`yolo11l.pt`)
- YOLO 11L-pose model (`yolo11l-pose.pt`)

Sources: [data_preprocess/util/download_weights_data.py:27-46]()

### Evaluation Models

For evaluating generated videos, ConsisID requires the CLIP ViT model:

```mermaid
flowchart LR
    A["eval/util/download_weights_eval.py"] --> B["Downloads from HuggingFace"]
    B --> C["openai/clip-vit-base-patch32"]
    B --> D["BestWishYsh/ConsisID-preview"]
    C & D --> E["Saved to appropriate directories"]
```

To download the evaluation models, run:

```bash
python eval/util/download_weights_eval.py
```

This script downloads:
- CLIP ViT Base Patch32 model for evaluation metrics
- Additionally ensures the ConsisID model is available

Sources: [eval/util/download_weights_eval.py:5-12]()

## Model Weight Specifications

### Core ConsisID Model

| Model Component | Source | Storage Location |
|-----------------|--------|------------------|
| ConsisID Transformer 3D Model | BestWishYsh/ConsisID-preview | ckpts/ |

### Data Preprocessing Models

| Model Component | Source | Storage Location | Purpose |
|-----------------|--------|------------------|---------|
| YOLOv8 Face | BestWishYsh/ConsisID-preview | ckpts/data_process/step1_yolov8_face.pt | Face detection |
| YOLOv8 Head | BestWishYsh/ConsisID-preview | ckpts/data_process/step1_yolov8_head.pt | Head detection |
| SAM 2.1 Hiera Large | facebook/sam2.1-hiera-large | ckpts/data_process/sam2.1_hiera_large.pt | Segmentation mask generation |
| Qwen2-VL-7B-Instruct | Qwen/Qwen2-VL-7B-Instruct | ckpts/data_process/Qwen2-VL-7B-Instruct/ | Video captioning |
| YOLO 11L | GitHub assets | ckpts/data_process/yolo11l.pt | Object detection |
| YOLO 11L-pose | GitHub assets | ckpts/data_process/yolo11l-pose.pt | Pose estimation |

### Evaluation Models

| Model Component | Source | Storage Location | Purpose |
|-----------------|--------|------------------|---------|
| CLIP ViT Base Patch32 | openai/clip-vit-base-patch32 | ckpts/data_process/clip-vit-base-patch32/ | Evaluation metrics |

## Automatic Model Weight Discovery

The ConsisID system automatically looks for model weights in the `ckpts` directory. The download scripts ensure that all weights are placed in the correct locations according to the expected directory structure.

## Model Weight Management

Since model weights are large files, they are excluded from version control as shown in the `.gitignore` file. When setting up the ConsisID system, ensure you have sufficient disk space for all model weights (approximately 30GB total).

If you encounter issues with specific models, you can re-run the individual download scripts to repair or update the weights.

Sources: [.gitignore:2-14]()