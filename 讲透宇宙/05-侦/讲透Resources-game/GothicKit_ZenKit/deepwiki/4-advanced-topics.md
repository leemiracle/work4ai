<!-- source: DeepWiki mcp.deepwiki.com · repo GothicKit/ZenKit · page 4 Advanced Topics · fetched 2026-11-16 -->

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/zenkit/Stream.hh](include/zenkit/Stream.hh)
- [include/zenkit/Vfs.hh](include/zenkit/Vfs.hh)
- [include/zenkit/vobs/VirtualObject.hh](include/zenkit/vobs/VirtualObject.hh)
- [src/Stream.cc](src/Stream.cc)
- [src/Vfs.cc](src/Vfs.cc)
- [src/vobs/Misc.cc](src/vobs/Misc.cc)
- [src/vobs/VirtualObject.cc](src/vobs/VirtualObject.cc)
- [tests/TestVfs.cc](tests/TestVfs.cc)
- [tests/samples/basic_zipped.vdf](tests/samples/basic_zipped.vdf)

</details>



This section covers advanced usage scenarios for ZenKit, including working with save game files, handling version differences between Gothic 1 and Gothic 2, and optimizing file I/O performance. These topics are essential for developers building tools that need to handle runtime game state, support multiple game versions, or process large numbers of game files efficiently.

