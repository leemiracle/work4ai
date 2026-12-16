<!-- source: DeepWiki mcp.deepwiki.com · repo Gericom/MobiclipDecoder · extra page MobiEncoder · fetched 2026-11-16 -->

# MobiEncoder

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs](LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs)

</details>



The `MobiEncoder` class is the primary entry point for encoding bitmap frames into Mobiclip video bitstreams. It orchestrates the entire encoding process, managing frame type selection (I-frame vs P-frame), adaptive quantization, rate control, and bitstream generation. This encoder implements a rate-distortion optimized encoding strategy that balances visual quality against target bitrate constraints.

For information about rate-distortion optimization and block configuration, see [Analyzer and Rate-Distortion Optimization](#6.2.5). For details on macroblock-level processing, see [MacroBlock Processing](#6.2.6). For bitstream writing, see [BitWriter and Bitstream Encoding](#6.2.7).

## Class Overview and State Management

The `MobiEncoder` class maintains significant state across multiple frames to enable inter-frame prediction and adaptive rate control.

```mermaid
classDiagram
    class MobiEncoder {
        +int Width
        +int Height
        +int BitsPerFrame
        +int Quantizer
        +FrameType LastFrameType
        +float[] QTable4x4
        +float[] QTable8x8
        +byte[] YDec
        +byte[] UVDec
        +MacroBlock[][] MacroBlocks
        +byte[][] PastFramesY
        +byte[][] PastFramesUV
        +EncodeFrame(Bitmap) byte[]
        -EncodeIntra(Bitmap) byte[]
        -EncodePrediction(Bitmap) byte[]
        -SetupQuantizationTables()
        -EncodeDCT(int[], int, BitWriter)
    }
    
    class FrameType {
        <<enumeration>>
        None
        Intra
        Prediction
    }
    
    MobiEncoder --> FrameType
    MobiEncoder --> MacroBlock
    MobiEncoder --> BitWriter
```

**Sources:** [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:10-67]()

### Key State Variables

| Property | Type | Purpose |
|----------|------|---------|
| `Width`, `Height` | `int` | Video dimensions, must be multiples of 16 |
| `BitsPerFrame` | `int` | Target bitrate per frame for rate control |
| `Quantizer` | `int` | Current quantization parameter (12-52 range, lower = higher quality) |
| `LastQuantizer` | `int` | Previous frame's quantizer for delta encoding |
| `LastFrameType` | `FrameType` | Previous frame type (None/Intra/Prediction) |
| `QTable4x4`, `QTable8x8` | `float[]` | Quantization tables for 4x4 and 8x8 DCT blocks |
| `YDec`, `UVDec` | `byte[]` | Decoded Y and UV planes for current frame |
| `PastFramesY`, `PastFramesUV` | `byte[][]` | Five reference frame buffers for motion estimation |
| `MacroBlocks` | `MacroBlock[][]` | 2D array of 16x16 macroblocks covering the frame |
| `Stride` | `int` | Memory stride (256, 512, or 1024 based on width) |

**Sources:** [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:19-67]()

## Frame Type Decision

The encoder automatically selects between I-frames (intra-coded) and P-frames (inter-coded with motion prediction) based on frame position and encoding efficiency.

```mermaid
stateDiagram-v2
    [*] --> None: "Constructor"
    None --> Intra: "First frame: EncodeFrame()"
    Intra --> Prediction: "NrPFrames < 90"
    Prediction --> Prediction: "NrPFrames < 90"
    Prediction --> Intra: "NrPFrames >= 90 OR\nnrpredict < (Width/16)*(Height/16)/3"
```

### I-Frame Triggering Conditions

The encoder forces an I-frame when:

1. **First frame**: `LastFrameType == FrameType.None` [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:122-123]()
2. **GOP limit**: `NrPFrames >= 90` (maximum 90 P-frames between I-frames) [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:123]()
3. **Insufficient inter-prediction benefit**: If fewer than 1/3 of macroblocks use inter-prediction, the frame is re-encoded as I-frame [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:249-257]()

When an I-frame is encoded, the encoder resets:
- `NrPFrames` counter to 0
- All five reference frame buffers (`PastFramesY`, `PastFramesUV`) to null

**Sources:** [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:117-147]()

## Main Encoding Pipeline

The `EncodeFrame` method is the public entry point that coordinates the entire encoding process.

```mermaid
flowchart TD
    Start["EncodeFrame(Bitmap Frame)"]
    Start --> DecideType{"Frame Type Decision"}
    
    DecideType -->|"LastFrameType == None OR\nNrPFrames >= 90"| Intra["EncodeIntra(Frame)"]
    DecideType -->|"Otherwise"| Pred["EncodePrediction(Frame)"]
    
    Intra --> CreateMB_I["Create MacroBlocks from bitmap\nLock bitmap, instantiate MacroBlock[][]"]
    CreateMB_I --> ConfigY_I["Analyzer.ConfigureBlockY()\nfor all blocks (intra=false)"]
    ConfigY_I --> ConfigUV_I["Analyzer.ConfigureBlockUV()\nfor all blocks"]
    ConfigUV_I --> RateLoop_I["Rate Control Loop\n(see Rate Control section)"]
    RateLoop_I --> WriteIntra["Write I-frame bitstream:\n- Frame header (1,1,0,Quantizer)\n- Intra predictors\n- DCT coefficients"]
    
    Pred --> CreateMB_P["Create MacroBlocks from bitmap"]
    CreateMB_P --> ConfigY_P["Analyzer.ConfigureBlockY()\nfor all blocks (intra=true)"]
    ConfigY_P --> CheckInter{"nrpredict >= \n(W/16)*(H/16)/3?"}
    CheckInter -->|No| ReEncodeIntra["Re-encode as I-frame\nreturn EncodeIntra(Frame)"]
    CheckInter -->|Yes| RateLoop_P["Rate Control Loop"]
    RateLoop_P --> WritePred["Write P-frame bitstream:\n- Frame header (0, deltaQ)\n- Motion vectors\n- DCT coefficients"]
    
    WriteIntra --> UpdateRefs["Update reference frames:\nshift PastFramesY/UV\nPastFrames[0] = current"]
    WritePred --> UpdateRefs
    ReEncodeIntra --> UpdateRefs
    
    UpdateRefs --> Return["return byte[] bitstream"]
```

**Sources:** [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:117-147](), [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:163-405](), [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:417-530]()

### Reference Frame Management

The encoder maintains a sliding window of five decoded reference frames for motion estimation. After encoding each frame, the reference buffers are rotated:

```mermaid
flowchart LR
    subgraph "After Encoding Current Frame"
        New["Current frame\n(YDec, UVDec)"]
        P0["PastFrames[0]"]
        P1["PastFrames[1]"]
        P2["PastFrames[2]"]
        P3["PastFrames[3]"]
        P4["PastFrames[4]"]
        
        New --> P0
        P0 --> P1
        P1 --> P2
        P2 --> P3
        P3 --> P4
        P4 -->|"discarded"| Discard[" "]
    end
```

**Sources:** [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:139-146]()

## Rate Control System

The encoder implements an iterative rate control loop that adjusts the quantization parameter to meet target bitrate constraints. This is one of the most sophisticated aspects of the encoder.

```mermaid
flowchart TD
    Start["Rate Control Entry"]
    Start --> Initial["Initial encoding with\ncurrent Quantizer"]
    Initial --> SetupDCTs["Call MacroBlock.SetupDCTs()\nfor all macroblocks\nCalculate NrBits"]
    
    SetupDCTs --> FirstCheck{"LastBits > 0 AND\nLastBits < BitsPerFrame AND\nNrBits > BitsPerFrame?"}
    FirstCheck -->|Yes| Revert["Revert to LastTmpQuantizer\nLastBits = -2\ngoto retry"]
    FirstCheck -->|No| SecondCheck{"LastBits != -2?"}
    
    SecondCheck -->|Yes| SaveState["LastBits = NrBits\nLastTmpQuantizer = Quantizer"]
    SaveState --> DiffCheck{"diff = LastQuantizer - Quantizer\nNrBits > BitsPerFrame OR\n(diff > -4 AND diff < 4)?"}
    
    DiffCheck -->|Yes| TestCalc["test = NrBits - BitsPerFrame"]
    TestCalc --> TooFew{"test < 0 AND\nQuantizer > 12?"}
    TooFew -->|Yes| DecQ["Quantizer--\nClamp to [12, 40]\nSetupQuantizationTables()\ngoto retry"]
    
    TooFew -->|No| TooMany{"test > 0 AND\nQuantizer < 40?"}
    TooMany -->|Yes| IncQ["Quantizer++\nClamp to [12, 40]\nSetupQuantizationTables()\ngoto retry"]
    
    TooMany -->|No| Done["Rate control converged"]
    DiffCheck -->|No| Done
    SecondCheck -->|No| Done
    
    Revert --> SetupDCTs
    DecQ --> SetupDCTs
    IncQ --> SetupDCTs
    
    Done --> Output["Proceed to bitstream writing"]
```

**Sources:** [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:216-248](), [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:468-500]()

### Rate Control Algorithm Details

The rate control loop uses these key variables:

| Variable | Purpose |
|----------|---------|
| `NrBits` | Total bits required for current encoding attempt |
| `BitsPerFrame` | Target bits per frame (from constructor) |
| `LastBits` | Bits from previous iteration (-1 = first iteration, -2 = reverted) |
| `LastTmpQuantizer` | Quantizer value from previous iteration |
| `Quantizer` | Current quantizer value (adjustable range: 12-40) |

**Algorithm behavior:**

1. **Reversion condition**: If the previous iteration was under budget (`LastBits < BitsPerFrame`) but this iteration exceeds budget (`NrBits > BitsPerFrame`), revert to the previous quantizer
2. **Convergence condition**: The loop continues adjusting quantizer until:
   - Bits are within acceptable range, OR
   - Quantizer hits boundary (12 or 40), OR
   - Quantizer delta from last frame is stable (within ±4)
3. **I-frame special case**: I-frames use `BitsPerFrame * 1.5` as the upper threshold [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:480]()

**Sources:** [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:181-248](), [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:434-500]()

## Quantization Table Setup

The encoder uses separate quantization tables for 4x4 and 8x8 DCT blocks, derived from base tables stored in `MobiConst`.

```mermaid
flowchart LR
    subgraph Input
        Q["Quantizer\n(12-52)"]
    end
    
    subgraph "Lookup Tables (byte_119004, byte_11903A)"
        Q --> r6["r6 = byte_119004[Q] + 8\n(shift amount)"]
        Q --> r5["r5 = byte_11903A[Q]\n(table index)"]
    end
    
    subgraph "Base Tables"
        r5 --> Base4["byte_118F94\n(4x4 base values)"]
        r5 --> Base8["byte_118DD4\n(8x8 base values)"]
    end
    
    subgraph "4x4 Quantization Table"
        Base4 --> Shift4["val << r6 >> 8"]
        Shift4 --> DeZig4["DeZigZag using\nMobiConst.DeZigZagTable4x4"]
        DeZig4 --> QTable4["QTable4x4[16]"]
    end
    
    subgraph "8x8 Quantization Table"
        Base8 --> Shift8["val << (r6-2) >> 8"]
        Shift8 --> DeZig8["DeZigZag using\nMobiConst.DeZigZagTable8x8"]
        DeZig8 --> QTable8["QTable8x8[64]"]
    end
```

**Sources:** [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:930-960](), [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:862-914]()

### Quantization Table Construction

The `SetupQuantizationTables` method is called:
- During construction [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:42]()
- Before each encoding pass [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:166](), [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:420]()
- After each quantizer adjustment in rate control [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:220](), [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:236](), [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:244]()

The tables are stored in zigzag-scan order for efficient DCT coefficient encoding.

**Sources:** [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:930-960]()

## DCT Coefficient Encoding

The encoder provides methods to perform DCT transform and encode coefficients using variable-length coding (VLC).

### DCT Transform Methods

```mermaid
graph LR
    subgraph "DCT Transform"
        Pixels["int[] InPixels\n(spatial domain)"]
        DCT64["DCT64(int[64])\n8x8 transform"]
        DCT16["DCT16(int[16])\n4x4 transform"]
        Pixels --> DCT64
        Pixels --> DCT16
        DCT64 --> Coef64["int[64]\nDCT coefficients"]
        DCT16 --> Coef16["int[16]\nDCT coefficients"]
    end
    
    subgraph "Inverse DCT"
        Coef64 --> IDCT64["IDCT64(int[], byte[])\nReconstruction"]
        Coef16 --> IDCT16["IDCT16(int[], byte[])\nReconstruction"]
        IDCT64 --> Recon64["byte[64]\nReconstruced pixels"]
        IDCT16 --> Recon16["byte[16]\nReconstructed pixels"]
    end
```

**Sources:** [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:962-1010](), [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:1012-1144](), [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:1146-1178](), [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:1180-1242]()

### VLC Encoding of DCT Coefficients

The `EncodeDCT` method writes DCT coefficients to the bitstream using Huffman variable-length codes defined in `MobiConst`.

```mermaid
flowchart TD
    Start["EncodeDCT(int[] DCT, int Table, BitWriter b)"]
    Start --> FindLast["Find lastnonzero index\n(last non-zero coefficient)"]
    FindLast --> LoopStart["for i = 0 to DCT.Length"]
    
    LoopStart --> CheckZero{"DCT[i] == 0 AND\ni < lastnonzero?"}
    CheckZero -->|Yes| Skip["skip++\ncontinue"]
    CheckZero -->|No| GetVal["val = abs(DCT[i])"]
    
    GetVal --> Path1{"val <= 31 AND\nVxTable0_A_Ref[val, skip, isLast]\nhas valid index?"}
    Path1 -->|Yes| Direct["Write Huffman code directly:\nnrbits = r11A[idx] & 0xF\nWrite adjusted idx + sign bit"]
    
    Path1 -->|No| Path2{"Can use\n'adjust skip' path?"}
    Path2 -->|Yes| AdjustSkip["Write escape code (3,7)\nWrite (1,1), (0,1)\nWrite Huffman code"]
    
    Path2 -->|No| Path3{"Can use\n'adjust value' path?"}
    Path3 -->|Yes| AdjustVal["Write escape code (3,7)\nWrite (0,1)\nWrite Huffman code"]
    
    Path3 -->|No| Fallback["Write full escape:\n(3,7), (1,1), (1,1)\nisLast bit, skip (6 bits)\nDCT value (12 bits)"]
    
    Direct --> CheckEnd{"i == lastnonzero?"}
    AdjustSkip --> CheckEnd
    AdjustVal --> CheckEnd
    Fallback --> CheckEnd
    
    CheckEnd -->|Yes| Done["return"]
    CheckEnd -->|No| LoopStart
    Skip --> LoopStart
```

**Sources:** [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:675-765]()

### Encoding Path Priority

The encoder tries three encoding strategies in order of efficiency:

1. **Direct Huffman encoding**: If the `(value, skip, isLast)` triple matches a Huffman code entry [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:694-710]()
2. **Adjusted skip encoding**: Adjust skip count and encode with prefix `0b0011101` [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:711-731]()
3. **Adjusted value encoding**: Adjust value and encode with prefix `0b001110` [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:733-752]()
4. **Full escape encoding**: Explicitly encode skip (6 bits) and value (12 bits) with prefix `0b001111` [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:753-762]()

The `CalculateNrBitsDCT` static method provides bit-count estimation without actually writing to a bitstream, used by the `Analyzer` for rate-distortion optimization [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:767-860]().

**Sources:** [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:675-860]()

## Integration with Other Components

The `MobiEncoder` coordinates several subsystems to produce the final bitstream.

```mermaid
graph TB
    subgraph "MobiEncoder"
        EncFrame["EncodeFrame(Bitmap)"]
        EncIntra["EncodeIntra()"]
        EncPred["EncodePrediction()"]
        SetupQ["SetupQuantizationTables()"]
        EncDCT["EncodeDCT(DCT, Table, BitWriter)"]
    end
    
    subgraph "Analyzer (RDO)"
        ConfigY["Analyzer.ConfigureBlockY()\nSelect best intra/inter mode"]
        ConfigUV["Analyzer.ConfigureBlockUV()\nSelect best chroma mode"]
    end
    
    subgraph "MacroBlock"
        MBCtor["MacroBlock(BitmapData, x, y)\nRGB to YUV conversion"]
        SetupDCT["MacroBlock.SetupDCTs()\nDCT + quantization"]
        InterConfig["MacroBlock.InterPredictionConfig\nMotion vectors"]
    end
    
    subgraph "BitWriter"
        WriteBits["WriteBits(value, nrbits)"]
        WriteVar["WriteVarIntSigned/Unsigned()"]
        ToArray["ToArray() -> byte[]"]
    end
    
    subgraph "MobiConst"
        Tables["VLC tables, zigzag tables,\nquantization lookup tables"]
    end
    
    EncFrame --> EncIntra
    EncFrame --> EncPred
    
    EncIntra --> MBCtor
    EncPred --> MBCtor
    
    EncIntra --> ConfigY
    EncIntra --> ConfigUV
    EncPred --> ConfigY
    EncPred --> ConfigUV
    
    ConfigY --> SetupDCT
    ConfigUV --> SetupDCT
    
    EncIntra --> SetupQ
    EncPred --> SetupQ
    SetupQ --> Tables
    
    EncIntra --> WriteBits
    EncPred --> WriteBits
    EncIntra --> WriteVar
    EncPred --> WriteVar
    
    EncDCT --> WriteBits
    EncDCT --> Tables
    
    EncIntra --> InterConfig
    EncPred --> InterConfig
    InterConfig --> WriteBits
    
    WriteBits --> ToArray
    WriteVar --> ToArray
```

**Sources:** [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:117-530]()

### Component Responsibilities

| Component | Responsibility in Encoding Process |
|-----------|-----------------------------------|
| `MobiEncoder` | Frame-level control, rate control, reference frame management |
| `Analyzer` | Rate-distortion optimization, mode selection [see page 6.2.5](#6.2.5) |
| `MacroBlock` | RGB→YUV conversion, prediction, DCT transform [see page 6.2.6](#6.2.6) |
| `BitWriter` | Bit-level stream writing, variable-length integer encoding [see page 6.2.7](#6.2.7) |
| `MobiConst` | Static lookup tables for VLC, quantization, zigzag [see page 6.2.8](#6.2.8) |

**Sources:** [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:1-1244]()

## Bitstream Structure

The encoder produces different bitstream structures for I-frames and P-frames.

### I-Frame Bitstream Format

```
┌─────────────────────────────────────────────────────────────┐
│ Frame Header (9 bits)                                       │
│   - Frame type: 1 bit (1 = I-frame)                        │
│   - YUV format: 1 bit (1 = YUV)                            │
│   - Table select: 1 bit (0 = table 0)                      │
│   - Quantizer: 6 bits                                      │
├─────────────────────────────────────────────────────────────┤
│ For each MacroBlock (scan order):                          │
│   - Block mode: 1 bit (0=full 16x16, 1=sub-block mode)   │
│   - DCT presence mask (variable-length)                    │
│   - Y prediction mode: 3 bits (if full block mode)         │
│   - Y plane DCT coefficients (8x8 or 4x4)                 │
│   - UV prediction mode: 3 bits                             │
│   - U/V plane DCT coefficients                             │
└─────────────────────────────────────────────────────────────┘
│ End marker: 16 zero bits                                   │
└─────────────────────────────────────────────────────────────┘
```

**Sources:** [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:501-530]()

### P-Frame Bitstream Format

```
┌─────────────────────────────────────────────────────────────┐
│ Frame Header                                                │
│   - Frame type: 1 bit (0 = P-frame)                        │
│   - Delta quantizer: variable-length signed integer        │
├─────────────────────────────────────────────────────────────┤
│ For each MacroBlock (scan order):                          │
│   IF inter-predicted:                                       │
│     - Motion vector encoding (relative to median)          │
│     - DCT presence mask                                     │
│     - DCT coefficients for residual                        │
│   IF intra-coded (within P-frame):                         │
│     - Intra escape code: 5 bits (0x0E or 0x18 >> 1)       │
│     - Block mode and prediction                            │
│     - DCT coefficients                                      │
└─────────────────────────────────────────────────────────────┘
│ End marker: 16 zero bits                                   │
└─────────────────────────────────────────────────────────────┘
```

**Sources:** [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:259-405]()

### Motion Vector Encoding

P-frames use **median prediction** for motion vectors to reduce bitstream size. For each macroblock, the motion vector is encoded relative to the median of three neighboring motion vectors (left, top, top-right) [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:267-323]().

The encoder maintains a prediction stack that tracks motion vectors across the scan line:

```mermaid
graph LR
    subgraph "PredictionStack for Median Calculation"
        S0["Stack[offset]\nLeft MB"]
        S1["Stack[offset+1]\nTop-Left MB"]
        S2["Stack[offset+2]\nTop MB"]
        S3["Stack[offset+3]\nTop-Right MB"]
    end
    
    S0 --> Median["Calculate median of X and Y\nusing sorting network"]
    S1 --> Median
    S2 --> Median
    
    Median --> Delta["dXBase, dYBase\n(median values)"]
    Delta --> Encode["InterPredictionConfig.Encode()\nWrite delta relative to median"]
```

**Sources:** [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:258-323]()

---

