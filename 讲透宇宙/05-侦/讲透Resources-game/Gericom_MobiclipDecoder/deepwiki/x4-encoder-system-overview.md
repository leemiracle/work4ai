<!-- source: DeepWiki mcp.deepwiki.com · repo Gericom/MobiclipDecoder · extra page Encoder System Overview · fetched 2026-11-16 -->

# Encoder System Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs](LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs)
- [LibMobiclip/LibMobiclip.csproj](LibMobiclip/LibMobiclip.csproj)

</details>



## Purpose and Scope

This page provides a high-level overview of the Mobiclip video encoding system, describing how the encoder components work together to compress video frames into the Mobiclip bitstream format. This overview covers the system architecture, component relationships, and encoding pipeline flow.

For detailed information about specific components, see:
- [MobiEncoder](#6.2.4) - Main encoder class and frame-level encoding
- [Analyzer and Rate-Distortion Optimization](#6.2.5) - Block optimization strategy
- [MacroBlock Processing](#6.2.6) - Block-level DCT and quantization
- [BitWriter and Bitstream Encoding](#6.2.7) - Bitstream output
- [MobiConst: Constants and Lookup Tables](#6.2.8) - Shared lookup tables

For encoding usage examples, see [MobiConverter CLI Application](#5).

---

## System Architecture

The encoder subsystem consists of four primary components that work together to transform bitmap frames into compressed Mobiclip bitstreams. The following diagram maps these components to their code entities:

```mermaid
graph TB
    subgraph "Entry Point"
        EncodeFrame["MobiEncoder.EncodeFrame()<br/>(MobiEncoder.cs:117)"]
    end
    
    subgraph "Block Analysis Layer"
        AnalyzerY["Analyzer.ConfigureBlockY()<br/>(Analyzer.cs)"]
        AnalyzerUV["Analyzer.ConfigureBlockUV()<br/>(Analyzer.cs)"]
        
        AnalyzerY --> RDO["Rate-Distortion<br/>Optimization"]
        AnalyzerUV --> RDO
    end
    
    subgraph "Block Processing Layer"
        MacroBlockInit["new MacroBlock(BitmapData, x, y)<br/>(MacroBlock.cs)"]
        SetupDCTs["MacroBlock.SetupDCTs()<br/>(MacroBlock.cs)"]
        
        MacroBlockInit --> RGB2YUV["RGB to YUV<br/>Conversion"]
        SetupDCTs --> DCT["DCT Transform"]
        SetupDCTs --> Quant["Quantization"]
    end
    
    subgraph "Bitstream Layer"
        BitWriter["BitWriter<br/>(BitWriter.cs)"]
        WriteBits["WriteBits()"]
        WriteVarInt["WriteVarIntUnsigned()<br/>WriteVarIntSigned()"]
        
        BitWriter --> WriteBits
        BitWriter --> WriteVarInt
    end
    
    subgraph "Shared Resources"
        MobiConst["MobiConst<br/>(MobiConst.cs)"]
        QTables["Quantization Tables"]
        VLCTables["VLC Huffman Tables"]
        ZigZag["ZigZag Scan Patterns"]
        
        MobiConst --- QTables
        MobiConst --- VLCTables
        MobiConst --- ZigZag
    end
    
    EncodeFrame --> MacroBlockInit
    EncodeFrame --> AnalyzerY
    EncodeFrame --> AnalyzerUV
    EncodeFrame --> SetupDCTs
    EncodeFrame --> BitWriter
    
    RDO -.->|"Uses"| MobiConst
    Quant -.->|"Uses"| QTables
    BitWriter -.->|"Uses"| VLCTables
    DCT -.->|"Uses"| ZigZag
```

**Diagram: Encoder Component Architecture**

The architecture follows a layered design where:
- **Entry Point**: `MobiEncoder` orchestrates the encoding process
- **Block Analysis Layer**: `Analyzer` evaluates encoding options using rate-distortion optimization
- **Block Processing Layer**: `MacroBlock` handles pixel-level transformations
- **Bitstream Layer**: `BitWriter` serializes encoded data
- **Shared Resources**: `MobiConst` provides lookup tables used across all layers

Sources: [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs](), [LibMobiclip/LibMobiclip.csproj:48-53]()

---

## Encoding Pipeline Flow

The encoding process transforms each input frame through multiple stages, with an adaptive quantization loop to achieve target bitrates:

```mermaid
flowchart TD
    Input["Input: Bitmap Frame<br/>(System.Drawing.Bitmap)"]
    
    Input --> FrameDecision{"Frame Type<br/>Decision"}
    
    FrameDecision -->|"First frame or<br/>NrPFrames >= 90"| IFrame["I-Frame Path<br/>EncodeIntra()"]
    FrameDecision -->|"Otherwise"| PFrame["P-Frame Path<br/>EncodePrediction()"]
    
    subgraph "Macroblock Loop (16x16 blocks)"
        CreateMB["Create MacroBlock[y/16][x/16]<br/>(MobiEncoder.cs:174, 428)"]
        
        CreateMB --> ConfigY["Analyzer.ConfigureBlockY()<br/>(MobiEncoder.cs:175, 429)"]
        
        ConfigY --> ConfigUV["Analyzer.ConfigureBlockUV()<br/>(MobiEncoder.cs:176, 430)"]
    end
    
    IFrame --> CreateMB
    PFrame --> CreateMB
    
    ConfigUV --> SetupDCT["SetupDCTs Loop<br/>(MobiEncoder.cs:213, 465)"]
    
    SetupDCT --> CountBits["Count Bits:<br/>NrBits += SetupDCTs()"]
    
    CountBits --> RateCheck{"NrBits vs<br/>BitsPerFrame?"}
    
    RateCheck -->|"NrBits > BitsPerFrame"| IncQ["Quantizer++<br/>(MobiEncoder.cs:241)"]
    RateCheck -->|"NrBits < BitsPerFrame<br/>& Quantizer > 12"| DecQ["Quantizer--<br/>(MobiEncoder.cs:233)"]
    RateCheck -->|"Within range or<br/>max iterations"| Encode["Encode to<br/>BitWriter"]
    
    IncQ --> SetupQuant["SetupQuantizationTables()<br/>(MobiEncoder.cs:236, 244)"]
    DecQ --> SetupQuant
    SetupQuant --> Retry["goto retry<br/>(MobiEncoder.cs:237, 245)"]
    Retry --> SetupDCT
    
    Encode --> WriteHeader["Write Frame Header<br/>(MobiEncoder.cs:260-263, 501-506)"]
    WriteHeader --> EncodeMBs["Encode Macroblocks<br/>(MobiEncoder.cs:266-400, 509-525)"]
    EncodeMBs --> Flush["BitWriter.Flush()<br/>(MobiEncoder.cs:402, 527)"]
    
    Flush --> UpdateRefs["Update PastFrames[0-4]<br/>(MobiEncoder.cs:139-145)"]
    
    UpdateRefs --> Output["Output: byte[] bitstream"]
```

**Diagram: Encoding Pipeline with Rate Control**

The pipeline consists of:

1. **Frame Type Decision** [MobiEncoder.cs:122-125](): Determines whether to encode as I-frame (intra) or P-frame (prediction) based on frame counter
2. **Macroblock Analysis** [MobiEncoder.cs:170-179, 424-431](): Creates 16×16 macroblocks and configures optimal prediction modes
3. **DCT Setup Loop** [MobiEncoder.cs:181-248, 434-500](): Applies DCT/quantization and counts output bits
4. **Rate Control** [MobiEncoder.cs:216-248, 468-500](): Iteratively adjusts quantizer until bitrate target is met
5. **Bitstream Encoding** [MobiEncoder.cs:259-404, 501-529](): Serializes macroblock data using variable-length coding
6. **Reference Update** [MobiEncoder.cs:139-145](): Stores decoded frame for future P-frame predictions

Sources: [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:117-530]()

---

## Component Roles

### MobiEncoder

The main encoder class that orchestrates the entire encoding process. Key responsibilities:

| Method | Purpose | Line Reference |
|--------|---------|----------------|
| `EncodeFrame(Bitmap)` | Main entry point for encoding a single frame | [MobiEncoder.cs:117]() |
| `EncodeIntra(Bitmap)` | Encodes I-frame using intra prediction only | [MobiEncoder.cs:417]() |
| `EncodePrediction(Bitmap)` | Encodes P-frame with inter prediction | [MobiEncoder.cs:163]() |
| `SetupQuantizationTables()` | Initializes quantization tables based on quantizer parameter | [MobiEncoder.cs:930]() |
| `EncodeDCT(int[], int, BitWriter)` | Serializes DCT coefficients using VLC | [MobiEncoder.cs:675]() |

**State Management:**
- Maintains `PastFramesY[5]` and `PastFramesUV[5]` for motion compensation [MobiEncoder.cs:39-40]()
- Tracks `Quantizer` value with adaptive rate control [MobiEncoder.cs:48]()
- Stores `MacroBlock[][]` array for entire frame [MobiEncoder.cs:34-38]()
- Enforces I-frame every 90 frames via `NrPFrames` counter [MobiEncoder.cs:69, 123]()

Sources: [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:10-147]()

### Analyzer

Performs rate-distortion optimization to select the best encoding mode for each macroblock. Evaluates multiple prediction strategies and chooses the one with the lowest rate-distortion cost.

**Key Functions:**
- `ConfigureBlockY()`: Evaluates intra and inter prediction modes for luma channel
- `ConfigureBlockUV()`: Configures chroma channel prediction modes

The Analyzer computes a cost metric combining distortion (pixel error) and rate (bits required), weighted by a lambda parameter. See [Analyzer and Rate-Distortion Optimization](#6.2.5) for details.

Sources: [LibMobiclip/LibMobiclip.csproj:48]()

### MacroBlock

Represents a 16×16 pixel block and handles RGB-to-YUV conversion, prediction, DCT, quantization, and reconstruction.

**Key Responsibilities:**
- Convert RGB pixels to YUV 4:2:0 format
- Store prediction configuration determined by Analyzer
- Apply DCT transform (8×8 or 4×4 blocks)
- Perform quantization using tables from MobiEncoder
- Reconstruct decoded pixels for reference frames

Each `MacroBlock` instance stores:
- Original YUV pixel data
- Prediction mode and parameters
- DCT coefficients (8×8 and/or 4×4)
- Flags indicating which DCT blocks are non-zero

Sources: [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:34-38, 174](), [LibMobiclip/LibMobiclip.csproj:50]()

### BitWriter

Handles bit-level stream writing with support for variable-length coding. Key features:

- `WriteBits(uint value, int nrBits)`: Writes fixed-width bit fields
- `WriteVarIntUnsigned(uint)`: Writes unsigned integers using Elias gamma coding
- `WriteVarIntSigned(int)`: Writes signed integers with sign bit
- `Flush()`: Byte-aligns output stream
- `ToArray()`: Returns accumulated byte array

The `BitWriter` maintains an internal buffer and bit position, allowing arbitrary bit lengths to be written without byte alignment constraints.

Sources: [LibMobiclip/LibMobiclip.csproj:49]()

### MobiConst

Provides static lookup tables shared across encoder and decoder:

| Table Category | Usage |
|----------------|-------|
| **VLC Tables** | `Vx2Table0_A`, `Vx2Table0_B` - Huffman codes for DCT coefficients |
| **ZigZag Patterns** | `DeZigZagTable4x4`, `DeZigZagTable8x8` - Scan order for frequency coefficients |
| **Quantization Tables** | Base quantization matrices referenced in `SetupQuantizationTables()` |
| **Clipping Tables** | `Vx2MinMaxTable` - Clamps pixel values to [0, 255] range |

Sources: [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:677-678, 944, 958](), [LibMobiclip/LibMobiclip.csproj:53]()

---

## Key Encoding Concepts

### Frame Types

The encoder produces two frame types:

```mermaid
graph LR
    IFrame["I-Frame (Intra)<br/>Independent frame<br/>Uses intra prediction only"]
    PFrame["P-Frame (Prediction)<br/>Predicted frame<br/>Uses inter prediction with<br/>motion compensation"]
    
    IFrame -.->|"Serves as reference"| PFrame
```

**Diagram: Frame Type Relationships**

- **I-Frame**: Encoded independently using 8 intra prediction modes. Occurs at start and every 90 frames [MobiEncoder.cs:122-124]()
- **P-Frame**: Uses motion compensation from up to 5 past reference frames [MobiEncoder.cs:39-40]()

Sources: [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:12-17, 122-138]()

### Adaptive Quantization and Rate Control

The encoder implements an iterative rate control loop:

1. Encode frame with current quantizer value
2. Count total bits required (`NrBits`)
3. Compare `NrBits` to target `BitsPerFrame`
4. Adjust quantizer: increment if over budget, decrement if under [MobiEncoder.cs:228-246]()
5. Re-encode with new quantization tables
6. Repeat until bitrate target is approached

**Quantizer Range**: 12 to 40 (higher values = more compression, lower quality) [MobiEncoder.cs:22-23, 234-235]()

**Convergence Strategy**: 
- Tracks `LastQuantizer` to detect oscillation [MobiEncoder.cs:49, 227]()
- Limits adjustment to ±4 range to prevent excessive iterations [MobiEncoder.cs:228]()
- Falls back to previous quantizer if overshoot occurs [MobiEncoder.cs:216-222]()

Sources: [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:19-50, 216-248, 468-500]()

### Hierarchical DCT Structure

Each 16×16 macroblock can use multiple DCT transform sizes:

```mermaid
graph TD
    MB["MacroBlock (16x16)"]
    
    MB --> Y0["Y Block 0 (8x8)"]
    MB --> Y1["Y Block 1 (8x8)"]
    MB --> Y2["Y Block 2 (8x8)"]
    MB --> Y3["Y Block 3 (8x8)"]
    MB --> U["U Block (8x8)"]
    MB --> V["V Block (8x8)"]
    
    Y0 --> Y0Decision{"Use 4x4?"}
    Y0Decision -->|Yes| Y0_4x4["4x 4x4 DCTs"]
    Y0Decision -->|No| Y0_8x8["1x 8x8 DCT"]
    
    U --> UDecision{"Use 4x4?"}
    UDecision -->|Yes| U_4x4["4x 4x4 DCTs"]
    UDecision -->|No| U_8x8["1x 8x8 DCT"]
```

**Diagram: Hierarchical DCT Transform Structure**

The encoder can adaptively choose between 8×8 and 4×4 DCT for each 8×8 region:
- **8×8 DCT**: Better for smooth regions, lower overhead
- **4×4 DCT**: Better for detailed regions, more flexible

Decision stored in `YUse4x4[]` and `UVUse4x4[]` flags [MobiEncoder.cs:193-212]().

Sources: [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:193-212, 335-383, 548-596]()

### Variable-Length Coding

DCT coefficients are encoded using a sophisticated VLC scheme:

1. **Run-Length Encoding**: Groups of zero coefficients are skipped [MobiEncoder.cs:684-691]()
2. **Table Lookup**: Common (value, skip, last) tuples use short Huffman codes [MobiEncoder.cs:697-710]()
3. **Escape Codes**: Rare values use longer escape sequences [MobiEncoder.cs:754-761]()
4. **Signed Values**: Least significant bit encodes sign [MobiEncoder.cs:706, 726, 747]()

The encoder references `MobiConst.VxTable0_A_Ref[val, skip, isLast]` to find optimal Huffman code indices.

Sources: [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:675-765]()

---

## Data Dependencies

The following diagram shows data flow between encoding components:

```mermaid
graph TB
    BitmapInput["Input:<br/>Bitmap Frame"]
    
    BitmapInput --> MacroBlockCtor["MacroBlock Constructor"]
    
    MacroBlockCtor --> YUVData["YUV Pixel Data<br/>(4:2:0 format)"]
    
    YUVData --> AnalyzerInput["Analyzer Input"]
    
    AnalyzerInput --> PredictionConfig["Prediction Configuration<br/>(mode, partitioning, MV)"]
    
    PredictionConfig --> MacroBlockState["MacroBlock State<br/>(stored in instance)"]
    
    MacroBlockState --> SetupDCTsInput["SetupDCTs Input"]
    
    SetupDCTsInput --> DCTCoeffs["DCT Coefficients<br/>(quantized, zigzag ordered)"]
    
    DCTCoeffs --> EncodeDCT["EncodeDCT"]
    
    EncodeDCT --> Bitstream["Output Bitstream<br/>(BitWriter)"]
    
    DCTCoeffs --> Reconstruction["Inverse DCT +<br/>Reconstruction"]
    
    Reconstruction --> DecodedFrame["Decoded Frame Buffer<br/>(YDec, UVDec)"]
    
    DecodedFrame --> PastFramesStorage["PastFrames[0-4]<br/>Reference Storage"]
    
    PastFramesStorage -.->|"Used by next P-frame"| AnalyzerInput
```

**Diagram: Data Flow Through Encoder Pipeline**

Key data structures:
- **YUV Buffers**: `YDec[Stride * Height]`, `UVDec[Stride * Height/2]` [MobiEncoder.cs:57-59, 119-120]()
- **Past References**: `PastFramesY[5][]`, `PastFramesUV[5][]` [MobiEncoder.cs:39-40]()
- **Macroblock Array**: `MacroBlocks[Height/16][Width/16]` [MobiEncoder.cs:34-38]()
- **Quantization Tables**: `QTable4x4[16]`, `QTable8x8[64]` [MobiEncoder.cs:54-55]()

Sources: [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:34-68, 117-147]()

---

## Summary

The Mobiclip encoder is a sophisticated multi-stage video compression system that:

1. **Orchestrates encoding** through the `MobiEncoder` class
2. **Optimizes compression** using rate-distortion analysis in `Analyzer`
3. **Processes blocks** with `MacroBlock` handling DCT and quantization
4. **Serializes output** via `BitWriter` with variable-length coding
5. **Shares resources** through `MobiConst` lookup tables

The system achieves target bitrates through adaptive quantization, supports both I-frames and P-frames with motion compensation, and uses hierarchical DCT transforms for flexible quality/bitrate tradeoffs.

For detailed component documentation, proceed to the following pages:
- [MobiEncoder](#6.2.4)
- [Analyzer and Rate-Distortion Optimization](#6.2.5)
- [MacroBlock Processing](#6.2.6)
- [BitWriter and Bitstream Encoding](#6.2.7)

Sources: [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs](), [LibMobiclip/LibMobiclip.csproj:48-53]()

---

