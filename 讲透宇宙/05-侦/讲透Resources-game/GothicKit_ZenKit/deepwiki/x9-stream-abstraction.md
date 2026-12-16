<!-- source: DeepWiki mcp.deepwiki.com · repo GothicKit/ZenKit · extra page Stream Abstraction · fetched 2026-11-16 -->

# Stream Abstraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/zenkit/Stream.hh](include/zenkit/Stream.hh)
- [include/zenkit/Vfs.hh](include/zenkit/Vfs.hh)
- [src/Stream.cc](src/Stream.cc)
- [src/Vfs.cc](src/Vfs.cc)
- [tests/TestVfs.cc](tests/TestVfs.cc)
- [tests/samples/basic_zipped.vdf](tests/samples/basic_zipped.vdf)

</details>



The Stream Abstraction layer provides a unified interface for reading from and writing to various data sources in ZenKit. It defines abstract `Read` and `Write` base classes with multiple built-in implementations supporting files, memory buffers, memory-mapped files, and compressed streams. This layer forms the foundation of ZenKit's I/O operations, used extensively by the Archive System ([2.2.1](#2.2.1)), Virtual File System ([2.1.2](#2.1.2)), and all file format parsers.

**Sources:** [include/zenkit/Stream.hh:23-77](), [src/Stream.cc:16-430]()

---

## Core Abstractions

The stream system consists of two primary abstract base classes that define the contract for all I/O operations.

### Read Interface

The `Read` class provides an abstract interface for sequential and seekable reading operations. All read operations return data in little-endian format.

```mermaid
classDiagram
    class Read {
        <<abstract>>
        +read(void* buf, size_t len) size_t*
        +seek(ssize_t off, Whence) void*
        +tell() size_t*
        +eof() bool*
        +read_char() char
        +read_byte() int8_t
        +read_ubyte() uint8_t
        +read_short() int16_t
        +read_ushort() uint16_t
        +read_int() int32_t
        +read_uint() uint32_t
        +read_float() float
        +read_string(size_t) string
        +read_line(bool) string
        +read_vec2() Vec2
        +read_vec3() Vec3
        +read_mat3() Mat3
        +read_mat4() Mat4
        +from(FILE*) unique_ptr~Read~$
        +from(istream*) unique_ptr~Read~$
        +from(byte*, size_t) unique_ptr~Read~$
        +from(vector~byte~*) unique_ptr~Read~$
        +from(vector~byte~) unique_ptr~Read~$
        +from(path) unique_ptr~Read~$
        +from_zipped(unique_ptr~Read~) unique_ptr~Read~$
    }
    
    class ReadFile {
        -FILE* _m_stream
    }
    
    class ReadStream {
        -istream* _m_stream
    }
    
    class ReadMemory {
        -byte* _m_bytes
        -size_t _m_length
        -size_t _m_position
    }
    
    class ReadVector {
        -vector~byte~ _m_vector
    }
    
    class ReadMmap {
        -Mmap _m_mmap
    }
    
    class ReadZipped {
        -unique_ptr~Read~ _m_stream
        -StreamHeader _m_header
        -vector~BlockInfo~ _m_blocks
        -vector~uint8_t~ _m_cache
        -size_t _m_position
        -uint32_t _m_current_block
        +init() bool
    }
    
    Read <|-- ReadFile
    Read <|-- ReadStream
    Read <|-- ReadMemory
    ReadMemory <|-- ReadVector
    ReadMemory <|-- ReadMmap
    Read <|-- ReadZipped
```

**Sources:** [include/zenkit/Stream.hh:77-112](), [src/Stream.cc:213-313](), [src/Stream.cc:501-661]()

#### Core Operations

Four pure virtual methods must be implemented by all `Read` subclasses:

| Method | Description |
|--------|-------------|
| `read(void* buf, size_t len)` | Reads up to `len` bytes into `buf`, returns actual bytes read |
| `seek(ssize_t off, Whence whence)` | Moves the read position relative to `BEG`, `CUR`, or `END` |
| `tell()` | Returns the current read position |
| `eof()` | Returns `true` if at end of stream |

**Sources:** [include/zenkit/Stream.hh:98-101]()

#### Convenience Methods

The `Read` class provides numerous convenience methods for reading typed data. These methods are implemented in terms of the core `read()` operation:

