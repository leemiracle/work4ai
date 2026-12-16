<!-- source: DeepWiki mcp.deepwiki.com · repo GothicKit/ZenKit · extra page Virtual File System · fetched 2026-11-16 -->

# Virtual File System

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



The Virtual File System (VFS) provides unified access to Gothic game data stored in VDF archives and host filesystem directories. It implements an in-memory hierarchical file tree that aggregates multiple data sources, handles file conflicts via configurable overwrite policies, and abstracts away the differences between archived and native files. The VFS serves as the primary entry point for accessing game assets in ZenKit.

For information about the underlying stream abstraction used by the VFS, see [Stream Abstraction](#2.1.1).

**Sources:** [include/zenkit/Vfs.hh:103-220](), [src/Vfs.cc:22-734]()

## System Architecture

```mermaid
graph TB
    subgraph ClientCode["Client Code"]
        App["Application"]
    end
    
    subgraph VfsCore["VFS Core Classes"]
        Vfs["Vfs<br/>Root management<br/>Mounting operations"]
        VfsNode["VfsNode<br/>File/directory node<br/>Hierarchical structure"]
        VfsFileDescriptor["VfsFileDescriptor<br/>Raw file data<br/>Reference counting"]
    end
    
    subgraph Sources["Data Sources"]
        VDFFile["VDF Archives<br/>(.vdf files)"]
        HostDir["Host Directories<br/>Native filesystem"]
        MemBuf["Memory Buffers<br/>Programmatic data"]
    end
    
    subgraph Storage["Internal Storage"]
        DataOwned["_m_data<br/>std::vector<std::unique_ptr<std::byte[]>>"]
        DataMapped["_m_data_mapped<br/>std::vector<Mmap>"]
    end
    
    App -->|"mount_disk()"| Vfs
    App -->|"mount_host()"| Vfs
    App -->|"resolve()/find()"| Vfs
    App -->|"open_read()"| VfsNode
    
    Vfs -->|contains| VfsNode
    VfsNode -->|references| VfsFileDescriptor
    
    VDFFile -->|parsed by| Vfs
    HostDir -->|traversed by| Vfs
    MemBuf -->|mounted via| Vfs
    
    VfsFileDescriptor -->|points to| DataOwned
    VfsFileDescriptor -->|points to| DataMapped
    
    VfsNode -->|"returns Read*"| ReadMemory["Read*<br/>Stream interface"]
```

**Sources:** [include/zenkit/Vfs.hh:105-220](), [src/Vfs.cc:174-733]()

## Core Classes

### VfsNode

`VfsNode` represents a single entry in the virtual file tree. Each node is either a directory (containing child nodes) or a file (containing a file descriptor). Nodes are stored in a case-insensitive sorted set using `VfsNodeComparator`.

```mermaid
classDiagram
    class VfsNode {
        -string _m_name
        -time_t _m_time
        -variant~ChildContainer,VfsFileDescriptor~ _m_data
        +VfsNodeType type()
        +string name()
        +time_t time()
        +ChildContainer children()
        +VfsNode* child(string_view)
        +VfsNode* create(VfsNode)
        +bool remove(string_view)
        +unique_ptr~Read~ open_read()
        +static VfsNode directory(string_view)
        +static VfsNode file(string_view, VfsFileDescriptor)
    }
    
    class VfsFileDescriptor {
        +byte* memory
        +size_t size
        +size_t raw_size
        +bool zipped
        -size_t* refcnt
    }
    
    class VfsNodeComparator {
        +bool operator()(VfsNode, VfsNode)
        +bool operator()(VfsNode, string_view)
        +bool operator()(string_view, VfsNode)
    }
    
    VfsNode --> VfsFileDescriptor : contains (if file)
    VfsNode ..> VfsNodeComparator : sorted by
```

| Member | Description |
|--------|-------------|
| `_m_name` | Node name (case-preserving) |
| `_m_time` | Timestamp (DOS format for VDF entries) |
| `_m_data` | Either `ChildContainer` (directory) or `VfsFileDescriptor` (file) |

**Key behaviors:**
- **Case-insensitive matching:** Node lookup uses `iequals` and `icompare` for case-insensitive name matching [src/Vfs.cc:60-70]()
- **Trailing whitespace trimming:** Node names are trimmed when searching to handle VDF padding [src/Vfs.cc:81-95]()
- **Factory methods:** Static `directory()` and `file()` methods construct nodes [src/Vfs.cc:146-160]()

**Sources:** [include/zenkit/Vfs.hh:53-94](), [src/Vfs.cc:60-173]()

### VfsFileDescriptor

`VfsFileDescriptor` wraps raw file data with reference counting for shared ownership. Files from VDF archives point directly into the archive's memory buffer, avoiding copies.

```mermaid
graph LR
    subgraph Descriptor["VfsFileDescriptor"]
        MemPtr["memory: byte*"]
        Size["size: size_t"]
        RawSize["raw_size: size_t"]
        Zipped["zipped: bool"]
        RefCnt["refcnt: size_t*"]
    end
    
    subgraph Storage["Backing Storage"]
        VDFBuf["VDF Archive Buffer"]
        HostBuf["Host File Buffer"]
        ProgBuf["Programmatic Buffer"]
    end
    
    MemPtr -->|points to| VDFBuf
    MemPtr -->|points to| HostBuf
    MemPtr -->|points to| ProgBuf
    
    RefCnt -->|null if non-owning| None["(no dealloc)"]
    RefCnt -->|"ptr if owning"| Count["Reference Count"]
```

| Field | Purpose |
|-------|---------|
| `memory` | Pointer to raw file data |
| `size` | Size of accessible data (may be smaller than `raw_size` for zipped files) |
| `raw_size` | Original uncompressed size from VDF catalog |
| `zipped` | Whether data is stored as ZippedStream blocks |
| `refcnt` | Shared reference count (null for non-owned data) |

**Reference counting logic:**
- Constructor with `del=true` allocates `refcnt` and initializes to 1 [src/Vfs.cc:41-42]()
- Copy constructor increments reference count [src/Vfs.cc:44-48]()
- Destructor decrements and deallocates when count reaches zero [src/Vfs.cc:50-58]()

**Sources:** [include/zenkit/Vfs.hh:39-51](), [src/Vfs.cc:41-58]()

### Vfs Class

The `Vfs` class manages the root directory and provides mounting, resolution, and file access operations.

```mermaid
graph TB
    subgraph VfsState["Vfs Internal State"]
        Root["_m_root: VfsNode<br/>(root directory '/')"]
        Data["_m_data: vector&lt;unique_ptr&lt;byte[]&gt;&gt;<br/>(owned buffers)"]
        DataMapped["_m_data_mapped: vector&lt;Mmap&gt;<br/>(memory-mapped files)"]
    end
    
    subgraph Operations["Primary Operations"]
        Mount["mount(VfsNode, path)<br/>Merge node into tree"]
        MountDisk["mount_disk(path)<br/>Load VDF archive"]
        MountHost["mount_host(path, parent)<br/>Load filesystem dir"]
        Resolve["resolve(path)<br/>Navigate by path"]
        Find["find(name)<br/>Search entire tree"]
        Mkdir["mkdir(path)<br/>Create directories"]
        Remove["remove(path)<br/>Delete node"]
    end
    
    Root -.->|operates on| Operations
    Data -.->|stores data for| Root
    DataMapped -.->|stores data for| Root
```

**Sources:** [include/zenkit/Vfs.hh:105-220](), [src/Vfs.cc:174-733]()

## Mounting Operations

### mount_disk: Loading VDF Archives

The `mount_disk` method loads a VDF archive from a file path or memory buffer. VDF archives use a TAR-like structure with a central catalog and file data stored sequentially.

**VDF Archive Structure:**

```mermaid
graph TB
    subgraph Header["VDF Header (288 bytes)"]
        Comment["Comment (256 bytes)<br/>Null-padded"]
        Signature["Signature (16 bytes)<br/>Version identifier"]
        EntryCount["Entry Count (4)<br/>Total entries"]
        FileCount["File Count (4)<br/>Non-directory entries"]
        Timestamp["Timestamp (4)<br/>DOS format"]
        DataSize["Data Size (4)<br/>Total archive size"]
        CatalogOffset["Catalog Offset (4)<br/>Start of catalog"]
        VolumeFlags["Volume Flags (4)<br/>0x50=normal, 0xA0=zipped"]
    end
    
    subgraph Catalog["Catalog (80 bytes per entry)"]
        EntryName["Name (64 bytes)<br/>Space-padded"]
        EntryOffset["Offset (4)<br/>Data location or child index"]
        EntrySize["Size (4)<br/>Uncompressed size"]
        EntryType["Type (4)<br/>Flags: dir, last, etc."]
        EntryAttr["Attributes (4)<br/>Reserved"]
    end
    
    subgraph FileData["File Data Region"]
        File1["File 1 Data"]
        File2["File 2 Data"]
        FileN["File N Data"]
    end
    
    Header -->|at offset 0| Catalog
    Catalog -->|entries point to| FileData
```

**VDF Signatures:**

| Signature | Game Version | Hex Representation |
|-----------|--------------|-------------------|
| `PSVDSC_V2.00\r\n\r\n` | Gothic 1 | 0x0D0A0D0A ending |
| `PSVDSC_V2.00\n\r\n\r` | Gothic 2 | 0x0A0D0A0D ending |
| `PSVDSC_V2.00\x1A\x1A\x1A\x1A` | VDFS Tool | 0x1A repeated |

**Volume Flags:**

| Flag | Value | Description |
|------|-------|-------------|
| `VFS_VOLUME_FLAG_NORMAL` | 0x50 (80) | Uncompressed file data |
| `VFS_VOLUME_FLAG_ZIPPED` | 0xA0 (160) | ZippedStream compressed data |

**Catalog Entry Type Flags:**

| Bit | Mask | Meaning |
|-----|------|---------|
| 31 | 0x80000000 | Directory entry |
| 30 | 0x40000000 | Last child in parent |

**Sources:** [src/Vfs.cc:23-32](), [src/Vfs.cc:406-444](), [src/Vfs.cc:584-733]()

**Loading Process:**

```mermaid
flowchart TD
    Start["mount_disk(path)"] --> LoadFile["Load file to memory<br/>(mmap or buffer)"]
    LoadFile --> ReadHeader["Read VDF header<br/>(288 bytes)"]
    ReadHeader --> ValidateSig["Validate signature<br/>G1/G2/VDFSTool"]
    ValidateSig -->|Invalid| ThrowError["throw VfsBrokenDiskError"]
    ValidateSig -->|Valid| CheckFlags["Check volume_flags"]
    CheckFlags -->|0x50| SetNormal["zipped = false"]
    CheckFlags -->|0xA0| SetZipped["zipped = true<br/>(requires ZK_ENABLE_ZIPPED_VDF)"]
    CheckFlags -->|Other| LogWarn["Log warning<br/>assume uncompressed"]
    SetNormal --> ParseCatalog["Seek to catalog_offset"]
    SetZipped --> ParseCatalog
    LogWarn --> ParseCatalog
    ParseCatalog --> LoadEntry["Load catalog entry<br/>(80 bytes)"]
    LoadEntry --> CheckType["Check entry type"]
    CheckType -->|Directory| CreateDir["Create/merge directory<br/>recurse for children"]
    CheckType -->|File| CreateFile["Create VfsNode::file<br/>VfsFileDescriptor"]
    CreateFile --> CheckLast["Last child?<br/>(type & 0x40000000)"]
    CreateDir --> CheckLast
    CheckLast -->|No| LoadEntry
    CheckLast -->|Yes| MergeTree["Merge into _m_root<br/>apply VfsOverwriteBehavior"]
    MergeTree --> Done["Complete"]
```

**Sources:** [src/Vfs.cc:406-444](), [src/Vfs.cc:584-733]()

**Entry type interpretation:**

```cpp
// From src/Vfs.cc:646-647
bool dir = (e_type & 0x80000000) != 0;
bool last = (e_type & 0x40000000) != 0;
```

**Sources:** [src/Vfs.cc:627-728]()

### mount_host: Loading Host Directories

The `mount_host` method recursively traverses a host filesystem directory and mounts its contents into the VFS tree.

```mermaid
flowchart TD
    Start["mount_host(sourcePath, mountPoint)"] --> CreateRoot["Create root VfsNode<br/>with directory name"]
    CreateRoot --> TraverseDir["Traverse directory<br/>filesystem::directory_iterator"]
    TraverseDir --> CheckEntry["For each entry"]
    CheckEntry --> IsDir{"Is directory?"}
    IsDir -->|Yes| CreateDirNode["Create VfsNode::directory<br/>with timestamp"]
    IsDir -->|No| LoadFile["Load file to buffer"]
    CreateDirNode --> RecurseDir["Recursively traverse<br/>load_directory(newNode, path)"]
    LoadFile --> CheckSize{"file_size > 0?"}
    CheckSize -->|No| Skip["Skip empty file"]
    CheckSize -->|Yes| CreateMemMap["Create Mmap or buffer<br/>(ZK_WITH_MMAP)"]
    CreateMemMap --> CreateFileNode["Create VfsNode::file<br/>with VfsFileDescriptor"]
    RecurseDir --> AddToParent["Add to parent node"]
    CreateFileNode --> AddToParent
    AddToParent --> CheckDone{"More entries?"}
    CheckDone -->|Yes| CheckEntry
    CheckDone -->|No| MountChildren["Mount root's children<br/>to mountPoint"]
    Skip --> CheckDone
    MountChildren --> Done["Complete"]
```

**Memory-mapped vs. buffered loading:**

| Build Flag | Enabled | Disabled |
|------------|---------|----------|
| `ZK_WITH_MMAP` | Uses `Mmap` for zero-copy access | Reads file into `std::byte[]` buffer |
| Storage | `_m_data_mapped` vector | `_m_data` vector |
| Performance | Fast, no copy | Slower, full copy |

**Sources:** [src/Vfs.cc:540-582]()

### mount: Merging Nodes

The `mount` method merges a `VfsNode` subtree into an existing parent path, handling conflicts according to `VfsOverwriteBehavior`.

**Overwrite Behaviors:**

| Behavior | Effect |
|----------|--------|
| `NONE` | Keep existing nodes, skip conflicts |
| `ALL` | Replace all conflicting nodes |
| `NEWER` | Replace only if source timestamp is newer |
| `OLDER` | Replace only if source timestamp is older |

**Merge Algorithm:**

```mermaid
flowchart TD
    Start["mount(node, parent, overwrite)"] --> ResolveParent["Resolve parent path<br/>to VfsNode*"]
    ResolveParent -->|Not found| ThrowNotFound["throw VfsNotFoundError"]
    ResolveParent -->|Found| CheckParentType{"Parent is directory?"}
    CheckParentType -->|No| ThrowExists["throw VfsFileExistsError"]
    CheckParentType -->|Yes| InitStacks["Initialize BFS stacks<br/>sourceTree, destTree"]
    InitStacks --> PopSource["Pop source node"]
    PopSource --> FindExisting["Find existing child<br/>with same name"]
    FindExisting -->|Not found| CreateNew["Create new child<br/>dest->create(source)"]
    FindExisting -->|Found| CheckTypes{"Both same type?"}
    CheckTypes -->|"Both dirs"| MergeDirs["Push all source children<br/>to sourceTree with existing"]
    CheckTypes -->|"Either file"| CheckOverwrite["Apply VfsOverwriteBehavior"]
    CheckOverwrite -->|"Keep existing"| Continue
    CheckOverwrite -->|"Replace"| RemoveCreate["dest->remove(name)<br/>dest->create(source)"]
    CreateNew --> CheckEmpty{"sourceTree empty?"}
    MergeDirs --> CheckEmpty
    Continue --> CheckEmpty
    RemoveCreate --> CheckEmpty
    CheckEmpty -->|No| PopSource
    CheckEmpty -->|Yes| Done["Complete"]
```

**Timestamp comparison for `NEWER`/`OLDER`:**

```cpp
// From src/Vfs.cc:482-487
case VfsOverwriteBehavior::NEWER:
    if (existing->time() <= source->time()) continue;
    break;
case VfsOverwriteBehavior::OLDER:
    if (existing->time() >= source->time()) continue;
    break;
```

**Sources:** [src/Vfs.cc:450-500]()

## File Access Operations

### resolve: Path-based Lookup

`resolve` navigates the VFS tree following a Unix-style path (e.g., `/DATA/TEXTURES/STONE.TEX`).

```mermaid
flowchart TD
    Start["resolve(path)"] --> InitContext["context = &_m_root"]
    InitContext --> CheckEmpty{"path empty?"}
    CheckEmpty -->|Yes| ReturnContext["return context"]
    CheckEmpty -->|No| FindSlash["Find next '/' in path"]
    FindSlash -->|"At start"| SkipSlash["Skip leading slash<br/>path = path.substr(1)"]
    FindSlash -->|"In middle"| ExtractName["name = path.substr(0, next)"]
    SkipSlash --> CheckEmpty
    ExtractName --> ChildLookup["context = context->child(name)"]
    ChildLookup -->|"Not found"| ReturnNull["return nullptr"]
    ChildLookup -->|"Found"| CheckMore{"More path components?"}
    CheckMore -->|No| ReturnContext
    CheckMore -->|Yes| AdvancePath["path = path.substr(next + 1)"]
    AdvancePath --> CheckEmpty
```

**Path semantics:**
- Leading slashes are ignored: `/TEXTURES` == `TEXTURES`
- Case-insensitive: `textures` == `TEXTURES` == `TeXtUrEs`
- Trailing whitespace is trimmed in node names [src/Vfs.cc:81-95]()
- Empty path or "/" returns root node [tests/TestVfs.cc:57-58]()

**Sources:** [src/Vfs.cc:176-195]()

### find: Name-based Search

`find` performs a breadth-first search across the entire tree to locate the first node with a matching name, regardless of path.

```mermaid
flowchart TD
    Start["find(name)"] --> InitStack["Initialize stack<br/>with _m_root"]
    InitStack --> PopNode["Pop node from stack"]
    PopNode --> CheckChild["Check if node has<br/>child named 'name'"]
    CheckChild -->|"Found"| ReturnChild["return child"]
    CheckChild -->|"Not found"| PushChildren["Push all directory children<br/>to stack"]
    PushChildren --> CheckStackEmpty{"Stack empty?"}
    CheckStackEmpty -->|No| PopNode
    CheckStackEmpty -->|Yes| ReturnNull["return nullptr"]
```

**Search characteristics:**
- Breadth-first traversal ensures shallow matches found first
- Case-insensitive name matching
- Only searches directory children, not files
- Returns first match, not all matches

**Sources:** [src/Vfs.cc:197-215]()

### open_read: Opening Files

`VfsNode::open_read()` creates a `Read` stream for accessing file contents. For zipped VDF files, it automatically wraps the reader with `ReadZipped` for transparent decompression.

```mermaid
flowchart TD
    Start["node->open_read()"] --> GetDescriptor["Get VfsFileDescriptor<br/>from _m_data"]
    GetDescriptor --> CreateReader["Create Read::from<br/>(fd.memory, fd.size)"]
    CreateReader --> CheckZipped{"fd.zipped?"}
    CheckZipped -->|No| ReturnDirect["return reader"]
    CheckZipped -->|Yes| WrapZipped["reader = Read::from_zipped(reader)"]
    WrapZipped --> CheckValid{"reader != nullptr?"}
    CheckValid -->|Yes| ReturnZipped["return reader"]
    CheckValid -->|No| UseFallback["Create fallback reader<br/>Read::from(fd.memory, fd.raw_size)"]
    UseFallback --> ReturnFallback["return fallback<br/>(raw data, no decompression)"]
```

**Zipped file handling:**
- When `ZK_WITH_ZIPPED_VDF` is enabled and `fd.zipped=true`, wraps reader with `ReadZipped` [src/Vfs.cc:130-134]()
- `ReadZipped::init()` validates ZippedStream header [src/Stream.cc:573-615]()
- If validation fails (e.g., raw Ogg Vorbis files), falls back to raw data [src/Vfs.cc:138-139]()
- Fallback uses `fd.raw_size` from catalog entry, not compressed size [src/Vfs.cc:139]()

**Sources:** [src/Vfs.cc:126-144](), [src/Stream.cc:501-669]()

## VDF Compression (ZippedStream)

When `ZK_ENABLE_ZIPPED_VDF` is enabled, ZenKit supports compressed VDF archives using Union's ZippedStream format. Compression is applied per-file, not to the entire archive.

### ZippedStream Format

```mermaid
graph TB
    subgraph StreamHeader["Stream Header (12 bytes)"]
        Length["Length (4)<br/>Uncompressed size"]
        BlockSize["BlockSize (4)<br/>Typically 8192"]
        BlocksCount["BlocksCount (4)<br/>Number of blocks"]
    end
    
    subgraph Block1["Block 1"]
        B1Header["Block Header (12)<br/>LengthSource (4)<br/>LengthCompressed (4)<br/>BlockSize (4)"]
        B1Data["Compressed Data<br/>(LengthCompressed bytes)<br/>zlib deflate"]
    end
    
    subgraph Block2["Block 2"]
        B2Header["Block Header (12)"]
        B2Data["Compressed Data"]
    end
    
    subgraph BlockN["Block N"]
        BNHeader["Block Header (12)"]
        BNData["Compressed Data"]
    end
    
    StreamHeader --> Block1
    Block1 --> Block2
    Block2 -.->|...| BlockN
```

**Block structure:**
- Each block is independently zlib-compressed [src/Stream.cc:652-653]()
- Block headers and data are interleaved [src/Vfs.cc:265-270]()
- Default block size: 8192 bytes [src/Vfs.cc:253]()

**Sources:** [src/Vfs.cc:251-300](), [src/Stream.cc:486-669]()

### Reading Compressed Files

The `ReadZipped` class implements on-demand decompression with block caching.

```mermaid
stateDiagram-v2
    [*] --> Init: from_zipped(reader)
    Init --> ValidateHeader: Read 12-byte header
    ValidateHeader --> ScanBlocks: Validate counts
    ScanBlocks --> Ready: Build block offset table
    
    Ready --> ReadBlock: read(buf, len)
    ReadBlock --> CheckCache: Block in cache?
    CheckCache --> DecompressBlock: No
    CheckCache --> CopyFromCache: Yes
    DecompressBlock --> CopyFromCache: zlib decompress
    CopyFromCache --> CheckMore: Bytes copied
    CheckMore --> ReadBlock: More data needed
    CheckMore --> Complete: Done
    Complete --> [*]
```

**Validation rules:**
- `blocks_count` must match `ceil(length / block_size)` [src/Stream.cc:591-596]()
- Zero `block_size` or `blocks_count` is invalid [src/Stream.cc:581-586]()
- Returns `nullptr` if validation fails (allows fallback to raw data) [src/Stream.cc:664-667]()

**Sources:** [src/Stream.cc:501-669]()

### Writing Compressed VDFs

The `Vfs::save_compressed` method creates compressed VDF archives. Audio files (`.WAV`, `.OGG`) are stored uncompressed to avoid quality loss.

```mermaid
flowchart TD
    Start["save_compressed(w, version)"] --> IterateFiles["Iterate all files in tree"]
    IterateFiles --> GetFileData["Read file data to buffer"]
    GetFileData --> CheckExt{"Extension?"}
    CheckExt -->|".wav or .ogg"| WriteRaw["Write raw data<br/>(no compression)"]
    CheckExt -->|"Other"| WriteZipped["vfs_write_zipped(w, data, size)"]
    WriteZipped --> CalcBlocks["blocks = ceil(size / 8192)"]
    CalcBlocks --> WriteStreamHeader["Write stream header<br/>Length, BlockSize, BlocksCount"]
    WriteStreamHeader --> CompressBlock["For each block:<br/>compress with mz_compress"]
    CompressBlock --> WriteBlockHeader["Write block header<br/>LengthSource, LengthCompressed, BlockSize"]
    WriteBlockHeader --> WriteBlockData["Write compressed data"]
    WriteBlockData --> CheckMoreBlocks{"More blocks?"}
    CheckMoreBlocks -->|Yes| CompressBlock
    CheckMoreBlocks -->|No| UpdateCatalog["Update catalog entry"]
    WriteRaw --> UpdateCatalog
    UpdateCatalog --> CheckMoreFiles{"More files?"}
    CheckMoreFiles -->|Yes| IterateFiles
    CheckMoreFiles -->|No| WriteHeader["Write VDF header<br/>with flag 0xA0"]
    WriteHeader --> Done["Complete"]
```

**File size in catalog:**
- Catalog `Size` field always stores uncompressed size [src/Vfs.cc:345]()
- For zipped files, `Offset` points to ZippedStream header
- Actual compressed size is determined by summing block `LengthCompressed` values

**Sources:** [src/Vfs.cc:257-261](), [src/Vfs.cc:302-304](), [src/Vfs.cc:348-356]()

## Directory Management

### mkdir: Creating Directories

`mkdir` creates all missing directories in a path, similar to `mkdir -p` in Unix.

```mermaid
flowchart TD
    Start["mkdir(path)"] --> InitContext["context = &_m_root"]
    InitContext --> CheckEmpty{"path empty?"}
    CheckEmpty -->|Yes| Return["return *context"]
    CheckEmpty -->|No| ParseSegment["Extract next segment<br/>up to '/'"]
    ParseSegment --> FindChild["child = context->child(name)"]
    FindChild -->|"Not found"| CreateDir["Create VfsNode::directory<br/>with current timestamp"]
    FindChild -->|"Found directory"| UseExisting["context = child"]
    FindChild -->|"Found file"| ThrowExists["throw VfsFileExistsError"]
    CreateDir --> AddToParent["context = context->create(node)"]
    AddToParent --> CheckMore{"More segments?"}
    UseExisting --> CheckMore
    CheckMore -->|Yes| ParseSegment
    CheckMore -->|No| Return
```

**Timestamp handling:**
- New directories use `std::chrono::system_clock::now()` [src/Vfs.cc:516]()
- Converted to `time_t` via `to_time_t()` [src/Vfs.cc:516]()

**Sources:** [src/Vfs.cc:502-528]()

### remove: Deleting Nodes

`remove` deletes a file or directory at the given path.

```mermaid
flowchart TD
    Start["remove(path)"] --> ParsePath["Split path into<br/>parent and name"]
    ParsePath --> FindParent["Resolve parent path"]
    FindParent -->|"Not found"| ReturnFalse["return false"]
    FindParent -->|"Found"| RemoveChild["parent->remove(name)"]
    RemoveChild --> ReturnResult["return result<br/>(true if existed)"]
```

**Path parsing:**
- `path.rfind('/')` finds last slash [src/Vfs.cc:531]()
- Parent: `path.substr(0, lastSlash)` [src/Vfs.cc:532]()
- Child: `path.substr(lastSlash + 1)` [src/Vfs.cc:533]()

**Sources:** [src/Vfs.cc:530-538]()

## Saving VDF Archives

The `save` method writes the VFS tree to a VDF archive. The process generates a catalog and writes file data sequentially.

```mermaid
flowchart TD
    Start["save(w, version, unix_t)"] --> WriteSpacing["Seek past header + catalog<br/>(288 + count*80 bytes)"]
    WriteSpacing --> TraverseTree["Recursive traversal<br/>write_node(&_m_root)"]
    TraverseTree --> ProcessNode["For each child node"]
    ProcessNode --> WriteName["Write name to catalog<br/>(64 bytes, space-padded)"]
    WriteName --> CheckType{"Node type?"}
    CheckType -->|File| OpenFile["Open and read file data"]
    OpenFile --> WriteOffset["Catalog: write current offset"]
    WriteOffset --> WriteSize["Catalog: write file size"]
    WriteSize --> WriteFileData["Write file data to stream"]
    WriteFileData --> MarkLast["Catalog: type = last ? 0x40000000 : 0"]
    CheckType -->|Directory| ReserveOffset["Catalog: reserve offset slot<br/>(to be filled later)"]
    ReserveOffset --> MarkDir["Catalog: type = last ? 0xC0000000 : 0x80000000"]
    MarkDir --> PushDir["Push directory to stack<br/>for later processing"]
    MarkLast --> WriteCatalogAttr["Catalog: write attributes (0)"]
    WriteCatalogAttr --> CheckMoreChildren{"More children?"}
    CheckMoreChildren -->|Yes| ProcessNode
    CheckMoreChildren -->|No| ProcessDirs["Process directory stack"]
    ProcessDirs --> FillDirOffset["Fill directory offset<br/>with child index"]
    FillDirOffset --> RecurseDir["write_node(directory)"]
    RecurseDir --> CheckMoreDirs{"More directories?"}
    CheckMoreDirs -->|Yes| ProcessDirs
    CheckMoreDirs -->|No| WriteHeader["Seek to start<br/>Write 288-byte header"]
    WriteHeader --> WriteComment["Comment (256, 0x1A-padded)<br/>'Created using ZenKit'"]
    WriteComment --> WriteSignature["Signature (16)<br/>G1/G2 based on version"]
    WriteSignature --> WriteMetadata["Entry count, file count<br/>timestamp, sizes, flags"]
    WriteMetadata --> WriteCatalog["Write generated catalog"]
    WriteCatalog --> Done["Complete"]
```

**Catalog generation:**
- Catalog is built in a separate buffer [src/Vfs.cc:312-313]()
- Directory offsets are filled in two passes [src/Vfs.cc:372-379]()
- First pass: write immediate children, record directory positions
- Second pass: fill directory offsets with child indices

**Header values:**

| Field | Value |
|-------|-------|
| Comment | "Created using ZenKit" (256 bytes, 0x1A padding) |
| Signature | Gothic 1: `VFS_DISK_SIGNATURE_G1`, Gothic 2: `VFS_DISK_SIGNATURE_G2` |
| Timestamp | DOS format from `unix_t` or current time |
| Volume Flags | Normal: 0x50, Compressed: 0xA0 |

**Sources:** [src/Vfs.cc:307-404]()

## Error Handling

The VFS system uses three custom exception types for error reporting:

| Exception | Thrown When | Usage |
|-----------|-------------|-------|
| `VfsBrokenDiskError` | VDF signature invalid or compression not supported | `mount_disk()` |
| `VfsFileExistsError` | Path component is a file when directory expected | `mount()`, `mkdir()` |
| `VfsNotFoundError` | Parent path doesn't exist | `mount()` |

**Examples:**

```cpp
// Invalid VDF signature
throw VfsBrokenDiskError(signature); // src/Vfs.cc:616

// Mounting into a file
if (pNode->type() != VfsNodeType::DIRECTORY) {
    throw VfsFileExistsError(parent); // src/Vfs.cc:457
}

// Parent not found
if (pNode == nullptr) {
    throw VfsNotFoundError(parent); // src/Vfs.cc:453
}
```

**Sources:** [include/zenkit/Vfs.hh:19-32](), [src/Vfs.cc:34-39]()

## Usage Patterns

### Basic VDF Mounting

```cpp
// Mount a VDF archive from disk
Vfs vfs;
vfs.mount_disk("./Data/Textures.vdf");

// Find and read a file
auto* node = vfs.find("STONE.TEX");
if (node && node->type() == VfsNodeType::FILE) {
    auto reader = node->open_read();
    // Read data...
}
```

**Sources:** [tests/TestVfs.cc:66-70]()

### Mounting Host Directories

```cpp
// Mount a filesystem directory
Vfs vfs;
vfs.mount_host("./Data/Textures", "/TEXTURES");

// Resolve by path
auto* node = vfs.resolve("/TEXTURES/STONE.TEX");
```

**Sources:** [tests/TestVfs.cc:72-76]()

### Multiple Mounts with Overwrite Policy

```cpp
// Load base game data
Vfs vfs;
vfs.mount_disk("./Data/Textures_Base.vdf", VfsOverwriteBehavior::OLDER);

// Load mod textures (newer files replace older)
vfs.mount_disk("./Mods/HD_Textures.vdf", VfsOverwriteBehavior::NEWER);

// User textures override everything
vfs.mount_host("./User/Textures", "/", VfsOverwriteBehavior::ALL);
```

### Creating and Saving VDFs

```cpp
Vfs vfs;

// Create directory structure
vfs.mkdir("/DATA/SCRIPTS");

// Add file (programmatic data)
std::vector<std::byte> data = ...;
auto fileNode = VfsNode::file("STARTUP.D", 
    VfsFileDescriptor{data.data(), data.size(), false});
vfs.mount(fileNode, "/DATA/SCRIPTS");

// Save to VDF
auto writer = Write::to("./Output.vdf");
vfs.save(writer.get(), GameVersion::GOTHIC_2);
```

**Sources:** [tests/TestVfs.cc:85-194]()

## Performance Considerations

### Memory Mapping

When `ZK_WITH_MMAP` is enabled, file I/O uses memory-mapped files for optimal performance:

| Operation | With Mmap | Without Mmap |
|-----------|-----------|--------------|
| VDF loading | Zero-copy, maps file directly | Copies entire file to buffer |
| Host file loading | Zero-copy per file | Copies each file to buffer |
| Memory usage | Virtual only (file size) | Physical RAM (file size) |
| Startup time | Fast (lazy loading) | Slow (eager loading) |

**Implementation:**
- VDF archives stored in `_m_data_mapped` [include/zenkit/Vfs.hh:217]()
- Host files create individual `Mmap` instances [src/Vfs.cc:557]()
- Fallback to buffer allocation if mmap unavailable [src/Vfs.cc:411-417]()

**Sources:** [src/Vfs.cc:407-418](), [src/Vfs.cc:540-582]()

### Compression Trade-offs

| Aspect | Uncompressed | Compressed (ZippedStream) |
|--------|--------------|---------------------------|
| File size | Larger | 30-70% smaller (varies by content) |
| Read performance | Direct memory access | Decompress on read |
| Write performance | Fast | Slow (compression overhead) |
| Build requirement | Always available | `ZK_ENABLE_ZIPPED_VDF` |

**Compression recommendations:**
- Textures: Compress (high redundancy)
- Scripts: Compress (text data)
- Audio: Don't compress (already compressed formats) [src/Vfs.cc:257-261]()
- Pre-compressed data: Don't compress (no benefit)

**Sources:** [src/Vfs.cc:302-304](), [tests/TestVfs.cc:78-195]()

---

