<!-- source: DeepWiki mcp.deepwiki.com · repo pixijs/pixijs · page 6 Texture System · fetched 2026-11-12 -->

# Texture System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/rendering/renderers/gl/texture/GlTexture.ts
- src/rendering/renderers/gl/texture/uploaders/GLTextureUploader.ts
- src/rendering/renderers/gl/texture/uploaders/glUploadImageResource.ts
- src/rendering/renderers/gl/texture/uploaders/glUploadVideoResource.ts
- src/rendering/renderers/gpu/renderTarget/GpuRenderTargetSystem.ts
- src/rendering/renderers/gpu/texture/uploaders/gpuUploadImageSource.ts
- src/rendering/renderers/gpu/texture/uploaders/gpuUploadVideoSource.ts
- src/rendering/renderers/shared/background/BackgroundSystem.ts
- src/rendering/renderers/shared/texture/Texture.ts
- src/rendering/renderers/shared/texture/TextureGCSystem.ts
- src/rendering/renderers/shared/texture/TexturePool.ts
- src/rendering/renderers/shared/texture/__tests__/VideoSource.test.ts
- src/rendering/renderers/shared/texture/sources/CanvasSource.ts
- src/rendering/renderers/shared/texture/sources/ImageSource.ts
- src/rendering/renderers/shared/texture/sources/VideoSource.ts
- src/rendering/renderers/shared/view/ViewSystem.ts

</details>



The Texture System is the resource management layer responsible for handling all texture resources from creation to GPU binding. It manages the complete lifecycle of textures including `TextureSource` creation, GPU uploading, sampling configuration, and memory management across WebGL and WebGPU backends. The system provides a unified interface for texture operations while handling backend-specific optimizations and resource cleanup.

The system consists of three main components: `TextureSource` (holds image data), `Texture` (defines usage frames), and `TextureStyle` (controls GPU sampling), along with renderer-specific systems (`GlTextureSystem`, `GpuTextureSystem`) and resource management utilities (`TexturePool`, garbage collectors).

## Core Components

The Texture System is built around several key components that work together to provide a unified interface for texture management.

### System Architecture

```mermaid
graph TB
    subgraph "Core Texture Classes"
        TS["TextureSource<br/>_resourceType: textureSource<br/>uid, _resourceId<br/>uploadMethodId"]
        T["Texture<br/>source: TextureSource<br/>frame: Rectangle<br/>uvs: UVs"]
        TST["TextureStyle<br/>_resourceType: textureSampler<br/>addressMode, scaleMode"]
    end
    
    subgraph "Renderer Systems"
        GTS["GlTextureSystem<br/>_managedTextures<br/>bind(), getGlSource()"]
        GPS["GpuTextureSystem<br/>_managedTextures<br/>getGpuSource()"]
    end
    
    subgraph "Resource Management"
        TP["TexturePool<br/>getOptimalTexture()<br/>returnTexture()"]
        TGC["TextureGCSystem<br/>count, maxIdle<br/>run()"]
    end
    
    subgraph "GPU Resources"
        GLT["GlTexture<br/>texture: WebGLTexture"]
        GPUT["GPUTexture"]
        BG["BindGroup<br/>resources<br/>_key"]
    end
    
    T --> TS
    TS --> TST
    
    GTS --> TS
    GPS --> TS
    
    GTS --> GLT
    GPS --> GPUT
    GPS --> BG
    
    TP --> T
    TGC --> TS
```

Sources: [src/rendering/renderers/shared/texture/Texture.ts:143-227](), [src/rendering/renderers/shared/texture/sources/TextureSource.ts:103-210](), [src/rendering/renderers/shared/texture/TextureStyle.ts:82-164](), [src/rendering/renderers/gl/texture/GlTextureSystem.ts:35-81](), [src/rendering/renderers/gpu/texture/GpuTextureSystem.ts:53-102]()

### Texture Class

The `Texture` class is the main interface developers interact with. It represents an image or part of an image that can be used for rendering. Each texture contains a reference to a `TextureSource` (which holds the actual image data) along with information about which portion of the source to use (frame) and how it's mapped to surfaces (UVs). [src/rendering/renderers/shared/texture/Texture.ts:143-147]()

Key features of the `Texture` class:
- References a `TextureSource` that contains the actual image data [src/rendering/renderers/shared/texture/Texture.ts:168-168]()
- Defines a frame rectangle to use a specific portion of the source [src/rendering/renderers/shared/texture/Texture.ts:196-196]()
- Maintains UV coordinates for mapping the texture onto surfaces [src/rendering/renderers/shared/texture/Texture.ts:179-179]()
- Supports rotation and trimming for optimized texture atlases [src/rendering/renderers/shared/texture/Texture.ts:177-177]()
- Can be created from various sources (images, canvases, videos) via `Texture.from()` [src/rendering/renderers/shared/texture/Texture.ts:155-155]()

```mermaid
flowchart TD
    A["Texture.from()"] --> B{"Source Type"}
    B -->|"Image"| C["ImageSource"]
    B -->|"Canvas"| D["CanvasSource"]
    B -->|"Video"| E["VideoSource"]
    B -->|"Buffer"| F["BufferImageSource"]
    C & D & E & F --> G["TextureSource"]
    G --> H["Texture"]
```

Sources: [src/rendering/renderers/shared/texture/Texture.ts:143-227](), [src/rendering/renderers/shared/texture/utils/textureFrom.ts:12-100]()

### TextureSource Class

The `TextureSource` class manages the actual image resource and handles uploading it to the GPU. It implements the `BindResource` interface with `_resourceType = 'textureSource'`. [src/rendering/renderers/shared/texture/sources/TextureSource.ts:112-146]()