- **Primitives:** `read_char()`, `read_byte()`, `read_ubyte()`, `read_short()`, `read_ushort()`, `read_int()`, `read_uint()`, `read_float()`
- **Strings:** `read_string(size_t len)` reads a fixed-length string, `read_line(bool skipws)` reads until newline
- **Vectors/Matrices:** `read_vec2()`, `read_vec3()`, `read_mat3()`, `read_mat4()` - matrices are automatically transposed during reading

**Sources:** [include/zenkit/Stream.hh:81-94](), [src/Stream.cc:29-116]()

### Write Interface

The `Write` class mirrors `Read` for output operations, writing data in little-endian format.

```mermaid
classDiagram
    class Write {
        <<abstract>>
        +write(void* buf, size_t len) size_t*
        +seek(ssize_t off, Whence) void*
        +tell() size_t*
        +write_char(char) void
        +write_byte(int8_t) void
        +write_ubyte(uint8_t) void
        +write_short(int16_t) void
        +write_ushort(uint16_t) void
        +write_int(int32_t) void
        +write_uint(uint32_t) void
        +write_float(float) void
        +write_string(string_view) void
        +write_string0(string_view) void
        +write_line(string_view) void
        +write_vec2(Vec2) void
        +write_vec3(Vec3) void
        +write_mat3(Mat3) void
        +write_mat4(Mat4) void
        +to(path) unique_ptr~Write~$
        +to(FILE*) unique_ptr~Write~$
        +to(ostream*) unique_ptr~Write~$
        +to(byte*, size_t) unique_ptr~Write~$
        +to(vector~byte~*) unique_ptr~Write~$
    }
    
    class WriteFile {
        -FILE* _m_stream
    }
    
    class WriteStream {
        -ostream* _m_stream
        -bool _m_own
    }
    
    class WriteStatic {
        -byte* _m_bytes
        -size_t _m_length
        -size_t _m_position
    }
    
    class WriteDynamic {
        -vector~byte~* _m_vector
        -size_t _m_position
    }
    
    Write <|-- WriteFile
    Write <|-- WriteStream
    Write <|-- WriteStatic
    Write <|-- WriteDynamic
```

**Sources:** [include/zenkit/Stream.hh:114-143](), [src/Stream.cc:315-428]()

#### Core Operations

Three pure virtual methods must be implemented:

| Method | Description |
|--------|-------------|
| `write(void const* buf, size_t len)` | Writes `len` bytes from `buf`, returns bytes written |
| `seek(ssize_t off, Whence whence)` | Moves the write position |
| `tell()` | Returns the current write position |

**Sources:** [include/zenkit/Stream.hh:134-136]()

---

## Read Implementations

ZenKit provides six built-in `Read` implementations, each optimized for different data sources.

```mermaid
graph TB
    subgraph "Read Factory Methods"
        FromFile["Read::from(FILE*)"]
        FromIStream["Read::from(istream*)"]
        FromMemory["Read::from(byte*, size_t)"]
        FromVector["Read::from(vector&lt;byte&gt;*)"]
        FromVectorOwned["Read::from(vector&lt;byte&gt;)"]
        FromPath["Read::from(path)"]
        FromZipped["Read::from_zipped(unique_ptr&lt;Read&gt;)"]
    end
    
    subgraph "Implementation Classes"
        ReadFile["detail::ReadFile<br/>C FILE* I/O"]
        ReadStream["detail::ReadStream<br/>C++ istream I/O"]
        ReadMemory["detail::ReadMemory<br/>Raw buffer pointer"]
        ReadVector["detail::ReadVector<br/>Owned vector&lt;byte&gt;"]
        ReadMmap["detail::ReadMmap<br/>Memory-mapped file"]
        ReadZipped["detail::ReadZipped<br/>Compressed stream"]
    end
    
    FromFile --> ReadFile
    FromIStream --> ReadStream
    FromMemory --> ReadMemory
    FromVector --> ReadMemory
    FromVectorOwned --> ReadVector
    FromPath --> ReadMmap
    FromZipped --> ReadZipped
    
    ReadVector -.inherits.-> ReadMemory
    ReadMmap -.inherits.-> ReadMemory
```

**Sources:** [src/Stream.cc:431-463](), [src/Stream.cc:664-668]()

