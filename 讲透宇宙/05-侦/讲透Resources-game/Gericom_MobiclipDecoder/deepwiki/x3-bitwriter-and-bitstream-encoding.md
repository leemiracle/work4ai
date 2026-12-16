<!-- source: DeepWiki mcp.deepwiki.com · repo Gericom/MobiclipDecoder · extra page BitWriter and Bitstream Encoding · fetched 2026-11-16 -->

# BitWriter and Bitstream Encoding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LibMobiclip/Codec/Mobiclip/BitWriter.cs](LibMobiclip/Codec/Mobiclip/BitWriter.cs)

</details>



## Purpose and Scope

The `BitWriter` class provides bit-level stream writing capabilities for the Mobiclip encoder. It implements a buffered bit output system with support for writing arbitrary-length bit sequences and variable-length integer encoding using Elias gamma coding. This component is responsible for serializing encoded video data into the compact bitstream format expected by Mobiclip decoders.

For information about how the encoder uses `BitWriter` to generate complete video frames, see [MobiEncoder](#6.2.4). For details on the overall encoding pipeline, see [Video Encoding Pipeline](#7.2).

**Sources:** [LibMobiclip/Codec/Mobiclip/BitWriter.cs:1-108]()

## Class Structure and State Management

The `BitWriter` class maintains internal state to buffer bits before writing them to the output stream. The state consists of three primary fields:

| Field | Type | Purpose |
|-------|------|---------|
| `Result` | `List<byte>` | Accumulates finalized output bytes |
| `Bits` | `uint` | 32-bit buffer holding pending bits |
| `BitCount` | `int` | Number of valid bits currently in buffer (0-31) |

The class accumulates bits in the high-order portion of the `Bits` buffer and automatically flushes 16 bits (2 bytes) at a time when the buffer fills beyond 16 bits. This approach enables efficient bit-aligned writing without requiring byte-aligned boundaries.

**Sources:** [LibMobiclip/Codec/Mobiclip/BitWriter.cs:11-14]()

## Bit Buffer Architecture

```mermaid
graph TB
    subgraph "BitWriter State"
        Bits["Bits<br/>(uint 32-bit buffer)"]
        BitCount["BitCount<br/>(0-31)"]
        Result["Result<br/>(List&lt;byte&gt;)"]
    end
    
    Input["WriteBits(value, nrBits)"]
    Input --> Pack["Pack bits into<br/>high-order positions"]
    Pack --> Bits
    Pack --> Increment["BitCount += nrBits"]
    Increment --> Check{BitCount >= 16?}
    
    Check -->|Yes| Flush["Flush()"]
    Check -->|No| Wait["Wait for more bits"]
    
    Flush --> Extract["Extract top 16 bits"]
    Extract --> Write["Write 2 bytes<br/>to Result"]
    Write --> Shift["Bits <<= 16<br/>BitCount -= 16"]
    Shift --> Bits
    
    Wait --> Ready["Ready for next write"]
    Shift --> Ready
```

**Diagram: Bit Buffer Management Flow**

The buffering mechanism ensures that bits are written in big-endian order within the 32-bit buffer. When `WriteBits` is called, the new bits are positioned at `(32 - NrBits) - BitCount`, effectively packing them from the most significant bits downward. This design allows the flush operation to simply extract the top 16 bits as two bytes in the correct order.

**Sources:** [LibMobiclip/Codec/Mobiclip/BitWriter.cs:16-22](), [LibMobiclip/Codec/Mobiclip/BitWriter.cs:58-65]()

## Basic Bit Writing Operations

### WriteBits Method

The core `WriteBits(uint Value, int NrBits)` method writes a specified number of bits to the stream:

```
Operation: WriteBits(value, nrBits)
1. Mask value to nrBits length: value & ((1 << nrBits) - 1)
2. Shift to position: value << ((32 - nrBits) - BitCount)
3. OR into Bits buffer
4. Increment BitCount
5. If BitCount >= 16, call Flush()
```

**Example Sequence:**
- State: `Bits=0x00000000`, `BitCount=0`
- Call: `WriteBits(0b1011, 4)`
- Result: `Bits=0xB0000000`, `BitCount=4`
- Call: `WriteBits(0b110, 3)`
- Result: `Bits=0xB6000000`, `BitCount=7`
- Call: `WriteBits(0xFF, 10)` (only lower 10 bits used)
- Result: Triggers flush after packing

**Sources:** [LibMobiclip/Codec/Mobiclip/BitWriter.cs:16-22]()

### Flush Mechanism

The `Flush()` method writes accumulated bits to the output when 16 or more bits are buffered:

```
Flush operation:
1. Extract bits[31:24] → Result[n]
2. Extract bits[23:16] → Result[n+1]
3. Left-shift Bits by 16 positions
4. Decrement BitCount by 16
```

Note that the byte order is `[bits 23:16]` followed by `[bits 31:24]`, which effectively writes bits in little-endian byte order within each 16-bit word. This matches the expected Mobiclip bitstream format.

**Sources:** [LibMobiclip/Codec/Mobiclip/BitWriter.cs:58-65]()

## Elias Gamma Coding for Variable-Length Integers

The `BitWriter` implements Elias gamma coding, a universal code that efficiently encodes integers of varying magnitudes. This variable-length encoding is used extensively in Mobiclip for motion vectors, DCT coefficients, and other parameters where small values are more common than large ones.

### Elias Gamma Encoding Algorithm

```mermaid
graph TD
    Start["Input: Value"]
    
    Start --> Calc["Calculate N = log2((Value+1)/2)"]
    Calc --> WriteZeros["Write N zero bits"]
    WriteZeros --> WriteStop["Write 1 stop bit"]
    WriteStop --> Subtract["Value -= (2^N - 1)"]
    Subtract --> WriteRemainder["Write Value as N bits"]
    WriteRemainder --> Done["Complete"]
    
    subgraph "Example: Value=9"
        Ex1["N = log2((9+1)/2) = log2(5) = 2"]
        Ex2["Write: 00"]
        Ex3["Write: 1"]
        Ex4["9 - (2^2-1) = 9-3 = 6"]
        Ex5["Write: 110 (6 in 2 bits)"]
        Ex6["Result: 00 1 10"]
    end
```

**Diagram: Elias Gamma Encoding Process**

### Unsigned Integer Encoding

The `WriteVarIntUnsigned(uint Value)` method encodes unsigned integers:

| Value | Binary Output | Bits Used | Explanation |
|-------|---------------|-----------|-------------|
| 0 | `1 0` | 2 | N=0: no leading zeros, stop bit, 0 bits remainder |
| 1 | `0 1 0` | 3 | N=1: 1 zero, stop bit, 1 bit (0) |
| 2 | `0 1 1` | 3 | N=1: 1 zero, stop bit, 1 bit (1) |
| 3 | `00 1 00` | 5 | N=2: 2 zeros, stop bit, 2 bits (00) |
| 9 | `00 1 10` | 5 | N=2: 2 zeros, stop bit, 2 bits (10) |
| 15 | `00 1 11` | 7 | N=3: 3 zeros, stop bit, 3 bits (111) |

**Sources:** [LibMobiclip/Codec/Mobiclip/BitWriter.cs:24-32]()

### Signed Integer Encoding

The `WriteVarIntSigned(int Value)` method first maps signed integers to unsigned space, then applies Elias gamma coding:

**Mapping Rule:**
- Negative or zero: `mapped = 1 - (Value * 2)` → produces odd numbers
- Positive: `mapped = Value * 2` → produces even numbers

**Examples:**
| Input Value | Mapped Value | Encoded Output |
|-------------|--------------|----------------|
| 0 | 1 | `0 1 0` (3 bits) |
| -1 | 3 | `00 1 00` (5 bits) |
| 1 | 2 | `0 1 1` (3 bits) |
| -2 | 5 | `00 1 01` (5 bits) |
| 2 | 4 | `00 1 01` (5 bits) |

This mapping ensures that values near zero (most common in residuals and motion vectors) use fewer bits regardless of sign.

**Sources:** [LibMobiclip/Codec/Mobiclip/BitWriter.cs:34-44]()

## CLZ Helper Function

The `CLZ(uint value)` method calculates the number of significant bits in a value (inverse of count-leading-zeros):

```
CLZ(0) = 0
CLZ(1) = 1
CLZ(2-3) = 2
CLZ(4-7) = 3
CLZ(8-15) = 4
```

This is used to determine the `N` parameter for Elias gamma coding, which represents the number of bits needed to encode the magnitude range.

**Sources:** [LibMobiclip/Codec/Mobiclip/BitWriter.cs:46-56]()

## Output Methods

```mermaid
graph LR
    Writer["BitWriter"]
    
    Writer --> Peek["PeekStream()"]
    Writer --> Final["ToArray()"]
    
    Peek --> TempFlush["Create temporary copy<br/>with pending bits"]
    TempFlush --> PeekResult["byte[] (non-destructive)"]
    
    Final --> FinalFlush["Flush() remaining bits"]
    FinalFlush --> FinalResult["byte[] (finalizes state)"]
    
    subgraph "Use Cases"
        UC1["Rate estimation:<br/>PeekStream()"]
        UC2["Frame completion:<br/>ToArray()"]
    end
```

**Diagram: Output Methods**

### PeekStream

`PeekStream()` returns the current stream content without modifying the internal state. If there are pending bits in the buffer, they are temporarily flushed to the returned array, but the internal `Result` and buffer state remain unchanged. This is used by the encoder's rate control system to estimate the bitstream size without committing to the output.

**Sources:** [LibMobiclip/Codec/Mobiclip/BitWriter.cs:67-75]()

### ToArray

`ToArray()` finalizes the bitstream by calling `Flush()` to write any remaining buffered bits, then returns the complete output as a byte array. After this call, the buffer is empty and ready for reuse.

**Sources:** [LibMobiclip/Codec/Mobiclip/BitWriter.cs:77-81]()

## Bit Count Estimation

The class provides static methods to calculate the number of bits required for encoding without actually writing:

| Method | Purpose | Usage Context |
|--------|---------|---------------|
| `GetNrBitsRequiredVarIntUnsigned` | Calculate bits for unsigned value | Rate-distortion optimization |
| `GetNrBitsRequiredVarIntSigned` | Calculate bits for signed value | Motion vector cost estimation |

These methods implement the same Elias gamma calculation as the encoding methods but return only the bit count. The encoder uses these extensively in its rate-distortion optimization loop to evaluate encoding decisions before committing to them.

**Sources:** [LibMobiclip/Codec/Mobiclip/BitWriter.cs:83-106]()

## Usage in Encoder Pipeline

```mermaid
sequenceDiagram
    participant Encoder as "MobiEncoder"
    participant Analyzer as "Analyzer"
    participant MacroBlock as "MacroBlock"
    participant BitWriter as "BitWriter"
    
    Encoder->>BitWriter: new BitWriter()
    Encoder->>BitWriter: WriteBits(frameType, 1)
    
    loop For each macroblock
        Analyzer->>BitWriter: GetNrBitsRequiredVarInt...(mv)
        Note over Analyzer: Estimate cost for RDO
        
        MacroBlock->>BitWriter: WriteVarIntSigned(mvX)
        MacroBlock->>BitWriter: WriteVarIntSigned(mvY)
        MacroBlock->>BitWriter: WriteBits(predMode, 3)
        
        loop For each coefficient
            MacroBlock->>BitWriter: WriteVarIntSigned(coeff)
        end
    end
    
    Encoder->>BitWriter: PeekStream()
    Note over Encoder: Check if within target rate
    
    alt Rate acceptable
        Encoder->>BitWriter: ToArray()
        Encoder->>Encoder: Finalize frame
    else Rate too high
        Encoder->>Encoder: Increase quantizer
        Note over Encoder: Re-encode with new Q
    end
```

**Diagram: BitWriter Integration in Encoding Pipeline**

The `BitWriter` is instantiated once per frame by `MobiEncoder` and passed through the encoding pipeline. The `Analyzer` queries bit requirements during rate-distortion optimization without writing, while `MacroBlock` writes the final chosen parameters. The encoder uses `PeekStream()` to check bitrate compliance before finalizing with `ToArray()`.

**Sources:** [LibMobiclip/Codec/Mobiclip/BitWriter.cs:1-108]()

## Performance Characteristics

The `BitWriter` implementation prioritizes simplicity and correctness over performance, using:

- `List<byte>` for dynamic array growth (minimal overhead for typical frame sizes)
- 32-bit buffer requiring 16-bit flushes (ensures efficient byte-aligned operations)
- Branch-based bit counting (CLZ) rather than intrinsics (portable but slower)

For typical Mobiclip encoding at 512×384 resolution, a frame produces 1-10 KB of bitstream data, making the overhead of these design choices negligible compared to the DCT and motion estimation costs.

**Sources:** [LibMobiclip/Codec/Mobiclip/BitWriter.cs:11-14](), [LibMobiclip/Codec/Mobiclip/BitWriter.cs:46-56]()

---

