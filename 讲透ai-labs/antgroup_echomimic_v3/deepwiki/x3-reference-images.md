<!-- source: DeepWiki mcp.deepwiki.com · repo antgroup/echomimic_v3 · extra page Reference Images · fetched 2026-11-19 -->

# Reference Images

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [datasets/echomimicv3_demos/imgs/demo_ch_man_01.jpeg](datasets/echomimicv3_demos/imgs/demo_ch_man_01.jpeg)
- [datasets/echomimicv3_demos/imgs/demo_ch_woman_04.png](datasets/echomimicv3_demos/imgs/demo_ch_woman_04.png)
- [datasets/echomimicv3_demos/imgs/here put reference images](datasets/echomimicv3_demos/imgs/here put reference images)

</details>



This page documents the reference images used as input to the EchoMimicV3 human animation generation system. Reference images serve as the visual foundation for generating animated talking head and body videos, providing the facial appearance and pose information that guides the animation process.

For information about audio inputs, see [Audio Samples](#4.2.1). For text prompts and face mask data, see [Prompts and Masks](#4.2.3).

## Purpose and Role

Reference images in EchoMimicV3 provide the visual identity and appearance characteristics for generated animations. These images undergo feature extraction through the CLIP image encoder and are combined with audio and text inputs to produce synchronized human animations.

The system supports both portrait-style talking head animations and semi-body talking animations, depending on the reference image content and configuration parameters.

## Image Processing Pipeline

The following diagram shows how reference images flow through the EchoMimicV3 processing pipeline:

```mermaid
graph TD
    subgraph "Reference Image Input"
        A["Reference Images<br/>(JPEG/PNG)"]
        B["datasets/echomimicv3_demos/imgs/"]
    end
    
    subgraph "Feature Extraction"
        C["CLIPModel<br/>Image Encoder"]
        D["Image Features<br/>Tensor Output"]
    end
    
    subgraph "Core Processing Pipeline"
        E["WanFunInpaintAudio<br/>Pipeline"]
        F["WanTransformer3D<br/>Audio-Mask Model"]
        G["AutoencoderKLWan<br/>VAE Decoder"]
    end
    
    subgraph "Output Generation"
        H["Generated Animation<br/>MP4 Video"]
    end
    
    A --> C
    B --> A
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    
    style A fill:#fff3e0
    style C fill:#e1f5fe
    style H fill:#e8f5e8
```

Sources: High-level system architecture diagrams, `src/models/` directory structure

## Demo Dataset Structure

The demo reference images are organized in a specific directory structure within the EchoMimicV3 dataset:

```mermaid
graph TD
    A["datasets/echomimicv3_demos/"] --> B["imgs/"]
    B --> C["demo_ch_man_01.jpeg"]
    B --> D["here put reference images"]
    B --> E["Additional demo images..."]
    
    subgraph "Image Processing"
        F["Image Loading<br/>PIL/OpenCV"]
        G["Preprocessing<br/>Resize/Normalize"]
        H["CLIP Encoding<br/>Feature Extraction"]
    end
    
    C --> F
    E --> F
    F --> G
    G --> H
```

Sources: [datasets/echomimicv3_demos/imgs/demo_ch_man_01.jpeg](), [datasets/echomimicv3_demos/imgs/here put reference images]()

## File Format Requirements

| Attribute | Specification |
|-----------|---------------|
| **Formats** | JPEG, PNG |
| **Encoding** | RGB color space |
| **Resolution** | Variable (auto-resized during preprocessing) |
| **Aspect Ratio** | Portrait orientation recommended for talking heads |
| **Content** | Clear facial features, minimal occlusion |

## Demo Images Overview

The demo dataset includes sample reference images for testing and demonstration purposes:

| Image File | Description | Use Case |
|------------|-------------|----------|
| `demo_ch_man_01.jpeg` | Chinese male portrait | Talking head animation demo |
| Additional files | Various demographics and poses | Extended testing scenarios |

The placeholder file `here put reference images` indicates where users can add their own reference images for custom animations.

## Integration with Processing Components

Reference images integrate with multiple system components during the generation process:

```mermaid
graph LR
    subgraph "Input Processing"
        A["Reference Image<br/>Input File"]
        B["Image Preprocessing<br/>Utils"]
    end
    
    subgraph "Feature Extraction"
        C["CLIPModel"]
        D["Image Features<br/>Tensor"]
    end
    
    subgraph "Multi-Modal Fusion"
        E["WanFunInpaintAudioPipeline"]
        F["Audio Features"]
        G["Text Features"]
        H["Mask Data"]
    end
    
    subgraph "Generation"
        I["WanTransformer3D"]
        J["VAE Decoding"]
        K["Output Video"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    
    F --> E
    G --> E
    H --> E
    
    E --> I
    I --> J
    J --> K
```

Sources: Core pipeline documentation, model architecture specifications

## Usage Guidelines

### Image Selection Criteria

1. **Facial Clarity**: Choose images with clear, unobstructed facial features
2. **Lighting**: Prefer well-lit images with even illumination
3. **Pose**: Front-facing or slight angle poses work best
4. **Resolution**: Higher resolution images generally produce better results
5. **Background**: Simple or neutral backgrounds reduce processing complexity

### Configuration Parameters

Reference images are processed alongside other configuration parameters:

- **Image CFG**: Guidance scale for image conditioning (typically 2-6)
- **Sampling Steps**: 5 steps for talking head, 15-25 for talking body
- **Long Video Support**: Enhanced processing for sequences >138 frames

### File Organization

Store reference images in the designated directory structure:

```
datasets/echomimicv3_demos/imgs/
├── demo_ch_man_01.jpeg          # Example demo image
├── your_custom_image_01.jpeg    # Custom reference images
├── your_custom_image_02.png     # Additional formats supported
└── here put reference images    # Placeholder/instruction file
```

## Technical Specifications

The reference image processing utilizes several key components:

- **CLIP Model**: Pre-trained vision-language model for feature extraction
- **Preprocessing Pipeline**: Handles resizing, normalization, and tensor conversion
- **Multi-Modal Fusion**: Combines image features with audio and text embeddings
- **Memory Optimization**: Supports efficient processing through FSDP and distributed inference

Sources: [datasets/echomimicv3_demos/imgs/demo_ch_man_01.jpeg](), [datasets/echomimicv3_demos/imgs/here put reference images](), system architecture documentation

---