### ReadFile and ReadStream

File-based reading using C-style `FILE*` or C++ `std::istream*`:

- **`detail::ReadFile`** - Wraps a `FILE*` pointer, using `fread()`, `fseek()`, `ftell()`, and `feof()`
- **`detail::ReadStream`** - Wraps an `std::istream*`, using stream methods `read()`, `seekg()`, `tellg()`, and `eof()`

Both implementations require the underlying stream to be seekable (e.g., `stdin` is not fully supported).

**Sources:** [src/Stream.cc:213-235](), [src/Stream.cc:237-260](), [src/Stream.cc:431-436]()

### ReadMemory

Memory buffer reading provides zero-copy access to data in RAM:

- **`detail::ReadMemory`** - Base implementation for raw memory buffer reading
- **`detail::ReadVector`** - Extends `ReadMemory` to own a `std::vector<std::byte>`, keeping data alive
- **`detail::ReadMmap`** - Extends `ReadMemory` with a `Mmap` instance for memory-mapped file access

The `ReadMemory` implementation uses `memcpy()` and manual position tracking for efficient buffer access.

**Sources:** [src/Stream.cc:262-292](), [src/Stream.cc:294-301](), [src/Stream.cc:304-312]()

### ReadMmap (Conditional)

When compiled with `_ZK_WITH_MMAP` enabled, `Read::from(std::filesystem::path const&)` creates a memory-mapped file reader instead of loading the entire file into memory. This provides significant performance benefits for large files:

```cpp
// With mmap enabled:
return std::make_unique<detail::ReadMmap>(path);

// Without mmap:
std::vector<std::byte> data {};
std::ifstream stream {path, std::ios::ate | std::ios::binary | std::ios::in};
data.resize(static_cast<size_t>(stream.tellg()));
stream.seekg(0);
stream.read(reinterpret_cast<char*>(data.data()), static_cast<std::streamsize>(data.size()));
return Read::from(std::move(data));
```

**Sources:** [src/Stream.cc:451-462]()

---

## Write Implementations

ZenKit provides four built-in `Write` implementations for different output scenarios.

```mermaid
graph TB
    subgraph "Write Factory Methods"
        ToPath["Write::to(path)"]
        ToFile["Write::to(FILE*)"]
        ToOStream["Write::to(ostream*)"]
        ToStatic["Write::to(byte*, size_t)"]
        ToDynamic["Write::to(vector&lt;byte&gt;*)"]
    end
    
    subgraph "Implementation Classes"
        WriteFile["detail::WriteFile<br/>C FILE* I/O"]
        WriteStream["detail::WriteStream<br/>C++ ostream I/O<br/>Owns ofstream if from path"]
        WriteStatic["detail::WriteStatic<br/>Fixed-size buffer"]
        WriteDynamic["detail::WriteDynamic<br/>Auto-growing vector"]
    end
    
    ToPath --> WriteStream
    ToFile --> WriteFile
    ToOStream --> WriteStream
    ToStatic --> WriteStatic
    ToDynamic --> WriteDynamic
```

**Sources:** [src/Stream.cc:465-483]()

### WriteFile and WriteStream

File-based writing using C or C++ I/O:

- **`detail::WriteFile`** - Wraps a `FILE*`, using `fwrite()`, `fseek()`, and `ftell()`
- **`detail::WriteStream`** - Wraps an `std::ostream*`, using `write()`, `seekp()`, and `tellp()`. When created via `Write::to(path)`, it owns an `std::ofstream` instance with `std::ios::binary | std::ios::out | std::ios::trunc` flags

**Sources:** [src/Stream.cc:315-333](), [src/Stream.cc:335-367](), [src/Stream.cc:465-474]()

### WriteStatic and WriteDynamic

Memory buffer writing for in-memory serialization:

- **`detail::WriteStatic`** - Writes to a pre-allocated fixed-size buffer, clipping writes that exceed capacity
- **`detail::WriteDynamic`** - Writes to a `std::vector<std::byte>*`, automatically growing the vector as needed with exponential capacity doubling (minimum 1024 bytes)

The dynamic writer is commonly used in VFS operations, such as building catalog data before writing to disk.

**Sources:** [src/Stream.cc:369-394](), [src/Stream.cc:396-428](), [src/Vfs.cc:312-314]()

