<!-- source: DeepWiki mcp.deepwiki.com · repo Gericom/MobiclipDecoder · extra page FrameUtil · fetched 2026-11-16 -->

# FrameUtil

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LibMobiclip/Codec/Majesco/MajescoDecoder.cs](LibMobiclip/Codec/Majesco/MajescoDecoder.cs)
- [LibMobiclip/Codec/Majesco/MajescoInflater.cs](LibMobiclip/Codec/Majesco/MajescoInflater.cs)
- [LibMobiclip/Utils/FrameUtil.cs](LibMobiclip/Utils/FrameUtil.cs)

</details>



## Overview

`FrameUtil` is a static utility class in the `LibMobiclip.Utils` namespace that provides high-performance pixel block manipulation operations for video decoding. The class uses unsafe C# code with direct pointer manipulation to achieve optimal performance when extracting and setting rectangular blocks of pixel data from frame buffers.

For information about the complete video decoding process, see [Frame Decoding Process](#6.2.2). For the encoder's use of pixel blocks, see [MacroBlock Processing](#6.2.6).

**Sources:** [LibMobiclip/Utils/FrameUtil.cs:1-145]()

---

## Purpose and Design

The class serves three primary functions in the video codec pipeline:

1. **Block Extraction**: Extract 4×4, 8×8, and 16×16 blocks of pixels from frame buffers
2. **Block Setting**: Write 4×4 and 8×8 blocks back to frame buffers
3. **Sub-pixel Interpolation**: Generate prediction blocks with half-pixel precision for motion compensation

All methods operate on byte arrays representing single-channel (Y, U, or V) data with configurable stride and offset parameters to support arbitrary frame layouts.

**Sources:** [LibMobiclip/Utils/FrameUtil.cs:8-145]()

---

## Class Structure

```mermaid
classDiagram
    class FrameUtil {
        <<static>>
        +GetBlockPixels16x16(byte[], int, int, int, int)$ byte[]
        +GetBlockPixels8x8(byte[], int, int, int, int)$ byte[]
        +GetBlockPixels4x4(byte[], int, int, int, int)$ byte[]
        +SetBlockPixels4x4(byte[], int, int, int, int, byte[])$ void
        +SetBlockPixels8x8(byte[], int, int, int, int, byte[])$ void
        +GetPBlock(byte[], int, int, uint, uint, int, int)$ byte[]
    }
    
    class MobiclipDecoder {
        +DecodeFrame()
    }
    
    class MacroBlock {
        +ConstructMacroBlock()
    }
    
    MobiclipDecoder ..> FrameUtil : uses for\nreconstruction
    MacroBlock ..> FrameUtil : uses for\nRGB→YUV
```

**Diagram: FrameUtil Class API and Usage**

The class exposes six static methods, all marked as `unsafe` to enable direct pointer operations. Each method accepts a source byte array (`Data`), position coordinates (`X`, `Y`), a stride value for row offsets, and an additional offset for buffer positioning.

**Sources:** [LibMobiclip/Utils/FrameUtil.cs:8-145]()

---

## Block Extraction Methods

### GetBlockPixels4x4

Extracts a 4×4 block (16 bytes) from a source frame buffer.

**Method Signature:**
```
public static unsafe byte[] GetBlockPixels4x4(byte[] Data, int X, int Y, int Stride, int Offset)
```

**Parameters:**
| Parameter | Description |
|-----------|-------------|
| `Data` | Source byte array containing pixel data |
| `X` | Horizontal coordinate of block top-left corner |
| `Y` | Vertical coordinate of block top-left corner |
| `Stride` | Number of bytes per row in the source buffer |
| `Offset` | Additional offset into the source buffer |

**Implementation Details:**

The method allocates a 16-byte output array and uses pointer arithmetic to copy four rows of four bytes each. It casts byte pointers to `uint*` pointers to copy entire rows in single 32-bit operations rather than byte-by-byte copying:

```mermaid
graph LR
    subgraph "Source Buffer"
        S0["Row Y"]
        S1["Row Y+1"]
        S2["Row Y+2"]
        S3["Row Y+3"]
    end
    
    subgraph "Copy Operations"
        C0["uint copy (4 bytes)"]
        C1["uint copy (4 bytes)"]
        C2["uint copy (4 bytes)"]
        C3["uint copy (4 bytes)"]
    end
    
    subgraph "Output Array"
        O["16-byte array"]
    end
    
    S0 --> C0
    S1 --> C1
    S2 --> C2
    S3 --> C3
    
    C0 --> O
    C1 --> O
    C2 --> O
    C3 --> O
```

**Diagram: GetBlockPixels4x4 Data Flow**

**Sources:** [LibMobiclip/Utils/FrameUtil.cs:54-66]()

---

### GetBlockPixels8x8

Extracts an 8×8 block (64 bytes) from a source frame buffer.

**Method Signature:**
```
public static unsafe byte[] GetBlockPixels8x8(byte[] Data, int X, int Y, int Stride, int Offset)
```

**Implementation Details:**

Similar to `GetBlockPixels4x4`, but uses `ulong*` pointers to copy entire 8-byte rows in single 64-bit operations. The method unrolls the loop completely, executing eight sequential `ulong` copy operations:

```
pLVals[0] = pData[0]           // Row 0
pLVals[1] = pData[Stride]      // Row 1
pLVals[2] = pData[Stride * 2]  // Row 2
...
pLVals[7] = pData[Stride * 7]  // Row 7
```

The commented-out code shows an alternative loop-based implementation that was replaced with explicit unrolling for performance.

**Sources:** [LibMobiclip/Utils/FrameUtil.cs:28-52]()

---

### GetBlockPixels16x16

Extracts a 16×16 block (256 bytes) from a source frame buffer.

**Method Signature:**
```
public static unsafe byte[] GetBlockPixels16x16(byte[] Data, int X, int Y, int Stride, int Offset)
```

**Implementation Details:**

Combines both optimization strategies: uses two sequential `ulong` copies per row (copying 16 bytes total) and iterates over 16 rows. Unlike the 8×8 method, this uses a loop structure since fully unrolling 16 iterations would create excessive code size:

```
for (int y3 = 0; y3 < 16; y3++)
{
    *pLVals++ = *((ulong*)pData);        // First 8 bytes
    *pLVals++ = *((ulong*)(pData + 8));  // Second 8 bytes
}
```

**Sources:** [LibMobiclip/Utils/FrameUtil.cs:10-26]()

---

## Block Setting Methods

### SetBlockPixels4x4

Writes a 4×4 block of pixel data into a destination frame buffer.

**Method Signature:**
```
public static unsafe void SetBlockPixels4x4(byte[] Data, int X, int Y, int Stride, int Offset, byte[] Values)
```

**Parameters:**
| Parameter | Description |
|-----------|-------------|
| `Data` | Destination byte array |
| `X` | Horizontal coordinate of block top-left corner |
| `Y` | Vertical coordinate of block top-left corner |
| `Stride` | Number of bytes per row in destination buffer |
| `Offset` | Additional offset into destination buffer |
| `Values` | 16-byte source array containing block data |

**Implementation Details:**

Mirrors the extraction method, using `uint*` pointers to write four rows of four bytes each in single 32-bit operations.

**Sources:** [LibMobiclip/Utils/FrameUtil.cs:68-78]()

---

### SetBlockPixels8x8

Writes an 8×8 block of pixel data into a destination frame buffer.

**Method Signature:**
```
public static unsafe void SetBlockPixels8x8(byte[] Data, int X, int Y, int Stride, int Offset, byte[] Values)
```

**Implementation Details:**

Uses `ulong*` pointers for 64-bit writes, fully unrolling eight sequential copy operations similar to the extraction counterpart.

**Sources:** [LibMobiclip/Utils/FrameUtil.cs:80-94]()

---

## Sub-Pixel Interpolation: GetPBlock

The `GetPBlock` method implements half-pixel interpolation for motion compensation in P-frame decoding. Motion vectors in the Mobiclip codec can reference fractional pixel positions, requiring interpolated values.

**Method Signature:**
```
public static unsafe byte[] GetPBlock(byte[] Src, int Dx, int Dy, uint Width, uint Height, int Offset, int Stride)
```

**Parameters:**
| Parameter | Description |
|-----------|-------------|
| `Src` | Source frame buffer containing reference pixels |
| `Dx` | Horizontal motion vector (in half-pixel units) |
| `Dy` | Vertical motion vector (in half-pixel units) |
| `Width` | Block width in pixels |
| `Height` | Block height in pixels |
| `Offset` | Buffer offset to frame data |
| `Stride` | Number of bytes per row |

**Returns:** A byte array of size `Width * Height` containing the interpolated block.

---

### Interpolation Modes

The method selects an interpolation strategy based on the fractional parts of `Dx` and `Dy`:

```mermaid
graph TD
    Start["Motion Vector (Dx, Dy)"]
    Start --> Check["Extract fractional bits<br/>(Dx & 1) | ((Dy & 1) << 1)"]
    
    Check -->|"Case 0"| Mode0["No interpolation<br/>result[i,j] = src[dx/2, dy/2]"]
    Check -->|"Case 1"| Mode1["Horizontal interpolation<br/>result[i,j] = (src[x,y] + src[x+1,y]) / 2"]
    Check -->|"Case 2"| Mode2["Vertical interpolation<br/>result[i,j] = (src[x,y] + src[x,y+1]) / 2"]
    Check -->|"Case 3"| Mode3["Bilinear interpolation<br/>result[i,j] = average of 2x2 neighborhood"]
```

**Diagram: GetPBlock Interpolation Mode Selection**

---

### Implementation Details

| Case | Condition | Operation | Formula |
|------|-----------|-----------|---------|
| 0 | Integer position | Direct copy | `result[i,j] = src[x,y]` |
| 1 | Horizontal half-pel | Horizontal average | `result[i,j] = (src[x,y] + src[x+1,y]) >> 1` |
| 2 | Vertical half-pel | Vertical average | `result[i,j] = (src[x,y] + src[x,y+1]) >> 1` |
| 3 | Both half-pel | Bilinear (2×2 average) | `result[i,j] = ((src[x,y] + src[x+1,y]) >> 1 + (src[x,y+1] + src[x+1,y+1]) >> 1) >> 1` |

**Code Structure:**

```
pSrc = pfSrc + Offset + (Dx >> 1) + (Dy >> 1) * Stride;  // Position to integer coordinates

for (int i = 0; i < Height; i++)
{
    switch ((Dx & 1) | ((Dy & 1) << 1))  // Select interpolation mode
    {
        case 0: /* Direct copy */
        case 1: /* Horizontal interpolation */
        case 2: /* Vertical interpolation */
        case 3: /* Bilinear interpolation */
    }
    pSrc += Stride - Width;  // Advance to next row
}
```

The method uses bit shifts (`>> 1`) instead of division by 2 for performance, and pointer arithmetic to traverse rows efficiently.

**Sources:** [LibMobiclip/Utils/FrameUtil.cs:96-143]()

---

## Performance Optimizations

### Unsafe Code and Pointer Arithmetic

All methods are marked `unsafe` and use C# `fixed` statements to obtain raw pointers to managed arrays:

```
fixed (byte* pVals = &values[0], pData = &Data[Y * Stride + X + Offset])
{
    uint* pLVals = (uint*)pVals;
    *pLVals++ = *((uint*)pData);
    // ...
}
```

This approach provides:
- **Direct memory access** without bounds checking
- **Pointer arithmetic** for efficient row traversal
- **Word-aligned operations** using `uint` and `ulong` casts

---

### Memory Access Patterns

```mermaid
graph TB
    subgraph "Traditional Byte-by-Byte Copy"
        T1["16 byte operations<br/>for 4x4 block"]
    end
    
    subgraph "Optimized Word Copy"
        O1["4 uint operations<br/>for 4x4 block"]
    end
    
    subgraph "Optimized Double-Word Copy"
        O2["8 ulong operations<br/>for 8x8 block"]
    end
    
    T1 -.->|"4x slower"| O1
    O1 -.->|"Scales to larger blocks"| O2
```

**Diagram: Performance Optimization Strategy**

By copying 4 or 8 bytes at a time instead of individual bytes, the methods reduce the number of memory operations by factors of 4× to 8×, significantly improving performance in video decoding loops that process thousands of blocks per frame.

**Sources:** [LibMobiclip/Utils/FrameUtil.cs:10-94]()

---

## Usage in the Codec Pipeline

### Integration with MobiclipDecoder

The decoder uses `FrameUtil` methods during frame reconstruction:

1. **Intra-frame decoding**: Extract reference blocks for prediction modes
2. **Inter-frame decoding**: Use `GetPBlock` for motion-compensated prediction
3. **Block reconstruction**: Use `SetBlockPixels*` to write decoded blocks back to frame buffers

```mermaid
sequenceDiagram
    participant Dec as "MobiclipDecoder"
    participant FU as "FrameUtil"
    participant Buf as "Frame Buffer"
    
    Note over Dec: Decode P-frame macroblock
    
    Dec->>Dec: Read motion vector (Dx, Dy)
    Dec->>FU: GetPBlock(RefFrame, Dx, Dy, 16, 16, ...)
    FU->>Buf: Read reference pixels
    FU->>FU: Apply interpolation based on<br/>(Dx & 1), (Dy & 1)
    FU-->>Dec: Return interpolated block
    
    Dec->>Dec: Add residual to prediction
    Dec->>FU: SetBlockPixels8x8(CurrentFrame, X, Y, ...)
    FU->>Buf: Write reconstructed block
```

**Diagram: FrameUtil Usage in Motion Compensation**

**Sources:** [LibMobiclip/Utils/FrameUtil.cs:96-143]()

---

### Integration with MacroBlock Encoder

The encoder uses `FrameUtil` for:

1. **RGB to YUV conversion**: Extract RGB blocks before color space conversion
2. **Reference block extraction**: Retrieve blocks from previous frames for motion estimation
3. **Reconstructed block storage**: Store encoded blocks for use as future references

**Sources:** [LibMobiclip/Utils/FrameUtil.cs:10-94]()

---

## Technical Constraints and Limitations

### Memory Alignment

The methods assume byte arrays are properly aligned for word-sized operations. On most modern architectures, unaligned access penalties are minimal, but the code does not explicitly enforce alignment.

### No Boundary Checking

Since the code uses `unsafe` pointers, it bypasses C# array bounds checking. Callers must ensure:
- `X + Width` does not exceed the buffer width
- `Y + Height` does not exceed the buffer height
- `Offset + Y * Stride + X` is within the array bounds

Invalid parameters can cause access violations or memory corruption.

### Single-Channel Operations Only

All methods operate on single-channel byte arrays. For YUV 4:2:0 frames, separate calls are needed for Y, U, and V planes with appropriate stride and offset calculations.

**Sources:** [LibMobiclip/Utils/FrameUtil.cs:10-143]()

---

## Summary

`FrameUtil` provides a compact, high-performance API for pixel block manipulation essential to video codec operations. The careful use of unsafe code, pointer arithmetic, and word-aligned memory operations achieves significant performance gains over naive byte-by-byte copying, making it a critical component in the performance-sensitive video decoding and encoding pipelines.

**Key Features:**
- **Three extraction sizes**: 4×4, 8×8, 16×16 blocks
- **Two setting sizes**: 4×4, 8×8 blocks
- **Sub-pixel interpolation**: Half-pixel precision motion compensation
- **Performance optimized**: Word-aligned operations and pointer arithmetic

**Sources:** [LibMobiclip/Utils/FrameUtil.cs:1-145]()

---

