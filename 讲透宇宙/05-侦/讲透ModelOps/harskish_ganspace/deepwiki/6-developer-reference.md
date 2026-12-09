<!-- source: DeepWiki mcp.deepwiki.com · repo harskish/ganspace · page 6 Developer Reference · fetched 2026-11-28 -->

# Developer Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [TkTorchWindow.py](TkTorchWindow.py)
- [utils.py](utils.py)

</details>



This document provides technical reference material for developers who want to extend GANSpace, integrate it into other projects, or contribute to the codebase. It covers the core APIs, extension points, and architectural patterns used throughout the system.

For end-user documentation on using GANSpace tools, see [User Guide](#3). For detailed examples and tutorials, see [Examples and Tutorials](#5).

## Core Extension Points

GANSpace is designed with several key extension points that allow developers to add new functionality:

### Model Integration API

The primary extension point is the `BaseModel` interface in `models/wrappers.py`, which enables support for new GAN architectures. New models must implement:

- `sample_latent()` - Generate random latent vectors
- `partial_forward()` - Forward pass through specific network layers  
- `get_latent_shape()` - Return latent space dimensions
- `latent_space_name()` - Provide human-readable name for the latent space

### Configuration System

The configuration system in `config.py` uses a hierarchical structure where model-specific settings override global defaults. Developers can extend this by adding new configuration sections for custom models or analysis parameters.

### Analysis Pipeline

The decomposition system in `decomposition.py` provides hooks for custom PCA implementations and caching strategies through the `get_or_compute()` function interface.

## Architecture Overview

The following diagram shows the main components and their relationships from a developer perspective:

```mermaid
graph TB
    subgraph "Extension_Points" ["Extension Points"]
        BaseModel["BaseModel<br/>Abstract Interface"]
        ConfigSystem["config.py<br/>Configuration Schema"]
        DecompInterface["decomposition.py<br/>get_or_compute()"]
    end
    
    subgraph "Core_APIs" ["Core APIs"]
        Utils["utils.py<br/>Download & Image Utils"]
        Visualization["TkTorchWindow.py<br/>GPU Rendering"]
        NotebookUtils["notebook_utils.py<br/>Image Strip Generation"]
    end
    
    subgraph "Client_Integration" ["Client Integration Points"]
        GetModel["get_model()<br/>Model Factory"]
        Interactive["interactive.py<br/>CLI Interface"]
        Visualize["visualize.py<br/>Batch Processing"]
    end
    
    subgraph "Data_Layer" ["Data Management"]
        CacheSystem["cache/components/<br/>NPZ Files"]
        Checkpoints["Model Checkpoints<br/>Auto-download"]
    end
    
    BaseModel --> GetModel
    ConfigSystem --> GetModel
    Utils --> Checkpoints
    Utils --> NotebookUtils
    DecompInterface --> CacheSystem
    GetModel --> Interactive
    GetModel --> Visualize
    Visualization --> Interactive
    
    style BaseModel fill:#f9f9f9
    style Utils fill:#f9f9f9
    style Visualization fill:#f9f9f9
```

Sources: `models/wrappers.py`, `config.py`, `decomposition.py`, `utils.py`, `TkTorchWindow.py`

## Utility Libraries Overview

GANSpace provides several utility modules for common development tasks:

### Core Utilities (`utils.py`)

The main utility functions handle file operations, downloads, and data processing:

| Function | Purpose | Key Parameters |
|----------|---------|----------------|
| `prettify_name()` | Sanitize strings for file paths | `name`: input string |
| `pad_frames()` | Add padding between image sequences | `strip`: image list, `pad_fract_horiz`: padding ratio |
| `download_ckpt()` | Download model checkpoints from various sources | `url`: source URL, `output_name`: destination path |

The download system automatically handles different sources including Google Drive, Mega.nz, and generic HTTP downloads through specialized handlers in [utils.py:86-92]().

### Image Processing Pipeline

```mermaid
graph LR
    Input["Image Sequences<br/>List[np.ndarray]"]
    PadFrames["pad_frames()<br/>Add padding"]
    Stack["np.hstack/vstack<br/>Combine images"]
    Output["Image Strip<br/>np.ndarray"]
    
    Input --> PadFrames
    PadFrames --> Stack
    Stack --> Output
    
    PadFrames --> PadConfig["Padding Configuration<br/>pad_fract_horiz<br/>pad_fract_vert<br/>pad_value"]
```

Sources: [utils.py:23-41]()

## Real-time Visualization System

The visualization system provides GPU-accelerated rendering of PyTorch tensors through OpenGL integration:

### Core Components

The `TorchImageView` class in `TkTorchWindow.py` implements the main visualization widget:

- **GPU Memory Sharing**: Direct tensor-to-texture copying using PyCUDA
- **Batch Visualization**: Automatic grid layout for multiple images
- **Real-time Performance**: Hardware-accelerated rendering pipeline

### Rendering Pipeline

```mermaid
graph TD
    TorchTensor["PyTorch Tensor<br/>(NCHW format)"]
    TypeCheck["Data Type Check<br/>Float -> Byte conversion"]
    GridLayout["get_grid_dims()<br/>Arrange N images"]
    TextureCreate["create_shared_texture()<br/>GL/CUDA shared buffer"]
    MemCopy["PyCUDA Memcpy2D<br/>GPU-to-GPU transfer"]
    GLRender["OpenGL Rendering<br/>Fragment shader"]
    Display["Screen Display"]
    
    TorchTensor --> TypeCheck
    TypeCheck --> GridLayout
    GridLayout --> TextureCreate
    TextureCreate --> MemCopy
    MemCopy --> GLRender
    GLRender --> Display
    
    TextureCreate --> SharedBuffer["Shared GPU Buffer<br/>tex: gloo.Texture2D<br/>cuda_buffer: RegisteredImage"]
```

Sources: [TkTorchWindow.py:150-194]()

### Key API Methods

The `TorchImageView` class exposes these primary methods for developers:

- `draw(img)` - Render a CUDA tensor to screen ([TkTorchWindow.py:150-194]())
- `update()` - Refresh display and handle events ([TkTorchWindow.py:195-199]())
- `initgl()` - Initialize OpenGL context ([TkTorchWindow.py:73-84]())

The system automatically handles tensor format conversion, memory management, and performance monitoring.

## Integration Patterns

### Adding New Model Support

To integrate a new GAN architecture:

1. **Implement BaseModel Interface**: Create a wrapper class in `models/wrappers.py`
2. **Register Model**: Add model configuration to the registry system
3. **Add Download Support**: Implement checkpoint download logic using `utils.download_ckpt()`
4. **Test Integration**: Verify compatibility with the analysis pipeline

### Custom Analysis Extensions

Developers can extend the analysis capabilities by:

1. **Custom Decomposition**: Implement alternative PCA algorithms in `decomposition.py`
2. **Cache Integration**: Use the NPZ-based caching system for performance
3. **Visualization Extensions**: Build custom viewers using the `TorchImageView` component

## Performance Considerations

### GPU Memory Management

The visualization system requires careful GPU memory management:

- Tensors must be CUDA-resident for direct rendering
- Texture resizing triggers buffer reallocation ([TkTorchWindow.py:176-179]())
- Memory synchronization points ensure data consistency ([TkTorchWindow.py:190]())

### Caching Strategy

The system implements multi-level caching:

- **Component Cache**: Pre-computed PCA results in `cache/components/`
- **Model Cache**: Downloaded checkpoints with automatic verification
- **Runtime Cache**: In-memory tensor and texture buffers

For detailed information about utility functions, see [Utility Libraries](#6.1). For visualization component internals, see [Visualization Components](#6.2). For data format specifications, see [Data Formats](#6.3).

Sources: `utils.py`, `TkTorchWindow.py`, `models/wrappers.py`, `decomposition.py`, `config.py`

---

