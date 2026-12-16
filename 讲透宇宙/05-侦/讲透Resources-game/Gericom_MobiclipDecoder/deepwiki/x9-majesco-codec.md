<!-- source: DeepWiki mcp.deepwiki.com · repo Gericom/MobiclipDecoder · extra page Majesco Codec · fetched 2026-11-16 -->

# Majesco Codec

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LibMobiclip/Codec/Majesco/MajescoDecoder.cs](LibMobiclip/Codec/Majesco/MajescoDecoder.cs)
- [LibMobiclip/Codec/Majesco/MajescoInflater.cs](LibMobiclip/Codec/Majesco/MajescoInflater.cs)
- [LibMobiclip/Utils/FrameUtil.cs](LibMobiclip/Utils/FrameUtil.cs)

</details>



## Purpose and Scope

This document describes the **Majesco compression codec** implementation in the LibMobiclip library. The Majesco codec is a specialized compression algorithm based on **US Patent 7353233**, used for decompressing image or video data in certain Nintendo DS titles published by Majesco Entertainment. This codec is separate from the main Mobiclip video codec (see [6.2](#6.2)) and the audio codecs (see [6.4.2](#6.4.2)).

The implementation consists of two classes: `MajescoDecoder` (a high-level decoder interface) and `MajescoInflater` (the core decompression engine). **Note: The implementation is currently incomplete** - the decoder class is a stub and the inflater's main entry point returns null.

---

## Architecture Overview

The Majesco codec implementation follows a two-layer design with a public decoder interface and an internal decompression engine.

### Component Structure

```mermaid
graph TB
    subgraph "Public API"
        MajescoDecoder["MajescoDecoder<br/>(empty stub)"]
    end
    
    subgraph "Compression Engine"
        MajescoInflater["MajescoInflater<br/>(core algorithm)"]
        Inflate["Inflate(byte[], int)<br/>→ byte[]"]
        GetOutputSize["GetOutputSize(byte[], int)<br/>→ uint"]
    end
    
    subgraph "Internal Methods"
        UncompressBlock["UncompressBlock()"]
        ReadBits["ReadBits(int)<br/>→ uint"]
        FillBits["FillBits()"]
        CreateDecodeTable["CreateDecodeTable()<br/>(static)"]
    end
    
    subgraph "Data Structures"
        HuffmanTable["HuffmanTable<br/>(struct)"]
        HuffmanTableNode["HuffmanTableNode<br/>(struct)"]
        LookupTables["mDistanceAndBytesToCopy[]<br/>unk_3002DA0[]"]
    end
    
    subgraph "Dependencies"
        IOUtil["IOUtil<br/>(binary I/O)"]
    end
    
    MajescoDecoder -.->|"(not implemented)"| MajescoInflater
    MajescoInflater --> Inflate
    MajescoInflater --> GetOutputSize
    
    Inflate --> UncompressBlock
    UncompressBlock --> ReadBits
    UncompressBlock --> CreateDecodeTable
    ReadBits --> FillBits
    
    CreateDecodeTable --> HuffmanTable
    CreateDecodeTable --> HuffmanTableNode
    UncompressBlock --> LookupTables
    
    FillBits --> IOUtil
    GetOutputSize --> IOUtil
```

**Sources:** [LibMobiclip/Codec/Majesco/MajescoDecoder.cs:10-16](), [LibMobiclip/Codec/Majesco/MajescoInflater.cs:1-379]()

---

## Compression Algorithm

The Majesco algorithm implements a **DEFLATE-like compression scheme** combining LZ77 back-references with Huffman coding. The algorithm is described in US Patent 7353233 and uses variable-length codes for both literals and distance/length pairs.

### Decompression Pipeline

```mermaid
flowchart TD
    Input["Compressed Data<br/>(byte array + offset)"]
    
    Input --> ReadHeader["Read 4-byte Header<br/>mOutputSize = ReadU32LE()"]
    
    ReadHeader --> Init["Initialize Inflater<br/>- mBits = 0<br/>- mNrBitsLeft = 0<br/>- field_38 = 0"]
    
    Init --> BlockLoop{{"Block Loop<br/>(UncompressBlock)"}}
    
    BlockLoop --> ReadBlockType["ReadBits(2)<br/>Determine Block Type"]
    
    ReadBlockType --> BlockSwitch{"field_3C<br/>value?"}
    
    BlockSwitch -->|0| Uncompressed["Uncompressed Block<br/>(case 5)"]
    BlockSwitch -->|1| DynamicHuffman["Dynamic Huffman<br/>(case 2)"]
    BlockSwitch -->|2| StaticHuffman["Static Huffman<br/>(case 1)"]
    BlockSwitch -->|3| Reserved["Reserved<br/>(case 7)"]
    
    StaticHuffman --> DecodeSymbol["Decode Symbol<br/>using Huffman tables"]
    DynamicHuffman --> BuildTables["CreateDecodeTable()<br/>Build Huffman tables"]
    BuildTables --> DecodeSymbol
    
    DecodeSymbol --> SymbolType{"Symbol Type?"}
    
    SymbolType -->|"0-255"| Literal["Literal Byte<br/>Write to output"]
    SymbolType -->|"256-287"| LengthCode["Length Code<br/>+ Distance Code"]
    
    LengthCode --> ReadDistance["Read Distance Bits<br/>from mDistanceAndBytesToCopy"]
    ReadDistance --> ReadLength["Read Length Bits<br/>from mDistanceAndBytesToCopy"]
    ReadLength --> CopyBytes["Copy bytes from<br/>output history"]
    
    Literal --> CheckDone{"Output<br/>Complete?"}
    CopyBytes --> CheckDone
    
    CheckDone -->|No| BlockLoop
    CheckDone -->|Yes| Output["Return mOutputData"]
    
    Output --> ReturnNull["⚠ Currently returns null<br/>(incomplete)"]
```

**Sources:** [LibMobiclip/Codec/Majesco/MajescoInflater.cs:114-125](), [LibMobiclip/Codec/Majesco/MajescoInflater.cs:127-170](), [LibMobiclip/Codec/Majesco/MajescoInflater.cs:368-372]()

---

## Data Structures and Constants

### Core Constants

The inflater defines several constants that govern the compression parameters:

| Constant | Value | Purpose |
|----------|-------|---------|
| `Literals` | 288 (256 + 32) | Total number of literal/length codes |
| `Distances` | 32 | Number of distance codes |
| `CodeMaxBits` | 15 | Maximum Huffman code length |
| `PrimaryTableBits` | 8 | Bits for primary lookup table |

**Sources:** [LibMobiclip/Codec/Majesco/MajescoInflater.cs:13-16]()

### Huffman Table Structures

The decoder uses two C-style structures for Huffman decoding:

```mermaid
classDiagram
    class HuffmanTable {
        +HuffmanTableNode* pRoot
        +uint SmallestLength
        +uint LargestLength
    }
    
    class HuffmanTableNode {
        +ushort Value
        +byte Length
    }
    
    HuffmanTable --> HuffmanTableNode : "points to array"
    
    note for HuffmanTable "Primary table: 2^8 entries<br/>Secondary tables: variable size<br/>Total allocated in pRoot"
    
    note for HuffmanTableNode "Value: symbol code or<br/>secondary table offset<br/>Length: code bits or<br/>extra bits indicator"
```

The `HuffmanTable` structure maintains:
- **pRoot**: Pointer to an array of table nodes (primary + secondary tables)
- **SmallestLength**: Minimum code length in the table (optimization)
- **LargestLength**: Maximum code length in the table

The `HuffmanTableNode` structure stores:
- **Value**: Either the decoded symbol (0-287) or offset to secondary table
- **Length**: Code length in bits, or 32-minus-extra-bits for secondary table pointers

**Sources:** [LibMobiclip/Codec/Majesco/MajescoInflater.cs:88-99]()

### Distance and Length Lookup Tables

The `mDistanceAndBytesToCopy` array is a 120-element lookup table encoding both distance and length codes in a compressed format:

```mermaid
graph LR
    subgraph "Distance Code Entry (every 4 elements)"
        D0["Base Distance<br/>(ushort)"]
        D1["Extra Bits<br/>(ushort)"]
    end
    
    subgraph "Length Code Entry (every 4 elements)"
        L0["Base Length<br/>(ushort)"]
        L1["Extra Bits<br/>(ushort)"]
    end
    
    D0 --> |"Code 0"| Ex0["0x0001, 0 bits"]
    D0 --> |"Code 8"| Ex1["0x0011, 3 bits"]
    D0 --> |"Code 29"| Ex2["0x6001, 13 bits"]
    
    L0 --> |"Code 0"| ExL0["0 bytes (escape)"]
    L0 --> |"Code 1"| ExL1["3 bytes, 0 extra"]
    L0 --> |"Code 29"| ExL2["258 bytes, 0 extra"]
```

Each code consists of:
- **Base value**: Starting distance or length
- **Extra bits**: Number of additional bits to read for full value
- Final value = base + ReadBits(extra_bits)

**Example entries:**
- Distance code 0: base=1, extra=0 → distance is exactly 1
- Distance code 14: base=0x81 (129), extra=6 → distance is 129 + [0-63]
- Length code 9: base=11, extra=1 → length is 11 or 12

**Sources:** [LibMobiclip/Codec/Majesco/MajescoInflater.cs:18-81]()

### Symbol Length Reordering Table

The `unk_3002DA0` array defines a reordering sequence for code lengths when building dynamic Huffman tables:

```
{ 0x10, 0x11, 0x12, 0, 8, 7, 9, 6, 0xA, 5, 0xB, 4, 0xC, 3, 0xD, 2, 0xE, 1, 0xF, 0 }
```

This table maps the order in which code lengths are read from the bitstream to their actual symbol positions, prioritizing commonly used lengths (16, 17, 18 are run-length codes, then length 0, then alternating patterns).

**Sources:** [LibMobiclip/Codec/Majesco/MajescoInflater.cs:83-86](), [LibMobiclip/Codec/Majesco/MajescoInflater.cs:162]()

---

## Bitstream Reading Mechanism

The inflater maintains a bit buffer for efficient bitstream reading:

### Bit Buffer State

```mermaid
stateDiagram-v2
    [*] --> Initialize: "mBits=0<br/>mNrBitsLeft=0"
    
    Initialize --> ReadingBits
    
    ReadingBits --> CheckBuffer: "ReadBits(n) called"
    
    CheckBuffer --> Sufficient: "mNrBitsLeft >= n"
    CheckBuffer --> NeedRefill: "mNrBitsLeft < n"
    
    NeedRefill --> FillBits: "Read 16 bits<br/>from input"
    FillBits --> Sufficient
    
    Sufficient --> ExtractBits: "result = mBits >> (32-n)<br/>mBits <<= n<br/>mNrBitsLeft -= n"
    
    ExtractBits --> ReadingBits: "return result"
```

### Bit Buffer Implementation

The `ReadBits()` and `FillBits()` methods work together:

| Field | Type | Purpose |
|-------|------|---------|
| `mBits` | uint | 32-bit shift register holding current bits |
| `mNrBitsLeft` | int | Number of valid bits remaining in `mBits` |
| `mData` | byte[] | Input compressed data buffer |
| `mDataOffset` | int | Current read position in `mData` |

**ReadBits(nrBits) operation:**
1. If `mNrBitsLeft < nrBits`, call `FillBits()`
2. Extract top `nrBits` from `mBits`: `result = mBits >> (32 - nrBits)`
3. Shift out used bits: `mBits <<= nrBits`
4. Update counter: `mNrBitsLeft -= nrBits`
5. Return result

**FillBits() operation:**
1. Read 16-bit little-endian value from `mData[mDataOffset]`
2. Insert into buffer: `mBits |= (value << (16 - mNrBitsLeft))`
3. Advance pointer: `mDataOffset += 2`
4. Increase counter: `mNrBitsLeft += 16`

**Sources:** [LibMobiclip/Codec/Majesco/MajescoInflater.cs:101-113](), [LibMobiclip/Codec/Majesco/MajescoInflater.cs:351-366]()

---

## Huffman Table Construction

The `CreateDecodeTable()` method builds optimized lookup tables for fast Huffman decoding using a two-level table approach.

### Table Building Algorithm

```mermaid
flowchart TD
    Input["Input:<br/>pTable (output)<br/>SymbolsCount<br/>pSymbolsLengths[]"]
    
    Input --> CountLengths["Count occurrences<br/>of each code length<br/>→ LengthOccuranceCount[]"]
    
    CountLengths --> SortSymbols["Sort symbols by length<br/>→ SymbolLengthsList[]<br/>→ pSymbolLengthPosition[]"]
    
    SortSymbols --> FindRange["Find SmallestLength<br/>and LargestLength"]
    
    FindRange --> BuildPrimary["Build Primary Table<br/>(2^PrimaryTableBits entries)"]
    
    BuildPrimary --> CheckSecondary{"LargestLength > PrimaryTableBits?"}
    
    CheckSecondary -->|No| ReturnPrimary["Return primary table size"]
    
    CheckSecondary -->|Yes| BuildSecondary["Build Secondary Tables<br/>for longer codes"]
    
    BuildSecondary --> LinkSecondary["Link primary entries<br/>to secondary tables<br/>(store offset in Value,<br/>extra bits in Length)"]
    
    LinkSecondary --> ReturnTotal["Return total table size"]
    
    ReturnPrimary --> Done[Done]
    ReturnTotal --> Done
```

### Table Structure

The resulting table structure uses a **two-level lookup** for efficient decoding:

**Primary Table (first 256 entries):**
- Indexed by first 8 bits of code
- For codes ≤ 8 bits: entry contains symbol directly
- For codes > 8 bits: entry contains pointer to secondary table

**Secondary Tables (following entries):**
- Each long code gets its own sub-table
- Primary entry stores: `Value = offset_to_secondary - 1`, `Length = 32 - extra_bits_needed`
- Decoder reads extra bits and indexes into secondary table

**Example:** For a 12-bit code:
1. Read 8 bits, look up in primary table
2. Entry indicates: "read 4 more bits, go to offset X"
3. Read 4 bits, index into secondary table at offset X
4. Get final symbol

**Sources:** [LibMobiclip/Codec/Majesco/MajescoInflater.cs:172-340]()

---

## Instance Fields

The `MajescoInflater` class maintains several fields during decompression:

| Field | Type | Purpose |
|-------|------|---------|
| `mData` | byte[] | Input compressed data |
| `mDataOffset` | int | Current read position in input |
| `mBits` | uint | Bit buffer for bitstream reading |
| `mNrBitsLeft` | int | Valid bits remaining in `mBits` |
| `mOutputSize` | uint | Expected decompressed size (from header) |
| `mOutputData` | byte[] | Output buffer for decompressed data |
| `mOutputDataOffset` | int | Current write position in output |
| `field_38` | int | Output position tracker (purpose unclear) |
| `field_3C` | int | Block type state machine value |

The constructor initializes these fields by reading the 4-byte output size from the data header and allocating the output buffer.

**Sources:** [LibMobiclip/Codec/Majesco/MajescoInflater.cs:101-125]()

---

## Public API

### MajescoInflater Methods

```mermaid
classDiagram
    class MajescoInflater {
        -byte[] mData
        -int mDataOffset
        -uint mOutputSize
        -byte[] mOutputData
        +static Inflate(byte[] Data, int Offset) byte[]
        +static GetOutputSize(byte[] Data, int Offset) uint
        -UncompressBlock() void
        -ReadBits(int nrBits) uint
        -FillBits() void
        -static CreateDecodeTable(...) uint
    }
    
    note for MajescoInflater "⚠ Inflate() currently returns null<br/>Implementation incomplete"
```

**Inflate(byte[] Data, int Offset) → byte[]**
- **Purpose:** Decompress Majesco-compressed data starting at the given offset
- **Parameters:**
  - `Data`: Byte array containing compressed data
  - `Offset`: Starting position of compressed data
- **Returns:** Decompressed byte array (currently returns null - **incomplete implementation**)
- **Implementation:** Creates inflater instance but doesn't call decompression logic

**GetOutputSize(byte[] Data, int Offset) → uint**
- **Purpose:** Read the expected decompressed size without decompressing
- **Parameters:**
  - `Data`: Byte array containing compressed data
  - `Offset`: Starting position of compressed data
- **Returns:** 32-bit little-endian value from first 4 bytes (decompressed size)

**Sources:** [LibMobiclip/Codec/Majesco/MajescoInflater.cs:368-377]()

---

## Implementation Status

The Majesco codec implementation is **incomplete and non-functional**:

### Current State

| Component | Status | Details |
|-----------|--------|---------|
| `MajescoDecoder` | Empty stub | Contains only empty constructor |
| `MajescoInflater.Inflate()` | Returns null | Creates inflater but doesn't decompress |
| `UncompressBlock()` | Partially implemented | Has block type dispatch but incomplete cases |
| `CreateDecodeTable()` | Fully implemented | Complete Huffman table builder |
| `ReadBits()` / `FillBits()` | Fully implemented | Bitstream reading works |
| Lookup tables | Fully defined | All distance/length tables present |

### Missing Functionality

1. **Symbol decoding loop:** The `UncompressBlock()` method has the block type state machine but doesn't implement the actual Huffman decoding loop
2. **Output writing:** No code writes decoded literals or back-references to `mOutputData`
3. **Block type handling:** Cases 5, 2, and 7 in the block type switch are incomplete
4. **Integration:** `MajescoDecoder` doesn't call `MajescoInflater`
5. **Testing:** No evidence of working decompression

The implementation includes the fundamental building blocks (Huffman tables, bitstream reading, lookup tables) based on the US7353233 patent specification, but lacks the core decompression loop that ties them together.

**Sources:** [LibMobiclip/Codec/Majesco/MajescoDecoder.cs:10-16](), [LibMobiclip/Codec/Majesco/MajescoInflater.cs:127-170](), [LibMobiclip/Codec/Majesco/MajescoInflater.cs:368-372]()

---

## Patent Reference

The implementation is based on **US Patent 7353233** titled "Data compression and decompression system and method". Key aspects of the patent implemented in this code:

- **LZ77-style back-references** with distance and length codes
- **Huffman coding** with dynamic and static code tables
- **Two-level lookup tables** for fast decoding (8-bit primary, variable secondary)
- **Symbol reordering** for efficient code length transmission
- **Variable-length codes** with base values plus extra bits

The patent describes a compression system optimized for embedded devices with limited memory, making it suitable for Nintendo DS cartridge-based games.

**Sources:** [LibMobiclip/Codec/Majesco/MajescoInflater.cs:10]()

---

