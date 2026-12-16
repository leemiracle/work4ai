<!-- source: DeepWiki mcp.deepwiki.com · repo Gericom/MobiclipDecoder · extra page Frame Decoding Process · fetched 2026-11-16 -->

# Frame Decoding Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LibMobiclip/Codec/Mobiclip/MobiclipDecoder.cs](LibMobiclip/Codec/Mobiclip/MobiclipDecoder.cs)

</details>



## Purpose and Scope

This page provides detailed documentation of the frame-by-frame decoding process within the Mobiclip video codec. It covers the low-level algorithms for decoding both I-frames (intra-coded) and P-frames (inter-coded with motion compensation), including bitstream parsing, variable-length code (VLC) decoding, inverse DCT transforms, prediction modes, motion compensation, and color space conversion.

For information about the high-level `MobiclipDecoder` class structure and codec version differences, see [MobiclipDecoder](#6.2.1). For the complete decoding pipeline from file to display, see [Video Decoding Pipeline](#7.1). For encoding processes, see [Encoder System Overview](#6.2.3).

## Frame Type Overview

The Mobiclip codec supports two fundamental frame types that determine how pixel data is compressed and reconstructed:

| Frame Type | Description | Prediction Source | Typical Usage |
|------------|-------------|-------------------|---------------|
| **I-frame** (Intra) | Self-contained keyframe using only spatial prediction | Current frame pixels only | Start of sequence, scene changes, periodic refresh |
| **P-frame** (Inter) | Predictive frame using temporal prediction | Previous decoded frames (up to 5 reference frames) | Most frames in sequence for compression efficiency |

The codec operates on **16×16 pixel macroblocks** as the fundamental unit of compression. Each macroblock can be further subdivided into smaller partitions (8×8, 4×4, 2×2) depending on the prediction mode and codec version.

```mermaid
graph LR
    subgraph "Frame Structure"
        Frame["Frame<br/>(W×H pixels)"]
        MB1["Macroblock 0<br/>(16×16)"]
        MB2["Macroblock 1<br/>(16×16)"]
        MB3["Macroblock N<br/>(16×16)"]
        
        Frame --> MB1
        Frame --> MB2
        Frame --> MB3
    end
    
    subgraph "Macroblock Components"
        MB["Macroblock<br/>(16×16)"]
        Y["Y Luma<br/>(16×16)"]
        U["U Chroma<br/>(8×8)"]
        V["V Chroma<br/>(8×8)"]
        
        MB --> Y
        MB --> U
        MB --> V
    end
    
    subgraph "Block Partitioning"
        Block16["16×16 block"]
        Block8["8×8 blocks<br/>(4 total)"]
        Block4["4×4 blocks<br/>(16 total)"]
        
        Block16 -.->|"subdivide"| Block8
        Block8 -.->|"subdivide"| Block4
    end
```

Sources: [LibMobiclip/Codec/MobiclipDecoder.cs]()

## Decoding Pipeline Stages

The complete frame decoding process follows a sequential pipeline from compressed bitstream to displayable RGB bitmap. Each stage transforms the data closer to the final output format.

```mermaid
flowchart TD
    Input["Compressed Frame Data<br/>(byte array)"]
    
    Input --> BitStream["Bitstream Parser<br/>BinaryReader wrapper"]
    
    BitStream --> VLC["VLC Decoding<br/>Variable-Length Code tables"]
    
    VLC --> FrameType{Frame Type<br/>Header Bit}
    
    FrameType -->|"I-frame bit=0"| IntraPath["Intra Prediction Path"]
    FrameType -->|"P-frame bit=1"| InterPath["Inter Prediction Path"]
    
    subgraph "Intra Processing"
        IntraPath --> IntraMode["Select Prediction Mode<br/>8 modes available"]
        IntraMode --> IntraPredict["Generate Prediction<br/>from neighbors"]
        IntraPredict --> IntraResidual["Decode Residual<br/>DCT coefficients"]
    end
    
    subgraph "Inter Processing"
        InterPath --> MotionVec["Decode Motion Vectors<br/>from bitstream"]
        MotionVec --> MotionComp["Motion Compensation<br/>fetch from reference frames"]
        MotionComp --> InterResidual["Decode Residual<br/>DCT coefficients"]
    end
    
    IntraResidual --> IDCT["Inverse DCT<br/>+ Dequantization"]
    InterResidual --> IDCT
    
    IDCT --> Reconstruct["Reconstruct Block<br/>Prediction + Residual"]
    
    Reconstruct --> YUVBuffer["YUV Frame Buffer<br/>4:2:0 format"]
    
    YUVBuffer --> ColorConvert["YUV to RGB Conversion<br/>ITU-R BT.601 standard"]
    
    ColorConvert --> Output["RGB Bitmap<br/>24-bit or 32-bit"]
```

**Key Stages:**

1. **Bitstream Parsing**: Read frame header containing frame type, quantization parameters, and macroblock metadata
2. **VLC Decoding**: Decode variable-length codes using Huffman-like tables from `MobiConst`
3. **Prediction**: Generate predicted pixel values using intra (spatial) or inter (temporal) methods
4. **Residual Decoding**: Decode quantized DCT coefficients representing prediction error
5. **IDCT**: Apply inverse discrete cosine transform to convert frequency domain back to spatial domain
6. **Reconstruction**: Add prediction to residual to obtain final pixel values
7. **Color Conversion**: Transform from YUV color space to RGB for display

Sources: [LibMobiclip/Codec/MobiclipDecoder.cs]()

## Codec Version Differences

The Mobiclip decoder supports three distinct codec versions with varying capabilities and complexity:

```mermaid
graph TB
    subgraph "VxDS - Nintendo DS Version"
        VDS_Method["DecodeVXS1()"]
        VDS_Features["• 8×8 blocks only<br/>• Limited prediction modes<br/>• Simpler VLC tables<br/>• Lower complexity"]
    end
    
    subgraph "ModsDS - Enhanced DS Version"
        MDS_Method["DecodeVXS2()"]
        MDS_Features["• 8×8 and 4×4 blocks<br/>• 8 intra prediction modes<br/>• Hierarchical partitioning<br/>• Motion compensation"]
    end
    
    subgraph "Moflex3DS - 3DS Version"
        M3DS_Method["DecodeVXS2()"]
        M3DS_Note["Uses same decode<br/>path as ModsDS"]
        M3DS_Features["• Full feature set<br/>• Better compression<br/>• Higher quality"]
    end
    
    Decoder["MobiclipDecoder<br/>Version field"]
    
    Decoder -->|"Version == VxDS"| VDS_Method
    Decoder -->|"Version == ModsDS"| MDS_Method
    Decoder -->|"Version == Moflex3DS"| M3DS_Method
    
    VDS_Method --- VDS_Features
    MDS_Method --- MDS_Features
    M3DS_Method --- M3DS_Features
```

| Feature | VxDS | ModsDS / Moflex3DS |
|---------|------|-------------------|
| Block Sizes | 8×8 only | 8×8, 4×4 |
| Intra Modes | Basic | 8 directional modes |
| Inter Prediction | Limited | Full motion compensation |
| DCT Transform | 8×8 only | 8×8 and 4×4 |
| Complexity | Low | High |

The version is determined during decoder initialization based on the container format and header information.

Sources: [LibMobiclip/Codec/MobiclipDecoder.cs]()

## I-Frame Decoding (Intra Prediction)

I-frames use **intra prediction** to compress data by exploiting spatial correlation between neighboring pixels within the same frame. The decoder reconstructs each macroblock by predicting pixel values based on already-decoded adjacent blocks, then adding the decoded residual.

### Intra Prediction Modes

The codec implements **8 directional prediction modes** (in ModsDS/Moflex3DS versions) that generate predicted pixel values from neighboring blocks:

```mermaid
graph TD
    CurrentBlock["Current Block<br/>(to be predicted)"]
    
    TopNeighbor["Top Neighbor<br/>(already decoded)"]
    LeftNeighbor["Left Neighbor<br/>(already decoded)"]
    TopLeftPixel["Top-Left Pixel<br/>(corner reference)"]
    
    CurrentBlock -.->|"references"| TopNeighbor
    CurrentBlock -.->|"references"| LeftNeighbor
    CurrentBlock -.->|"references"| TopLeftPixel
    
    subgraph "Prediction Modes"
        Mode0["Mode 0: DC<br/>Average of neighbors"]
        Mode1["Mode 1: Vertical<br/>Copy from top"]
        Mode2["Mode 2: Horizontal<br/>Copy from left"]
        Mode3["Mode 3: Plane<br/>Linear interpolation"]
        Mode4["Mode 4-7: Directional<br/>Diagonal patterns"]
    end
    
    TopNeighbor --> Mode1
    LeftNeighbor --> Mode2
    TopNeighbor --> Mode0
    LeftNeighbor --> Mode0
    TopNeighbor --> Mode3
    LeftNeighbor --> Mode3
    TopLeftPixel --> Mode3
```

**Mode Descriptions:**

- **Mode 0 (DC)**: Fills block with average value of top and left neighbors
- **Mode 1 (Vertical)**: Copies pixel values vertically from top neighbor
- **Mode 2 (Horizontal)**: Copies pixel values horizontally from left neighbor
- **Mode 3 (Plane)**: Generates smooth gradient using linear interpolation
- **Modes 4-7 (Directional)**: Predict along various diagonal angles (45°, 135°, etc.)

The mode selection is encoded in the bitstream for each macroblock. The decoder reads the mode index and applies the corresponding prediction algorithm.

### Intra Decoding Process

The complete intra macroblock decoding sequence:

```mermaid
sequenceDiagram
    participant BS as Bitstream
    participant Dec as MobiclipDecoder
    participant VLC as VLC Decoder
    participant Pred as Prediction Generator
    participant IDCT as IDCT Transform
    participant Buffer as Frame Buffer
    
    BS->>Dec: Read macroblock header
    Dec->>Dec: Determine I-frame type
    Dec->>VLC: Decode prediction mode index
    VLC-->>Dec: Mode number (0-7)
    
    Dec->>Pred: Generate prediction (mode, neighbors)
    Pred->>Buffer: Fetch top/left pixels
    Buffer-->>Pred: Neighbor pixel values
    Pred-->>Dec: Predicted block
    
    Dec->>VLC: Decode DCT coefficients
    VLC-->>Dec: Quantized coefficients
    
    Dec->>IDCT: Dequantize and transform
    IDCT-->>Dec: Residual block
    
    Dec->>Dec: Add prediction + residual
    Dec->>Buffer: Write reconstructed block
```

**Key Steps:**
1. Read macroblock type flag (intra bit)
2. Decode intra prediction mode from bitstream
3. Fetch neighboring pixels from frame buffer
4. Generate predicted block using selected mode
5. Decode quantized DCT coefficients for residual
6. Apply dequantization and IDCT to residual
7. Add prediction and residual: `reconstructed = prediction + residual`
8. Write result to frame buffer for use by future blocks

Sources: [LibMobiclip/Codec/MobiclipDecoder.cs]()

## P-Frame Decoding (Inter Prediction)

P-frames achieve higher compression by using **inter prediction** with motion compensation. Instead of predicting from neighboring blocks within the same frame, P-frames predict from blocks in previously decoded reference frames.

### Motion Vector Decoding

Motion vectors describe the spatial displacement between the current block and its best match in a reference frame:

```mermaid
graph LR
    subgraph "Current Frame (P-frame)"
        CurrBlock["Current Block<br/>(16×16)"]
    end
    
    subgraph "Reference Frame (Previous)"
        RefArea["Search Area"]
        RefBlock["Matching Block<br/>at offset (dx, dy)"]
        
        RefArea -.->|"contains"| RefBlock
    end
    
    MV["Motion Vector<br/>(dx, dy)"]
    
    CurrBlock -.->|"references via"| MV
    MV -->|"points to"| RefBlock
    
    subgraph "Decoded Motion Vector"
        MVX["Horizontal<br/>Component (dx)"]
        MVY["Vertical<br/>Component (dy)"]
        
        MV --- MVX
        MV --- MVY
    end
```

The decoder reads motion vectors from the bitstream using differential encoding:
- Motion vectors are encoded relative to predicted motion (from neighboring blocks)
- Uses variable-length codes from `MobiConst` lookup tables
- Supports sub-pixel precision (quarter-pixel or half-pixel)
- Multiple reference frames (up to 5 frames) may be used

### Hierarchical Block Partitioning

P-frame macroblocks can be split into variable-sized partitions to better match local motion patterns:

```mermaid
graph TD
    MB16["16×16 Macroblock"]
    
    MB16 -->|"Option 1"| Single["Single 16×16 block<br/>1 motion vector"]
    
    MB16 -->|"Option 2"| Four8["Four 8×8 blocks<br/>4 motion vectors"]
    
    MB16 -->|"Option 3"| Sixteen4["Sixteen 4×4 blocks<br/>16 motion vectors"]
    
    Four8 -->|"Can further split"| Sub4["4×4 sub-blocks<br/>per 8×8 region"]
    
    Sixteen4 -->|"Can further split"| Sub2["2×2 sub-blocks<br/>(codec dependent)"]
    
    Note["Partition selection<br/>encoded in bitstream<br/>per macroblock"]
```

The partition structure is signaled in the bitstream using a hierarchical syntax:
1. Macroblock-level flag indicates 16×16 or subdivided
2. If subdivided, per-partition flags indicate further splits
3. Each partition has its own motion vector and residual

### Motion Compensation Process

Motion compensation reconstructs a predicted block by copying pixels from a reference frame at the location specified by the motion vector:

```mermaid
flowchart TD
    Start["P-frame Macroblock"]
    
    Start --> ReadMV["Decode Motion Vector<br/>VLC tables + differential"]
    
    ReadMV --> RefSelect{Multiple<br/>References?}
    
    RefSelect -->|"Yes"| ReadRefIdx["Decode reference<br/>frame index"]
    RefSelect -->|"No"| UseDefault["Use most recent<br/>decoded frame"]
    
    ReadRefIdx --> FetchRef
    UseDefault --> FetchRef["Fetch Reference<br/>Frame Buffer"]
    
    FetchRef --> Precision{Sub-pixel<br/>Precision?}
    
    Precision -->|"Integer pixel"| CopyDirect["Direct pixel copy<br/>from (x+dx, y+dy)"]
    
    Precision -->|"Half/Quarter pixel"| Interpolate["Interpolate pixels<br/>bilinear or cubic"]
    
    CopyDirect --> Predicted["Predicted Block"]
    Interpolate --> Predicted
    
    Predicted --> DecodeResidual["Decode Residual<br/>DCT coefficients"]
    
    DecodeResidual --> IDCT["IDCT Transform<br/>+ Dequantization"]
    
    IDCT --> AddRes["Add Prediction<br/>+ Residual"]
    
    AddRes --> Reconstruct["Reconstructed Block"]
```

**Motion Compensation Steps:**
1. Decode motion vector components (horizontal and vertical)
2. Optionally decode reference frame index (if multiple references)
3. Calculate source position in reference frame: `(x + dx, y + dy)`
4. If sub-pixel precision, perform interpolation using neighboring pixels
5. Copy or interpolate predicted block from reference frame
6. Decode and transform residual DCT coefficients
7. Add prediction and residual to obtain final block

Sources: [LibMobiclip/Codec/MobiclipDecoder.cs](), [LibMobiclip/Utils/FrameUtil.cs]()

## Block Transform and Reconstruction

After prediction generation, the decoder must decode and apply the residual (prediction error) to obtain the final reconstructed block.

### DCT Coefficient Decoding

The residual is encoded as quantized DCT (Discrete Cosine Transform) coefficients in the frequency domain:

```mermaid
graph LR
    subgraph "Bitstream Data"
        BS["Coefficient Bitstream"]
        VLC_Codes["Variable-Length Codes"]
        
        BS --> VLC_Codes
    end
    
    VLC_Codes --> VLCDecode["VLC Decoder<br/>MobiConst tables"]
    
    VLCDecode --> Coeffs["Quantized Coefficients<br/>in zigzag order"]
    
    Coeffs --> Reorder["Zigzag Reordering<br/>MobiConst.ZigZagTable"]
    
    Reorder --> Matrix["2D Coefficient Matrix<br/>8×8 or 4×4"]
    
    Matrix --> Dequant["Dequantization<br/>multiply by QP table"]
    
    Dequant --> IDCT_Trans["IDCT Transform<br/>frequency → spatial"]
    
    IDCT_Trans --> Residual["Residual Block<br/>(spatial domain)"]
```

**Decoding Process:**
1. **VLC Decoding**: Decode run-length encoded coefficients using Huffman-like tables
2. **Zigzag Reordering**: Convert from 1D zigzag order to 2D matrix (low-freq to high-freq scanning)
3. **Dequantization**: Multiply coefficients by quantization step size to restore approximate original values
4. **IDCT**: Apply inverse DCT to transform from frequency domain to spatial domain

### Block Sizes and Transform Types

Different block sizes use different DCT transforms:

| Block Size | Transform | Typical Use | Coefficient Count |
|------------|-----------|-------------|-------------------|
| 8×8 | 8×8 IDCT | Standard blocks, luma | 64 coefficients |
| 4×4 | 4×4 IDCT | Fine detail, chroma | 16 coefficients |
| 16×16 | DC-only or hierarchical | Smooth areas | Variable |

The VxDS codec version only supports 8×8 transforms, while ModsDS and Moflex3DS support both 8×8 and 4×4.

### Final Reconstruction

The reconstructed pixel values are obtained by adding the prediction and residual:

```
reconstructed[y][x] = clamp(prediction[y][x] + residual[y][x], 0, 255)
```

The `clamp` operation ensures pixel values remain in valid range [0, 255] for 8-bit color.

Sources: [LibMobiclip/Codec/MobiclipDecoder.cs](), [LibMobiclip/Codec/MobiConst.cs]()

## Color Space Conversion

The Mobiclip codec operates internally in **YUV 4:2:0** color space, but must convert to RGB for display. The YUV format separates luminance (Y) from chrominance (U, V) and uses chroma subsampling for compression efficiency.

### YUV 4:2:0 Format

```mermaid
graph TB
    subgraph "Macroblock Structure"
        MB["16×16 Macroblock"]
        
        Y_Block["Y (Luma)<br/>16×16 full resolution<br/>256 pixels"]
        U_Block["U (Chroma)<br/>8×8 subsampled<br/>64 pixels"]
        V_Block["V (Chroma)<br/>8×8 subsampled<br/>64 pixels"]
        
        MB --> Y_Block
        MB --> U_Block
        MB --> V_Block
    end
    
    subgraph "Chroma Subsampling"
        Four_Pixels["Four Y pixels<br/>(2×2 block)"]
        One_U["One U value<br/>(shared)"]
        One_V["One V value<br/>(shared)"]
        
        Four_Pixels -.->|"share"| One_U
        Four_Pixels -.->|"share"| One_V
    end
```

**YUV 4:2:0 Characteristics:**
- Y plane: Full resolution (same as final image dimensions)
- U and V planes: Quarter resolution (halved in both dimensions)
- Each 2×2 block of Y pixels shares one U and one V value
- Reduces color data by 75% with minimal perceptual impact

### RGB Conversion Formula

The decoder converts YUV to RGB using the ITU-R BT.601 standard transformation:

```
R = Y + 1.402 × (V - 128)
G = Y - 0.344 × (U - 128) - 0.714 × (V - 128)
B = Y + 1.772 × (U - 128)
```

Implementation considerations:
- Y, U, V values are in range [0, 255]
- Chroma values are biased by 128 (offset from zero)
- Results must be clamped to [0, 255] for valid RGB
- U and V values are upsampled (replicated or interpolated) to match Y resolution

### Conversion Pipeline

```mermaid
flowchart LR
    YUV_Buf["YUV Frame Buffer<br/>Y: W×H<br/>U: W/2×H/2<br/>V: W/2×H/2"]
    
    YUV_Buf --> Upsample["Chroma Upsampling<br/>Replicate U,V to full size"]
    
    Upsample --> Convert["Apply RGB Formula<br/>per pixel"]
    
    Convert --> Clamp["Clamp to [0,255]<br/>Handle overflow"]
    
    Clamp --> Bitmap["RGB Bitmap<br/>24-bit or 32-bit<br/>Format24bppRgb"]
    
    Bitmap --> Display["PictureBox Display<br/>or AVI output"]
```

**Conversion Steps:**
1. **Chroma Upsampling**: Expand U and V planes from half-resolution to full-resolution (simple pixel replication or bilinear interpolation)
2. **Per-Pixel Conversion**: Apply RGB transformation formula to each pixel using Y, U, V values
3. **Clamping**: Ensure all RGB values are within [0, 255] range
4. **Bitmap Construction**: Pack RGB values into 24-bit or 32-bit bitmap format
5. **Output**: Write to display buffer or video output stream

The conversion is typically performed after all macroblocks in the frame have been decoded and reconstructed in YUV space.

Sources: [LibMobiclip/Codec/MobiclipDecoder.cs](), [LibMobiclip/Utils/FrameUtil.cs]()

## Decoding State Management

The decoder maintains internal state across frames to support inter-frame prediction and ensure correct reconstruction.

### Reference Frame Buffer

```mermaid
graph TB
    subgraph "Reference Frame Management"
        Decoder["MobiclipDecoder State"]
        
        Ref0["Reference Frame 0<br/>(Most recent)"]
        Ref1["Reference Frame 1"]
        Ref2["Reference Frame 2"]
        Ref3["Reference Frame 3"]
        Ref4["Reference Frame 4<br/>(Oldest)"]
        
        Decoder --> Ref0
        Decoder --> Ref1
        Decoder --> Ref2
        Decoder --> Ref3
        Decoder --> Ref4
    end
    
    subgraph "Frame Buffer Update"
        NewFrame["Newly Decoded Frame"]
        NewFrame -->|"Shift buffer"| Ref0
        Ref0 -->|"becomes"| Ref1
        Ref1 -->|"becomes"| Ref2
        Ref2 -->|"becomes"| Ref3
        Ref3 -->|"becomes"| Ref4
        Ref4 -->|"discard"| Old["Dropped"]
    end
    
    PFrame["P-frame Decoding"] -.->|"reads from"| Ref0
    PFrame -.->|"may read from"| Ref1
    PFrame -.->|"may read from"| Ref2
```

The decoder maintains a **circular buffer of decoded reference frames**:
- Up to 5 previous frames are retained
- P-frames can reference any of these frames
- After decoding, the current frame is added to the buffer
- Oldest frame is discarded when buffer is full

### Decoder Reset Conditions

The decoder state must be reset in certain situations:
- **I-frame encountered**: Reference frames may be invalidated
- **Seek operation**: Random access requires starting from an I-frame
- **Stream discontinuity**: New video sequence begins
- **Resolution change**: Frame dimensions differ from current buffers

Sources: [LibMobiclip/Codec/MobiclipDecoder.cs]()

## Performance Considerations

Frame decoding performance impacts real-time playback capability, especially on resource-constrained platforms like Nintendo DS and 3DS.

### Computational Bottlenecks

| Operation | Relative Cost | Optimization Opportunities |
|-----------|--------------|----------------------------|
| IDCT Transform | High | Fixed-point arithmetic, lookup tables |
| Motion Compensation | Medium-High | Block copying, sub-pixel interpolation |
| VLC Decoding | Medium | Table-driven decoding, bit buffering |
| Color Conversion | Medium | SIMD operations, batch processing |
| Prediction Generation | Low | Simple arithmetic operations |

### Block Size Trade-offs

- **Larger blocks (16×16, 8×8)**: Fewer loop iterations, better cache locality, lower overhead
- **Smaller blocks (4×4, 2×2)**: More precise motion vectors, better compression, higher decoding cost

The encoder selects block sizes based on rate-distortion optimization (see [Analyzer and Rate-Distortion Optimization](#6.2.5)), balancing compression efficiency against decoder complexity.

### Memory Access Patterns

Efficient decoding requires careful memory management:
- **Sequential access**: Process macroblocks in raster scan order for predictable cache behavior
- **Reference frame storage**: Keep decoded frames in contiguous buffers for fast motion compensation
- **YUV to RGB conversion**: Batch process after all blocks decoded to improve locality

Sources: [LibMobiclip/Codec/MobiclipDecoder.cs](), [LibMobiclip/Utils/FrameUtil.cs]()

---

