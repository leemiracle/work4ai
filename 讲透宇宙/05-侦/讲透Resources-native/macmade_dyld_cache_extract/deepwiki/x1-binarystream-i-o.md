<!-- source: DeepWiki mcp.deepwiki.com · repo macmade/dyld_cache_extract · extra page BinaryStream I/O · fetched 2026-11-16 -->

# BinaryStream I/O

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DCE/include/DCE/BinaryStream.hpp](DCE/include/DCE/BinaryStream.hpp)
- [DCE/source/BinaryStream.cpp](DCE/source/BinaryStream.cpp)

</details>



## Purpose and Scope
`DCE::BinaryStream` provides the foundational low-level binary input/output abstraction used across the entire `libDCE` parsing and extraction engine. It wraps standard C++ file streams (`std::ifstream`) using the PIMPL (Pointer to IMPLementation) idiom to expose typed read operations, explicit endianness conversion (big-endian and little-endian support), fixed-point decoding, null-terminated string extraction, and stream-seeking primitives required to parse Mach-O binaries and dyld shared cache files.

---

## Class Architecture and PIMPL Pattern

The `DCE::BinaryStream` class inherits from `XS::PIMPL::Object< BinaryStream >` [DCE/include/DCE/BinaryStream.hpp:40-41]. Its internal state is isolated within a nested `IMPL` structure defined in the compilation unit [DCE/source/BinaryStream.cpp:39-51]. This `IMPL` structure maintains an active `std::ifstream` file stream handle alongside the target file path string [DCE/source/BinaryStream.cpp:49-50].

```mermaid
classDiagram
    class BinaryStream {
        +BinaryStream()
        +BinaryStream(std::string path)
        +ReadUnsignedChar() uint8_t
        +ReadBigEndianUnsignedInteger() uint32_t
        +ReadLittleEndianUnsignedInteger() uint32_t
        +SeekG(std::streampos pos) std::istream&
        +SeekG(std::streamoff off, std::ios_base::seekdir dir) std::istream&
        +TellG() std::streampos
        +IsGood() bool
    }
    class IMPL {
        +std::ifstream _stream
        +std::string _path
        +IMPL()
        +IMPL(const std::string& path)
    }
    BinaryStream --> IMPل : "contains via XS::PIMPL::Object"
    IMPL --> std_ifstream : "manages"
```
*(Sources: [DCE/include/DCE/BinaryStream.hpp:40-41](), [DCE/source/BinaryStream.cpp:39-51]() )*

---

## Typed Binary Reading Interface

`BinaryStream` exposes typed accessors for primitive integer and character types, allowing parsers to read fixed-width fields directly into native variables without manual casting or buffer management.

### Primitive and Endian-Specific Reads
- **Unsigned and Signed Primitives**: Methods such as `ReadUnsignedChar`, `ReadSignedChar`, `ReadUnsignedShort`, `ReadSignedShort`, `ReadUnsignedInteger`, `ReadSignedInteger`, `ReadUnsignedLong`, and `ReadSignedLong` read standard-width integers directly from the underlying stream [DCE/include/DCE/BinaryStream.hpp:49-66].
- **Endianness Conversion**: To correctly interpret multi-byte architectures within dyld caches and Mach-O files, explicit endianness readers are provided:
  - `ReadBigEndianUnsignedShort` / `ReadLittleEndianUnsignedShort` [DCE/include/DCE/BinaryStream.hpp:54-55]
  - `ReadBigEndianUnsignedInteger` / `ReadLittleEndianUnsignedInteger` [DCE/include/DCE/BinaryStream.hpp:59-60]
  - `ReadBigEndianUnsignedLong` / `ReadLittleEndianUnsignedLong` [DCE/include/DCE/BinaryStream.hpp:64-65]

```mermaid
graph TD
    A["BinaryStream::ReadBigEndianUnsignedInteger"] --> B["Read 4 raw bytes into uint8_t c[4]"]
    B --> C["Cast bytes to uint32_t n1, n2, n3, n4"]
    C --> D["Combine via bitwise shifts: (n1 << 24) | (n2 << 16) | (n3 << 8) | n4"]
    D --> E["Return uint32_t value"]
```
*(Sources: [DCE/include/DCE/BinaryStream.hpp:59-60](), [DCE/source/BinaryStream.cpp:176-203]() )*

### Specialized Readers
- **Fixed-Point Numbers**: `ReadBigEndianFixedPoint` and `ReadLittleEndianFixedPoint` parse fixed-point numeric representations given specified integer and fractional bit lengths [DCE/include/DCE/BinaryStream.hpp:67-68].
- **Strings**: `ReadNULLTerminatedString` reads sequential characters from the stream until a null terminator (`\0`) is encountered [DCE/include/DCE/BinaryStream.hpp:70].

---

## Stream Control and Seeking Utilities

To navigate binary structures and inspect parser error states, `BinaryStream` forwards and adapts standard `std::istream` operations.

### Stream State and Position Queries
- `IsGood`, `IsEOF`, `IsFail`, and `IsBad` expose the underlying stream error and status flags [DCE/include/DCE/BinaryStream.hpp:72-75].
- `TellG` returns the current get pointer position as a `std::streampos` [DCE/include/DCE/BinaryStream.hpp:81].
- `GCount` returns the number of characters extracted by the last unformatted input operation [DCE/include/DCE/BinaryStream.hpp:84].

### Navigation and Buffering
- `SeekG(std::streampos pos)` and `SeekG(std::streamoff off, std::ios_base::seekdir dir)` position the input pointer [DCE/include/DCE/BinaryStream.hpp:97-98].
- `Peek`, `Get`, `Sync`, `PutBack`, and `Unget` provide fine-grained character-level stream manipulation [DCE/include/DCE/BinaryStream.hpp:77-80, 95-96].
- `Read`, `ReadSome`, and overloaded `Get` variants handle block data transfers into character buffers [DCE/include/DCE/BinaryStream.hpp:83-94].

*(Sources: [DCE/include/DCE/BinaryStream.hpp:72-98](), [DCE/source/BinaryStream.cpp:62-248]() )*

---

