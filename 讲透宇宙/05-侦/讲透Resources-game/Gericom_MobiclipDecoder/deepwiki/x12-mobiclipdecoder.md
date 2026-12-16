<!-- source: DeepWiki mcp.deepwiki.com · repo Gericom/MobiclipDecoder · extra page MobiclipDecoder · fetched 2026-11-16 -->

# MobiclipDecoder

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LibMobiclip/Codec/Mobiclip/MobiConst.cs](LibMobiclip/Codec/Mobiclip/MobiConst.cs)
- [LibMobiclip/Codec/Mobiclip/MobiclipDecoder.cs](LibMobiclip/Codec/Mobiclip/MobiclipDecoder.cs)

</details>



## Purpose and Scope

This page documents the `MobiclipDecoder` class, the primary decoder component for Mobiclip video streams. This class is responsible for parsing compressed video bitstreams and producing decoded frame bitmaps. It supports three Mobiclip codec versions (VxDS, ModsDS, and Moflex3DS) and handles both I-frame (intra) and P-frame (inter) decoding with motion compensation.

For information about the detailed frame decoding algorithms, see [Frame Decoding Process](#6.2.2). For encoder implementation, see [MobiEncoder](#6.2.4). For the lookup tables used by the decoder, see [MobiConst](#6.2.8).

Sources: [LibMobiclip/Codec/Mobiclip/MobiclipDecoder.cs:1-100]()

## Class Overview

The `MobiclipDecoder` class is located in the `LibMobiclip.Codec.Mobiclip` namespace and implements the core video decoding logic for Mobiclip video streams. The class is marked `unsafe` to enable efficient direct memory access for pixel manipulation.

### Key Responsibilities

| Responsibility | Description |
|---------------|-------------|
| **Bitstream Parsing** | Reads variable-length coded bitstream data |
| **Frame Buffer Management** | Maintains 6 frame buffers (current + 5 reference frames) |
| **Intra Prediction** | Decodes I-frames using 8 prediction modes |
| **Motion Compensation** | Decodes P-frames with hierarchical block partitioning |
| **Color Space Conversion** | Converts YUV 4:2:0 to RGB for display |
| **Multi-Version Support** | Handles VxDS, ModsDS, and Moflex3DS codec variants |

Sources: [LibMobiclip/Codec/Mobiclip/MobiclipDecoder.cs:11-54]()

## Class Structure

```mermaid
classDiagram
    class MobiclipDecoder {
        +byte[] Data
        +int Offset
        +uint Width
        +uint Height
        +byte[][] Y
        +byte[][] UV
        +MobiclipVersion Version
        +int Stride
        +uint Quantizer
        +ushort[] Table0A
        +byte[] Table0B
        +ushort[] Table1A
        +byte[] Table1B
        +uint[] Internal
        +MobiclipDecoder(Width, Height, Version)
        +Bitmap DecodeFrame()
        -Bitmap DecodeVXS1()
        -Bitmap DecodeVXS2()
        -void ReadPBlock16x16()
        -void DecIntraFullBlockPMode()
        -void DecIntraSubBlockPMode()
        -void PredictIntra()
        -void CopyBlock()
    }
    
    class MobiclipVersion {
        <<enumeration>>
        VxDS
        ModsDS
        Moflex3DS
    }
    
    class MobiConst {
        +ushort[] Vx2Table0_A
        +byte[] Vx2Table0_B
        +ushort[] Vx2Table1_A
        +byte[] Vx2Table1_B
        +byte[] Vx2MinMaxTable
    }
    
    MobiclipDecoder --> MobiclipVersion
    MobiclipDecoder ..> MobiConst : uses lookup tables
```

Sources: [LibMobiclip/Codec/Mobiclip/MobiclipDecoder.cs:13-54]()

## Codec Versions

The decoder supports three distinct Mobiclip codec versions through the `MobiclipVersion` enumeration:

```mermaid
graph TD
    Version["MobiclipVersion Enum"]
    
    VxDS["VxDS<br/>Nintendo DS .vx format<br/>Partially implemented"]
    ModsDS["ModsDS<br/>Nintendo DS .mods format<br/>Fully supported"]
    Moflex3DS["Moflex3DS<br/>Nintendo 3DS .moflex format<br/>Fully supported"]
    
    Version --> VxDS
    Version --> ModsDS
    Version --> Moflex3DS
    
    VxDS --> VXS1["DecodeVXS1()<br/>Line 63-83"]
    ModsDS --> VXS2["DecodeVXS2()<br/>Line 97-329"]
    Moflex3DS --> VXS2
    
    VXS2 --> IFrame["I-Frame Path<br/>Line 222-259"]
    VXS2 --> PFrame["P-Frame Path<br/>Line 115-221"]
```

| Version | Platform | Status | Decoder Method | Notes |
|---------|----------|--------|----------------|-------|
| **VxDS** | Nintendo DS | Partial | `DecodeVXS1()` | Limited implementation, returns null |
| **ModsDS** | Nintendo DS | Full | `DecodeVXS2()` | Complete decode support |
| **Moflex3DS** | Nintendo 3DS | Full | `DecodeVXS2()` | Complete decode support with different YUV conversion |

Sources: [LibMobiclip/Codec/Mobiclip/MobiclipDecoder.cs:32-61]()

## Data Structures

### Frame Buffers

The decoder maintains reference frame buffers for motion compensation:

```mermaid
graph LR
    subgraph "Frame Buffer Arrays"
        Y["Y[6]<br/>Luma buffers<br/>Stride × Height each"]
        UV["UV[6]<br/>Chroma buffers<br/>Stride × Height/2 each"]
    end
    
    subgraph "Frame Indices"
        Y0["Y[0] = Current frame"]
        Y1["Y[1] = Previous frame<br/>(srcFrame=4)"]
        Y2["Y[2] = 2 frames back<br/>(srcFrame=8)"]
        Y3["Y[3] = 3 frames back<br/>(srcFrame=12)"]
        Y4["Y[4] = 4 frames back<br/>(srcFrame=16)"]
        Y5["Y[5] = 5 frames back<br/>(srcFrame=20)"]
    end
    
    Y --> Y0
    Y --> Y1
    Y --> Y2
    Y --> Y3
    Y --> Y4
    Y --> Y5
```

**Frame Buffer Management:**
- Each new frame shifts buffers: `Y[i] = Y[i-1]` for i from 5 down to 1
- Current frame decoded into `Y[0]` and `UV[0]`
- P-frames reference previous frames by `srcFrame` parameter (4, 8, 12, 16, 20)
- `srcFrame / 4` gives the buffer index

Sources: [LibMobiclip/Codec/Mobiclip/MobiclipDecoder.cs:19-20](), [LibMobiclip/Codec/Mobiclip/MobiclipDecoder.cs:102-108]()

### Internal State

| Field | Type | Purpose |
|-------|------|---------|
| `Data` | `byte[]` | Input bitstream buffer |
| `Offset` | `int` | Current read position in bitstream |
| `Width`, `Height` | `uint` | Frame dimensions |
| `Stride` | `int` | Row stride (256, 512, or 1024 bytes) |
| `Quantizer` | `uint` | Current quantization parameter |
| `YuvFormat` | `uint` | YUV format flag for I-frames |
| `Internal` | `uint[392]` | Internal state array for prediction context |
| `Table0A/B`, `Table1A/B` | Arrays | Huffman decoding tables from `MobiConst` |
| `MinMaxTable` | `byte[]` | Value clamping lookup table |

Sources: [LibMobiclip/Codec/Mobiclip/MobiclipDecoder.cs:15-28](), [LibMobiclip/Codec/Mobiclip/MobiclipDecoder.cs:45-53]()

## Decoding Pipeline

### Main Entry Point

The `DecodeFrame()` method serves as the primary public interface:

```mermaid
flowchart TD
    Start["DecodeFrame()"]
    CheckVer{"Version?"}
    
    Start --> CheckVer
    
    CheckVer -->|VxDS| VXS1["DecodeVXS1()<br/>Line 63"]
    CheckVer -->|ModsDS or<br/>Moflex3DS| VXS2["DecodeVXS2()<br/>Line 97"]
    
    VXS1 --> Null["Return null<br/>(Not implemented)"]
    VXS2 --> Bitmap["Return Bitmap<br/>RGB output"]
```

Sources: [LibMobiclip/Codec/Mobiclip/MobiclipDecoder.cs:56-61]()

### DecodeVXS2 Flow

The main decoding function for ModsDS and Moflex3DS versions:

```mermaid
flowchart TD
    Start["DecodeVXS2()"]
    
    RotateBuffers["Rotate frame buffers<br/>Y[i] = Y[i-1], UV[i] = UV[i-1]<br/>Line 102-106"]
    AllocNew["Allocate new Y[0], UV[0]<br/>Line 107-108"]
    ReadHeader["Read bitstream header<br/>2 bytes into r3<br/>Line 110-112"]
    CheckIFrame{"I-frame?<br/>Check bit flag<br/>Line 113"}
    
    Start --> RotateBuffers
    RotateBuffers --> AllocNew
    AllocNew --> ReadHeader
    ReadHeader --> CheckIFrame
    
    CheckIFrame -->|Yes| IFramePath["I-Frame Decoding<br/>Line 222-259"]
    CheckIFrame -->|No| PFramePath["P-Frame Decoding<br/>Line 115-221"]
    
    IFramePath --> IReadQuant["Read YuvFormat, Table, Quantizer<br/>Line 224-236"]
    IReadQuant --> ILoopMB["Loop over macroblocks<br/>16×16 blocks"]
    ILoopMB --> ICheckMode{"PredictPMode bit?<br/>Line 244"}
    ICheckMode -->|1| SubBlock["DecIntraSubBlockPMode()<br/>4×8×8 sub-blocks<br/>Line 248"]
    ICheckMode -->|0| FullBlock["DecIntraFullBlockPMode()<br/>4×8×8 blocks<br/>Line 249"]
    
    PFramePath --> PReadQuant["Update Quantizer<br/>(differential)<br/>Line 117-143"]
    PReadQuant --> PInitInternal["Initialize Internal array<br/>motion vector context<br/>Line 144-154"]
    PInitInternal --> PLoopMB["Loop over macroblocks<br/>16×16 blocks"]
    PLoopMB --> PMedian["Compute median motion vectors<br/>from neighbors<br/>Line 163-209"]
    PMedian --> PReadBlock["ReadPBlock16x16()<br/>Decode block type & motion<br/>Line 211"]
    
    SubBlock --> YUV2RGB["YUV to RGB conversion<br/>Line 260-323"]
    FullBlock --> YUV2RGB
    PReadBlock --> YUV2RGB
    
    YUV2RGB --> Return["Return Bitmap<br/>Line 328"]
```

**Key Steps:**

1. **Buffer Rotation** (lines 102-108): Shift previous frames to make room for new frame
2. **Bitstream Initialization** (lines 110-112): Read 2-byte header, detect frame type
3. **Quantizer Setup** (lines 117-143 for P-frames, 231-236 for I-frames): Configure quantization tables
4. **Macroblock Loop**: Process frame in 16×16 pixel blocks
5. **Block Decoding**: Use intra prediction (I-frames) or motion compensation (P-frames)
6. **Color Conversion** (lines 262-322): Convert YUV 4:2:0 to RGB32

Sources: [LibMobiclip/Codec/Mobiclip/MobiclipDecoder.cs:97-329]()

## Bitstream Reading

The decoder uses variable-length coding with bit-level stream access:

```mermaid
graph TD
    Bits["Bit Buffer (r3)<br/>32-bit register<br/>MSB first"]
    
    ReadVarInt["ReadVarIntUnsigned()<br/>ReadVarIntSigned()<br/>Elias gamma coding"]
    
    FillBits["FillBits()<br/>Refill from Data[Offset]<br/>when nrBitsRemaining < 0"]
    
    Huffman["Huffman Tables<br/>PBlock16x16HuffmanTable<br/>PBlock8x8HuffmanTable<br/>etc."]
    
    Bits --> ReadVarInt
    Bits --> FillBits
    Bits --> Huffman
    
    FillBits --> DataArray["Data array<br/>byte[] input buffer"]
```

**Bitstream State:**
- `r3`: 32-bit shift register holding current bits (MSB aligned)
- `nrBitsRemaining`: Count of valid bits in `r3`
- `Offset`: Current byte position in `Data` array

**Operations:**
- Bits are consumed from MSB: `r3 >> N` to read top N bits
- After reading: `r3 <<= N; nrBitsRemaining -= N`
- When `nrBitsRemaining < 0`, call `FillBits()` to read more bytes

Sources: [LibMobiclip/Codec/Mobiclip/MobiclipDecoder.cs:110-112](), [LibMobiclip/Codec/Mobiclip/MobiclipDecoder.cs:2342-2373]()

## I-Frame Decoding

I-frames (intra frames) use spatial prediction without reference to previous frames:

```mermaid
flowchart TD
    IFrame["I-Frame Block<br/>16×16 macroblock"]
    
    Mode{"Prediction Mode?"}
    
    IFrame --> Mode
    
    Mode -->|PredictPMode=0| Full["DecIntraFullBlockPMode()<br/>Line 1759"]
    Mode -->|PredictPMode=1| Sub["DecIntraSubBlockPMode()<br/>Line 1789"]
    
    Full --> ReadPattern["Read partition pattern<br/>byte_115FC4 table<br/>which 8×8 blocks to decode"]
    Sub --> ReadPattern
    
    ReadPattern --> CheckDC{"DC mode?<br/>r12 == 2"}
    
    CheckDC -->|Yes| DC["sub_1167BC()<br/>Decode DC coefficients"]
    CheckDC -->|No| Modes["Apply prediction mode<br/>0-8 for each 8×8 block"]
    
    DC --> Modes
    
    Modes --> Pred0["Mode 0: Vertical<br/>Copy from above"]
    Modes --> Pred1["Mode 1: Horizontal<br/>Copy from left"]
    Modes --> Pred2["Mode 2: DC<br/>sub_116CCC()"]
    Modes --> Pred3["Mode 3: Plane<br/>Gradient prediction"]
    Modes --> Pred4["Mode 4: Diagonal<br/>Complex interpolation"]
    
    Pred0 --> Chroma["Decode UV chroma<br/>loc_116290()"]
    Pred1 --> Chroma
    Pred2 --> Chroma
    Pred3 --> Chroma
    Pred4 --> Chroma
```

**Prediction Modes** (from `PredictIntra`, lines 1883-2112):

| Mode | Name | Description |
|------|------|-------------|
| 0 | Vertical | Copy 8 pixels from row above |
| 1 | Horizontal | Copy pixels from left column |
| 2 | DC | Apply DCT coefficients |
| 3 | Plane | Average-based flat fill |
| 4 | Diagonal | Diagonal interpolation from corners |
| 5-8 | Directional | Various directional predictions |
| 9 | Default | Used when mode selection skipped |

**Partition Patterns:**
- `byte_115FC4` table (line 1748) maps to 64 partition patterns
- Each pattern specifies which 8×8 blocks within the 16×16 macroblock use which mode
- Bits indicate: bit 0 = top-left, bit 1 = top-right, bit 2 = bottom-left, bit 3 = bottom-right

Sources: [LibMobiclip/Codec/Mobiclip/MobiclipDecoder.cs:1748-1807](), [LibMobiclip/Codec/Mobiclip/MobiclipDecoder.cs:1883-2112]()

## P-Frame Decoding

P-frames (predicted frames) use motion compensation from previous frames:

```mermaid
flowchart TD
    PFrame["P-Frame Block<br/>16×16 macroblock"]
    
    Median["Compute median MVs<br/>from neighbors<br/>Internal[219-220]<br/>Line 163-209"]
    
    PFrame --> Median
    
    Median --> ReadBlock["ReadPBlock16x16()<br/>Line 211, 559"]
    
    ReadBlock --> Huffman["Decode via Huffman<br/>byte_114884 (Moflex)<br/>PBlock16x16HuffmanTableModsDS"]
    
    Huffman --> Switch["SwitchPBlock16x16()<br/>Line 469"]
    
    Switch --> Mode0["Mode 0: Copy 16×16<br/>Same MV as median"]
    Switch --> Mode1["Mode 1: Copy 16×16<br/>Read delta MV"]
    Switch --> Mode2["Mode 2-5: Copy 16×16<br/>From frame -2,-3,-4,-5"]
    Switch --> Mode6["Mode 6: Intra 16×16<br/>DecIntraFullBlockPMode()"]
    Switch --> Mode7["Mode 7: Intra 16×16<br/>DecIntraSubBlockPMode()"]
    Switch --> Mode8["Mode 8: Split 16×8<br/>Two horizontal blocks"]
    Switch --> Mode9["Mode 9: Split 8×16<br/>Two vertical blocks"]
    
    Mode0 --> Copy["CopyBlock()<br/>Motion compensation<br/>Line 418"]
    Mode1 --> Copy
    Mode2 --> Copy
    
    Mode8 --> Recurse8["ReadPBlock16x8() × 2"]
    Mode9 --> Recurse16["ReadPBlock8x16() × 2"]
    
    Recurse8 --> MoreSplit["Further hierarchical split<br/>Down to 2×2 blocks"]
    Recurse16 --> MoreSplit
    
    Copy --> Residual["loc_1161A0()<br/>Add DCT residuals<br/>Line 476, 1818"]
```

**Hierarchical Block Partitioning:**

The decoder supports recursive block splitting from 16×16 down to 2×2:

| Block Size | Read Function | Huffman Table | Split Options |
|-----------|---------------|---------------|---------------|
| 16×16 | `ReadPBlock16x16()` | `byte_114884` / `PBlock16x16HuffmanTableModsDS` | 16×8, 8×16, or intra |
| 16×8 | `ReadPBlock16x8()` | `byte_1150B4` / `PBlock16x8HuffmanTableModsDS` | 16×4, 8×8 |
| 8×16 | `ReadPBlock8x16()` | `PBlock8x16HuffmanTableMoflex3DS` | 8×8, 4×16 |
| 8×8 | `ReadPBlock8x8()` | `byte_115418` / `PBlock8x8HuffmanTableModsDS` | 8×4, 4×8 |
| 8×4 | `ReadPBlock8x4()` | `byte_11553C` / `PBlock8x4HuffmanTableModsDS` | 8×2, 4×4 |
| 4×8 | `ReadPBlock4x8()` | `byte_11577C` / `PBlock4x8HuffmanTableModsDS` | 4×4, 2×8 |
| 4×4 | `ReadPBlock4x4()` | `byte_1158B0` / `PBlock4x4HuffmanTableModsDS` | 4×2, 2×4 |
| 4×2 | `ReadPBlock4x2()` | `byte_1159D4` / `PBlock4x2HuffmanTableModsDS` | 2×2 |
| 2×4 | `ReadPBlock2x4()` | `byte_115BEC` / `PBlock2x4HuffmanTableModsDS` | 2×2 |
| 2×2 | `ReadPBlock2x2()` | `byte_115CF8` / `PBlock2x2HuffmanTableModsDS` | None (leaf) |

**Motion Vector Context:**

The `Internal` array maintains motion vector prediction context:
- `Internal[219]`: Median X motion vector from neighbors
- `Internal[220]`: Median Y motion vector from neighbors  
- `Internal[221+]`: Per-block motion vectors for next row prediction

Sources: [LibMobiclip/Codec/Mobiclip/MobiclipDecoder.cs:163-211](), [LibMobiclip/Codec/Mobiclip/MobiclipDecoder.cs:469-540](), [LibMobiclip/Codec/Mobiclip/MobiclipDecoder.cs:559-1746]()

## Motion Compensation

The `CopyBlock()` method performs sub-pixel interpolation for motion compensation:

```mermaid
flowchart TD
    Copy["CopyBlock()<br/>Line 418"]
    
    CheckSubpixel{"Motion vector<br/>fractional part?<br/>(Dx & 1) | ((Dy & 1) << 1)"}
    
    Copy --> CheckSubpixel
    
    CheckSubpixel -->|Case 0<br/>Integer MV| Direct["Direct copy<br/>Array.Copy()"]
    CheckSubpixel -->|Case 1<br/>Half-X| InterpX["Horizontal interpolation<br/>(pixel + pixel_right) / 2"]
    CheckSubpixel -->|Case 2<br/>Half-Y| InterpY["Vertical interpolation<br/>(pixel + pixel_below) / 2"]
    CheckSubpixel -->|Case 3<br/>Half-X & Half-Y| InterpXY["Bilinear interpolation<br/>Average of 4 pixels"]
    
    Direct --> Output["Write to Y[0] or UV[0]"]
    InterpX --> Output
    InterpY --> Output
    InterpXY --> Output
```

**Sub-pixel Interpolation Cases:**
- **Case 0** (line 426): Integer motion vector - direct copy
- **Case 1** (lines 429-436): Half-pixel X offset - average horizontally adjacent pixels
- **Case 2** (lines 437-444): Half-pixel Y offset - average vertically adjacent pixels  
- **Case 3** (lines 445-452): Half-pixel both X and Y - average 4 corner pixels (bilinear)

**Block Copying:**
- Y (luma) blocks: 16×16, 16×8, 8×16, 8×8, down to 2×2
- UV (chroma) blocks: Half dimensions of Y blocks
- Separate calls for U plane and V plane (both in `UV[0]` array, V at offset `Stride/2`)

Sources: [LibMobiclip/Codec/Mobiclip/MobiclipDecoder.cs:418-456]()

## Color Space Conversion

Final step converts YUV 4:2:0 to RGB for bitmap output:

```mermaid
flowchart TD
    YUV["YUV 4:2:0 Buffers<br/>Y[0], UV[0]"]
    
    ReadY["Read Y value<br/>Y[0][y * Stride + x]<br/>Line 266"]
    ReadU["Read U value<br/>UV[0][y/2 * Stride + x/2]<br/>Line 267"]
    ReadV["Read V value<br/>UV[0][y/2 * Stride + x/2 + Stride/2]<br/>Line 268"]
    
    YUV --> ReadY
    YUV --> ReadU
    YUV --> ReadV
    
    Interp{"Chroma interpolation<br/>needed?<br/>Lines 269-296"}
    
    ReadU --> Interp
    ReadV --> Interp
    
    Interp -->|x or y odd| BilinearUV["Bilinear interpolation<br/>of chroma samples"]
    Interp -->|x and y even| Direct["Use chroma directly"]
    
    BilinearUV --> ConversionCheck{"Version?"}
    Direct --> ConversionCheck
    
    ConversionCheck -->|Moflex3DS| ITU601["ITU-R BT.601<br/>R = Y + 1.420V<br/>G = Y - 0.344U - 0.714V<br/>B = Y + 1.772U<br/>Scale to 0-255<br/>Lines 300-305"]
    
    ConversionCheck -->|ModsDS| Custom["Custom formula<br/>R = Y + U - V<br/>G = Y + V<br/>B = Y - U - V<br/>Lines 309-311"]
    
    ITU601 --> Clamp["Clamp to [0, 255]<br/>Lines 314-319"]
    Custom --> Clamp
    
    Clamp --> WriteBitmap["Write to Bitmap<br/>Format32bppArgb<br/>Line 320"]
```

**YUV 4:2:0 Format:**
- Y (luma) has full resolution: `Width × Height`
- U and V (chroma) are subsampled 2×2: `Width/2 × Height/2`
- Storage: Y in first plane, U and V interleaved or separate

**Chroma Interpolation** (lines 269-296):
- For pixels at odd positions, interpolate between adjacent chroma samples
- Uses bilinear averaging based on `(x & 1)` and `(y & 1)` position

**Version-Specific Color Conversion:**

| Version | Formula | Range Adjustment |
|---------|---------|------------------|
| **Moflex3DS** | ITU-R BT.601 standard | Scale from [16,235] to [0,255] |
| **ModsDS** | Custom simplified | No scaling |

Sources: [LibMobiclip/Codec/Mobiclip/MobiclipDecoder.cs:260-323]()

## Public API

### Constructor

```csharp
public MobiclipDecoder(uint Width, uint Height, MobiclipVersion Version)
```

**Parameters:**
- `Width`: Frame width in pixels
- `Height`: Frame height in pixels  
- `Version`: Codec version (`VxDS`, `ModsDS`, or `Moflex3DS`)

**Initialization:**
- Assigns lookup tables from `MobiConst` (lines 45-49)
- Calculates `Stride` based on width: 256 for ≤256, 512 for ≤512, else 1024 (lines 50-52)
- Stores version for later decode path selection

Sources: [LibMobiclip/Codec/Mobiclip/MobiclipDecoder.cs:41-54]()

### DecodeFrame

```csharp
public Bitmap DecodeFrame()
```

**Returns:** `Bitmap` object containing decoded frame in 32-bit RGB format, or `null` if version is VxDS

**Prerequisites:**
- `Data` field must be set to compressed frame data
- `Offset` field should be set to starting position (typically 0)

**Process:**
1. Routes to version-specific decoder
2. Parses bitstream and decodes blocks
3. Converts YUV to RGB
4. Returns `System.Drawing.Bitmap`

Sources: [LibMobiclip/Codec/Mobiclip/MobiclipDecoder.cs:56-61]()

## Usage Example

Typical usage pattern from calling code:

```
// Initialize decoder
var decoder = new MobiclipDecoder(
    width: 512, 
    height: 384, 
    version: MobiclipVersion.Moflex3DS
);

// Set compressed frame data
decoder.Data = frameBytes;
decoder.Offset = 0;

// Decode frame
Bitmap frame = decoder.DecodeFrame();

// Display or process frame
if (frame != null) {
    pictureBox.Image = frame;
}
```

Sources: [LibMobiclip/Codec/Mobiclip/MobiclipDecoder.cs:41-61]()

## Implementation Notes

### Thread Safety

The `MobiclipDecoder` class is **not thread-safe**. Each decoder instance maintains mutable state (`Offset`, `Internal`, frame buffers) that would be corrupted by concurrent access. Applications should:
- Use one decoder instance per decoding thread
- Or externally synchronize access to shared decoder instances

### Memory Management

**Frame Buffer Allocation:**
- Frame buffers are allocated on-demand in `DecodeVXS2()` (lines 107-108)
- Previous frames are referenced but not copied (efficient)
- Memory footprint: approximately `(Width × Height × 1.5 × 6)` bytes for 6 YUV frames

**Bitmap Output:**
- Each `DecodeFrame()` call creates a new `Bitmap` object
- Caller is responsible for disposing bitmaps when done
- Consider reusing or pooling bitmaps for continuous playback

### Performance Characteristics

**Bottlenecks:**
- YUV to RGB conversion (lines 262-322): Per-pixel loop with floating-point math
- Motion compensation interpolation: Sub-pixel averaging
- Bitstream parsing: Variable-length decoding with bit shifts

**Optimization Opportunities:**
- YUV conversion could use lookup tables or SIMD
- Bitmap locking is used but per-pixel writes are slow
- Consider unsafe pointer arithmetic for faster pixel access

Sources: [LibMobiclip/Codec/Mobiclip/MobiclipDecoder.cs:97-329]()

## Related Components

| Component | Relationship | Reference |
|-----------|-------------|-----------|
| **MobiConst** | Provides lookup tables | [MobiConst](#6.2.8) |
| **MoLiveDemux** | Feeds compressed data | [Moflex Container](#6.3.1) |
| **ModsDemuxer** | Feeds compressed data | [Mods Container](#6.3.2) |
| **FrameUtil** | Alternative pixel operations | [FrameUtil](#6.5.2) |
| **MobiEncoder** | Encoding counterpart | [MobiEncoder](#6.2.4) |

Sources: [LibMobiclip/Codec/Mobiclip/MobiclipDecoder.cs:1-15]()

---

