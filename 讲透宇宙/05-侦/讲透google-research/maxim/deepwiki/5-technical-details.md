<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/maxim · page 5 Technical Details · fetched 2026-11-24 -->

# Technical Details

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [maxim/models/maxim.py](maxim/models/maxim.py)

</details>



This document provides an in-depth exploration of the technical architecture and implementation details of MAXIM (Multi-Axis MLP for Image Processing). For installation instructions, see [Installation and Setup](#2), and for information about using MAXIM for specific image processing tasks, see [Image Processing Tasks](#3).

## Architecture Overview

MAXIM is built on a novel multi-axis MLP architecture specifically designed for image processing tasks. The model utilizes a UNet-like encoder-decoder structure enhanced with specialized MLP-based blocks to effectively capture both local and global image dependencies.

**Core Technical Innovations:**
- Multi-Axis MLP blocks that process features along different spatial dimensions
- Cross-Gating mechanisms for feature interaction
- Multi-stage and multi-scale architecture for progressive refinement

### High-Level Architecture

```mermaid
flowchart TD
    subgraph "MAXIM Architecture"
        Input["Input Image"] --> Encoder
        
        subgraph "Encoder"
            EncBlock1["Encoder Block 1"]
            EncBlock2["Encoder Block 2"] 
            EncBlock3["Encoder Block 3"]
            
            EncBlock1 --> EncBlock2 --> EncBlock3
        end
        
        Encoder --> Bottleneck["Bottleneck Blocks"]
        
        Bottleneck --> Decoder
        
        subgraph "Decoder"
            DecBlock3["Decoder Block 3"]
            DecBlock2["Decoder Block 2"]
            DecBlock1["Decoder Block 1"]
            
            DecBlock3 --> DecBlock2 --> DecBlock1
        end
        
        Encoder -.-> |"Skip Connections \n(Cross-Gating)"| Decoder
        
        Decoder --> Output["Output Image"]
        
        subgraph "Multi-Stage Structure"
            direction LR
            Stage1["Stage 1"] --> Stage2["Stage 2"] --> Stage3["Stage 3"]
            SAM1["SAM"] --> SAM2["SAM"]
        end
        
        Decoder --> SAM1
        Stage2 --> SAM2
    end
```

Sources: [maxim/models/maxim.py:605-877](), [README.md:62-66]()

## Multi-Axis MLP Architecture

The core innovation in MAXIM is its Multi-Axis MLP architecture, which uses specialized MLP blocks to model dependencies across different spatial dimensions of image features.

### Multi-Axis MLP Block

```mermaid
flowchart TD
    Input["Input Features"] --> Split["Split Features"]
    Split --> |"Path 1"| GridPath["Grid Path"]
    Split --> |"Path 2"| BlockPath["Block Path"]
    
    subgraph "GridGmlpLayer"
        GridPath --> GridBlock["Block Images"]
        GridBlock --> GridLayerNorm["Layer Norm"]
        GridLayerNorm --> GridDense["Dense Projection"]
        GridDense --> GridGELU["GELU Activation"]
        GridGELU --> GridGating["Grid Gating Unit"]
        GridGating --> GridDenseOut["Dense Projection"]
        GridDenseOut --> GridDropout["Dropout"]
        GridDropout --> GridUnblock["Unblock Images"]
    end
    
    subgraph "BlockGmlpLayer"
        BlockPath --> BlockBlock["Block Images"]
        BlockBlock --> BlockLayerNorm["Layer Norm"]
        BlockLayerNorm --> BlockDense["Dense Projection"]
        BlockDense --> BlockGELU["GELU Activation"]
        BlockGELU --> BlockGating["Block Gating Unit"]
        BlockGating --> BlockDenseOut["Dense Projection"]
        BlockDenseOut --> BlockDropout["Dropout"]
        BlockDropout --> BlockUnblock["Unblock Images"]
    end
    
    GridUnblock --> Concat["Concatenate Features"]
    BlockUnblock --> Concat
    Concat --> OutputProj["Output Projection"]
    OutputProj --> Add["Add Residual"]
    Input --> Add
    Add --> Output["Output Features"]
```

Sources: [maxim/models/maxim.py:225-267](), [maxim/models/maxim.py:152-222]()

The Multi-Axis MLP Block (`ResidualSplitHeadMultiAxisGmlpLayer`) consists of two parallel branches:

1. **GridGmlpLayer**: Handles global (grid-level) feature mixing
   - Rearranges image into grids
   - Applies a spatial gating mechanism across grids
   - Captures long-range dependencies

2. **BlockGmlpLayer**: Handles local (block-level) feature mixing
   - Rearranges image into blocks
   - Applies a spatial gating mechanism within blocks
   - Captures fine-grained local details

Both layers use specialized gating units (`GridGatingUnit` and `BlockGatingUnit`) that perform spatial mixing along different axes.

Sources: [maxim/models/maxim.py:133-196]()

## Cross-Gating Block

The Cross-Gating Block enables effective interaction between different feature streams, particularly for skip connections and multi-stage feature fusion.

```mermaid
flowchart LR
    X["X Features"] --> XProj["X Projection"]
    Y["Y Features"] --> YProj["Y Projection"]
    
    XProj --> XLN["Layer Norm"]
    YProj --> YLN["Layer Norm"]
    
    XLN --> XDense["Dense"]
    YLN --> YDense["Dense"]
    
    XDense --> XGating["Get Spatial Gating Weights"]
    YDense --> YGating["Get Spatial Gating Weights"]
    
    XGating --> CrossGatingY["Cross Gating: Y * GX"]
    YGating --> CrossGatingX["Cross Gating: X * GY"]
    
    CrossGatingX --> XOut["X Output"]
    CrossGatingY --> YOut["Y Output"]
    
    YOut --> Add["Add To X"]
    XProj --> Add
    Add --> Output["Final Output"]
```

Sources: [maxim/models/maxim.py:499-559]()

The Cross-Gating Block:
- Takes two feature streams X and Y
- Computes spatial gating weights for each stream
- Applies cross-modulation: X is gated by weights from Y, and Y is gated by weights from X
- Enables effective information exchange between different feature streams

## Model Implementation Details

### Model Configuration and Variants

MAXIM comes in several variants with different capacities:

| Variant | Features | Depth | Stages | #Parameters | FLOPs |
|---------|----------|-------|--------|------------|-------|
| S-1     | 32       | 3     | 1      | 6.1M       | 93.2G |
| S-2     | 32       | 3     | 2      | 13.4M      | 206.7G|
| S-3     | 32       | 3     | 3      | 20.6M      | 320.3G|
| M-1     | 64       | 3     | 1      | 19.4M      | 308.5G|
| M-2     | 64       | 3     | 2      | 40.8M      | 675.3G|
| M-3     | 64       | 3     | 3      | 62.3M      | 1042.0G|

Sources: [maxim/models/maxim.py:880-974]()

The model configuration parameters include:
- `features`: Base feature dimension
- `depth`: Number of encoder/decoder blocks
- `num_stages`: Number of processing stages
- `num_groups`: Number of residual blocks per stage
- `block_size_hr/lr`: Block sizes for high/low resolution stages
- `grid_size_hr/lr`: Grid sizes for high/low resolution stages

### Processing Pipeline

```mermaid
flowchart TD
    Input["Input Image"] --> PreProcess["Preprocessing"]
    PreProcess --> ModelInference["MAXIM Model Inference"]
    ModelInference --> PostProcess["Postprocessing"]
    PostProcess --> Output["Output Image"]
    
    subgraph "Model Inference Flow"
        InputConv["Input Convolution"] --> EncoderBlocks["Encoder Blocks"]
        EncoderBlocks --> Bottleneck["Bottleneck Blocks"]
        Bottleneck --> DecoderBlocks["Decoder Blocks"]
        DecoderBlocks --> OutputConv["Output Convolution"]
        
        subgraph "Multi-Scale Processing"
            Scale1["Scale 1 (Original)"]
            Scale2["Scale 2 (1/2)"]
            Scale3["Scale 3 (1/4)"]
        end
        
        subgraph "Multi-Stage Processing"
            Stage1["Stage 1"] --> SAM1["SAM"]
            SAM1 --> Stage2["Stage 2"] 
            Stage2 --> SAM2["SAM"]
            SAM2 --> Stage3["Stage 3"]
        end
    end
```

Sources: [maxim/models/maxim.py:669-877](), [README.md:105-171]()

The processing pipeline consists of:
1. **Input Processing**: The model accepts images of various sizes
2. **Feature Extraction**: Multiple encoder blocks extract features at different scales
3. **Bottleneck Processing**: Multi-Axis MLP blocks process features
4. **Feature Reconstruction**: Decoder blocks reconstruct the processed image
5. **Multi-Stage Refinement**: Optional additional stages with Supervised Attention Modules (SAM)

### Key Components Implementation

#### 1. UNet Encoder-Decoder Structure

The encoder and decoder follow a UNet-like structure:
- **Encoder**: Multiple `UNetEncoderBlock` instances with downsampling
- **Bottleneck**: `BottleneckBlock` instances with Multi-Axis MLPs
- **Decoder**: Multiple `UNetDecoderBlock` instances with upsampling
- **Skip Connections**: Enhanced with Cross-Gating blocks

Sources: [maxim/models/maxim.py:342-443]()

#### 2. Supervised Attention Module (SAM)

The SAM module enables multi-stage training and refinement:
- Takes features from a decoder stage
- Outputs an intermediate restored image
- Provides attention-weighted features for the next stage

```mermaid
flowchart LR
    Features["Decoder Features"] --> Conv1["Conv 3x3"]
    Features --> Conv2["Conv 3x3"]
    Input["Input Image"] --> Add
    Conv2 --> Add["Add"]
    Add --> IntOutput["Intermediate Output"]
    IntOutput --> SigmoidConv["Sigmoid(Conv 3x3)"]
    Conv1 --> Multiply["Multiply"]
    SigmoidConv --> Multiply
    Multiply --> AddRes["Add Residual"]
    Features --> AddRes
    AddRes --> NextStage["Features for Next Stage"]
```

Sources: [maxim/models/maxim.py:562-602]()

## Implementation Examples

### Multi-Axis MLP Block Implementation

The Multi-Axis MLP block combines global and local feature processing:

1. The input features are split into two parts
2. One part goes through the `GridGmlpLayer` for global processing
3. The other part goes through the `BlockGmlpLayer` for local processing
4. The outputs are concatenated and projected back to the original dimension

This approach enables the model to capture both global context and local details efficiently.

Sources: [maxim/models/maxim.py:225-267]()

### Cross-Gating Implementation

The Cross-Gating mechanism enables effective feature interaction:

1. Features from two sources (X and Y) are normalized and projected
2. Spatial gating weights are computed for each source
3. The features are cross-modulated: X is multiplied by gating weights from Y, and vice versa
4. The modulated features are combined with residual connections

This mechanism is particularly important for skip connections in the UNet-like structure and for multi-stage feature fusion.

Sources: [maxim/models/maxim.py:499-559]()

## Performance Considerations

The computational complexity of MAXIM increases with:
- Base feature dimension (`features`)
- Number of stages (`num_stages`)
- Depth of the encoder-decoder structure (`depth`)

For resource-constrained environments, smaller variants like MAXIM-2S (14.1M parameters) provide a good trade-off between performance and efficiency. For high-quality processing, larger variants like MAXIM-3S (22.2M parameters) are recommended.

The model has been specifically optimized for various image processing tasks:
- MAXIM-3S for denoising, deblurring tasks
- MAXIM-2S for deraining, dehazing, enhancement tasks

Sources: [README.md:85-99]()

## Technical Optimizations

MAXIM includes several optimization techniques to enhance performance:

1. **Block and Grid Processing**: By partitioning images into blocks and grids, the model can efficiently process both local and global information
2. **Channel Attention**: The model uses squeeze-and-excitation style channel attention to emphasize important features
3. **Multi-Scale Supervision**: The architecture supports supervision at multiple scales, improving gradient flow
4. **Multi-Stage Processing**: Progressive refinement through multiple stages with intermediate supervision

These optimizations enable MAXIM to achieve state-of-the-art performance across various image processing tasks.

Sources: [maxim/models/maxim.py:92-131](), [maxim/models/maxim.py:669-877]()

---