---

## Compressed Streams (ReadZipped)

The `detail::ReadZipped` implementation handles Union's ZippedStream format, used for compressed data in VDF archives when the volume flag is `0xA0`.

### ZippedStream Format

ZippedStream stores data as independently compressed blocks, allowing random access without decompressing the entire file:

```mermaid
graph TB
    subgraph "ZippedStream Layout"
        Header["Stream Header<br/>Length (4 bytes)<br/>BlockSize (4 bytes)<br/>BlocksCount (4 bytes)"]
        
        Block1["Block 0 Header<br/>LengthSource (4)<br/>LengthCompressed (4)<br/>BlockSize (4)"]
        Data1["Block 0 Data<br/>(compressed bytes)"]
        
        Block2["Block 1 Header<br/>LengthSource (4)<br/>LengthCompressed (4)<br/>BlockSize (4)"]
        Data2["Block 1 Data<br/>(compressed bytes)"]
        
        BlockN["Block N-1 Header<br/>LengthSource (4)<br/>LengthCompressed (4)<br/>BlockSize (4)"]
        DataN["Block N-1 Data<br/>(compressed bytes)"]
    end
    
    Header --> Block1
    Block1 --> Data1
    Data1 --> Block2
    Block2 --> Data2
    Data2 --> BlockN
    BlockN --> DataN
```

**Sources:** [src/Stream.cc:488-500](), [src/Vfs.cc:263-270]()

### Implementation Details

The `ReadZipped` class wraps another `Read` stream and provides transparent decompression:

| Component | Description |
|-----------|-------------|
| **Stream Header** | Contains uncompressed size, block size (typically 8192 bytes), and block count |
| **Block Headers** | Interleaved with data; each header specifies source (uncompressed) and compressed sizes |
| **Block Cache** | Single-block cache storing the most recently decompressed block |
| **Validation** | `init()` validates that `blocks_count == ceil(length / block_size)` to reject non-ZippedStream data |

The implementation scans all block headers during initialization to record each block's compressed data offset, then decompresses blocks on-demand during `read()`:

```cpp
bool cache_block(uint32_t idx) {
    if (idx >= _m_blocks.size()) return false;
    
    BlockInfo& blk = _m_blocks[idx];
    _m_stream->seek(blk.offset, Whence::BEG);
    std::vector<uint8_t> cmp_data(blk.len_cmp);
    if (_m_stream->read(cmp_data.data(), blk.len_cmp) != blk.len_cmp) return false;
    
    _m_cache.resize(blk.len_src);
    mz_ulong out_len = static_cast<mz_ulong>(blk.len_src);
    int res = mz_uncompress(_m_cache.data(), &out_len, cmp_data.data(), static_cast<mz_ulong>(blk.len_cmp));
    
    if (res != MZ_OK) return false;
    
    _m_cache_idx = idx;
    _m_cache_valid = true;
    return true;
}
```

**Sources:** [src/Stream.cc:501-661](), [src/Stream.cc:642-660]()

### Usage in VFS

The VFS system uses `ReadZipped` for files in compressed VDF archives. When a file descriptor has `zipped = true`, `VfsNode::open_read()` wraps the raw memory stream:

```cpp
std::unique_ptr<Read> VfsNode::open_read() const {
    auto fd = std::get<VfsFileDescriptor>(_m_data);
    auto reader = Read::from(fd.memory, fd.size);
    
    #ifdef _ZK_WITH_ZIPPED_VDF
    if (fd.zipped) {
        auto zipped = Read::from_zipped(std::move(reader));
        if (zipped != nullptr) {
            return zipped;
        }
        
        // ZippedStream header validation failed (e.g. raw Ogg Vorbis audio).
        // Fall back to raw data using the catalog entry size.
        return Read::from(fd.memory, fd.raw_size);
    }
    #endif
    
    return reader;
}
```

This approach handles edge cases where audio files (`.WAV`, `.OGG`) are stored uncompressed even in compressed VDFs, following Union's convention.

**Sources:** [src/Vfs.cc:126-144](), [src/Vfs.cc:255-261]()

---

## Usage Patterns

### Reading from Different Sources

The factory methods provide a consistent interface regardless of data source:

