<!-- source: DeepWiki mcp.deepwiki.com · repo PKU-YuanGroup/ConsisID · page 2 Core Architecture · fetched 2026-11-12 -->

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

