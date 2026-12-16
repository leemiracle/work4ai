<!-- source: DeepWiki mcp.deepwiki.com · repo Gericom/MobiclipDecoder · page 7 Technical Deep Dives · fetched 2026-11-16 -->

# Technical Deep Dives

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LibMobiclip/Codec/Mobiclip/Analyzer.cs](LibMobiclip/Codec/Mobiclip/Analyzer.cs)
- [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs](LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs)
- [LibMobiclip/Codec/Mobiclip/MobiclipDecoder.cs](LibMobiclip/Codec/Mobiclip/MobiclipDecoder.cs)

</details>



This section provides detailed technical explanations of the core algorithms and system behaviors in the Mobiclip codec implementation. It covers the mathematical transforms, prediction strategies, and optimization techniques that enable video compression and decompression.

For high-level system architecture and component relationships, see [Architecture Overview](#3). For API-level documentation of encoder and decoder classes, see [Mobiclip Video Codec](#6.2).

## Scope and Coverage

This section focuses on four critical algorithmic subsystems:

1. **Video Decoding Pipeline** ([7.1](#7.1)) - The complete flow from bitstream to RGB pixels, including VLC decoding, IDCT, motion compensation, and color space conversion
2. **Video Encoding Pipeline** ([7.2](#7.2)) - The encoding flow from RGB input to bitstream, including prediction selection, DCT, quantization, and VLC encoding  
3. **Motion Compensation and Prediction** ([7.3](#7.3)) - Motion estimation algorithms, hierarchical block partitioning, and motion vector encoding
4. **Quantization and Rate Control** ([7.4](#7.4)) - Adaptive quantization, the iterative rate control loop, and bitrate targeting

## Codec Architecture Overview

The Mobiclip codec implements a hybrid block-based video compression scheme with both intra-frame (I-frame) and inter-frame (P-frame) coding modes. The architecture follows a traditional encode-decode symmetry where the encoder includes a reconstruction loop that mirrors the decoder.

```mermaid
graph TB
    subgraph "Encoding Path"
        RGB1["RGB Input<br/>Bitmap Frame"]
        MB1["MacroBlock Creation<br/>16x16 subdivision"]
        Analyzer1["Analyzer.ConfigureBlockY()<br/>Rate-Distortion Optimization"]
        Decision1{"Frame Type?"}
        IntraEnc["Intra Encoding<br/>8 prediction modes"]
        InterEnc["Inter Encoding<br/>Motion estimation<br/>3-step search"]
        DCT1["DCT Transform<br/>MobiEncoder.DCT64/DCT16"]
        Quant1["Quantization<br/>QTable4x4/QTable8x8"]
        VLC1["VLC Encoding<br/>BitWriter.WriteBits"]
        RateCtrl["Rate Control Loop<br/>MobiEncoder:216-247"]
        
        RGB1 --> MB1
        MB1 --> Analyzer1
        Analyzer1 --> Decision1
        Decision1 -->|I-frame| IntraEnc
        Decision1 -->|P-frame| InterEnc
        IntraEnc --> DCT1
        InterEnc --> DCT1
        DCT1 --> Quant1
        Quant1 --> VLC1
        VLC1 --> RateCtrl
        RateCtrl -.->|Adjust Quantizer| Quant1
    end
    
    subgraph "Decoding Path"
        Bitstream["Compressed Bitstream<br/>MobiclipDecoder.Data"]
        VLC2["VLC Decoding<br/>ReadVarIntSigned/Unsigned"]
        FrameType{"Frame Type Bit<br/>DecodeVXS2:113"}
        IntraDec["Intra Decoding<br/>DecIntraFullBlockPMode<br/>DecIntraSubBlockPMode"]
        InterDec["Inter Decoding<br/>ReadPBlock16x16<br/>SwitchPBlock16x16"]
        IDCT1["Inverse DCT<br/>MobiEncoder.IDCT64/IDCT16"]
        Dequant["Dequantization<br/>SetupQuantizationTables"]
        MotionComp["Motion Compensation<br/>CopyBlock:418-456"]
        YUV2RGB["Color Space Conversion<br/>MobiclipDecoder:262-322"]
        Output["RGB Output<br/>Bitmap"]
        
        Bitstream --> VLC2
        VLC2 --> FrameType
        FrameType -->|I-frame| IntraDec
        FrameType -->|P-frame| InterDec
        IntraDec --> Dequant
        InterDec --> MotionComp
        MotionComp --> Dequant
        Dequant --> IDCT1
        IDCT1 --> YUV2RGB
        YUV2RGB --> Output
    end
    
    subgraph "Shared Data Structures"
        MobiConst["MobiConst<br/>Lookup Tables"]
        Tables1["Huffman VLC Tables<br/>Vx2Table0_A/B"]
        Tables2["Quantization Tables<br/>byte_118DD4/byte_118F94"]
        Tables3["ZigZag Patterns<br/>DeZigZagTable4x4/8x8"]
        
        MobiConst --- Tables1
        MobiConst --- Tables2
        MobiConst --- Tables3
    end
    
    VLC1 -.->|Uses| Tables1
    VLC2 -.->|Uses| Tables1
    Quant1 -.->|Uses| Tables2
    Dequant -.->|Uses| Tables2
    DCT1 -.->|Uses| Tables3
    IDCT1 -.->|Uses| Tables3
```

**Sources:** [LibMobiclip/Codec/Mobiclip/MobiclipDecoder.cs:97-329](), [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:117-529](), [LibMobiclip/Codec/Mobiclip/Analyzer.cs:704-1066]()

## Core Data Structures

The codec operates on a hierarchical block structure where frames are subdivided into macroblocks, which are further subdivided into smaller transform units:

```mermaid
graph LR
    Frame["Frame<br/>Width × Height"]
    MB["MacroBlock[y/16][x/16]<br/>16×16 pixels"]
    Y8x8["Y Data<br/>4× 8×8 blocks"]
    Y4x4["Y Data<br/>16× 4×4 blocks"]
    UV8x8["UV Data<br/>2× 8×8 blocks"]
    UV4x4["UV Data<br/>8× 4×4 blocks"]
    
    Frame -->|"Subdivide"| MB
    MB -->|"Luma channel"| Y8x8
    MB -->|"Chroma channels"| UV8x8
    Y8x8 -.->|"Optional subdivision"| Y4x4
    UV8x8 -.->|"Optional subdivision"| UV4x4
    
    subgraph "MacroBlock State"
        UseInterPrediction["UseInterPrediction: bool"]
        UseIntraSubBlockMode["UseIntraSubBlockMode: bool"]
        YPredictionMode["YPredictionMode: int"]
        InterPredictionConfig["InterPredictionConfig: PBlock"]
        YDCT8x8["YDCT8x8[4]: int[]"]
        YDCT4x4["YDCT4x4[4][4]: int[]"]
    end
    
    MB --> UseInterPrediction
    MB --> UseIntraSubBlockMode
    MB --> YPredictionMode
    MB --> InterPredictionConfig
    MB --> YDCT8x8
    MB --> YDCT4x4
```

**Sources:** [LibMobiclip/Codec/Mobiclip/Encoder/MacroBlock.cs:1-100]()

### Frame Storage Format

Both encoder and decoder maintain decoded frame buffers in a planar YUV format:

| Component | Buffer | Layout | Dimensions |
|-----------|--------|--------|------------|
| Luma (Y) | `YDec` / `Y[0-5]` | Planar | `Stride × Height` |
| Chroma (U) | `UVDec` / `UV[0-5]` | Planar, interleaved | `Stride × Height / 2` |
| Chroma (V) | `UVDec` / `UV[0-5]` + offset | Planar, interleaved | `Stride × Height / 2` |
| Stride | `Stride` | Power-of-2 alignment | 256, 512, or 1024 |

The stride is selected based on frame width for memory alignment: 256 for width ≤256, 512 for width ≤512, otherwise 1024.

**Sources:** [LibMobiclip/Codec/Mobiclip/MobiclipDecoder.cs:19-31](), [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:29-32]()

## Transform Coefficients and Quantization

The codec uses two DCT variants depending on block size:

### 8×8 DCT Transform

The 8×8 DCT is computed using a separable two-pass algorithm implementing a scaled integer DCT approximation:

```mermaid
graph LR
    Input["Input Block<br/>8×8 pixels<br/>scaled by 64"]
    Pass1["Horizontal Pass<br/>8 iterations<br/>MobiEncoder.DCT64:970-988"]
    Temp["Temporary Buffer<br/>8×8 coefficients"]
    Pass2["Vertical Pass<br/>8 iterations<br/>MobiEncoder.DCT64:990-1007"]
    Output["DCT Coefficients<br/>8×8 frequency domain"]
    
    Input --> Pass1
    Pass1 --> Temp
    Temp --> Pass2
    Pass2 --> Output
```

Each pass applies the same butterfly operations:
- DC coefficient: `(w + v + u + t + s + r + q + p) / 8`
- AC coefficients: Weighted sums with fixed-point multipliers

**Sources:** [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:962-1010]()

### 4×4 DCT Transform

The 4×4 DCT uses a simpler integer approximation suitable for smaller blocks:

```mermaid
graph LR
    Input4["Input Block<br/>4×4 pixels<br/>scaled by 64"]
    Pass1_4["Horizontal Pass<br/>4 iterations<br/>MobiEncoder.DCT16:1154-1164"]
    Temp4["Temporary Buffer<br/>4×4 coefficients"]
    Pass2_4["Vertical Pass<br/>4 iterations<br/>MobiEncoder.DCT16:1166-1176"]
    Output4["DCT Coefficients<br/>4×4 frequency domain"]
    
    Input4 --> Pass1_4
    Pass1_4 --> Temp4
    Temp4 --> Pass2_4
    Pass2_4 --> Output4
```

**Sources:** [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:1146-1178]()

### Quantization Process

Quantization applies frequency-dependent scaling determined by the quantizer parameter (range 12-52):

```mermaid
graph TB
    QParam["Quantizer Parameter<br/>MobiEncoder.Quantizer<br/>range: 12-52"]
    Lookup1["Table Index Lookup<br/>byte_119004<br/>byte_11903A"]
    BaseTable["Base Quantization Matrix<br/>byte_118DD4 (8×8)<br/>byte_118F94 (4×4)"]
    Shift["Shift and Scale<br/>SetupQuantizationTables:930-959"]
    QTable8["QTable8x8[64]<br/>De-zigzagged"]
    QTable4["QTable4x4[16]<br/>De-zigzagged"]
    
    QParam --> Lookup1
    Lookup1 --> Shift
    BaseTable --> Shift
    Shift --> QTable8
    Shift --> QTable4
    
    DCTCoeff["DCT Coefficient<br/>DCT[i]"]
    Quantized["Quantized Value<br/>DCT[i] / QTable[i]"]
    
    DCTCoeff --> Quantized
    QTable8 -.->|"8×8 blocks"| Quantized
    QTable4 -.->|"4×4 blocks"| Quantized
```

The quantization tables are computed once per quantizer change and reused for all blocks in a frame.

**Sources:** [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:930-960](), [LibMobiclip/Codec/Mobiclip/MobiConst.cs]()

## Variable-Length Coding (VLC)

Quantized DCT coefficients are encoded using context-adaptive Huffman coding with run-length encoding for zero coefficients:

| Encoding Strategy | Condition | Bits Required |
|-------------------|-----------|---------------|
| Direct Huffman | `val ≤ 31` and index exists | Variable (Table A) |
| Skip + Huffman | `skip` reduction possible | 7 + 2 + Variable |
| Value offset + Huffman | `val - offset ≤ 31` | 7 + 1 + Variable |
| Escape code | All else | 7 + 1 + 1 + 1 + 6 + 12 = 28 |

The encoder selects the shortest encoding for each coefficient. The lookup tables `MobiConst.Vx2Table0_A` and `MobiConst.Vx2Table0_B` define the Huffman codes and their bit lengths.

**Sources:** [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:675-765]()

## Key Algorithm Cross-References

The following table maps high-level concepts to specific implementation functions:

| Algorithm | Encoder Entry Point | Decoder Entry Point |
|-----------|---------------------|---------------------|
| Frame encoding/decoding | `MobiEncoder.EncodeFrame:117` | `MobiclipDecoder.DecodeFrame:56` |
| I-frame processing | `MobiEncoder.EncodeIntra:417` | `MobiclipDecoder.DecodeVXS2:97` (Iframe=true) |
| P-frame processing | `MobiEncoder.EncodePrediction:163` | `MobiclipDecoder.DecodeVXS2:97` (Iframe=false) |
| Block configuration | `Analyzer.ConfigureBlockY:704` | N/A (decoder-side implicit) |
| Motion estimation | `Analyzer.InterPredict2x2:608` | N/A (uses encoded vectors) |
| Motion compensation | N/A (encoder reconstructs) | `MobiclipDecoder.CopyBlock:418` |
| DCT forward | `MobiEncoder.DCT64:962` / `DCT16:1146` | N/A |
| DCT inverse | `MobiEncoder.IDCT64:1012` / `IDCT16:1180` | Used in reconstruction |
| Quantization setup | `MobiEncoder.SetupQuantizationTables:930` | `MobiclipDecoder.SetupQuantizationTables` |
| Rate control | `MobiEncoder.EncodePrediction:216-247` | N/A |
| VLC encoding | `MobiEncoder.EncodeDCT:675` | N/A |
| VLC decoding | N/A | `MobiclipDecoder.ReadVarIntSigned` / `ReadVarIntUnsigned` |

**Sources:** [LibMobiclip/Codec/Mobiclip/MobiclipDecoder.cs:56-1660](), [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:117-1243](), [LibMobiclip/Codec/Mobiclip/Analyzer.cs:704-1066]()

## Subsection Navigation

- **[Video Decoding Pipeline](#7.1)** - Detailed walkthrough of bitstream parsing, entropy decoding, IDCT, motion compensation, and YUV→RGB conversion
- **[Video Encoding Pipeline](#7.2)** - Complete encoding flow including prediction mode selection, DCT, quantization, and bitstream generation
- **[Motion Compensation and Prediction](#7.3)** - Three-step search algorithm, hierarchical partitioning strategy, and motion vector encoding schemes
- **[Quantization and Rate Control](#7.4)** - Quantization table generation, adaptive quantizer adjustment, and the iterative rate control loop

Each subsection provides mathematical formulations, pseudocode, and detailed code citations for the algorithms described.

---