```cpp
// From filesystem path (memory-mapped if enabled, otherwise loads to memory)
auto reader = Read::from("data/WORLD.ZEN");

// From C FILE*
FILE* f = fopen("data.bin", "rb");
auto reader = Read::from(f);

// From C++ stream
std::ifstream stream("data.bin", std::ios::binary);
auto reader = Read::from(&stream);

// From memory buffer (non-owning)
std::byte* buffer = ...;
size_t size = ...;
auto reader = Read::from(buffer, size);

// From memory buffer (owning)
std::vector<std::byte> data = ...;
auto reader = Read::from(std::move(data));

// From compressed stream
auto base = Read::from("file.dat");
auto reader = Read::from_zipped(std::move(base));
```

**Sources:** [include/zenkit/Stream.hh:106-112](), [src/Stream.cc:431-468]()

### Writing to Different Targets

Similar patterns apply for writing:

```cpp
// To filesystem path
auto writer = Write::to("output.vdf");

// To C FILE*
FILE* f = fopen("output.bin", "wb");
auto writer = Write::to(f);

// To C++ stream
std::ofstream stream("output.bin", std::ios::binary);
auto writer = Write::to(&stream);

// To fixed buffer
std::byte buffer[1024];
auto writer = Write::to(buffer, sizeof(buffer));

// To dynamic buffer
std::vector<std::byte> data;
auto writer = Write::to(&data);
```

**Sources:** [include/zenkit/Stream.hh:138-142](), [src/Stream.cc:465-483]()

### Typical Read Operations

Reading typed data is straightforward:

```cpp
auto r = Read::from("data.bin");

// Primitives
uint32_t magic = r->read_uint();
float value = r->read_float();

// Strings
std::string name = r->read_string(64);  // Fixed length
std::string line = r->read_line(true);  // Until newline, skip whitespace

// Vectors and matrices
Vec3 position = r->read_vec3();
Mat4 transform = r->read_mat4();  // Automatically transposed

// Raw binary data
std::vector<std::byte> chunk(256);
r->read(chunk.data(), chunk.size());

// Seeking
r->seek(100, Whence::BEG);  // Absolute position
r->seek(10, Whence::CUR);   // Relative to current
r->seek(-8, Whence::END);   // Relative to end
```

**Sources:** [src/Stream.cc:29-116]()

### Integration with Archive System

The Stream Abstraction is fundamental to the Archive System. `ReadArchive` and `WriteArchive` accept `Read*` and `Write*` pointers, allowing archives to be read from any source:

```cpp
// Read archive from VDF file
auto vfs = Vfs {};
vfs.mount_disk("WORLD.VDF");
auto node = vfs.find("NEWWORLD.ZEN");
auto reader = node->open_read();  // Returns appropriate Read implementation
auto archive = ReadArchive::from(reader.get());
```

**Sources:** [src/Vfs.cc:126-144]()

---

## Whence Enumeration

The `Whence` enum controls seek behavior, mirroring standard POSIX semantics:

| Value | Description | Standard Equivalent |
|-------|-------------|-------------------|
| `Whence::BEG` | Seek from beginning | `SEEK_SET` / `std::ios::beg` |
| `Whence::CUR` | Seek from current position | `SEEK_CUR` / `std::ios::cur` |
| `Whence::END` | Seek from end | `SEEK_END` / `std::ios::end` |

Internal conversion tables map these values to platform-specific constants:

```cpp
constexpr int INTO_C_WHENCE[] = {
    SEEK_SET,
    SEEK_CUR,
    SEEK_END,
};

constexpr std::ios::seekdir INTO_CXX_WHENCE[] = {
    std::ios::beg,
    std::ios::cur,
    std::ios::end,
};
```

**Sources:** [include/zenkit/Stream.hh:21](), [src/Stream.cc:183-193]()

---

## Build Configuration

Stream behavior depends on compile-time flags:

| Flag | Effect |
|------|--------|
| `_ZK_WITH_MMAP` | Enables memory-mapped file reading via `ReadMmap` |
| `_ZK_WITH_ZIPPED_VDF` | Enables compressed stream support via `ReadZipped` |

Without these flags, ZenKit falls back to traditional I/O methods or disables compression support entirely.

**Sources:** [src/Stream.cc:11](), [src/Stream.cc:303](), [src/Stream.cc:451-462](), [src/Stream.cc:486]()

---

