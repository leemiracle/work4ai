<!-- source: DeepWiki mcp.deepwiki.com · repo Gericom/MobiclipDecoder · extra page MobiConst: Constants and Lookup Tables · fetched 2026-11-16 -->

# MobiConst: Constants and Lookup Tables

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LibMobiclip/Codec/Mobiclip/MobiConst.cs](LibMobiclip/Codec/Mobiclip/MobiConst.cs)

</details>



## Purpose and Scope

This document describes the `MobiConst` class, which serves as a centralized repository of static lookup tables and constants used throughout the Mobiclip video codec. These tables are essential for both encoding and decoding operations, providing pre-computed values for variable-length coding, DCT coefficient ordering, quantization matrices, and motion vector references.

For information about how these tables are used in the encoding pipeline, see [Video Encoding Pipeline](#7.2). For decoder usage, see [Video Decoding Pipeline](#7.1).

## Overview

`MobiConst` is a static class containing immutable lookup tables that are shared across the Mobiclip codec implementation. The use of pre-computed lookup tables improves performance by avoiding runtime calculations for frequently-used values and provides standardized data structures that ensure encoding/decoding compatibility.

The class contains four primary categories of tables:
1. **Huffman VLC Tables** - Variable-length coding for entropy encoding
2. **ZigZag Scan Tables** - DCT coefficient ordering patterns
3. **Quantization Tables** - Quantization and dequantization matrices
4. **Motion Vector Tables** - Motion vector prediction and decoding references

```mermaid
graph TB
    subgraph "MobiConst Class"
        HuffmanTables["Huffman VLC Tables"]
        ZigZagTables["ZigZag Scan Tables"]
        QuantTables["Quantization Tables"]
        MVTables["Motion Vector Tables"]
    end
    
    subgraph "Encoder Components"
        BitWriter["BitWriter<br/>VLC Encoding"]
        DCTQuant["DCT + Quantization"]
        AnalyzerRDO["Analyzer<br/>RDO"]
    end
    
    subgraph "Decoder Components"
        BitstreamParser["Bitstream Parser<br/>VLC Decoding"]
        IDCTDequant["IDCT + Dequantization"]
        MotionComp["Motion Compensation"]
    end
    
    HuffmanTables -.->|"Read"| BitWriter
    HuffmanTables -.->|"Read"| BitstreamParser
    
    ZigZagTables -.->|"Read"| DCTQuant
    ZigZagTables -.->|"Read"| IDCTDequant
    
    QuantTables -.->|"Read"| DCTQuant
    QuantTables -.->|"Read"| IDCTDequant
    
    MVTables -.->|"Read"| MotionComp
    MVTables -.->|"Read"| AnalyzerRDO
```

**Sources:** Based on system architecture diagrams (Diagram 4, Diagram 6)

## Huffman VLC Tables

### Purpose

Huffman variable-length coding (VLC) tables enable efficient entropy coding of frequently-occurring values with shorter bit sequences. The codec uses these tables to encode and decode various syntax elements including:
- DCT coefficients
- Motion vector differences
- Macroblock modes and flags
- Block partition information

### Table Structure

The Huffman tables are organized as lookup structures that map symbols to their corresponding bit patterns and lengths. During encoding, the `BitWriter` class uses these tables to convert symbols into their variable-length bit representations. During decoding, the bitstream parser performs the inverse operation, reading variable-length bit sequences and mapping them back to symbols.

```mermaid
graph LR
    subgraph "Encoding Path"
        Symbol1["Symbol Value"]
        Lookup1["MobiConst<br/>Huffman Table"]
        BitPattern1["Bit Pattern + Length"]
        
        Symbol1 --> Lookup1
        Lookup1 --> BitPattern1
        BitPattern1 --> Bitstream1["Write to Bitstream"]
    end
    
    subgraph "Decoding Path"
        Bitstream2["Read from Bitstream"]
        BitPattern2["Bit Sequence"]
        Lookup2["MobiConst<br/>Huffman Table"]
        Symbol2["Decoded Symbol"]
        
        Bitstream2 --> BitPattern2
        BitPattern2 --> Lookup2
        Lookup2 --> Symbol2
    end
```

### Usage in BitWriter

The `BitWriter` class references MobiConst's Huffman tables when encoding variable-length codes using Elias gamma coding and other VLC schemes. The encoder selects appropriate table entries based on the symbol being encoded and writes the corresponding bit pattern to the output stream.

**Sources:** Referenced in [BitWriter and Bitstream Encoding](#6.2.7), system Diagram 6

## ZigZag Scan Tables

### Purpose

ZigZag scan patterns define the order in which DCT coefficients are serialized and transmitted in the bitstream. These patterns traverse the 2D coefficient matrix in a specific sequence that tends to group low-frequency coefficients (which are more likely to be non-zero) together, improving compression efficiency through run-length encoding.

### Scan Pattern Types

The Mobiclip codec supports multiple scan patterns for different block sizes and prediction modes:

| Block Size | Scan Pattern | Usage Context |
|-----------|--------------|---------------|
| 8x8 | Standard ZigZag | Full 8x8 DCT blocks |
| 4x4 | 4x4 ZigZag | Hierarchical partitioning |
| 2x2 | 2x2 Scan | Smallest partition units |
| DC-only | Direct coding | Skip pattern for DC coefficient |

```mermaid
graph TB
    subgraph "8x8 Block ZigZag Pattern"
        Start["Position 0,0<br/>DC Coefficient"]
        Next1["Position 0,1"]
        Next2["Position 1,0"]
        Next3["Position 2,0"]
        Next4["Position 1,1"]
        Next5["Position 0,2"]
        Continue["...continues diagonally<br/>to Position 7,7"]
        
        Start --> Next1
        Next1 --> Next2
        Next2 --> Next3
        Next3 --> Next4
        Next4 --> Next5
        Next5 --> Continue
    end
    
    Usage1["DCT + Quantization"] -.->|"Apply scan order"| Start
    Usage2["IDCT + Dequantization"] -.->|"Reverse scan order"| Start
```

### Application in Codec

During encoding, after DCT and quantization, coefficients are reordered according to the zigzag pattern before being written to the bitstream. During decoding, the inverse process applies: coefficients are read in zigzag order and then rearranged into their 2D matrix form before inverse quantization and IDCT.

**Sources:** Referenced in [MacroBlock Processing](#6.2.6), [Frame Decoding Process](#6.2.2), system Diagram 6

## Quantization Lookup Tables

### Purpose

Quantization tables define the divisors used to reduce the precision of DCT coefficients during encoding and the corresponding multipliers used to reconstruct approximate values during decoding. These tables are essential for lossy compression and rate control.

### Table Organization

Quantization tables are indexed by the quantization parameter (QP), which ranges from 12 to 52 in the Mobiclip encoder. Each QP value corresponds to a different quantization step size, with higher QP values resulting in coarser quantization and lower bitrates.

```mermaid
graph TB
    subgraph "Quantization Process"
        QP["Quantization Parameter<br/>QP = 12 to 52"]
        LookupEnc["MobiConst<br/>Quantization Table"]
        Divisor["Quantization Divisor"]
        
        DCTCoeff["DCT Coefficient"]
        QuantCoeff["Quantized Coefficient"]
        
        QP --> LookupEnc
        LookupEnc --> Divisor
        DCTCoeff --> Divide["Divide Operation"]
        Divisor --> Divide
        Divide --> QuantCoeff
    end
    
    subgraph "Dequantization Process"
        QP2["Quantization Parameter<br/>QP = 12 to 52"]
        LookupDec["MobiConst<br/>Dequantization Table"]
        Multiplier["Dequantization Multiplier"]
        
        QuantCoeff2["Quantized Coefficient"]
        ReconCoeff["Reconstructed Coefficient"]
        
        QP2 --> LookupDec
        LookupDec --> Multiplier
        QuantCoeff2 --> Multiply["Multiply Operation"]
        Multiplier --> Multiply
        Multiply --> ReconCoeff
    end
```

### Adaptive Quantization

The encoder's rate control system dynamically adjusts the QP value to achieve target bitrates. Higher QP values (approaching 52) produce more aggressive quantization with higher distortion but lower bitrates, while lower QP values (approaching 12) preserve more detail at the cost of higher bitrates.

**Sources:** Referenced in [MobiEncoder](#6.2.4), [Quantization and Rate Control](#7.4), system Diagram 4

## Motion Vector Tables

### Purpose

Motion vector lookup tables facilitate efficient encoding and decoding of motion vectors used in inter-frame prediction. These tables provide reference patterns and prediction contexts that reduce the number of bits required to transmit motion vector information.

### Table Contents

The motion vector tables include:
- **Prediction patterns** - Median prediction from neighboring blocks
- **Differential encoding references** - Common motion vector differences
- **Block partition references** - Valid motion vector configurations for hierarchical partitions

```mermaid
graph TB
    subgraph "Motion Vector Encoding"
        CurrentMV["Current Block<br/>Motion Vector"]
        Neighbors["Adjacent Block<br/>Motion Vectors"]
        PredictMV["Predicted MV<br/>median A,B,C"]
        MVDiff["MV Differential"]
        
        Neighbors --> MVTable1["MobiConst<br/>MV Prediction Table"]
        MVTable1 --> PredictMV
        CurrentMV --> Subtract["Subtract"]
        PredictMV --> Subtract
        Subtract --> MVDiff
        MVDiff --> Encode["Encode to Bitstream"]
    end
    
    subgraph "Motion Vector Decoding"
        ReadBits["Read from Bitstream"]
        MVDiff2["MV Differential"]
        PredictMV2["Predicted MV<br/>median A,B,C"]
        ReconMV["Reconstructed MV"]
        
        ReadBits --> MVDiff2
        Neighbors2["Adjacent Block<br/>Motion Vectors"]
        Neighbors2 --> MVTable2["MobiConst<br/>MV Prediction Table"]
        MVTable2 --> PredictMV2
        MVDiff2 --> Add["Add"]
        PredictMV2 --> Add
        Add --> ReconMV
    end
```

### Hierarchical Partition Support

For hierarchical block partitioning (16x16 down to 2x2 blocks), the motion vector tables provide rules for inheriting and scaling motion vectors from parent partitions, ensuring consistency across partition boundaries.

**Sources:** Referenced in [Motion Compensation and Prediction](#7.3), [Analyzer and Rate-Distortion Optimization](#6.2.5), system Diagram 6

## Other Constants

### General Codec Constants

Beyond the lookup tables, `MobiConst` may contain additional constant values used throughout the codec:

| Constant Type | Purpose | Example Usage |
|--------------|---------|---------------|
| Block sizes | Define standard block dimensions | 16x16, 8x8, 4x4, 2x2 macroblock partitions |
| Codec versions | Identify VxDS, ModsDS, Moflex3DS | Format detection and decoder selection |
| Prediction modes | Enumerate intra prediction types | 8 intra modes (vertical, horizontal, DC, plane, etc.) |
| Reference frame limits | Maximum past frames for motion estimation | Typically 5 reference frames |

### Version-Specific Constants

Different Mobiclip codec versions (VxDS, ModsDS, Moflex3DS) may use different constant values or table variants. The `MobiclipDecoder` class queries these constants to implement version-specific decoding logic.

**Sources:** Referenced in [MobiclipDecoder](#6.2.1), system Diagram 3

## Usage Patterns

### Static Access Model

`MobiConst` is implemented as a static class, meaning all tables are loaded once at application startup and shared across all encoding and decoding operations. This design provides:
- **Memory efficiency** - Single copy of tables in memory
- **Performance** - No repeated initialization overhead
- **Thread safety** - Immutable read-only access requires no synchronization

### Component Dependencies

The following components directly access `MobiConst` tables:

```mermaid
graph TB
    MobiConst["MobiConst<br/>Static Class"]
    
    subgraph "Encoding Components"
        MobiEncoder["MobiEncoder"]
        Analyzer["Analyzer"]
        MacroBlock["MacroBlock"]
        BitWriter["BitWriter"]
    end
    
    subgraph "Decoding Components"
        MobiclipDecoder["MobiclipDecoder"]
        DecodeVXS1["DecodeVXS1 method"]
        DecodeVXS2["DecodeVXS2 method"]
    end
    
    MobiEncoder -.->|"Quantization tables"| MobiConst
    Analyzer -.->|"MV tables, zigzag"| MobiConst
    MacroBlock -.->|"Quant tables, zigzag"| MobiConst
    BitWriter -.->|"Huffman VLC tables"| MobiConst
    
    MobiclipDecoder -.->|"All table types"| MobiConst
    DecodeVXS1 -.->|"VxDS-specific tables"| MobiConst
    DecodeVXS2 -.->|"ModsDS/Moflex tables"| MobiConst
```

### Performance Considerations

Because all tables are static and immutable:
- **No locking required** - Multiple threads can safely read tables simultaneously
- **Cache-friendly** - Tables remain in CPU cache across frames
- **Predictable performance** - No allocation or initialization latency during encoding/decoding

**Sources:** Based on system architecture diagrams (Diagram 6), component relationship analysis

## Summary

`MobiConst` serves as the foundational data layer for the Mobiclip codec, providing:

1. **Huffman VLC tables** for entropy coding efficiency
2. **ZigZag scan patterns** for optimal coefficient ordering
3. **Quantization matrices** for rate-distortion control
4. **Motion vector references** for prediction efficiency

These lookup tables enable both the encoder and decoder to operate efficiently while maintaining format compatibility across different Mobiclip codec versions (VxDS, ModsDS, Moflex3DS). The static, immutable design ensures thread-safe access with minimal performance overhead.

**Sources:** System architecture diagrams (Diagram 4, Diagram 6), Table of Contents entries for related pages

---

