<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/TRELLIS.2 · page 4 Architecture · fetched 2026-11-19 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page provides a technical overview of TRELLIS.2's system architecture, describing how its components are organized and interact to enable efficient 3D generation. The architecture comprises multiple layers: user-facing applications, pipeline orchestration, model components, and high-performance backends.

For detailed information about specific subsystems, see:
- [Model Architecture](#4.1) for the 4B parameter DiT model and Sparse 3D VAE
- [High-Performance Backends](#4.2) for custom CUDA-accelerated packages
- [O-Voxel Representation](#3.1) for the core data structure
- [Generation Pipeline](#3.2) for the end-to-end workflow

## System Layering

TRELLIS.2 is organized into four distinct architectural layers, each with clear responsibilities and interfaces:

```mermaid
graph TB
    subgraph "Layer 1: User Interface"
        AppPy["app.py<br/>Gradio Web Application"]
        AppTex["app_texturing.py<br/>Gradio Texturing Application"]
    end
    
    subgraph "Layer 2: Pipeline Orchestration"
        ImgTo3D["Trellis2ImageTo3DPipeline<br/>trellis2.pipelines"]
        TexPipe["Trellis2TexturingPipeline<br/>trellis2.pipelines"]
        RenderUtils["render_utils<br/>trellis2.utils"]
    end
    
    subgraph "Layer 3: Model Components"
        DiT["DiT Model<br/>4B Parameters"]
        VAE["Sparse3DVAE<br/>16x Downsampling"]
        Sampler["3-Stage Sampler<br/>ss/shape_slat/tex_slat"]
    end
    
    subgraph "Layer 4: High-Performance Backends"
        OVoxel["o-voxel<br/>Mesh Conversion"]
        FlexGEMM["FlexGEMM<br/>Sparse Convolution"]
        CuMesh["CuMesh<br/>Mesh Processing"]
        NvDiff["nvdiffrast<br/>Differentiable Rendering"]
        FlashAttn["flash-attn<br/>Attention Optimization"]
    end
    
    subgraph "Layer 5: Framework"
        PyTorch["PyTorch 2.6.0"]
        CUDA["CUDA 12.4"]
    end
    
    AppPy --> ImgTo3D
    AppTex --> TexPipe
    ImgTo3D --> DiT
    ImgTo3D --> VAE
    ImgTo3D --> Sampler
    ImgTo3D --> RenderUtils
    TexPipe --> DiT
    TexPipe --> VAE
    
    DiT --> FlashAttn
    VAE --> OVoxel
    VAE --> FlexGEMM
    RenderUtils --> NvDiff
    RenderUtils --> OVoxel
    OVoxel --> CuMesh
    
    FlashAttn --> CUDA
    FlexGEMM --> CUDA
    CuMesh --> CUDA
    NvDiff --> CUDA
    DiT --> PyTorch
    VAE --> PyTorch
    PyTorch --> CUDA
```

**Sources:** [README.md:1-224]()

## Pipeline Architecture

### Trellis2ImageTo3DPipeline

The `Trellis2ImageTo3DPipeline` class orchestrates the complete image-to-3D generation workflow. It is the primary entry point for programmatic usage.

```mermaid
graph LR
    subgraph "Trellis2ImageTo3DPipeline"
        LoadModel["from_pretrained()<br/>Load Model Weights"]
        PreprocImg["preprocess_image()<br/>Alpha Extraction + Resize"]
        RunPipe["run()<br/>Generate 3D Asset"]
        
        subgraph "run() Internal Stages"
            Stage1["Stage 1: ss_sampling_steps<br/>Sparse Structure Generation"]
            Stage2["Stage 2: shape_slat_sampling_steps<br/>Shape Latent Refinement"]
            Stage3["Stage 3: tex_slat_sampling_steps<br/>Texture Latent Generation"]
        end
        
        Decode["decode()<br/>VAE Decode to O-Voxel"]
        PostProc["postprocess()<br/>Mesh Extraction"]
    end
    
    Input["PIL.Image<br/>Input Image"] --> PreprocImg
    PreprocImg --> RunPipe
    RunPipe --> Stage1
    Stage1 --> Stage2
    Stage2 --> Stage3
    Stage3 --> Decode
    Decode --> PostProc
    PostProc --> Output["TriangleMesh<br/>with PBR Attributes"]
```

The pipeline implements a three-stage sampling strategy where each stage can be independently configured:

| Stage | Parameter | Default | Purpose |
|-------|-----------|---------|---------|
| Stage 1 | `ss_sampling_steps` | 12 | Generates sparse voxel structure |
| Stage 2 | `shape_slat_sampling_steps` | 12 | Refines geometry in latent space |
| Stage 3 | `tex_slat_sampling_steps` | 12 | Generates material attributes |

**Sources:** [README.md:117-168]()

### Trellis2TexturingPipeline

The `Trellis2TexturingPipeline` provides shape-conditioned texture generation for existing meshes:

```mermaid
graph LR
    MeshInput["3D Mesh<br/>.ply/.obj/.glb/.gltf"] --> LoadMesh["trimesh.load()<br/>Mesh Loading"]
    ImgInput["PIL.Image<br/>Reference Image"] --> PreprocImg["preprocess_image()<br/>Image Preprocessing"]
    
    LoadMesh --> Convert["to_o_voxel()<br/>Mesh to O-Voxel"]
    Convert --> TexPipe["Trellis2TexturingPipeline.run()<br/>tex_slat_sampler_params"]
    PreprocImg --> TexPipe
    
    TexPipe --> Decode["decode()<br/>Generate PBR Textures"]
    Decode --> Export["to_glb()<br/>Export with Textures"]
    Export --> Output["GLB File<br/>WebP Textures"]
```

**Sources:** [README.md:186-188](), [app_texturing.py]() (inferred from system diagrams)

## Component Interaction

### Data Flow Through the System

The following diagram illustrates how data transforms as it flows through TRELLIS.2:

```mermaid
graph TB
    Input["Input Image<br/>PIL.Image<br/>RGBA or RGB"]
    
    subgraph "Preprocessing"
        AlphaExt["Alpha Extraction<br/>Background Removal"]
        Resize["Image Resizing<br/>Target Resolution"]
    end
    
    subgraph "Latent Generation"
        Encode["DiT Forward Pass<br/>Image → Latent Codes"]
        Stage1Lat["Sparse Structure Latents<br/>Low-res voxel occupancy"]
        Stage2Lat["Shape Latents<br/>Geometry refinement"]
        Stage3Lat["Texture Latents<br/>Material attributes"]
    end
    
    subgraph "Decoding"
        VAEDec["Sparse3DVAE.decode()<br/>Latents → O-Voxel"]
        OVoxRep["O-Voxel Representation<br/>coords + attrs + layout"]
    end
    
    subgraph "Post-Processing"
        MeshExt["Mesh Extraction<br/>o_voxel.postprocess"]
        Simplify["mesh.simplify()<br/>Triangle Reduction"]
        Remesh["Remeshing<br/>CuMesh utilities"]
        UVUnwrap["UV Unwrapping<br/>Texture coordinate generation"]
        TexBake["Texture Baking<br/>Attribute sampling"]
    end
    
    Output["GLB File<br/>Textured Mesh"]
    
    Input --> AlphaExt
    AlphaExt --> Resize
    Resize --> Encode
    Encode --> Stage1Lat
    Stage1Lat --> Stage2Lat
    Stage2Lat --> Stage3Lat
    Stage3Lat --> VAEDec
    VAEDec --> OVoxRep
    OVoxRep --> MeshExt
    MeshExt --> Simplify
    Simplify --> Remesh
    Remesh --> UVUnwrap
    UVUnwrap --> TexBake
    TexBake --> Output
```

**Sources:** [README.md:117-168]()

### Session Management and State Serialization

The Gradio applications implement a session-based architecture to handle multi-step workflows:

```mermaid
graph TB
    subgraph "Session Lifecycle"
        StartSess["start_session()<br/>Create tmp/session_hash/"]
        GenState["Generation Phase<br/>pipeline.run()"]
        PackState["pack_state()<br/>Serialize latents + metadata"]
        StoreState["State Storage<br/>.pkl file in session dir"]
        UnpackState["unpack_state()<br/>Deserialize for export"]
        Export["GLB Export<br/>User-configurable parameters"]
        EndSess["end_session()<br/>Cleanup tmp directory"]
    end
    
    UserReq["User Request<br/>Generate Button"] --> StartSess
    StartSess --> GenState
    GenState --> PackState
    PackState --> StoreState
    
    UserReq2["User Request<br/>Extract GLB Button"] --> UnpackState
    StoreState -.Persists.-> UnpackState
    UnpackState --> Export
    
    Export --> EndSess
    
    style PackState fill:#f9f9f9
    style UnpackState fill:#f9f9f9
```

This design enables:
- **Separation of concerns**: Generation and export are independent operations
- **Parameter iteration**: Users can export multiple GLB files with different settings from a single generation
- **Memory efficiency**: Latents are serialized to disk rather than held in GPU memory between requests

**Sources:** [app.py]() (inferred from system diagrams), referenced in Diagram 2

## Performance Optimization Strategy

TRELLIS.2 achieves high performance through architectural decisions at multiple levels:

### Compute Hierarchy

```mermaid
graph TB
    subgraph "Optimization Layers"
        L1["Layer 1: Algorithmic<br/>Sparse 3D VAE (16x downsampling)<br/>Compact latent space"]
        L2["Layer 2: Model Architecture<br/>Vanilla DiT (no exotic components)<br/>Flash Attention backend"]
        L3["Layer 3: Custom Kernels<br/>FlexGEMM (Triton sparse conv)<br/>CuMesh (CUDA mesh ops)"]
        L4["Layer 4: Data Representation<br/>O-Voxel (field-free)<br/>Instant mesh conversion"]
        L5["Layer 5: Framework<br/>PyTorch + CUDA 12.4<br/>Expandable memory segments"]
    end
    
    L1 --> L2
    L2 --> L3
    L3 --> L4
    L4 --> L5
```

### Resolution Scaling Characteristics

The architecture scales efficiently across resolutions due to sparse computation:

| Resolution | Latent Size | Generation Time | Memory Usage |
|------------|-------------|-----------------|--------------|
| 512³ | ~32³ sparse | ~3s | ~6GB VRAM |
| 1024³ | ~64³ sparse | ~17s | ~12GB VRAM |
| 1536³ | ~96³ sparse | ~60s | ~24GB VRAM |

The VAE's 16× spatial downsampling combined with sparse representation means that doubling the output resolution does not result in 8× computation increase as would occur with dense representations.

**Sources:** [README.md:20-29]()

### Backend Selection Strategy

The system provides fallback mechanisms for different hardware configurations:

```mermaid
graph LR
    subgraph "Attention Backend Selection"
        CheckGPU{"GPU Supports<br/>Flash Attention?"}
        UseFlash["flash-attn<br/>Fastest option"]
        UseXFormers["xformers<br/>Fallback option"]
        SetEnv["Set ATTN_BACKEND<br/>environment variable"]
    end
    
    CheckGPU -->|Yes: H100, A100| UseFlash
    CheckGPU -->|No: V100, older| UseXFormers
    UseXFormers --> SetEnv
```

**Sources:** [README.md:79]()

## Rendering Integration

The architecture includes a comprehensive rendering system for visualization and export:

```mermaid
graph TB
    subgraph "Rendering Pipeline"
        Mesh["TriangleMesh<br/>vertices + faces + attrs"]
        EnvMap["EnvMap<br/>HDRI environment"]
        
        subgraph "render_utils Functions"
            RenderVideo["render_video()<br/>Multi-angle rendering"]
            MakePBRVis["make_pbr_vis_frames()<br/>Composite visualization"]
        end
        
        subgraph "nvdiffrast Renderer"
            DiffRast["Differentiable Rasterization<br/>GPU-accelerated"]
            PBRShader["PBR Shader<br/>Split-sum rendering"]
        end
        
        Output["Video Frames<br/>or Preview Images"]
    end
    
    Mesh --> RenderVideo
    EnvMap --> RenderVideo
    RenderVideo --> DiffRast
    DiffRast --> PBRShader
    PBRShader --> MakePBRVis
    MakePBRVis --> Output
```

The rendering system supports multiple modes:
- **Normal**: Surface normal visualization
- **Clay**: Unlit diffuse preview
- **Base Color**: Albedo without lighting
- **PBR with HDRI**: Full physically-based rendering with environment lighting

**Sources:** [README.md:132-149](), [app.py]() (inferred from system diagrams)

## Export Pathway

The final stage converts O-Voxel representation to industry-standard formats:

```mermaid
graph LR
    OVox["O-Voxel<br/>coords + attrs + layout"] --> ToGLB["o_voxel.postprocess.to_glb()"]
    
    subgraph "Export Configuration"
        DecTarget["decimation_target<br/>Max triangle count"]
        TexSize["texture_size<br/>Texture resolution"]
        RemeshOpt["remesh<br/>Topology optimization"]
        RemeshBand["remesh_band<br/>Surface band width"]
        RemeshProj["remesh_project<br/>Projection iterations"]
    end
    
    DecTarget --> ToGLB
    TexSize --> ToGLB
    RemeshOpt --> ToGLB
    RemeshBand --> ToGLB
    RemeshProj --> ToGLB
    
    ToGLB --> CuMeshProc["CuMesh Processing<br/>Remesh + Decimate + UV"]
    CuMeshProc --> BakeTex["Texture Baking<br/>Sample O-Voxel attrs"]
    BakeTex --> Compress["WebP Compression<br/>extension_webp=True"]
    Compress --> GLB["GLB File<br/>Industry-standard format"]
```

The export process is configurable to balance quality and file size:
- **Decimation target**: Controls triangle count (default: 1M triangles)
- **Texture size**: Resolution of baked textures (default: 4096×4096)
- **Remeshing**: Improves topology quality using CuMesh (optional)

**Sources:** [README.md:152-167]()

## Application-Level Architecture

The two Gradio applications implement similar architectural patterns:

```mermaid
graph TB
    subgraph "app.py Architecture"
        UIImg["gr.Image<br/>Image upload"]
        UIParams["gr.Accordion<br/>Generation params"]
        UIGen["gr.Button<br/>Generate"]
        UIPreview["gr.HTML<br/>48-view preview"]
        UIExtract["gr.Button<br/>Extract GLB"]
        
        BackendGen["image_to_3d()<br/>Pipeline execution"]
        BackendPack["pack_state()<br/>Serialization"]
        BackendExtract["extract_glb()<br/>Export with params"]
    end
    
    subgraph "app_texturing.py Architecture"
        UIMesh["gr.Model3D<br/>Mesh upload"]
        UIImg2["gr.Image<br/>Reference image"]
        UITexGen["gr.Button<br/>Generate"]
        UITexPreview["gr.Model3D<br/>Result preview"]
        
        BackendTex["texture_mesh()<br/>Pipeline execution"]
    end
    
    UIImg --> BackendGen
    UIParams --> BackendGen
    UIGen --> BackendGen
    BackendGen --> BackendPack
    BackendPack --> UIPreview
    UIExtract --> BackendExtract
    BackendExtract --> UIPreview
    
    UIMesh --> BackendTex
    UIImg2 --> BackendTex
    UITexGen --> BackendTex
    BackendTex --> UITexPreview
```

Both applications follow the pattern:
1. **Input collection**: Gradio components for user inputs
2. **Pipeline execution**: Backend functions that call pipeline classes
3. **State management**: Serialization for multi-step workflows (app.py only)
4. **Result display**: Interactive 3D preview or downloadable files

**Sources:** [README.md:177-188]()

## Summary

The TRELLIS.2 architecture demonstrates clear separation of concerns across five layers, from user interface down to CUDA kernels. Key architectural decisions include:

- **Pipeline abstraction**: `Trellis2ImageTo3DPipeline` and `Trellis2TexturingPipeline` provide clean APIs for programmatic use
- **Three-stage generation**: Independent configuration of sparse structure, shape, and texture stages
- **Session-based state**: Serialization enables separation of generation from export
- **Custom backends**: O-Voxel, FlexGEMM, and CuMesh provide domain-specific optimizations
- **Sparse computation**: 16× downsampling with sparse VAE enables efficient high-resolution generation
- **Flexible rendering**: Integration with nvdiffrast for high-quality PBR visualization

This architecture achieves the performance characteristics documented in the README (3-60s generation times at 512³-1536³ resolutions) while maintaining code clarity and extensibility.

---

