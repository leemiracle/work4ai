<!-- source: DeepWiki mcp.deepwiki.com · repo Gericom/MobiclipDecoder · extra page MacroBlock Processing · fetched 2026-11-16 -->

# MacroBlock Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LibMobiclip/Codec/Mobiclip/Encoder/MacroBlock.cs](LibMobiclip/Codec/Mobiclip/Encoder/MacroBlock.cs)

</details>



This page documents the `MacroBlock` class, which is responsible for processing individual 16×16 macroblocks during Mobiclip video encoding. The class handles RGB-to-YUV conversion, hierarchical block subdivision, prediction, DCT transformation, quantization, and reconstruction.

For information about how macroblocks are configured and evaluated through rate-distortion optimization, see [Analyzer and Rate-Distortion Optimization](#6.2.5). For information about the main encoding loop that processes macroblocks, see [MobiEncoder](#6.2.4).

## Overview

The `MacroBlock` class serves as a fundamental processing unit in the Mobiclip encoder pipeline. Each instance represents a 16×16 pixel region from the input frame and contains:

- **Color space conversion**: RGB → YUV with 4:2:0 chroma subsampling
- **Hierarchical storage**: Multiple representations at different block sizes (16×16, 8×8, 4×4, 2×2)
- **Prediction support**: Computation of predicted blocks for both intra and inter modes
- **Transform and quantization**: DCT application and coefficient quantization
- **Reconstruction**: Decoding quantized coefficients for reference frame building

Sources: [LibMobiclip/Codec/Mobiclip/Encoder/MacroBlock.cs:11-222]()

## Class Structure and Data Organization

The `MacroBlock` class maintains pixel data in multiple hierarchical representations to support various encoding decisions made by the `Analyzer`.

```mermaid
graph TB
    subgraph "MacroBlock Instance"
        Position["Position<br/>X, Y (int)"]
        
        subgraph "Y Channel Data"
            Y16["YData16x16<br/>byte[256]"]
            Y8["YData8x8<br/>byte[4][64]"]
            Y4["YData4x4<br/>byte[4][4][16]"]
            Y2["YData2x2<br/>byte[64][4]"]
        end
        
        subgraph "U/V Channel Data"
            U8["UData8x8<br/>byte[64]"]
            U4["UData4x4<br/>byte[4][16]"]
            V8["VData8x8<br/>byte[64]"]
            V4["VData4x4<br/>byte[4][16]"]
        end
        
        subgraph "Prediction Configuration"
            YPMode["YPredictionMode (int)"]
            UVPMode["UVPredictionMode (int)"]
            InterConfig["InterPredictionConfig<br/>Analyzer.PBlock"]
            IntraSubMode["YIntraSubBlockModeTypes<br/>int[4][4]"]
        end
        
        subgraph "DCT Coefficients"
            YDCT8["YDCT8x8<br/>int[4][64]"]
            YDCT4["YDCT4x4<br/>int[4][4][16]"]
            UVDCT8["UVDCT8x8<br/>int[2][64]"]
            UVDCT4["UVDCT4x4<br/>int[2][4][16]"]
        end
        
        subgraph "Encoding Flags"
            YComplex["YUseComplex8x8<br/>bool[4]"]
            YUse4["YUse4x4<br/>bool[4]"]
            YDCT4Flag["YUseDCT4x4<br/>bool[4][4]"]
            UVComplex["UVUseComplex8x8<br/>bool[2]"]
            UVUse4["UVUse4x4<br/>bool[2]"]
            UVDCT4Flag["UVUseDCT4x4<br/>bool[2][4]"]
        end
    end
```

**Key Data Members:**

| Member | Type | Purpose |
|--------|------|---------|
| `YData16x16` | `byte[256]` | Full 16×16 luma block |
| `YData8x8` | `byte[4][64]` | Four 8×8 luma sub-blocks |
| `YData4x4` | `byte[4][4][16]` | Sixteen 4×4 luma sub-blocks |
| `YData2x2` | `byte[64][4]` | Sixty-four 2×2 luma sub-blocks |
| `UData8x8`, `VData8x8` | `byte[64]` | 8×8 chroma planes (subsampled) |
| `UData4x4`, `VData4x4` | `byte[4][16]` | Four 4×4 chroma sub-blocks each |
| `YDCT8x8`, `YDCT4x4` | `int[][]` | Quantized DCT coefficients for Y |
| `UVDCT8x8`, `UVDCT4x4` | `int[][]` | Quantized DCT coefficients for U/V |

Sources: [LibMobiclip/Codec/Mobiclip/Encoder/MacroBlock.cs:13-186]()

## Construction and RGB-to-YUV Conversion

The constructor extracts a 16×16 pixel region from the input bitmap and performs color space conversion with video-level scaling.

```mermaid
flowchart TD
    Input["BitmapData<br/>X, Y coordinates"]
    
    Input --> Extract["Extract 16x16 RGB pixels<br/>from (X,Y)"]
    
    Extract --> VideoScale["Apply video level scaling<br/>RGB * (255-16)/255 + 16"]
    
    VideoScale --> YConv["Y conversion<br/>Y = 0.299R + 0.587G + 0.114B"]
    
    VideoScale --> SubSample["2x2 subsampling<br/>Average 4 pixels"]
    
    SubSample --> UConv["U conversion<br/>U = -0.169R - 0.331G + 0.500B + 128"]
    
    SubSample --> VConv["V conversion<br/>V = 0.500R - 0.419G - 0.081B + 128"]
    
    YConv --> YHier["Create Y hierarchies<br/>8x8, 4x4, 2x2"]
    UConv --> UHier["Create U hierarchies<br/>4x4 blocks"]
    VConv --> VHier["Create V hierarchies<br/>4x4 blocks"]
    
    YHier --> Arrays["Populate data arrays"]
    UHier --> Arrays
    VHier --> Arrays
```

**Conversion Formulas:**

The Y channel uses ITU-R BT.601 coefficients:
```
Y = (R × 299 + G × 587 + B × 114) / 1000
```

The U and V channels with 4:2:0 subsampling:
```
U = (R × -169 + G × -331 + B × 500) / 1000 + 128
V = (R × 500 + G × -419 + B × -81) / 1000 + 128
```

Each U and V sample represents the average of a 2×2 block of pixels in the original image.

Sources: [LibMobiclip/Codec/Mobiclip/Encoder/MacroBlock.cs:51-121]()

## Hierarchical Block Subdivision

The macroblock subdivides data into progressively smaller blocks to support flexible encoding decisions:

```mermaid
graph TD
    subgraph "Y Channel: 16x16 pixels"
        MB["YData16x16<br/>256 bytes"]
        
        MB --> Y8_0["YData8x8[0]<br/>(0,0) to (7,7)"]
        MB --> Y8_1["YData8x8[1]<br/>(8,0) to (15,7)"]
        MB --> Y8_2["YData8x8[2]<br/>(0,8) to (7,15)"]
        MB --> Y8_3["YData8x8[3]<br/>(8,8) to (15,15)"]
        
        Y8_0 --> Y4_00["YData4x4[0][0-3]<br/>Four 4x4 blocks"]
        Y8_1 --> Y4_01["YData4x4[1][0-3]"]
        Y8_2 --> Y4_02["YData4x4[2][0-3]"]
        Y8_3 --> Y4_03["YData4x4[3][0-3]"]
        
        Y4_00 --> Y2["YData2x2[0-63]<br/>64 2x2 blocks"]
    end
    
    subgraph "U/V Channels: 8x8 pixels each"
        U8["UData8x8<br/>64 bytes"]
        V8["VData8x8<br/>64 bytes"]
        
        U8 --> U4["UData4x4[0-3]<br/>Four 4x4 blocks"]
        V8 --> V4["VData4x4[0-3]<br/>Four 4x4 blocks"]
    end
```

**Block Organization:**

- **16×16 Y block**: Single array, 256 bytes
- **Four 8×8 Y blocks**: Extracted using `FrameUtil.GetBlockPixels8x8` at offsets (0,0), (8,0), (0,8), (8,8)
- **Sixteen 4×4 Y blocks**: Four per 8×8 block, extracted at 4-pixel intervals
- **Sixty-four 2×2 Y blocks**: Extracted from every 2×2 region in the 16×16 block
- **8×8 U/V blocks**: One per channel, subsampled 2:1 in each dimension
- **Four 4×4 U/V blocks**: Subdivisions of the 8×8 chroma blocks

Sources: [LibMobiclip/Codec/Mobiclip/Encoder/MacroBlock.cs:63-121]()

## DCT Processing Flow

The `SetupDCTs` method is the primary processing function, invoked by `MobiEncoder` after the `Analyzer` has determined the optimal prediction configuration.

```mermaid
flowchart TD
    Start["SetupDCTs(Context, PFrame)"]
    
    Start --> CheckPlane{"YPredictionMode == 2<br/>(Plane mode)?"}
    
    CheckPlane -->|Yes| GenPlane["PredictIntraPlane16x16<br/>Generate predicted block"]
    CheckPlane -->|No| CheckInter
    
    GenPlane --> CheckInter{"UseInterPrediction?"}
    
    CheckInter -->|Yes| GetInterPred["InterPredictionConfig.GetCompvalsY<br/>Get motion-compensated prediction"]
    CheckInter -->|No| ProcessY
    
    GetInterPred --> ProcessY["Process Y blocks<br/>Loop: y=0,1 x=0,1"]
    
    ProcessY --> CheckY8{"YUseComplex8x8[i]?"}
    
    CheckY8 -->|No| NextY[Continue to next block]
    CheckY8 -->|Yes| CheckY4{"YUse4x4[i]?"}
    
    CheckY4 -->|No| Process8x8["Process 8x8 block:<br/>1. Get comparison values<br/>2. Calculate residual<br/>3. DCT64<br/>4. Quantize<br/>5. IDCT64<br/>6. Store in YDec"]
    
    CheckY4 -->|Yes| Process4x4["Process sixteen 4x4 blocks:<br/>Loop: y2=0,1 x2=0,1<br/>1. Get comparison values<br/>2. Calculate residual<br/>3. DCT16<br/>4. Quantize<br/>5. IDCT16<br/>6. Store in YDec"]
    
    Process8x8 --> CountBits8["CalculateNrBitsDCT<br/>Add to NrBits"]
    Process4x4 --> CountBits4["CalculateNrBitsDCT<br/>Add to NrBits"]
    
    CountBits8 --> NextY
    CountBits4 --> NextY
    
    NextY --> ProcessUV["Process U/V blocks<br/>Similar logic for chroma"]
    
    ProcessUV --> Return["Return NrBits"]
```

**Processing Steps for Each Block:**

1. **Obtain predicted block** (`CompVals`):
   - Inter: From `InterPredictionConfig.GetCompvals*` methods
   - Intra plane: From generated plane prediction
   - Intra spatial: From `GetCompvals8x8` or `GetCompvals4x4`

2. **Calculate residual**:
   ```
   Block2[i] = OriginalData[i] - CompVals[i]
   ```

3. **Apply DCT**:
   - `MobiEncoder.DCT64` for 8×8 blocks
   - `MobiEncoder.DCT16` for 4×4 blocks

4. **Quantize coefficients**:
   ```
   QuantizedDCT[zigzag[i]] = round(DCT[i] / QTable[i])
   ```

5. **Reconstruct** for reference:
   - Dequantize: `RealDCT[i] = QuantizedDCT[i] * QTable[i]`
   - Apply IDCT and add prediction: `MobiEncoder.IDCT64/16`
   - Store result in `Context.YDec`, `Context.UVDec`

6. **Count bits**:
   - `MobiEncoder.CalculateNrBitsDCT` estimates bitstream size
   - Used for rate control in parent encoder

Sources: [LibMobiclip/Codec/Mobiclip/Encoder/MacroBlock.cs:224-509]()

## Prediction Modes

The `MacroBlock` class implements multiple intra-prediction modes through the `GetCompvals8x8` and `GetCompvals4x4` methods.

```mermaid
graph TB
    subgraph "8x8 Block Prediction Modes"
        Mode0_8["Mode 0: Vertical<br/>Copy bottom row of top block"]
        Mode1_8["Mode 1: Horizontal<br/>Copy rightmost column of left block"]
        Mode3_8["Mode 3: DC<br/>Average of available neighbors"]
        Mode4_8["Mode 4: Diagonal Down-Left"]
        Mode5_8["Mode 5: Diagonal Down-Right"]
        Mode6_8["Mode 6: Vertical-Right"]
        Mode7_8["Mode 7: Horizontal-Down"]
        Mode8_8["Mode 8: Vertical-Left"]
    end
    
    subgraph "4x4 Block Prediction Modes"
        Mode10_4["Mode 10: Vertical<br/>Copy bottom row of top block"]
        Mode11_4["Mode 11: Horizontal<br/>Copy rightmost column of left block"]
        Mode13_4["Mode 13: DC<br/>Average of available neighbors"]
        Mode14_4["Mode 14: Diagonal Down-Left"]
        Mode15_4["Mode 15: Diagonal Down-Right"]
        Mode16_4["Mode 16: Vertical-Right"]
        Mode17_4["Mode 17: Horizontal-Down"]
        Mode18_4["Mode 18: Vertical-Left"]
    end
```

**Spatial Prediction Modes:**

| Mode | Name | Description |
|------|------|-------------|
| 0 / 10 | Vertical | Replicates the bottom row of the top neighbor block |
| 1 / 11 | Horizontal | Replicates the rightmost column of the left neighbor block |
| 3 / 13 | DC | Fills with average of available neighbors (128 if none) |
| 4 / 14 | Diagonal Down-Left | Angular prediction using top and top-right neighbors |
| 5 / 15 | Diagonal Down-Right | Angular prediction using top, left, and top-left neighbors |
| 6 / 16 | Vertical-Right | Interpolated vertical prediction |
| 7 / 17 | Horizontal-Down | Interpolated horizontal prediction |
| 8 / 18 | Vertical-Left | Interpolated left-leaning prediction |

**Plane Prediction:**

For mode 2 (16×16 Y only), the `PredictIntraPlane16x16` method generates a smoothly varying prediction plane using gradients computed from top and left neighbors. Similar methods exist for 8×8 and 4×4 blocks.

Sources: [LibMobiclip/Codec/Mobiclip/Encoder/MacroBlock.cs:630-1182](), [LibMobiclip/Codec/Mobiclip/Encoder/MacroBlock.cs:1184-1475](), [LibMobiclip/Codec/Mobiclip/Encoder/MacroBlock.cs:1477-1791]()

## Integration with Encoder Pipeline

The `MacroBlock` class operates within the larger encoding pipeline coordinated by `MobiEncoder` and `Analyzer`:

```mermaid
sequenceDiagram
    participant ME as MobiEncoder
    participant Analyzer
    participant MB as MacroBlock
    participant Context as MobiEncoder<br/>(YDec/UVDec)
    
    ME->>MB: new MacroBlock(BitmapData, X, Y)
    Note over MB: RGB→YUV conversion<br/>Create hierarchies
    
    ME->>Analyzer: ConfigureBlock(MB)
    Note over Analyzer: Rate-distortion optimization<br/>Evaluate all prediction modes
    Analyzer->>MB: Set YPredictionMode
    Analyzer->>MB: Set UVPredictionMode
    Analyzer->>MB: Set InterPredictionConfig
    Analyzer->>MB: Set YUse4x4, etc.
    
    ME->>MB: SetupDCTs(Context, PFrame)
    
    loop For each Y 8x8 block
        MB->>MB: GetCompvals8x8 or GetCompvals4x4
        MB->>ME: DCT64 or DCT16
        Note over MB: Calculate residual<br/>Apply DCT<br/>Quantize
        MB->>ME: IDCT64 or IDCT16
        MB->>Context: Store reconstructed block<br/>in YDec
    end
    
    loop For each UV 8x8 block
        MB->>MB: GetCompvals8x8 or GetCompvals4x4
        MB->>ME: DCT64 or DCT16
        MB->>ME: IDCT64 or IDCT16
        MB->>Context: Store reconstructed block<br/>in UVDec
    end
    
    MB-->>ME: Return NrBits
    
    ME->>ME: Accumulate total bits<br/>Check against target rate
```

**Key Interactions:**

1. **Construction**: `MobiEncoder` creates a `MacroBlock` instance for each 16×16 region
2. **Configuration**: `Analyzer.ConfigureBlock` determines optimal prediction modes and block subdivisions
3. **Processing**: `MacroBlock.SetupDCTs` performs DCT, quantization, and reconstruction
4. **Reconstruction storage**: Decoded blocks are written to `Context.YDec` and `Context.UVDec` for use as reference
5. **Bit counting**: Returns estimated bitstream size for rate control decisions

Sources: [LibMobiclip/Codec/Mobiclip/Encoder/MacroBlock.cs:224-509]()

## Helper Methods

The class provides static helper methods for processing individual blocks:

**Block Encoding/Decoding:**

- `EncodeDecode8x8Block`: Processes an 8×8 block with DCT, quantization, IDCT, and reconstruction
- `EncodeDecode4x4Block`: Processes a 4×4 block with DCT, quantization, IDCT, and reconstruction

These methods combine the forward transform, quantization, inverse transform, and reconstruction into a single operation, updating the reference frame data (`RefDecData`) in place.

**Prediction Value Generation:**

- `GetCompvals8x8`: Generates predicted values for an 8×8 block based on prediction mode
- `GetCompvals4x4`: Generates predicted values for a 4×4 block based on prediction mode
- `PredictIntraPlane16x16`: Generates 16×16 plane prediction with gradient-based interpolation
- `PredictIntraPlane8x8`: Generates 8×8 plane prediction
- `PredictIntraPlane4x4`: Generates 4×4 plane prediction

The plane prediction methods implement a bilinear interpolation based on horizontal and vertical gradients computed from neighboring pixels.

Sources: [LibMobiclip/Codec/Mobiclip/Encoder/MacroBlock.cs:571-627](), [LibMobiclip/Codec/Mobiclip/Encoder/MacroBlock.cs:1477-1791]()

## Quantization and Zigzag Ordering

During DCT coefficient quantization, the class applies zigzag ordering to convert 2D coefficient blocks into 1D arrays for entropy coding:

**8×8 Block Quantization:**
```
QuantizedDCT[MobiConst.ZigZagTable8x8[i]] = round(DCT[i] / Context.QTable8x8[i])
```

**4×4 Block Quantization:**
```
QuantizedDCT[MobiConst.ZigZagTable4x4[i]] = round(DCT[i] / Context.QTable4x4[i])
```

The zigzag ordering arranges coefficients from low to high frequency, enabling efficient run-length encoding in the bitstream. The quantization tables (`QTable8x8`, `QTable4x4`) are stored in `MobiEncoder` and adjusted by the rate control system.

**Coefficient Suppression:**

The class implements a coefficient suppression optimization: if all coefficients are zero after quantization, it sets the corresponding `UseComplex` flag to false, signaling that the block can be encoded as pure prediction without residual data.

Sources: [LibMobiclip/Codec/Mobiclip/Encoder/MacroBlock.cs:263-264](), [LibMobiclip/Codec/Mobiclip/Encoder/MacroBlock.cs:308-316]()

## Memory Layout and Reinitialization

The `ReInit` method allows the same `MacroBlock` instance to be reused for multiple frames, resetting prediction configuration and DCT arrays while preserving the hierarchical pixel data:

```mermaid
graph LR
    ReInit["ReInit()"]
    
    ReInit --> ResetPred["Reset prediction modes<br/>YPredictionMode = 0<br/>UVPredictionMode = 0"]
    ReInit --> ResetFlags["Reset encoding flags<br/>YUseComplex8x8 = new bool[4]<br/>YUse4x4 = new bool[4]"]
    ReInit --> ResetDCT["Reset DCT arrays<br/>YDCT8x8 = new int[4][]<br/>YDCT4x4 = new int[4][][]"]
    ReInit --> ResetInter["Reset inter prediction<br/>UseInterPrediction = false<br/>InterPredictionConfig = null"]
```

This approach reduces memory allocation overhead during encoding by reusing the same object structure across frames.

Sources: [LibMobiclip/Codec/Mobiclip/Encoder/MacroBlock.cs:187-222]()

---

