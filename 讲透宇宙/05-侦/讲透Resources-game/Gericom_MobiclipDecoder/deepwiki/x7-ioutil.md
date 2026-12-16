<!-- source: DeepWiki mcp.deepwiki.com · repo Gericom/MobiclipDecoder · extra page IOUtil · fetched 2026-11-16 -->

# IOUtil

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LibMobiclip/Utils/IOUtil.cs](LibMobiclip/Utils/IOUtil.cs)
- [MobiConverter/Program.cs](MobiConverter/Program.cs)

</details>



The `IOUtil` class provides static utility methods for reading and writing multi-byte integer values from byte arrays in both little-endian and big-endian formats. This utility is essential for parsing and writing binary container formats used throughout the MobiclipDecoder repository, where different file formats store integers with varying byte orders and sizes.

For pixel-level operations on frame data, see [FrameUtil](#6.5.2).

**Sources:** [LibMobiclip/Utils/IOUtil.cs:1-103]()

---

## Overview

`IOUtil` is a stateless utility class located in the `LibMobiclip.Utils` namespace that abstracts the low-level details of binary data serialization. The class handles:

- **16-bit integers** (signed and unsigned)
- **24-bit integers** (unsigned only)
- **32-bit integers** (unsigned only)
- **64-bit integers** (unsigned only)

Each data type supports little-endian (LE) and/or big-endian (BE) byte ordering depending on the needs of the container formats in the codebase. The class is used extensively by container demuxers and the CLI converter to parse binary file headers and data structures.

**Sources:** [LibMobiclip/Utils/IOUtil.cs:1-103]()

---

## Class Structure

```mermaid
classDiagram
    class IOUtil {
        <<static>>
        +ReadS16LE(byte[] Data, int Offset) short
        +ReadS16sLE(byte[] Data, int Offset, int Count) short[]
        +WriteS16LE(byte[] Data, int Offset, short Value) void
        +WriteS16sLE(byte[] Data, int Offset, short[] Values) void
        +ReadU16LE(byte[] Data, int Offset) ushort
        +WriteU16LE(byte[] Data, int Offset, ushort Value) void
        +ReadU16BE(byte[] Data, int Offset) ushort
        +WriteU16BE(byte[] Data, int Offset, ushort Value) void
        +ReadU24BE(byte[] Data, int Offset) uint
        +WriteU24BE(byte[] Data, int Offset, uint Value) void
        +ReadU32LE(byte[] Data, int Offset) uint
        +WriteU32LE(byte[] Data, int Offset, uint Value) void
        +ReadU32BE(byte[] Data, int Offset) uint
        +WriteU64BE(byte[] Data, int Offset, ulong Value) void
    }
```

The class contains 14 public static methods organized into read and write operations for different integer sizes and byte orders.

**Sources:** [LibMobiclip/Utils/IOUtil.cs:8-102]()

---

## Supported Data Types and Endianness

The following table summarizes the complete API surface of `IOUtil`:

| Data Type | Size | Endianness | Read Method | Write Method |
|-----------|------|------------|-------------|--------------|
| Signed 16-bit | 2 bytes | Little-endian | `ReadS16LE` | `WriteS16LE` |
| Signed 16-bit array | 2 bytes × count | Little-endian | `ReadS16sLE` | `WriteS16sLE` |
| Unsigned 16-bit | 2 bytes | Little-endian | `ReadU16LE` | `WriteU16LE` |
| Unsigned 16-bit | 2 bytes | Big-endian | `ReadU16BE` | `WriteU16BE` |
| Unsigned 24-bit | 3 bytes | Big-endian | `ReadU24BE` | `WriteU24BE` |
| Unsigned 32-bit | 4 bytes | Little-endian | `ReadU32LE` | `WriteU32LE` |
| Unsigned 32-bit | 4 bytes | Big-endian | `ReadU32BE` | — |
| Unsigned 64-bit | 8 bytes | Big-endian | — | `WriteU64BE` |

Note that some operations only provide read or write functionality, reflecting the actual usage patterns in the codebase.

**Sources:** [LibMobiclip/Utils/IOUtil.cs:10-101]()

---

## Method Categories

### 16-bit Signed Integer Operations

These methods handle signed 16-bit integers, primarily used for audio sample data:

- **`ReadS16LE(byte[] Data, int Offset)`** - Reads a single signed 16-bit value in little-endian format [LibMobiclip/Utils/IOUtil.cs:10-13]()
- **`ReadS16sLE(byte[] Data, int Offset, int Count)`** - Reads an array of signed 16-bit values [LibMobiclip/Utils/IOUtil.cs:15-23]()
- **`WriteS16LE(byte[] Data, int Offset, short Value)`** - Writes a single signed 16-bit value [LibMobiclip/Utils/IOUtil.cs:25-29]()
- **`WriteS16sLE(byte[] Data, int Offset, short[] Values)`** - Writes an array of signed 16-bit values [LibMobiclip/Utils/IOUtil.cs:31-37]()

The array read/write methods iterate over individual elements, calling the single-value methods repeatedly.

**Sources:** [LibMobiclip/Utils/IOUtil.cs:10-37]()

### 16-bit Unsigned Integer Operations

These methods handle unsigned 16-bit integers with support for both endianness:

- **`ReadU16LE(byte[] Data, int Offset)`** - Reads unsigned 16-bit little-endian [LibMobiclip/Utils/IOUtil.cs:39-42]()
- **`WriteU16LE(byte[] Data, int Offset, ushort Value)`** - Writes unsigned 16-bit little-endian [LibMobiclip/Utils/IOUtil.cs:44-48]()
- **`ReadU16BE(byte[] Data, int Offset)`** - Reads unsigned 16-bit big-endian [LibMobiclip/Utils/IOUtil.cs:56-59]()
- **`WriteU16BE(byte[] Data, int Offset, ushort Value)`** - Writes unsigned 16-bit big-endian [LibMobiclip/Utils/IOUtil.cs:50-54]()

**Sources:** [LibMobiclip/Utils/IOUtil.cs:39-59]()

### 24-bit, 32-bit, and 64-bit Operations

Higher-precision integer operations:

- **`ReadU24BE(byte[] Data, int Offset)`** - Reads 24-bit big-endian as uint [LibMobiclip/Utils/IOUtil.cs:61-64]()
- **`WriteU24BE(byte[] Data, int Offset, uint Value)`** - Writes 24-bit big-endian [LibMobiclip/Utils/IOUtil.cs:66-71]()
- **`ReadU32LE(byte[] Data, int Offset)`** - Reads 32-bit little-endian [LibMobiclip/Utils/IOUtil.cs:73-76]()
- **`WriteU32LE(byte[] Data, int Offset, uint Value)`** - Writes 32-bit little-endian [LibMobiclip/Utils/IOUtil.cs:78-84]()
- **`ReadU32BE(byte[] Data, int Offset)`** - Reads 32-bit big-endian [LibMobiclip/Utils/IOUtil.cs:86-89]()
- **`WriteU64BE(byte[] Data, int Offset, ulong Value)`** - Writes 64-bit big-endian [LibMobiclip/Utils/IOUtil.cs:91-101]()

**Sources:** [LibMobiclip/Utils/IOUtil.cs:61-101]()

---

## Implementation Details

### Byte Order Conversion

All methods perform manual byte-order conversion using bitwise shift and mask operations. For example, reading a little-endian 16-bit value:

```
ReadU16LE: (Data[Offset + 1] << 8) | Data[Offset]
```

This places the high byte (at `Offset + 1`) in the upper 8 bits and the low byte (at `Offset`) in the lower 8 bits.

For big-endian 16-bit values, the byte order is reversed:

```
ReadU16BE: (Data[Offset] << 8) | Data[Offset + 1]
```

**Sources:** [LibMobiclip/Utils/IOUtil.cs:10-13](), [LibMobiclip/Utils/IOUtil.cs:56-59]()

### Write Operations

Write operations decompose the input value into individual bytes using right-shift and mask operations. For example, `WriteU32LE` writes a 32-bit value as four bytes:

```
Data[Offset + 0] = (byte)((Value >> 0) & 0xFF)
Data[Offset + 1] = (byte)((Value >> 8) & 0xFF)
Data[Offset + 2] = (byte)((Value >> 16) & 0xFF)
Data[Offset + 3] = (byte)((Value >> 24) & 0xFF)
```

The mask `& 0xFF` ensures only the lowest byte is retained after the shift operation.

**Sources:** [LibMobiclip/Utils/IOUtil.cs:78-84]()

### Array Operations

The array read/write methods (`ReadS16sLE` and `WriteS16sLE`) are implemented as simple loops that call the single-value methods:

```
public static short[] ReadS16sLE(byte[] Data, int Offset, int Count)
{
    short[] result = new short[Count];
    for (int i = 0; i < Count; i++)
    {
        result[i] = ReadS16LE(Data, Offset + i * 2);
    }
    return result;
}
```

This design promotes code reuse and maintainability.

**Sources:** [LibMobiclip/Utils/IOUtil.cs:15-23](), [LibMobiclip/Utils/IOUtil.cs:31-37]()

---

## Usage in the Codebase

### Integration with Container Demuxers

The following diagram shows how `IOUtil` integrates into the file parsing pipeline:

```mermaid
flowchart TD
    FileStream["FileStream<br/>(Binary file data)"]
    ByteArray["byte[] buffer"]
    IOUtil["IOUtil<br/>(Static utility)"]
    Demuxer["Container Demuxer<br/>(ModsDemuxer, etc.)"]
    ParsedData["Parsed Data<br/>(Headers, metadata)"]
    
    FileStream -->|"Read into"| ByteArray
    ByteArray -->|"Pass to"| IOUtil
    IOUtil -->|"Returns parsed values"| Demuxer
    Demuxer -->|"Builds"| ParsedData
```

**Sources:** [MobiConverter/Program.cs:42-44](), [MobiConverter/Program.cs:251]()

### Example Usage in MobiConverter

In the CLI converter, `IOUtil.ReadU16LE` is used to parse frame header flags in Mods files:

```csharp
// MobiConverter/Program.cs:251
if (dm.Header.TagId == 0x334E && (IOUtil.ReadU16LE(framedata, 0) & 0x8000) != 0)
    Offset += 4;
```

This reads a 16-bit little-endian value from the beginning of the frame data and checks if the most significant bit is set, which affects the audio offset calculation.

**Sources:** [MobiConverter/Program.cs:251-252]()

---

## Byte Order Conventions

### Little-Endian vs Big-Endian

Different container formats in the repository use different byte ordering conventions:

```mermaid
graph LR
    subgraph "Little-Endian Formats"
        LE1["DS Mods<br/>Uses U16LE"]
        LE2["Audio samples<br/>Uses S16LE"]
        LE3["VX2 lengths<br/>Uses U32LE"]
    end
    
    subgraph "Big-Endian Formats"
        BE1["3DS Moflex<br/>Uses U24BE, U16BE"]
        BE2["Chunk headers<br/>Uses U32BE"]
        BE3["Timestamps<br/>Uses U64BE"]
    end
    
    IOUtil["IOUtil<br/>Supports both"]
    
    LE1 -.->|"Calls"| IOUtil
    LE2 -.->|"Calls"| IOUtil
    LE3 -.->|"Calls"| IOUtil
    BE1 -.->|"Calls"| IOUtil
    BE2 -.->|"Calls"| IOUtil
    BE3 -.->|"Calls"| IOUtil
```

**Nintendo DS formats** (Mods, VX) typically use **little-endian** encoding, which matches the ARM7/ARM9 processors' native byte order in the Nintendo DS.

**Nintendo 3DS formats** (Moflex) use **big-endian** encoding for certain fields, particularly in chunk headers and metadata structures.

**Sources:** [MobiConverter/Program.cs:206-358](), [LibMobiclip/Utils/IOUtil.cs:1-103]()

---

## Method Reference

### ReadS16LE

```csharp
public static short ReadS16LE(byte[] Data, int Offset)
```

Reads a signed 16-bit integer from the specified offset in little-endian byte order.

**Parameters:**
- `Data` - Source byte array
- `Offset` - Starting position in the array

**Returns:** Signed 16-bit integer value

**Sources:** [LibMobiclip/Utils/IOUtil.cs:10-13]()

---

### ReadS16sLE

```csharp
public static short[] ReadS16sLE(byte[] Data, int Offset, int Count)
```

Reads an array of signed 16-bit integers from the specified offset in little-endian byte order.

**Parameters:**
- `Data` - Source byte array
- `Offset` - Starting position in the array
- `Count` - Number of 16-bit integers to read

**Returns:** Array of signed 16-bit integers

**Sources:** [LibMobiclip/Utils/IOUtil.cs:15-23]()

---

### WriteS16LE

```csharp
public static void WriteS16LE(byte[] Data, int Offset, short Value)
```

Writes a signed 16-bit integer to the specified offset in little-endian byte order.

**Parameters:**
- `Data` - Destination byte array
- `Offset` - Starting position in the array
- `Value` - Signed 16-bit integer to write

**Sources:** [LibMobiclip/Utils/IOUtil.cs:25-29]()

---

### WriteS16sLE

```csharp
public static void WriteS16sLE(byte[] Data, int Offset, short[] Values)
```

Writes an array of signed 16-bit integers to the specified offset in little-endian byte order.

**Parameters:**
- `Data` - Destination byte array
- `Offset` - Starting position in the array
- `Values` - Array of signed 16-bit integers to write

**Sources:** [LibMobiclip/Utils/IOUtil.cs:31-37]()

---

### ReadU16LE

```csharp
public static ushort ReadU16LE(byte[] Data, int Offset)
```

Reads an unsigned 16-bit integer from the specified offset in little-endian byte order.

**Parameters:**
- `Data` - Source byte array
- `Offset` - Starting position in the array

**Returns:** Unsigned 16-bit integer value

**Sources:** [LibMobiclip/Utils/IOUtil.cs:39-42]()

---

### WriteU16LE

```csharp
public static void WriteU16LE(byte[] Data, int Offset, ushort Value)
```

Writes an unsigned 16-bit integer to the specified offset in little-endian byte order.

**Parameters:**
- `Data` - Destination byte array
- `Offset` - Starting position in the array
- `Value` - Unsigned 16-bit integer to write

**Sources:** [LibMobiclip/Utils/IOUtil.cs:44-48]()

---

### ReadU16BE

```csharp
public static ushort ReadU16BE(byte[] Data, int Offset)
```

Reads an unsigned 16-bit integer from the specified offset in big-endian byte order.

**Parameters:**
- `Data` - Source byte array
- `Offset` - Starting position in the array

**Returns:** Unsigned 16-bit integer value

**Sources:** [LibMobiclip/Utils/IOUtil.cs:56-59]()

---

### WriteU16BE

```csharp
public static void WriteU16BE(byte[] Data, int Offset, ushort Value)
```

Writes an unsigned 16-bit integer to the specified offset in big-endian byte order.

**Parameters:**
- `Data` - Destination byte array
- `Offset` - Starting position in the array
- `Value` - Unsigned 16-bit integer to write

**Sources:** [LibMobiclip/Utils/IOUtil.cs:50-54]()

---

### ReadU24BE

```csharp
public static uint ReadU24BE(byte[] Data, int Offset)
```

Reads an unsigned 24-bit integer from the specified offset in big-endian byte order. The result is returned as a 32-bit unsigned integer with the upper 8 bits zeroed.

**Parameters:**
- `Data` - Source byte array
- `Offset` - Starting position in the array

**Returns:** Unsigned 32-bit integer containing the 24-bit value

**Sources:** [LibMobiclip/Utils/IOUtil.cs:61-64]()

---

### WriteU24BE

```csharp
public static void WriteU24BE(byte[] Data, int Offset, uint Value)
```

Writes the lower 24 bits of an unsigned integer to the specified offset in big-endian byte order.

**Parameters:**
- `Data` - Destination byte array
- `Offset` - Starting position in the array
- `Value` - Unsigned integer (only lower 24 bits are written)

**Sources:** [LibMobiclip/Utils/IOUtil.cs:66-71]()

---

### ReadU32LE

```csharp
public static uint ReadU32LE(byte[] Data, int Offset)
```

Reads an unsigned 32-bit integer from the specified offset in little-endian byte order.

**Parameters:**
- `Data` - Source byte array
- `Offset` - Starting position in the array

**Returns:** Unsigned 32-bit integer value

**Sources:** [LibMobiclip/Utils/IOUtil.cs:73-76]()

---

### WriteU32LE

```csharp
public static void WriteU32LE(byte[] Data, int Offset, uint Value)
```

Writes an unsigned 32-bit integer to the specified offset in little-endian byte order. Note: The method signature includes `unsafe` but does not use unsafe code.

**Parameters:**
- `Data` - Destination byte array
- `Offset` - Starting position in the array
- `Value` - Unsigned 32-bit integer to write

**Sources:** [LibMobiclip/Utils/IOUtil.cs:78-84]()

---

### ReadU32BE

```csharp
public static uint ReadU32BE(byte[] Data, int Offset)
```

Reads an unsigned 32-bit integer from the specified offset in big-endian byte order.

**Parameters:**
- `Data` - Source byte array
- `Offset` - Starting position in the array

**Returns:** Unsigned 32-bit integer value

**Sources:** [LibMobiclip/Utils/IOUtil.cs:86-89]()

---

### WriteU64BE

```csharp
public static void WriteU64BE(byte[] Data, int Offset, ulong Value)
```

Writes an unsigned 64-bit integer to the specified offset in big-endian byte order.

**Parameters:**
- `Data` - Destination byte array
- `Offset` - Starting position in the array
- `Value` - Unsigned 64-bit integer to write

**Sources:** [LibMobiclip/Utils/IOUtil.cs:91-101]()

---

## Design Considerations

### Performance

All methods use direct array indexing and bitwise operations, avoiding allocations and providing optimal performance for binary parsing operations. The implementation does not use `BitConverter` or `BinaryReader`, likely to avoid dependencies and maintain explicit control over byte ordering.

### Safety

The class does not perform bounds checking. Callers are responsible for ensuring that:
- The `Data` array is not null
- The `Offset` parameter is valid
- Sufficient bytes exist at the offset for the requested operation

This design prioritizes performance over safety, which is acceptable for internal utility code where the calling contexts can guarantee valid inputs.

**Sources:** [LibMobiclip/Utils/IOUtil.cs:1-103]()

---