For basic file format loading and parsing, see the **Game Data Formats** section ([3](#3)). For build configuration and conditional feature compilation, see **Build System** ([5.1](#5.1)).

---

## Save Game Files

Save game files (`.SAV`) differ from standard world files (`.ZEN`) in that they contain runtime state information beyond the static world definition. The archive format indicates whether data is from a save game through the `ReadArchive::is_save_game()` and `WriteArchive::is_save_game()` methods.

### Runtime State Fields

When loading objects from save games, additional runtime fields are serialized that are not present in standard world files. These fields capture the dynamic state of the game world at the moment of saving.

**VirtualObject Save Game Extensions**

```mermaid
graph TB
    subgraph "Standard World File"
        A["VirtualObject<br/>position, rotation<br/>visual, ai"]
    end
    
    subgraph "Save Game File"
        B["VirtualObject<br/>+ sleep_mode<br/>+ next_on_timer<br/>+ rigid_body"]
        C["RigidBody<br/>vel, mode<br/>gravity_enabled<br/>slide_direction"]
        D["EventManager<br/>cleared, active<br/>cutscene"]
        
        B --> C
        B --> D
    end
    
    A -.->|"save game adds"| B
```

Sources: [src/vobs/VirtualObject.cc:191-200](), [include/zenkit/vobs/VirtualObject.hh:472-475]()

The `RigidBody` structure stores physics simulation state and is only present when `physics_enabled` is true:

| Field | Type | Purpose |
|-------|------|---------|
| `vel` | `Vec3` | Current velocity vector |
| `mode` | `uint8_t` | Physics mode flags |
| `gravity_enabled` | `bool` | Gravity simulation state |
| `gravity_scale` | `float` | Gravity multiplier |
| `slide_direction` | `Vec3` | Surface sliding vector |

Sources: [src/vobs/VirtualObject.cc:326-340](), [include/zenkit/vobs/VirtualObject.hh:186-195]()

### NPC-Specific Save State

The `VNpc` class contains extensive runtime state for character AI, inventory, and progression:

```mermaid
graph LR
    subgraph "NPC Save State Categories"
        A["VNpc"] --> B["AI State<br/>current_state_name<br/>next_state_name<br/>has_routine<br/>walkmode_routine"]
        A --> C["Inventory<br/>items[]<br/>slots[]<br/>carry_vob<br/>packed[]"]
        A --> D["Progression<br/>level, xp<br/>talents[]<br/>missions[]<br/>aivar[]"]
        A --> E["Social<br/>news[]<br/>attitude<br/>enemy"]
    end
```

Sources: [src/vobs/Misc.cc:272-429](), [include/zenkit/vobs/Misc.hh:84-266]()

Key runtime-only fields in `VNpc`:

- **Inventory slots**: `slots[]` contains equipped items with `used`, `name`, `item`, and `in_inventory` flags
- **AI state machine**: `current_state_valid`, `current_state_name`, `next_state_name` track script execution
- **News system**: `news[]` contains NPCs' knowledge of player actions, with spread time and gossip flags
- **Routine state**: `has_routine`, `routine_changed`, `routine_overlay` control daily schedule execution

Sources: [src/vobs/Misc.cc:384-428]()

### Detecting Save Games

```cpp
// Archives indicate save game status
auto archive = ReadArchive::from(reader.get());
if (archive->is_save_game()) {
    // Load with save-game-specific fields
    // Physics bodies, AI state, runtime flags will be present
}
```

The save game flag affects object loading throughout the codebase. The `VirtualObject::load()` method checks this flag at line 191 to conditionally load `sleep_mode`, `next_on_timer`, and `rigid_body` fields.

Sources: [src/vobs/VirtualObject.cc:191-200](), [src/vobs/Misc.cc:20-24](), [src/vobs/Misc.cc:43-48]()

---

## Version Compatibility

ZenKit supports both Gothic 1 and Gothic 2 file formats through the `GameVersion` enum. Version differences affect serialization formats, field counts, and data structures throughout the codebase.

### Version-Dependent Serialization

```mermaid
graph TB
    subgraph "Version Detection"
        A["GameVersion enum"] --> B["GOTHIC_1"]
        A --> C["GOTHIC_2"]
    end
    
    subgraph "Format Differences"
        B --> D["Packed VOB: 74 bytes<br/>8-bit bitfield<br/>50 AI vars<br/>No animations"]
        C --> E["Packed VOB: 83 bytes<br/>16-bit bitfield<br/>100 AI vars<br/>Animation fields"]
    end
    
    subgraph "Version Identifiers"
        B --> F["VirtualObject: 12289<br/>Archive signatures"]
        C --> G["VirtualObject: 52224<br/>Archive signatures"]
    end
```

Sources: [src/vobs/VirtualObject.cc:73-116](), [src/vobs/VirtualObject.cc:318-320]()

### Packed VOB Format Differences

The packed binary format for `VirtualObject` varies significantly between versions:

**Gothic 1 Packed Format (74 bytes)**
- Bounding box: 24 bytes
- Position (Vec3): 12 bytes
- Rotation (Mat3): 36 bytes
- Bitfield 0: 1 byte (8 flags)
- Bitfield 1: 1 byte (8 flags)
- Total: 74 bytes

**Gothic 2 Packed Format (83 bytes)**
- Same as Gothic 1: 72 bytes
- Bitfield 0: 1 byte (8 flags)
- Bitfield 1: 2 bytes (16 flags)
- Animation strength: 4 bytes
- Far clip scale: 4 bytes
- Total: 83 bytes

Sources: [src/vobs/VirtualObject.cc:74-115](), [src/vobs/VirtualObject.cc:206-251]()

### NPC Version Differences

The `VNpc` class has substantial version-specific differences:

| Field | Gothic 1 | Gothic 2 | Notes |
|-------|----------|----------|-------|
| `hit_chance[]` | Not present | 7 integers | Combat calculation data |
| `aivar[]` count | 50 | 100 | Script variable storage |
| `packed[]` format | 9 strings | Semicolon-delimited | Body part textures |
| `bs_interruptable_override` | Not present | Integer | Animation control |
| `npc_type` | Not present | Integer | NPC classification |
| `spell_mana` | Integer | Integer | Mana cost for spells |

Sources: [src/vobs/Misc.cc:310-329](), [src/vobs/Misc.cc:423-428]()

### VDF Signature Versions

The VFS system recognizes three VDF signature variants:

```cpp
constexpr std::string_view VFS_DISK_SIGNATURE_G1 = "PSVDSC_V2.00\r\n\r\n";
constexpr std::string_view VFS_DISK_SIGNATURE_G2 = "PSVDSC_V2.00\n\r\n\r";
constexpr std::string_view VFS_DISK_SIGNATURE_VDFSTOOL = "PSVDSC_V2.00\x1A\x1A\x1A\x1A";
```

Gothic 1 uses `\r\n\r\n` line endings, Gothic 2 uses `\n\r\n\r`, and VDFSTool uses escape characters. The signature is read at byte offset 256 in the VDF header.

Sources: [src/Vfs.cc:23-25](), [src/Vfs.cc:609-617]()

### Version Handling Pattern

```cpp
void serialize_object(Object& obj, Archive& archive, GameVersion version) {
    if (version == GameVersion::GOTHIC_1) {
        // Load/save Gothic 1 format
        // - Smaller field counts
        // - Different bitfield sizes
        // - Missing animation data
    } else { // GameVersion::GOTHIC_2
        // Load/save Gothic 2 format
        // - Larger field counts
        // - Extended bitfields
        // - Animation fields present
    }
}
```

All `Object::load()` and `Object::save()` methods accept a `GameVersion` parameter to handle format differences. This pattern is consistent across the entire codebase.

Sources: [src/vobs/VirtualObject.cc:65-201](), [src/vobs/Misc.cc:272-595]()

---

## Performance Optimization

ZenKit provides several mechanisms for optimizing file I/O performance, particularly important when processing large numbers of game files or working with multiple VDF archives.

### Memory-Mapped File I/O

When compiled with `ZK_ENABLE_MMAP=ON`, ZenKit uses memory-mapped files for optimal read performance. This avoids copying data from kernel space to user space.

```mermaid
graph LR
    subgraph "Without Memory Mapping"
        A["File"] --> B["Read to buffer"] --> C["Copy to memory"] --> D["Parse"]
    end
    
    subgraph "With Memory Mapping (ZK_ENABLE_MMAP)"
        E["File"] --> F["Mmap maps to memory"] --> G["Parse directly"]
    end
    
    style E fill:#f0f0f0
    style F fill:#f0f0f0
    style G fill:#f0f0f0
```

**Memory-Mapped Read Implementation**

The `ReadMmap` class wraps a memory-mapped file and provides zero-copy access:

```mermaid
graph TB
    A["Read::from(path)"] --> B{_ZK_WITH_MMAP?}
    B -->|Yes| C["ReadMmap<br/>Mmap member<br/>maps file to memory"]
    B -->|No| D["ReadVector<br/>load entire file<br/>into std::vector"]
    
    C --> E["ReadMemory base<br/>read() uses memcpy<br/>from mapped region"]
    D --> F["ReadMemory base<br/>read() uses memcpy<br/>from vector"]
```

Sources: [src/Stream.cc:304-313](), [src/Stream.cc:451-463]()

The VFS system also uses memory mapping when loading VDF archives:

```cpp
#ifdef _ZK_WITH_MMAP
    auto& mem = _m_data_mapped.emplace_back(host);
    this->mount_disk(mem.data(), mem.size(), overwrite);
#else
    // Fallback: load entire file into heap-allocated buffer
    auto& data = _m_data.emplace_back(new std::byte[size]);
    stream.read((char*) data.get(), size);
#endif
```

Sources: [src/Vfs.cc:406-418](), [src/Vfs.cc:556-572]()

### Compressed VDF Support

When compiled with `ZK_ENABLE_ZIPPED_VDF=ON`, ZenKit can read and write compressed VDF archives using the Union ZippedStream format.

**Compression Architecture**

```mermaid
graph TB
    subgraph "VDF Volume Header"
        A["volume_flags"] --> B{0x50: Normal}
        A --> C{0xA0: Zipped}
    end
    
    subgraph "File Storage"
        B --> D["Raw file data<br/>at catalog offset"]
        C --> E["ZippedStream<br/>block-compressed<br/>data"]
    end
    
    subgraph "ZippedStream Format"
        E --> F["Stream Header<br/>length, block_size<br/>blocks_count"]
        F --> G["Block N<br/>header + zlib data"]
        G --> H["Block N+1<br/>header + zlib data"]
    end
```

Sources: [src/Vfs.cc:31-32](), [src/Vfs.cc:594-607]()

**ZippedStream Block Structure**

Each block in a compressed file is independently compressed:

| Component | Size | Description |
|-----------|------|-------------|
| Stream Header | 12 bytes | `length`, `block_size`, `blocks_count` |
| Block Header | 12 bytes | `len_src`, `len_cmp`, `size_blk` |
| Block Data | Variable | zlib-compressed payload |

The default block size is 8192 bytes. Audio files (`.WAV`, `.OGG`) are stored uncompressed even in zipped VDFs, following Union VDFS convention.

Sources: [src/Vfs.cc:252-300](), [src/Stream.cc:486-669]()

### Stream Abstraction Performance

Different `Read` implementations have different performance characteristics:

```mermaid
graph TB
    subgraph "Read Implementations"
        A["Read::from()"] --> B["ReadFile<br/>FILE* based<br/>syscalls per read"]
        A --> C["ReadStream<br/>std::istream<br/>buffered I/O"]
        A --> D["ReadMemory<br/>memcpy from buffer<br/>fastest for small files"]
        A --> E["ReadMmap<br/>mapped memory<br/>zero-copy for large files"]
        A --> F["ReadZipped<br/>decompression on demand<br/>block caching"]
    end
    
    subgraph "Performance Characteristics"
        B --> G["Moderate<br/>system call overhead"]
        C --> H["Good<br/>library buffering"]
        D --> I["Fast<br/>pure memory operations"]
        E --> J["Best<br/>OS page cache"]
        F --> K["Variable<br/>depends on compression"]
    end
```

Sources: [src/Stream.cc:213-313](), [src/Stream.cc:431-463]()

### VFS Mounting Strategies

The VFS overwrite behavior affects both performance and memory usage when mounting multiple archives:

**Overwrite Behaviors**

| Behavior | Effect | Use Case |
|----------|--------|----------|
| `VfsOverwriteBehavior::NONE` | Keep existing files | Preserve base game files |
| `VfsOverwriteBehavior::ALL` | Replace all conflicts | Mod archives override everything |
| `VfsOverwriteBehavior::NEWER` | Replace if newer timestamp | Incremental updates |
| `VfsOverwriteBehavior::OLDER` | Replace if older timestamp | Fallback resources |

```cpp
// Efficient mounting pattern for mod stacking
vfs.mount_disk("Data/base.vdf", VfsOverwriteBehavior::OLDER);
vfs.mount_disk("Data/patch.vdf", VfsOverwriteBehavior::NEWER);
vfs.mount_disk("Mods/textures.vdf", VfsOverwriteBehavior::ALL);
```

The `OLDER` behavior is used as default for base game archives because Gothic loads VDFs in order, with later ones taking precedence. Using `OLDER` maintains this behavior when loading multiple archives.

Sources: [src/Vfs.cc:450-500](), [include/zenkit/Vfs.hh:96-101]()

### Zero-Copy File Access

When files are accessed from a VFS, the `VfsFileDescriptor` provides direct memory pointers without copying:

```cpp
// VfsNode stores direct pointer to file data in VDF
struct VfsFileDescriptor {
    std::byte const* memory;  // Points into mapped VDF
    size_t size;              // Uncompressed size
    size_t raw_size;          // Catalog entry size
    bool zipped;              // Needs decompression?
};

// Opening a file returns a Read stream wrapping the memory
auto reader = node->open_read();  // Zero-copy for uncompressed files
```

For uncompressed files, this provides zero-copy access to file contents. For compressed files, decompression occurs on-demand as data is read.

Sources: [src/Vfs.cc:41-58](), [src/Vfs.cc:126-144](), [include/zenkit/Vfs.hh:39-51]()

### Packed VOB Serialization

The `VirtualObject::enable_packed_save(bool)` function controls whether VOBs are serialized in compact binary format or verbose text format:

```cpp
// Enable packed format for smaller save files
VirtualObject::enable_packed_save(true);

// Packed format: 74-83 bytes vs. potentially hundreds of bytes
// Trade-off: faster serialization, smaller files vs. human readability
```

The packed format stores most VOB data in fixed-size binary fields with bitflags, reducing serialization overhead and file size significantly. This is the default format used by the original Gothic engine.

Sources: [src/vobs/VirtualObject.cc:322-324](), [src/vobs/VirtualObject.cc:206-253]()

---

