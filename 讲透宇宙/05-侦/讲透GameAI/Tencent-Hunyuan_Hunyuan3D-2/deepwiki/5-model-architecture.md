<!-- source: DeepWiki mcp.deepwiki.com · repo Tencent-Hunyuan/Hunyuan3D-2 · page 5 Model Architecture · fetched 2026-11-12 -->

# Model Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- hy3dgen/shapegen/models/autoencoders/__init__.py
- hy3dgen/shapegen/models/autoencoders/attention_blocks.py
- hy3dgen/shapegen/models/autoencoders/attention_processors.py
- hy3dgen/shapegen/models/autoencoders/model.py
- hy3dgen/shapegen/models/autoencoders/surface_extractors.py
- hy3dgen/shapegen/models/autoencoders/volume_decoders.py
- hy3dgen/shapegen/models/denoisers/__init__.py
- hy3dgen/texgen/hunyuanpaint/unet/modules.py

</details>



This document provides a comprehensive technical overview of the neural network architectures and model components that power Hunyuan3D 2.0's 3D generation capabilities. It covers the core model architectures for both shape generation and texture synthesis stages of the pipeline.

For information about the complete processing pipelines and how these models are orchestrated, see [Core Pipelines](#3). For implementation details of the rendering and processing infrastructure, see [Rendering and Processing](#6).

## Architecture Overview

Hunyuan3D 2.0 employs a two-stage neural architecture: shape generation followed by texture synthesis. The shape generation stage uses a Diffusion Transformer (DiT) combined with a Variational Autoencoder (VAE) to generate 3D geometry from images or text. The texture synthesis stage uses a specialized 2.5D UNet with multi-view attention mechanisms to apply realistic textures to the generated geometry.

**System Architecture Diagram**
```mermaid
graph TB
    subgraph "Shape Generation Architecture"
        HunyuanDiT["Hunyuan3DDiT<br/>Diffusion Transformer"]
        ShapeVAE_Model["ShapeVAE<br/>3D Variational Autoencoder"]
        
        subgraph "VAE Components"
            Transformer_Block["Transformer<br/>Self-Attention Layers"]
            CrossAttentionDecoder_Block["CrossAttentionDecoder<br/>Query-to-Latent Decoder"]
            FourierEmbedder_Block["FourierEmbedder<br/>Positional Encoding"]
        end
        
        subgraph "Volume Processing"
            VanillaVolumeDecoder_Block["VanillaVolumeDecoder"]
            FlashVDMVolumeDecoding_Block["FlashVDMVolumeDecoding"]
            HierarchicalVolumeDecoding_Block["HierarchicalVolumeDecoding"]
        end
    end
    
    subgraph "Texture Generation Architecture"
        UNet2p5D["UNet2p5DConditionModel<br/>2.5D Conditional UNet"]
        
        subgraph "2.5D Attention Blocks"
            Basic2p5DTransformer["Basic2p5DTransformerBlock<br/>Multi-view Transformer"]
            MultiviewAttn["attn_multiview<br/>Cross-view Attention"]
            RefAttn["attn_refview<br/>Reference Attention"]
        end
    end
    
    subgraph "Surface Extraction"
        MCSurfaceExtractor_Block["MCSurfaceExtractor<br/>Marching Cubes"]
        DMCSurfaceExtractor_Block["DMCSurfaceExtractor<br/>Differentiable Marching Cubes"]
    end
    
    HunyuanDiT --> ShapeVAE_Model
    ShapeVAE_Model --> Transformer_Block
    Transformer_Block --> CrossAttentionDecoder_Block
    CrossAttentionDecoder_Block --> FourierEmbedder_Block
    
    ShapeVAE_Model --> VanillaVolumeDecoder_Block
    ShapeVAE_Model --> FlashVDMVolumeDecoding_Block
    ShapeVAE_Model --> HierarchicalVolumeDecoding_Block
    
    VanillaVolumeDecoder_Block --> MCSurfaceExtractor_Block
    FlashVDMVolumeDecoding_Block --> DMCSurfaceExtractor_Block
    
    Basic2p5DTransformer --> MultiviewAttn
    Basic2p5DTransformer --> RefAttn
    UNet2p5D --> Basic2p5DTransformer
```

Sources: [hy3dgen/shapegen/models/autoencoders/model.py:132-190](), [hy3dgen/texgen/hunyuanpaint/unet/modules.py:404-435](), [hy3dgen/shapegen/models/autoencoders/attention_blocks.py:435-494]()

## Shape Generation Models

The shape generation architecture consists of a Diffusion Transformer that operates in a learned latent space defined by a 3D Variational Autoencoder.

### ShapeVAE Architecture

The `ShapeVAE` class extends `VectsetVAE` and serves as the core 3D shape representation model. It uses a transformer-based architecture to process latent vectors and decode them into 3D volumes.

**ShapeVAE Component Diagram**
```mermaid
graph TB
    subgraph "ShapeVAE Core Components"
        PostKL["post_kl<br/>Linear(embed_dim → width)"]
        TransformerBlock["transformer<br/>Transformer(n_ctx=num_latents)"]
        GeoDecoder["geo_decoder<br/>CrossAttentionDecoder"]
        
        subgraph "Transformer Details"
            ResidualAttentionBlock_Detail["ResidualAttentionBlock<br/>n_ctx × layers"]
            MultiheadAttention_Detail["MultiheadAttention<br/>QKVMultiheadAttention"]
            MLP_Detail["MLP<br/>expand_ratio=4"]
        end
        
        subgraph "CrossAttentionDecoder Details"
            QueryProj["query_proj<br/>fourier_embedder.out_dim → width"]
            CrossAttnBlock["cross_attn_decoder<br/>ResidualCrossAttentionBlock"]
            OutputProj["output_proj<br/>width → out_channels"]
        end
    end
    
    PostKL --> TransformerBlock
    TransformerBlock --> GeoDecoder
    
    TransformerBlock --> ResidualAttentionBlock_Detail
    ResidualAttentionBlock_Detail --> MultiheadAttention_Detail
    ResidualAttentionBlock_Detail --> MLP_Detail
    
    GeoDecoder --> QueryProj
    QueryProj --> CrossAttnBlock
    CrossAttnBlock --> OutputProj
```

Sources: [hy3dgen/shapegen/models/autoencoders/model.py:132-190](), [hy3dgen/shapegen/models/autoencoders/attention_blocks.py:397-433](), [hy3dgen/shapegen/models/autoencoders/attention_blocks.py:435-494]()

### Key Architecture Parameters

| Component | Parameter | Default Value | Description |
|-----------|-----------|---------------|-------------|
| `num_latents` | Latent count | Variable | Number of latent vectors in the representation |
| `embed_dim` | Embedding dimension | Variable | Dimension of input latent embeddings |
| `width` | Model width | Variable | Hidden dimension throughout the model |
| `heads` | Attention heads | Variable | Number of attention heads in transformers |
| `num_decoder_layers` | Layer count | Variable | Number of transformer layers |
| `num_freqs` | Fourier frequencies | 8 | Number of frequencies in positional encoding |

Sources: [hy3dgen/shapegen/models/autoencoders/model.py:132-151]()

### Attention Mechanisms

The shape generation models employ sophisticated attention mechanisms for processing 3D spatial information:

#### FourierEmbedder
The `FourierEmbedder` provides positional encoding for 3D query points using sinusoidal embeddings:

```python
# From attention_blocks.py:72-131
out_dim = input_dim * (num_freqs * 2 + temp)  # where temp = 1 if include_input else 0
```

#### Cross-Attention Processing
The `CrossAttentionDecoder` uses query-to-latent cross-attention to decode 3D occupancy from spatial queries:

- **Query Processing**: 3D coordinates → Fourier embeddings → query projections
- **Cross-Attention**: Queries attend to learned latent representations  
- **Output**: Per-query occupancy logits

Sources: [hy3dgen/shapegen/models/autoencoders/attention_blocks.py:36-131](), [hy3dgen/shapegen/models/autoencoders/attention_blocks.py:435-494]()

## Texture Generation Models

The texture generation stage uses a specialized 2.5D UNet architecture that extends standard 2D diffusion models with multi-view attention mechanisms.

### UNet2p5DConditionModel Architecture

The `UNet2p5DConditionModel` wraps a standard `UNet2DConditionModel` and replaces its transformer blocks with `Basic2p5DTransformerBlock` instances that support multi-view processing.

**UNet2p5D Architecture Diagram**
```mermaid
graph TB
    subgraph "UNet2p5DConditionModel Structure"
        BaseUNet["unet<br/>UNet2DConditionModel"]
        DualUNet["unet_dual<br/>UNet2DConditionModel (optional)"]
        
        subgraph "Input Processing"
            ConvIn["conv_in<br/>Conv2d(12 → out_channels)"]
            LearnedClipGen["learned_text_clip_gen<br/>Parameter(1, 77, 1024)"]
            LearnedClipRef["learned_text_clip_ref<br/>Parameter(1, 77, 1024)"]
            CameraEmbed["class_embedding<br/>Embedding(max_cameras, 1280)"]
        end
        
        subgraph "2.5D Transformer Blocks"
            DownBlocks["down_blocks<br/>Basic2p5DTransformerBlock"]
            MidBlocks["mid_block<br/>Basic2p5DTransformerBlock"] 
            UpBlocks["up_blocks<br/>Basic2p5DTransformerBlock"]
        end
    end
    
    BaseUNet --> ConvIn
    BaseUNet --> DownBlocks
    DownBlocks --> MidBlocks
    MidBlocks --> UpBlocks
    
    BaseUNet -.-> DualUNet
    ConvIn --> LearnedClipGen
    ConvIn --> LearnedClipRef
    ConvIn --> CameraEmbed
```

Sources: [hy3dgen/texgen/hunyuanpaint/unet/modules.py:404-435](), [hy3dgen/texgen/hunyuanpaint/unet/modules.py:436-461](), [hy3dgen/texgen/hunyuanpaint/unet/modules.py:458-491]()

### Multi-View Attention Mechanisms

The `Basic2p5DTransformerBlock` implements two key attention mechanisms for multi-view consistency:

#### Multi-View Attention (`attn_multiview`)
Enables cross-view information sharing between different camera viewpoints:

```python
# From modules.py:207-237
multivew_hidden_states = rearrange(norm_hidden_states, '(b n) l c -> b (n l) c', n=num_in_batch)
attn_output = self.attn_multiview(
    multivew_hidden_states,
    encoder_hidden_states=multivew_hidden_states,
    **cross_attention_kwargs
)
```

#### Reference Attention (`attn_refview`)  
Allows generation views to attend to reference image features:

```python
# From modules.py:177-204
condition_embed = condition_embed_dict[self.layer_name]
attn_output = self.attn_refview(
    norm_hidden_states,
    encoder_hidden_states=condition_embed,
    **cross_attention_kwargs
)
```

Sources: [hy3dgen/texgen/hunyuanpaint/unet/modules.py:46-97](), [hy3dgen/texgen/hunyuanpaint/unet/modules.py:177-237]()

### Turbo Mode Optimizations

The texture models support a "turbo mode" with position-aware attention optimizations:

| Feature | Implementation | Purpose |
|---------|----------------|---------|
| Position Masking | `position_attn_mask` | Spatial attention constraints |
| Voxel Indices | `position_voxel_indices` | 3D position encoding |
| Weight Initialization | Zero-initialized output layers | Stable training |

Sources: [hy3dgen/texgen/hunyuanpaint/unet/modules.py:80-96](), [hy3dgen/texgen/hunyuanpaint/unet/modules.py:210-225]()

## Volume Decoding Strategies

The shape models support multiple volume decoding strategies for converting latent representations to 3D grids:

### Decoding Strategy Comparison

| Strategy | Class | Use Case | Key Features |
|----------|-------|----------|--------------|
| Standard | `VanillaVolumeDecoder` | High quality | Dense grid evaluation |
| Hierarchical | `HierarchicalVolumeDecoding` | Memory efficient | Multi-resolution processing |
| Accelerated | `FlashVDMVolumeDecoding` | Fast inference | Adaptive attention selection |

**Volume Decoding Pipeline**
```mermaid
graph LR
    subgraph "Input"
        Latents["latents<br/>torch.FloatTensor"]
        Bounds["bounds<br/>spatial bounds"]
        Resolution["octree_resolution<br/>grid resolution"]
    end
    
    subgraph "Grid Generation"
        DenseGrid["generate_dense_grid_points<br/>xyz_samples"]
        QueryChunks["chunk queries<br/>num_chunks"]
    end
    
    subgraph "Decoding Methods"
        VanillaDecoder["VanillaVolumeDecoder<br/>dense evaluation"]
        HierarchicalDecoder["HierarchicalVolumeDecoding<br/>coarse-to-fine"]
        FlashVDMDecoder["FlashVDMVolumeDecoding<br/>adaptive attention"]
    end
    
    subgraph "Output"
        GridLogits["grid_logits<br/>3D occupancy volume"]
    end
    
    Latents --> DenseGrid
    Bounds --> DenseGrid
    Resolution --> DenseGrid
    
    DenseGrid --> QueryChunks
    QueryChunks --> VanillaDecoder
    QueryChunks --> HierarchicalDecoder
    QueryChunks --> FlashVDMDecoder
    
    VanillaDecoder --> GridLogits
    HierarchicalDecoder --> GridLogits
    FlashVDMDecoder --> GridLogits
```

Sources: [hy3dgen/shapegen/models/autoencoders/volume_decoders.py:141-183](), [hy3dgen/shapegen/models/autoencoders/volume_decoders.py:185-278](), [hy3dgen/shapegen/models/autoencoders/volume_decoders.py:280-436]()

### FlashVDM Attention Optimization

The `FlashVDMVolumeDecoding` strategy employs adaptive attention mechanisms to accelerate volume decoding:

#### Attention Processor Types

- **`FlashVDMCrossAttentionProcessor`**: Top-k attention selection based on query-key similarity
- **`FlashVDMTopMCrossAttentionProcessor`**: Activated token selection using softmax thresholding

```python
# From attention_processors.py:35-82
def select_topkv(self, q_chunk, k, v, topk):
    q1 = q_chunk[:, :, ::50, :]  # Subsample queries
    sim = q1 @ k.transpose(-1, -2)  # Compute similarity
    topk_ind = torch.topk(sim, dim=-1, k=topk).indices  # Select top-k
```

Sources: [hy3dgen/shapegen/models/autoencoders/attention_processors.py:35-82](), [hy3dgen/shapegen/models/autoencoders/attention_processors.py:84-97]()

## Surface Extraction

The final step converts 3D volume logits to mesh representations using surface extraction algorithms:

### Surface Extractor Types

| Algorithm | Class | Method | Characteristics |
|-----------|-------|--------|-----------------|
| Marching Cubes | `MCSurfaceExtractor` | `measure.marching_cubes` | Classic, stable |
| Differentiable MC | `DMCSurfaceExtractor` | `DiffDMC` | Gradient-friendly |

**Surface Extraction Flow**
```mermaid
graph LR
    subgraph "Input Processing"
        GridLogits["grid_logits<br/>3D volume"]
        MCLevel["mc_level<br/>iso-surface threshold"]
        Bounds_SE["bounds<br/>spatial bounds"]
    end
    
    subgraph "Extraction Methods"
        MC["MCSurfaceExtractor<br/>measure.marching_cubes"]
        DMC["DMCSurfaceExtractor<br/>DiffDMC"]
    end
    
    subgraph "Output"
        Vertices["vertices<br/>mesh points"]
        Faces["faces<br/>triangle indices"]
        MeshOutput["Latent2MeshOutput<br/>mesh_v, mesh_f"]
    end
    
    GridLogits --> MC
    GridLogits --> DMC
    MCLevel --> MC
    Bounds_SE --> MC
    
    MC --> Vertices
    MC --> Faces
    DMC --> Vertices
    DMC --> Faces
    
    Vertices --> MeshOutput
    Faces --> MeshOutput
```

Sources: [hy3dgen/shapegen/models/autoencoders/surface_extractors.py:67-77](), [hy3dgen/shapegen/models/autoencoders/surface_extractors.py:79-95](), [hy3dgen/shapegen/models/autoencoders/surface_extractors.py:22-27]()

This architecture enables Hunyuan3D 2.0 to generate high-quality 3D content by combining state-of-the-art diffusion models with specialized 3D representations and multi-view attention mechanisms. The modular design allows for flexible deployment scenarios and performance optimizations based on specific use cases.

---

