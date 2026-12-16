<!-- source: DeepWiki mcp.deepwiki.com · repo magic-research/magic-animate · page 4 Input Data · fetched 2026-11-19 -->

# Input Data

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [inputs/applications/driving/densepose/dancing2.mp4](inputs/applications/driving/densepose/dancing2.mp4)
- [inputs/applications/driving/densepose/demo4.mp4](inputs/applications/driving/densepose/demo4.mp4)
- [inputs/applications/source_image/demo4.png](inputs/applications/source_image/demo4.png)

</details>



This page documents the types of input data required for the MagicAnimate animation system and explains how these inputs are processed through the animation pipeline. For information about using these inputs through the system's interfaces, see [Usage](#3).

MagicAnimate requires two primary input types to generate animations:
1. Source images that define the visual appearance to be preserved
2. Motion sequences (DensePose videos) that define the movements to be applied

## Input Data Flow

```mermaid
flowchart LR
    subgraph "Input Data"
        SI["Source Image\n(inputs/applications/source_image/)"]
        DV["Motion Sequence\n(inputs/applications/driving/densepose/)"]
    end
    
    subgraph "Processing Components"
        AE["Appearance Encoder"]
        DC["DensePose ControlNet"]
        TA["Temporal Attention Module"]
    end
    
    subgraph "Animation Generation"
        UNet["UNet Diffusion Model"]
        VAE["VAE Decoder"]
    end
    
    SI --> AE
    DV --> DC
    
    AE --> UNet
    DC --> UNet
    TA --> UNet
    
    UNet --> VAE
    VAE --> AR["Animation Result"]
```

Sources: High-Level System Architecture diagram, Data Flow Diagram

## Source Images

Source images provide the appearance reference that will be maintained throughout the animation.

### Location and Format
- **Directory**: `inputs/applications/source_image/`
- **File Types**: PNG, JPG
- **Example**: `demo4.png` (included in the repository)
- **Content**: Single person in frame with clear visibility
- **Resolution**: Sufficient for detail extraction (typically 512×512 pixels or higher)

### Technical Processing

Source images are processed by the Appearance Encoder component which extracts visual features:

```mermaid
flowchart TD
    SI["Source Image"] --> AE["Appearance Encoder"]
    AE --> FM["Feature Maps"]
    FM --> FB["Fusion Blocks (mid+up)"]
    
    DC["DensePose Control"] --> FB
    TE["Text Encoder"] --> FB
    
    FB --> DM["Diffusion Process"]
    DM --> LR["Latent Representation"]
    LR --> VAE["VAE Decoder"]
    VAE --> AF["Animation Frame"]
```

Sources: Model Component Architecture diagram, Technical Implementation Overview

The Appearance Encoder captures visual characteristics including:
- Identity features (facial appearance, body type)
- Clothing details (style, color, texture)
- Overall visual style and attributes

These features are injected into the UNet's fusion blocks to guide the generation process while allowing pose modifications based on the motion sequence.

## Motion Sequences (DensePose)

Motion sequences provide the movement patterns that drive the animation using DensePose representation.

### Location and Format
- **Directory**: `inputs/applications/driving/densepose/`
- **Format**: Videos with frame-by-frame DensePose representations
- **Content**: Human motion sequences that define the animation's movement

### DensePose Technology

DensePose is a dense human pose estimation technology that maps RGB image pixels to a 3D surface model of the human body. This creates a detailed body part segmentation map that enables precise pose transfer between subjects.

```mermaid
flowchart TD
    RF["RGB Video Frame"] --> DP["DensePose Estimation"]
    DP --> BM["Body Part Map"]
    BM --> UV["UV Coordinates"]
    UV --> DC["DensePose ControlNet"]
    DC --> CG["Control Guidance"]
    CG --> UNet["UNet Diffusion Model"]
    
    AE["Appearance Features"] --> UNet
    TA["Temporal Attention"] --> UNet
    
    UNet --> LR["Latent Representation"]
    LR --> VAE["VAE Decoder"]
    VAE --> AF["Animation Frame"]
```

Sources: Data Flow Diagram, Model Component Architecture diagram

### Technical Processing

The DensePose motion sequences are processed by the DensePose ControlNet, which:
1. Interprets the pose data frame by frame
2. Extracts structural information about body pose and movement
3. Provides conditioning signals to the UNet Diffusion Model
4. Guides the generation process to follow the reference motion

The ControlNet serves as a specialized conditioning mechanism that ensures the generated animation follows the structural guidance from the motion sequence.

## Integration in Animation Pipeline

The animation pipeline integrates both input types through several key components:

1. **Appearance Encoding**: Source image → Appearance Encoder → Feature maps
2. **Motion Control**: DensePose video → DensePose ControlNet → Structural guidance
3. **Feature Fusion**: Fusion blocks combine appearance and motion information
4. **Temporal Consistency**: Temporal Attention module ensures frame-to-frame consistency
5. **Diffusion Process**: UNet generates frames balancing appearance preservation and motion fidelity
6. **VAE Decoding**: VAE decoder transforms latent representations to final animation frames

This approach enables MagicAnimate to create temporally consistent animations that maintain the visual identity of the source image while accurately following the motion pattern from the driving video.

Sources: Technical Implementation Overview, Data Flow Diagram, Model Component Architecture diagram

## Input Data Examples

The repository contains example data in the following directories:
- Source Images: `inputs/applications/source_image/`
- Motion Sequences: `inputs/applications/driving/densepose/`

These examples can be used to test the animation system and understand the expected input formats.

Sources: High-Level System Architecture diagram

---