It extends `EventEmitter` to notify systems of changes:
- Emits `'update'` when pixel data changes [src/rendering/renderers/shared/texture/sources/TextureSource.ts:105-105]()
- Emits `'resize'` when dimensions change [src/rendering/renderers/shared/texture/sources/TextureSource.ts:108-108]()
- Emits `'styleChange'` when sampling parameters change [src/rendering/renderers/shared/texture/sources/TextureSource.ts:109-109]()
- Emits `'destroy'` and `'unload'` for lifecycle management [src/rendering/renderers/shared/texture/sources/TextureSource.ts:106-107]()

#### Upload Method System

The texture system uses a pluggable upload architecture where different types of resources use specialized upload handlers. Both `GlTextureSystem` and `GpuTextureSystem` maintain registries of these upload handlers, selected based on the source's `uploadMethodId` property. [src/rendering/renderers/gl/texture/GlTextureSystem.ts:84-94](), [src/rendering/renderers/gpu/texture/GpuTextureSystem.ts:91-101]()

| Upload Method | Description | Source Types |
|---------------|-------------|--------------|
| `image` | Standard image resources | `ImageSource` |
| `buffer` | Raw pixel data buffers | `BufferImageSource` |
| `video` | Video frame resources | `VideoSource` |
| `compressed` | Compressed texture formats | Compressed textures |

Sources: [src/rendering/renderers/shared/texture/sources/TextureSource.ts:103-210](), [src/rendering/renderers/gl/texture/GlTextureSystem.ts:84-94](), [src/rendering/renderers/gpu/texture/GpuTextureSystem.ts:91-101]()

## Texture Management

The `Texture Management` child page covers the details of class relationships and lifecycle.

For details, see [Texture Management](#6.1).

### Key Concepts in Management:
- **Lifecycle**: How textures move from creation to destruction. [src/rendering/renderers/shared/texture/sources/TextureSource.ts:446-500]()
- **Specialized Sources**: Handling of `VideoSource`, `CanvasSource`, and `BufferImageSource`. [src/rendering/renderers/shared/texture/sources/VideoSource.ts:59-82](), [src/rendering/renderers/shared/texture/sources/BufferImageSource.ts:14-25]()
- **Resolution**: Managing `pixelWidth/Height` vs logical `width/height`. [src/rendering/renderers/shared/texture/sources/TextureSource.ts:164-178]()

## GPU Texture Handling

The `GPU Texture Handling` child page details how the renderers interact with the GPU.

For details, see [GPU Texture Handling](#6.2).

### Key Concepts in GPU Handling:
- **Binding**: How `GlTextureSystem` and `GpuTextureSystem` bind textures to the pipeline. [src/rendering/renderers/gl/texture/GlTextureSystem.ts:133-155](), [src/rendering/renderers/gpu/texture/GpuTextureSystem.ts:235-253]()
- **Uploading**: The process of moving CPU-side resources to GPU memory via `GLTextureUploader` and `GpuTextureUploader`. [src/rendering/renderers/gl/texture/GlTextureSystem.ts:295-307](), [src/rendering/renderers/gpu/texture/GpuTextureSystem.ts:169-185]()
- **Garbage Collection**: The `GCManagedHash` and `TextureGCSystem` which prune unused GPU resources. Note that `TextureGCSystem` is deprecated in favor of the more general `GCSystem`. [src/rendering/renderers/gl/texture/GlTextureSystem.ts:76-81](), [src/rendering/renderers/gpu/texture/GpuTextureSystem.ts:84-89](), [src/rendering/renderers/shared/texture/TextureGCSystem.ts:45-47]()

## Texture Styles and Sampling

The `TextureStyle` class defines how a texture is sampled when rendered. It implements the `BindResource` interface with `_resourceType = 'textureSampler'`. [src/rendering/renderers/shared/texture/TextureStyle.ts:82-90]()

It controls properties like:
- **Address Mode**: Handling of coordinates outside 0-1 (clamp, repeat, mirror). [src/rendering/renderers/shared/texture/TextureStyle.ts:114-117]()
- **Scale Mode**: Interpolation method (nearest, linear). [src/rendering/renderers/shared/texture/TextureStyle.ts:102-102]()
- **Mipmap Filter**: Blending between mipmap levels. [src/rendering/renderers/shared/texture/TextureStyle.ts:105-105]()

Sources: [src/rendering/renderers/shared/texture/TextureStyle.ts:82-164]()

## Advanced Features

### Mipmapping
The system supports automatic mipmap generation during upload. For WebGPU, this is handled by `GpuMipmapGenerator`. [src/rendering/renderers/gpu/texture/GpuTextureSystem.ts:187-197]() For WebGL, it uses native `gl.generateMipmap`. [src/rendering/renderers/gl/texture/GlTextureSystem.ts:310-317]()

### Texture Pooling
`TexturePool` provides a mechanism to reuse textures of similar dimensions and formats, reducing the overhead of frequent allocations and deallocations, especially for temporary render targets. The pool buckets textures by size, flags, format, and scale mode. [src/rendering/renderers/shared/texture/TexturePool.ts:19-171]()

```mermaid
graph TD
    A[Request Texture] --> B{TexturePool.getOptimalTexture()};
    B --> C{Check Buckets};
    C -- "Found" --> D[Return Existing Texture];
    C -- "Not Found" --> E[Create New Texture];
    E --> D;
    D --> F[Use Texture];
    F --> G[Return Texture];
    G --> H{TexturePool.returnTexture()};
    H --> I[Add to Buckets];
```

Sources: [src/rendering/renderers/gpu/texture/GpuTextureSystem.ts:187-197](), [src/rendering/renderers/gl/texture/GlTextureSystem.ts:310-317](), [src/rendering/renderers/shared/texture/TexturePool.ts:19-171]()

---

