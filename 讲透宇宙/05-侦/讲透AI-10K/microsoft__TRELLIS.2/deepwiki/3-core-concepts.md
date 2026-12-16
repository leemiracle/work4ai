<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/TRELLIS.2 · page 3 Core Concepts · fetched 2026-11-19 -->

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document explains the fundamental concepts underlying TRELLIS.2's architecture and design. It covers the core representation (O-Voxel), the generation pipeline architecture, the three-stage generation strategy, and the PBR material model. These concepts form the theoretical and practical foundation for understanding how TRELLIS.2 achieves high-quality 3D asset generation from images.

For detailed implementation specifics of each concept, see the child pages: [O-Voxel Representation](#3.1), [Generation Pipeline](#3.2), [Three-Stage Generation Process](#3.3), and [PBR Materials](#3.4). For practical usage examples, see [Quick Start Guide](#2.2). For architecture component details, see [Architecture Components](#4).

---

## O-Voxel: Field-Free Sparse Voxel Representation

The O-Voxel (Octree-based Voxel) representation is TRELLIS.2's native 3D data structure that fundamentally distinguishes it from field-based approaches. Unlike implicit representations (SDF, NeRF) or surface-constrained methods (TriPlane, Gaussian Splatting), O-Voxel is an explicit sparse voxel grid that directly stores geometry and attributes without requiring field queries or iso-surface extraction.

### Representation Structure

```mermaid
graph TB
    subgraph "O-Voxel Core Components"
        Coords["coords<br/>(N×3 tensor)<br/>Voxel positions"]
        Attrs["attrs<br/>(N×C×H×W×D tensor)<br/>Per-voxel attributes"]
        Layout["layout<br/>Channel semantics"]
        VoxelSize["voxel_size<br/>Spatial resolution"]
    end
    
    subgraph "Mesh Conversion"
        Vertices["vertices<br/>(V×3 tensor)"]
        Faces["faces<br/>(F×3 tensor)"]
        MeshAttrs["Surface attributes<br/>(V×C tensor)"]
    end
    
    subgraph "Code Entities"
        OVoxelMesh["o_voxel.OVoxelMesh"]
        ToMesh["o_voxel.decoder.to_mesh"]
        FromMesh["o_voxel.encoder.from_mesh"]
    end
    
    Coords --> OVoxelMesh
    Attrs --> OVoxelMesh
    Layout --> OVoxelMesh
    VoxelSize --> OVoxelMesh
    
    OVoxelMesh -->|"to_mesh()"| ToMesh
    ToMesh --> Vertices
    ToMesh --> Faces
    ToMesh --> MeshAttrs
    
    Vertices -->|"from_mesh()"| FromMesh
    Faces --> FromMesh
    MeshAttrs --> FromMesh
    FromMesh --> OVoxelMesh
```

**Figure 1: O-Voxel Representation Structure and Code Mapping**

The O-Voxel structure consists of four key components:

| Component | Type | Description |
|-----------|------|-------------|
| `coords` | `torch.Tensor (N, 3)` | Integer coordinates of occupied voxels in 3D grid |
| `attrs` | `torch.Tensor (N, C, H, W, D)` | Dense attribute volumes per voxel (e.g., 8³ sub-voxel resolution) |
| `layout` | `dict` | Channel layout defining semantic meaning (color, normal, roughness, etc.) |
| `voxel_size` | `float` | Physical size of each voxel in world space |

**Sources**: [README.md:15](), [README.md:31-44](), [example.py:152-158]()

### Key Advantages

The O-Voxel representation provides several critical capabilities:

1. **Arbitrary Topology**: Handles open surfaces, non-manifold geometry, and internal structures without topological constraints [README.md:31-35]()
2. **Instant Conversion**: Bidirectional mesh conversion completes in under 100ms on GPU [README.md:42-43]()
3. **Compact Storage**: Sparse structure stores only occupied regions, enabling efficient compression
4. **Native Generation**: Diffusion models can generate directly in O-Voxel space without lossy intermediate representations

**Sources**: [README.md:31-35](), [README.md:42-43]()

---

## Generation Pipeline Architecture

TRELLIS.2 employs a three-component pipeline that transforms input images into 3D assets through latent space generation.

```mermaid
graph LR
    subgraph InputProcessing["Input Processing"]
        Image["Input Image"]
        Preprocess["pipeline.preprocess_image"]
    end
    
    subgraph SparseVAE["Sparse 3D VAE"]
        Encoder["VAE Encoder<br/>16x downsampling"]
        LatentSpace["Latent Space"]
        Decoder["VAE Decoder<br/>16x upsampling"]
    end
    
    subgraph DiTGen["DiT Generator"]
        DiT["Diffusion Transformer<br/>4B parameters"]
        Noise["Gaussian Noise"]
        Denoising["Iterative Denoising"]
    end
    
    subgraph OVoxelOut["O-Voxel Output"]
        OVoxel["O-Voxel Structure"]
        Mesh["Textured Mesh<br/>mesh.vertices<br/>mesh.faces<br/>mesh.attrs"]
    end
    
    subgraph CodeClasses["Code Classes"]
        Pipeline["Trellis2ImageTo3DPipeline"]
        VAEModel["pipeline.vae"]
        DiTModel["pipeline.dit"]
    end
    
    Image --> Preprocess
    Preprocess --> Encoder
    Encoder --> LatentSpace
    
    Noise --> DiT
    LatentSpace --> Denoising
    DiT --> Denoising
    Denoising --> LatentSpace
    
    LatentSpace --> Decoder
    Decoder --> OVoxel
    OVoxel --> Mesh
    
    Pipeline -.contains.-> VAEModel
    Pipeline -.contains.-> DiTModel
    VAEModel -.implements.-> Encoder
    VAEModel -.implements.-> Decoder
    DiTModel -.implements.-> DiT
```

**Figure 2: Generation Pipeline Architecture and Code Classes**

### Pipeline Components

The `Trellis2ImageTo3DPipeline` class orchestrates three main components:

| Component | Parameters | Function |
|-----------|------------|----------|
| **Sparse 3D VAE** | Encoder + Decoder | Compresses 3D space 16× spatially; maps O-Voxels ↔ latents |
| **Diffusion Transformer** | 4 Billion | Generates structured latents conditioned on image features |
| **O-Voxel Decoder** | Native to O-Voxel | Converts latents directly to sparse voxel representation |

**Sources**: [README.md:15](), [README.md:20-21](), [README.md:139-140](), [example.py:139-145]()

### Latent Space Design

The Sparse 3D VAE achieves 16× spatial downsampling in each dimension, resulting in a 4096× compression ratio for 3D space. This enables the 4B parameter DiT to generate high-resolution assets efficiently:

- **512³ resolution**: ~100k latent tokens, ~2s generation on H100
- **1024³ resolution**: ~800k latent tokens, ~10s generation on H100  
- **1536³ resolution**: ~2.7M latent tokens, ~35s generation on H100

The latent space is specifically designed for structured 3D data, preserving spatial coherence and geometric features better than unstructured token sequences.

**Sources**: [README.md:20-29]()

---

## Three-Stage Generation Strategy

TRELLIS.2 employs a progressive refinement strategy that generates 3D assets in three sequential stages, each with specialized guidance parameters.

```mermaid
graph TB
    subgraph Stage1["Stage 1: Sparse Structure"]
        SS_Input["Image Features"]
        SS_Gen["DiT Generation<br/>guidance_scale=7.5"]
        SS_Output["Sparse Latent"]
    end
    
    subgraph Stage2["Stage 2: Shape SLAT"]
        Shape_Input["Sparse Structure<br/>+ Image Features"]
        Shape_Gen["DiT Generation<br/>guidance_scale=7.5"]
        Shape_Output["Dense Geometry<br/>Full spatial detail"]
    end
    
    subgraph Stage3["Stage 3: Texture SLAT"]
        Tex_Input["Shape Latent<br/>+ Image Features"]
        Tex_Gen["DiT Generation<br/>guidance_scale=1.0"]
        Tex_Output["PBR Materials"]
    end
    
    subgraph PipelineMethods["Pipeline Methods"]
        RunMethod["pipeline.run"]
        DecodeVAE["pipeline.vae.decode"]
    end
    
    SS_Input --> SS_Gen
    SS_Gen --> SS_Output
    
    SS_Output --> Shape_Input
    Shape_Input --> Shape_Gen
    Shape_Gen --> Shape_Output
    
    Shape_Output --> Tex_Input
    Tex_Input --> Tex_Gen
    Tex_Gen --> Tex_Output
    
    Tex_Output --> DecodeVAE
    
    RunMethod -.orchestrates.-> SS_Gen
    RunMethod -.orchestrates.-> Shape_Gen
    RunMethod -.orchestrates.-> Tex_Gen
```

**Figure 3: Three-Stage Generation Flow**

### Stage Parameters and Design Rationale

| Stage | Output | Guidance Scale | Sampling Steps | Purpose |
|-------|--------|----------------|----------------|---------|
| **1. Sparse Structure** | Sparse occupancy grid | 7.5 | 12 (default) | Establish coarse 3D layout and topology |
| **2. Shape SLAT** | Dense geometry latents | 7.5 | 12 (default) | Refine surface details and geometric features |
| **3. Texture SLAT** | Material property latents | 1.0 | 12 (default) | Generate creative textures with low guidance |

The guidance scale progression is critical to the generation quality:

- **High guidance (7.5)** in stages 1-2 ensures geometric fidelity to the input image
- **Low guidance (1.0)** in stage 3 allows creative texture synthesis while maintaining physical plausibility

This staged approach enables the model to progressively refine from coarse structure to fine details, similar to how artists work.

**Sources**: [example.py:143-144]()

---

## PBR Material Model

TRELLIS.2 models physically-based rendering (PBR) materials as part of the O-Voxel representation, storing per-voxel material properties that enable photorealistic rendering.

### Material Attributes

The O-Voxel `attrs` tensor stores multiple material channels following the PBR metallic-roughness workflow:

| Attribute | Channels | Range | Description |
|-----------|----------|-------|-------------|
| **Base Color** | 3 (RGB) | [0, 1] | Diffuse albedo or metal reflectance |
| **Roughness** | 1 | [0, 1] | Surface microsurface roughness (0=mirror, 1=diffuse) |
| **Metallic** | 1 | [0, 1] | Metallic vs. dielectric (0=dielectric, 1=metal) |
| **Opacity** | 1 | [0, 1] | Transparency (0=transparent, 1=opaque) |

These attributes are stored in the `layout` dictionary which maps channel indices to semantic meanings. The layout is flexible and can accommodate additional attributes if needed.

**Sources**: [README.md:37-38](), [example.py:152-158]()

### Rendering Integration

The PBR attributes integrate with the rendering stack through environment map-based image-based lighting (IBL):

```mermaid
graph LR
    subgraph OVoxelData["O-Voxel Material Data"]
        BaseColor["Base Color<br/>mesh.attrs channels 0-2"]
        Roughness["Roughness<br/>mesh.attrs channel 3"]
        Metallic["Metallic<br/>mesh.attrs channel 4"]
        Opacity["Opacity<br/>mesh.attrs channel 5"]
    end
    
    subgraph RenderPipeline["Rendering Pipeline"]
        Mesh["Textured Mesh<br/>mesh.vertices<br/>mesh.faces<br/>mesh.attrs"]
        Rasterize["nvdiffrast<br/>Rasterization"]
        PBR["nvdiffrec<br/>Split-Sum PBR"]
        EnvMap["EnvMap<br/>HDRI lighting"]
    end
    
    subgraph CodeEntryPoints["Code Entry Points"]
        RenderVideo["render_utils.render_video"]
        MakePBR["render_utils.make_pbr_vis_frames"]
    end
    
    BaseColor --> Mesh
    Roughness --> Mesh
    Metallic --> Mesh
    Opacity --> Mesh
    
    Mesh --> Rasterize
    Rasterize --> PBR
    EnvMap --> PBR
    
    RenderVideo -.calls.-> Rasterize
    MakePBR -.calls.-> PBR
```

**Figure 4: PBR Material Data Flow to Rendering**

The rendering system supports six visualization modes:
- **Normal**: Displays surface normals for geometric inspection
- **Clay**: Uniform gray material for shape evaluation
- **Base Color**: Albedo/diffuse color only
- **3× HDRI modes**: Full PBR rendering with different environment lighting

**Sources**: [README.md:37-38](), [example.py:133-136](), [example.py:148-149]()

---

## Key Design Principles

### 1. Field-Free Architecture

TRELLIS.2 avoids field-based representations (signed distance fields, neural radiance fields) entirely. This design choice enables:

- **Direct generation**: No marching cubes or iso-surface extraction required
- **Topology freedom**: Open surfaces and non-manifold geometry handled natively
- **Instant decoding**: No iterative optimization or neural network queries

The O-Voxel representation is the native output format of the VAE decoder, requiring no post-processing beyond mesh extraction via `o_voxel.decoder.to_mesh()`.

**Sources**: [README.md:32-35](), [README.md:40-43]()

### 2. Sparse-Native Processing

All pipeline components operate on sparse data structures:

- **Sparse 3D VAE**: Only processes occupied voxel regions
- **DiT Generator**: Works with compressed latent tokens representing sparse structure
- **O-Voxel Operations**: Mesh conversion only processes non-empty voxels

This sparsity-aware design enables:
- Memory efficiency: O(occupied voxels) instead of O(resolution³)
- Computational efficiency: Sparse convolutions via `flexgemm` [README.md:195-196]()
- Scalability: Generate 1536³ assets on 24GB GPUs

**Sources**: [README.md:20-27](), [README.md:195-196]()

### 3. Minimalist Post-Processing

The pipeline prioritizes instant, deterministic conversions over iterative optimization:

| Operation | Time | Method |
|-----------|------|--------|
| **Mesh → O-Voxel** | <10s (CPU) | Voxelization with attribute sampling |
| **O-Voxel → Mesh** | <100ms (CUDA) | Direct triangulation via `cumesh` |
| **Mesh Simplification** | <1s (CUDA) | Optional, for nvdiffrast 16M face limit |

For export-quality assets, optional post-processing through `o_voxel.postprocess.to_glb()` includes remeshing, decimation, and UV unwrapping, but these are not required for basic mesh extraction.

**Sources**: [README.md:40-43](), [example.py:145](), [example.py:152-167]()

### 4. Structured Latent Representation

The latent space is explicitly structured to preserve 3D spatial relationships:

- **Sparse Structure Stage**: Generates global 3D layout as sparse coordinates
- **SLAT (Structured Latent)**: Maintains spatial coherence across refinement stages
- **16× Compression**: Balances compact representation with spatial detail

This structured approach contrasts with unstructured token sequences (e.g., transformers on flattened point clouds) and enables better geometric consistency and detail preservation.

**Sources**: [README.md:15](), [README.md:20-21]()

---

## Implementation Overview

The core concepts map to code entities as follows:

| Concept | Primary Implementation | Key Methods/Attributes |
|---------|------------------------|------------------------|
| **O-Voxel** | `o_voxel.OVoxelMesh` | `coords`, `attrs`, `layout`, `voxel_size` |
| **Pipeline** | `Trellis2ImageTo3DPipeline` | `run()`, `preprocess_image()` |
| **Sparse VAE** | `pipeline.vae` | `encode()`, `decode()` |
| **DiT Generator** | `pipeline.dit` | Forward diffusion sampling |
| **Mesh Conversion** | `o_voxel.decoder.to_mesh()` | O-Voxel → vertices + faces |
| **Post-Processing** | `o_voxel.postprocess.to_glb()` | Remeshing, decimation, UV unwrap, GLB export |

For practical examples demonstrating these concepts, see [example.py:119-168]().

**Sources**: [README.md:119-168](), [example.py:119-168]()

---

