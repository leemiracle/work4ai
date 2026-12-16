<!-- source: DeepWiki mcp.deepwiki.com · repo morkt/GARbro · page 6 Utilities and Infrastructure · fetched 2026-11-16 -->

# Utilities and Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ArcFormats/Abel/ArcARC.cs](ArcFormats/Abel/ArcARC.cs)
- [ArcFormats/Abel/ImageGPS.cs](ArcFormats/Abel/ImageGPS.cs)
- [ArcFormats/BeF/AudioVZY.cs](ArcFormats/BeF/AudioVZY.cs)
- [ArcFormats/BeF/ImageALO.cs](ArcFormats/BeF/ImageALO.cs)
- [ArcFormats/Crowd/ImageZBM.cs](ArcFormats/Crowd/ImageZBM.cs)
- [GameRes/Checksum.cs](GameRes/Checksum.cs)
- [GameRes/Utility.cs](GameRes/Utility.cs)
- [GameRes/ZLibStream.cs](GameRes/ZLibStream.cs)

</details>



This document covers the foundational utility systems and infrastructure components that support the entire GARbro codebase. These include low-level binary manipulation tools, compression algorithms, checksum implementations, and common format detection utilities that are used across all format handlers.

For information about the core resource abstractions and Virtual File System, see [Core Architecture](#2). For details about specific format implementations that use these utilities, see [Format Handling Libraries](#4) and [Major Format Systems](#5).

## System Overview

The utilities and infrastructure form the foundation layer that all format handlers depend on. This includes binary data manipulation, compression/decompression, checksum calculation, and common format detection patterns.

```mermaid
graph TB
    subgraph "Core Utilities Layer"
        BinaryOps["Binary Operations<br/>GameRes.Utility.Binary<br/>GameRes.Utility.BigEndian<br/>GameRes.Utility.LittleEndian"]
        Compression["Compression Systems<br/>ZLibStream<br/>LzssStream<br/>CompressionMode"]
        Checksums["Checksum Algorithms<br/>Crc32<br/>Adler32<br/>CheckedStream"]
        StringUtils["String Utilities<br/>AsciiString<br/>GetCString<br/>AsciiEqual"]
    end
    
    subgraph "Format Handler Layer"
        ArchiveFormats["Archive Format Handlers<br/>ArcFormats/*.cs"]
        ImageFormats["Image Format Handlers<br/>Image*.cs"]
        AudioFormats["Audio Format Handlers<br/>Audio*.cs"]
    end
    
    subgraph "Application Layer"
        GUI["GARbro GUI<br/>File Operations"]
        CLI["Command Line Tools<br/>GarExtract, GarConvert"]
    end
    
    BinaryOps --> ArchiveFormats
    BinaryOps --> ImageFormats
    BinaryOps --> AudioFormats
    
    Compression --> ArchiveFormats
    Compression --> ImageFormats
    
    Checksums --> ArchiveFormats
    Checksums --> Compression
    
    StringUtils --> ArchiveFormats
    StringUtils --> ImageFormats
    StringUtils --> AudioFormats
    
    ArchiveFormats --> GUI
    ImageFormats --> GUI
    AudioFormats --> GUI
    
    ArchiveFormats --> CLI
    ImageFormats --> CLI
    AudioFormats --> CLI
```

Sources: [GameRes/Utility.cs:1-374](), [GameRes/Checksum.cs:1-301](), [GameRes/ZLibStream.cs:1-251]()

## Binary Operations and Utilities

The `GameRes.Utility` namespace provides essential binary data manipulation capabilities used throughout the codebase. These utilities handle endian conversion, string operations, and low-level data processing.

### Binary Data Manipulation

The `Binary` class provides fundamental operations for working with binary data:

```mermaid
classDiagram
    class Binary {
        +BigEndian(uint) uint
        +BigEndian(int) int
        +BigEndian(ushort) ushort
        +BigEndian(short) short
        +BigEndian(ulong) ulong
        +BigEndian(long) long
        +AsciiEqual(byte[], string) bool
        +AsciiEqual(byte[], int, string) bool
        +CopyOverlapped(byte[], int, int, int) void
        +GetCString(byte[], int, int, Encoding) string
        +GetCString(byte[], int, int) string
        +GetCString(byte[], int) string
        +RotR(uint, int) uint
        +RotL(uint, int) uint
        +RotByteR(byte, int) byte
        +RotByteL(byte, int) byte
    }
    
    class BigEndian {
        +ToUInt16(TArray, int) ushort
        +ToInt16(TArray, int) short
        +ToUInt32(TArray, int) uint
        +ToInt32(TArray, int) int
        +Pack(ushort, byte[], int) void
        +Pack(uint, byte[], int) void
        +Pack(ulong, byte[], int) void
    }
    
    class LittleEndian {
        +ToUInt16(TArray, int) ushort
        +ToInt16(TArray, int) short
        +ToUInt32(TArray, int) uint
        +ToInt32(TArray, int) int
        +ToUInt64(TArray, int) ulong
        +ToInt64(TArray, int) long
        +Pack(ushort, byte[], int) void
        +Pack(uint, byte[], int) void
        +Pack(ulong, byte[], int) void
    }
    
    class AsciiString {
        +Value byte[]
        +Length int
        +ToString() string
        +Equals(object) bool
        +GetHashCode() int
    }
```

Key operations include:

- **Endian Conversion**: The `BigEndian()` methods convert values between little-endian and big-endian representations [GameRes/Utility.cs:33-57]()
- **String Comparison**: `AsciiEqual()` compares byte arrays with ASCII strings without creating temporary string objects [GameRes/Utility.cs:59-72]()
- **Overlapped Copying**: `CopyOverlapped()` handles potentially overlapping memory copies, essential for compression algorithms [GameRes/Utility.cs:80-96]()
- **C-String Extraction**: `GetCString()` extracts null-terminated strings from byte arrays with specified encodings [GameRes/Utility.cs:103-119]()
- **Bit Rotation**: `RotR()` and `RotL()` methods perform bit rotation operations used in cryptographic algorithms [GameRes/Utility.cs:121-155]()

### Endian Conversion Classes

The `BigEndian` and `LittleEndian` classes provide specialized methods for reading and writing multi-byte values:

- **BigEndian**: Converts data from big-endian byte order [GameRes/Utility.cs:158-214]()
- **LittleEndian**: Converts data from little-endian byte order [GameRes/Utility.cs:216-282]()

Both classes support generic array types implementing `IList<byte>`, allowing operation on various container types.

Sources: [GameRes/Utility.cs:31-282]()

### Checksum Algorithms

The checksum system provides data integrity verification through multiple algorithms:

```mermaid
graph TB
    ICheckSum["ICheckSum Interface<br/>+Value uint<br/>+Update(byte[], int, int)"]
    
    Crc32["Crc32 Class<br/>Static CRC table<br/>UpdateCrc()<br/>Compute()"]
    
    Adler32["Adler32 Class<br/>BASE = 65521<br/>NMAX = 5552<br/>Unsafe operations"]
    
    CheckedStream["CheckedStream Class<br/>Wraps Stream<br/>Calculates checksum<br/>during I/O operations"]
    
    ICheckSum <|-- Crc32
    ICheckSum <|-- Adler32
    CheckedStream --> ICheckSum
```

#### CRC32 Implementation

The `Crc32` class implements the standard CRC32 algorithm:
- Uses a pre-computed 256-entry lookup table [GameRes/Checksum.cs:39-60]()
- Provides both static and instance methods [GameRes/Checksum.cs:66-86]()
- Initialized with `0xffffffff` and returns the 1's complement [GameRes/Checksum.cs:80-81]()

#### Adler32 Implementation

The `Adler32` class implements the Adler-32 checksum used by zlib:
- Uses unsafe code for performance optimization [GameRes/Checksum.cs:119-244]()
- Implements modulo arithmetic with prime base 65521 [GameRes/Checksum.cs:112]()
- Processes data in optimized chunks for better performance [GameRes/Checksum.cs:163-188]()

#### CheckedStream Wrapper

The `CheckedStream` class wraps any stream to automatically calculate checksums during I/O operations [GameRes/Checksum.cs:247-300]().

Sources: [GameRes/Checksum.cs:1-301]()

### Compression Infrastructure

The compression system provides unified interfaces for various compression algorithms:

```mermaid
graph TB
    subgraph "Compression Enums"
        CompressionMode["CompressionMode<br/>Compress<br/>Decompress"]
        CompressionLevel["CompressionLevel<br/>NoCompression = 0<br/>BestSpeed = 1<br/>BestCompression = 9<br/>Default = 6"]
    end
    
    subgraph "ZLib Implementation"
        ZLibStream["ZLibStream<br/>RFC 1950 compatible<br/>Wraps DeflateStream<br/>Handles zlib headers"]
        ZLibCompressor["ZLibCompressor<br/>Static helper methods<br/>Compress(Stream)<br/>DeCompress(Stream)"]
    end
    
    subgraph "Checksum Integration"
        CheckedStream2["CheckedStream<br/>Adler32 calculation<br/>for compression"]
    end
    
    CompressionMode --> ZLibStream
    CompressionLevel --> ZLibStream
    ZLibStream --> CheckedStream2
    ZLibCompressor --> ZLibStream
```

#### ZLibStream Implementation

The `ZLibStream` class provides RFC 1950 compatible zlib compression:

- **Header Validation**: Validates zlib magic bytes (0x78 or 0x58) and checksum [GameRes/ZLibStream.cs:100-103]()
- **Compression**: Writes zlib headers and Adler32 checksum [GameRes/ZLibStream.cs:108-133]()
- **Decompression**: Strips zlib headers and validates format [GameRes/ZLibStream.cs:98-106]()
- **Checksum Integration**: Uses `CheckedStream` with `Adler32` for integrity verification [GameRes/ZLibStream.cs:131-142]()

#### ZLibCompressor Utility

The `ZLibCompressor` class provides high-level compression methods:
- `Compress()`: Compresses a stream to a new `MemoryStream` [GameRes/ZLibStream.cs:229-238]()
- `DeCompress()`: Decompresses a stream to a new `MemoryStream` [GameRes/ZLibStream.cs:240-249]()

Sources: [GameRes/ZLibStream.cs:1-251]()

## Image Format Support

While GARbro primarily focuses on game-specific formats, it provides infrastructure for handling standard image formats and custom format decoders.

### Standard Format Integration

The system integrates with standard image formats through format-specific handlers that use the utility infrastructure:

```mermaid
graph TB
    subgraph "Standard Formats"
        BmpSupport["BMP Format Handler<br/>Bmp.ReadMetaData()<br/>Bmp.Read()"]
        PngSupport["PNG Format Handler<br/>Built-in .NET support"]
        TgaSupport["TGA Format Handler<br/>Custom implementation"]
        JpegSupport["JPEG Format Handler<br/>Built-in .NET support"]
    end
    
    subgraph "Custom Format Pipeline"
        ObfuscatedBmp["Obfuscated BMP<br/>ALO Format<br/>Strip headers"]
        CompressedBmp["Compressed BMP<br/>GPS Format<br/>ZBM Format"]
        CustomFormats["Game-Specific<br/>Format Decoders"]
    end
    
    subgraph "Utility Integration"
        BinaryUtils["Binary Utilities<br/>Header manipulation<br/>Data transformation"]
        CompressionUtils["Compression<br/>LzssStream<br/>ZLibStream"]
        StreamUtils["Stream Utilities<br/>StreamRegion<br/>PrefixStream"]
    end
    
    BinaryUtils --> ObfuscatedBmp
    BinaryUtils --> CompressedBmp
    CompressionUtils --> CompressedBmp
    StreamUtils --> ObfuscatedBmp
    StreamUtils --> CompressedBmp
    
    ObfuscatedBmp --> BmpSupport
    CompressedBmp --> BmpSupport
    CustomFormats --> BmpSupport
```

### Obfuscated Format Handling

Many game formats are simply obfuscated versions of standard formats. The ALO format demonstrates this pattern:

1. **Header Reconstruction**: Replace null bytes with BMP signature [ArcFormats/BeF/ImageALO.cs:58-61]()
2. **Stream Composition**: Use `PrefixStream` to prepend correct headers [ArcFormats/BeF/ImageALO.cs:59-60]()
3. **Standard Decoder**: Pass reconstructed stream to standard BMP decoder [ArcFormats/BeF/ImageALO.cs:52-53]()

### Compressed Format Pipeline

Compressed image formats like GPS and ZBM follow a decompression-then-decode pattern:

1. **Format Detection**: Check signatures and validate headers [ArcFormats/Abel/ImageGPS.cs:58-78]()
2. **Decompression**: Apply appropriate decompression algorithm [ArcFormats/Abel/ImageGPS.cs:108-123]()
3. **Standard Decoding**: Use standard image decoders on decompressed data [ArcFormats/Abel/ImageGPS.cs:98-100]()

Sources: [ArcFormats/BeF/ImageALO.cs:1-76](), [ArcFormats/Abel/ImageGPS.cs:1-154](), [ArcFormats/Crowd/ImageZBM.cs:1-86]()

## Common Archive Utilities

Archive format handlers share common patterns and utilities for file detection, data extraction, and format validation.

### Format Detection Patterns

Archive formats typically follow standardized detection patterns:

```mermaid
graph TB
    subgraph "Detection Pipeline"
        SignatureCheck["Signature Verification<br/>ArcView.AsciiEqual()<br/>Header validation"]
        CountValidation["Entry Count Validation<br/>IsSaneCount()<br/>Bounds checking"]
        OffsetValidation["Offset Validation<br/>CheckPlacement()<br/>MaxOffset bounds"]
        IndexValidation["Index Structure<br/>Size calculations<br/>Integrity checks"]
    end
    
    subgraph "Common Utilities"
        AsciiEqual["AsciiString Operations<br/>Binary.AsciiEqual()<br/>No string allocation"]
        GetCString["C-String Extraction<br/>Binary.GetCString()<br/>Encoding handling"]
        CopyOverlapped["Overlapped Copy<br/>Binary.CopyOverlapped()<br/>Decompression support"]
    end
    
    subgraph "Stream Operations"
        StreamRegion["StreamRegion<br/>Bounded access<br/>Offset management"]
        BinMemoryStream["BinMemoryStream<br/>In-memory data<br/>Named streams"]
        PrefixStream["PrefixStream<br/>Header reconstruction<br/>Stream composition"]
    end
    
    SignatureCheck --> AsciiEqual
    IndexValidation --> GetCString
    IndexValidation --> CopyOverlapped
    
    CountValidation --> StreamRegion
    OffsetValidation --> BinMemoryStream
    SignatureCheck --> PrefixStream
```

### Archive Entry Processing

The ARC format handler demonstrates common archive processing patterns:

1. **Header Validation**: Check signature and validate basic structure [ArcFormats/Abel/ArcARC.cs:53-62]()
2. **Index Decompression**: Extract compressed directory information [ArcFormats/Abel/ArcARC.cs:64-66]()
3. **Entry Creation**: Parse individual entries with name extraction [ArcFormats/Abel/ArcARC.cs:68-82]()
4. **Format-Specific Processing**: Handle special file types and compression [ArcFormats/Abel/ArcARC.cs:87-124]()

### String and Encoding Utilities

The `AsciiString` class provides efficient string operations for format handlers:

- **Zero-Allocation Comparison**: Compare byte arrays with strings without creating temporary objects [GameRes/Utility.cs:349-366]()
- **Hash Code Optimization**: Implements efficient hash calculation for dictionary operations [GameRes/Utility.cs:319-327]()
- **Operator Overloading**: Provides natural comparison syntax [GameRes/Utility.cs:329-366]()

### Compression Integration

Archive formats frequently use compression, with utilities providing seamless integration:

- **LZSS Decompression**: Widely used algorithm with frame-based processing [ArcFormats/Abel/ArcARC.cs:119-121]()
- **ZLib Integration**: Standard compression with checksum validation [ArcFormats/BeF/AudioVZY.cs:59-71]()
- **Custom Algorithms**: Format-specific compression schemes [ArcFormats/Abel/ImageGPS.cs:125-152]()

Sources: [ArcFormats/Abel/ArcARC.cs:1-126](), [GameRes/Utility.cs:284-374](), [ArcFormats/BeF/AudioVZY.cs:1-73]()

---

