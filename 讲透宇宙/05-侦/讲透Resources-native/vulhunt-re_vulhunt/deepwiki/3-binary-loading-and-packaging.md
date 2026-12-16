<!-- source: DeepWiki mcp.deepwiki.com · repo vulhunt-re/vulhunt · page 3 Binary Loading and Packaging · fetched 2026-11-16 -->

# Binary Loading and Packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bias-core/src/loader/efi.rs](bias-core/src/loader/efi.rs)
- [bias-core/src/loader/pe.rs](bias-core/src/loader/pe.rs)
- [bias-core/src/loader/te.rs](bias-core/src/loader/te.rs)
- [bias-loader-bndb/src/source.rs](bias-loader-bndb/src/source.rs)
- [bias/src/loader/meta/efi.rs](bias/src/loader/meta/efi.rs)
- [bias/src/loader/mod.rs](bias/src/loader/mod.rs)
- [bias/src/loader/platform/component.rs](bias/src/loader/platform/component.rs)
- [bias/src/loader/platform/efi.rs](bias/src/loader/platform/efi.rs)
- [bias/src/loader/platform/mod.rs](bias/src/loader/platform/mod.rs)
- [bias/src/pipeline/source.rs](bias/src/pipeline/source.rs)
- [bias/src/platform/efi/mod.rs](bias/src/platform/efi/mod.rs)

</details>



This document describes the binary loading and packaging system in VulHunt, which provides a unified interface for loading, storing, and identifying binary components from various sources. The system centers around the **BA2 archive format**, a compressed package format that stores binaries with rich metadata, and the **component identity system** that enables deduplication and tracking of components across packages.

For details on specific package loaders and streaming implementations, see [Package Loaders and Sources](#3.1). For platform-specific loading (EFI, POSIX, Windows), see [Platform Support](#3.2).

## Overview

The packaging system serves three primary functions:

1. **Standardized Storage**: BA2 archives provide a consistent container format for storing binaries with associated metadata, regardless of their original source (firmware images, individual files, Binary Ninja databases, etc.)

2. **Component Identity**: A deterministic identity system based on content hashing and structural properties enables deduplication and tracking of components across packages

3. **Lazy Loading**: Components are streamed and loaded on-demand through asynchronous interfaces, supporting efficient processing of large firmware images containing thousands of modules

**Sources:** [bias/src/loader/mod.rs:1-150](), [Diagram 3: Binary Loading and Analysis Pipeline]()

## BA2 Archive Format

### Archive Structure

BA2 archives are ZIP-based containers with a specific internal structure. Each archive contains a metadata manifest and compressed component data:

```mermaid
graph TB
    subgraph BA2["BA2 Archive (.ba2 file)"]
        MetaJSON["meta.json or meta.json.zstd<br/>Package + Component Metadata"]
        
        subgraph Components["Component Data (zstd compressed)"]
            Module["module/GUID-NAME.efi"]
            Firmware["firmware/NAME-HASH.bin"]
            RawSection["raw-section/GUID-NAME.bin"]
            Microcode["microcode/DATE-SIG.bin"]
            NVRAM["nvram/GUID-NAME.bin"]
        end
    end
    
    MetaJSON --> Module
    MetaJSON --> Firmware
    MetaJSON --> RawSection
    MetaJSON --> Microcode
    MetaJSON --> NVRAM
```

**Diagram: BA2 Archive Internal Structure**

The metadata file (`meta.json` or compressed `meta.json.zstd`) contains the `BA2Metadata` structure, which includes:
- Package identifier and hashes
- Array of component metadata (`BA2ComponentMetadata`)
- Dependency graph information
- Version information

Component data files are stored compressed with zstd and organized by type in subdirectories.

**Sources:** [bias/src/loader/mod.rs:66-79](), [bias/src/loader/mod.rs:194-229]()

### Loading and Unpacking

The `BA2Loader` class handles archive loading:

```mermaid
graph LR
    File["File/Bytes"] --> Open["ZipArchive::new()"]
    Open --> MetaLoad["Unpack meta.json"]
    MetaLoad --> Parse["BA2Metadata::from_reader()"]
    Parse --> DepGraph["Build PackageDependencyGraph"]
    DepGraph --> Identity["Compute Component Identities"]
    Identity --> Loader["BA2Loader"]
    
    Loader --> GetByUUID["get_by_uuid()"]
    Loader --> GetByPath["get_by_path()"]
    Loader --> Stream["stream_package_components()"]
```

**Diagram: BA2 Archive Loading Process**

The loader performs several initialization steps [bias/src/loader/mod.rs:250-534]():

1. **Archive Opening**: Opens the ZIP archive using `ZipArchive` from raw bytes or memory-mapped file
2. **Metadata Extraction**: Locates and decompresses `meta.json` or `meta.json.zstd`
3. **Dependency Graph Construction**: Builds `PackageDependencyGraph` from component relationships
4. **Identity Assignment**: Computes or validates global component identities for deduplication
5. **Version Upgrade**: Applies schema migrations for older metadata versions

Key methods:
- `BA2Loader::from_file()` / `from_bytes()` - Load archive from disk or memory [bias/src/loader/mod.rs:174-192]()
- `get_by_uuid()` - Fetch component by UUID, decompressing on-demand [bias/src/loader/mod.rs:566-611]()
- `read_by_uuid()` - Stream component data without full decompression [bias/src/loader/mod.rs:628-664]()

**Sources:** [bias/src/loader/mod.rs:151-534](), [bias/src/loader/mod.rs:566-664]()

### Metadata Schema

The `BA2Metadata` structure contains:

| Field | Type | Description |
|-------|------|-------------|
| `id` | `Uuid` | Package unique identifier |
| `version` | `u32` | Metadata schema version (current: 3) |
| `components` | `Vec<BA2ComponentMetadata>` | Component metadata entries |
| `dependencies` | `Vec<(Uuid, Uuid, Kind)>` | Inter-component relationships |
| `environment` | `String` | Environment classification (firmware, application, etc.) |

Each `BA2ComponentMetadata` entry stores [bias/src/loader/meta/mod.rs:1-200]():

| Field | Type | Description |
|-------|------|-------------|
| `id` | `Uuid` | Component instance identifier |
| `name` | `String` | Display name |
| `path` | `String` | Virtual path in source |
| `container_path` | `Option<String>` | Path within BA2 archive |
| `hashes` | `BA2ComponentHashes` | MD5, SHA1, SHA256 |
| `attributes` | `BA2ComponentAttributes` | Platform-specific attributes |
| `global_component_id` | `Option<Uuid>` | Content-based identity |
| `primary_component_id` | `Option<Uuid>` | Reference to canonical instance |

**Sources:** [bias/src/loader/meta/mod.rs:1-200](), [bias/src/loader/mod.rs:520-527]()

## Component Identity System

### Identity Computation

The component identity system enables content-based deduplication across packages. Each component has two identifiers:

1. **Instance ID** (`id`): Unique per occurrence in a package
2. **Global Component ID** (`global_component_id`): Content-based identity shared by equivalent components

The `ComponentIdentityBuilder` computes deterministic global IDs:

```mermaid
graph TB
    Component["Component Data"] --> Builder["ComponentIdentityBuilder"]
    
    subgraph Inputs["Identity Inputs"]
        Bytes["Raw Bytes"]
        Platform["Platform Type"]
        Attrs["Platform Attributes"]
    end
    
    Bytes --> Hash["Blake3 Hash"]
    Platform --> Hash
    Attrs --> Hash
    
    Hash --> GlobalID["Global Component ID<br/>(UUIDv5)"]
    
    subgraph Deduplication["Deduplication"]
        GlobalID --> Compare["Compare Global IDs"]
        Compare --> Primary["Mark Primary Component"]
        Compare --> Duplicate["Link Duplicates<br/>(primary_component_id)"]
    end
```

**Diagram: Component Identity Computation and Deduplication**

The `PrimaryComponents` structure tracks canonical instances [bias/src/loader/platform/common.rs:1-100]():

```
PrimaryComponents::get_or_insert_full(id, component, platform)
  → (global_id: Uuid, primary_id: Uuid)
```

- **First occurrence**: `primary_id == id` (this is the primary)
- **Duplicate**: `primary_id != id` (points to the primary component)

This enables the system to:
- Store only one copy of duplicate binaries
- Track relationships between duplicate instances
- Report findings on canonical components

**Sources:** [bias/src/component/identity.rs:1-150](), [bias/src/loader/platform/common.rs:1-100](), [bias/src/loader/mod.rs:491-516]()

### Platform-Specific Attributes

The `BA2ComponentAttributes` enum contains platform-specific metadata:

| Variant | Description | Key Fields |
|---------|-------------|-----------|
| `EFIModulePE` / `EFIModuleTE` | EFI drivers and applications | GUID, module type, DEPEX, architecture |
| `EFIVariable` | NVRAM variables | Name, GUID, attributes, variable type |
| `EFIAmdMicrocode` / `EFIIntelMicrocode` | CPU microcode updates | CPU signature, date, revision |
| `PosixELF` | Linux/Unix binaries | Architecture, dynamic linking |
| `WindowsPE` | Windows executables | Architecture, subsystem |
| `JavaArchive` | JAR files | Manifest, entry points |
| `SourceC` / `SourcePython` / etc. | Source code | Language, encoding |

Each attribute type implements `HasComponentIdentity` to participate in identity computation with platform-specific properties.

**Sources:** [bias/src/loader/meta/attr.rs:1-500](), [bias/src/loader/meta/efi.rs:1-480]()

## Loading Sources

The system supports multiple input sources through the `BA2PackageLoader` trait:

```mermaid
graph TB
    subgraph Sources["Package Sources"]
        BA2File[".ba2 Archive<br/>BA2Loader"]
        BinFile["Individual Binary<br/>ComponentSource"]
        BNDB["Binary Ninja DB<br/>BNDBSource"]
        Firmware["Firmware Image<br/>EFIFirmwareSource"]
    end
    
    subgraph Trait["BA2PackageLoader Trait"]
        FromFile["from_file_and_config()"]
        ShouldAnalyse["should_analyse()"]
        GetByUUID["component_by_uuid()"]
        Components["components()"]
    end
    
    BA2File --> Trait
    BinFile --> Trait
    BNDB --> Trait
    Firmware --> Trait
    
    subgraph Output["Unified Output"]
        Package["Package"]
        CompData["PackageComponentData"]
        DepGraph["PackageDependencyGraph"]
    end
    
    Trait --> Output
```

**Diagram: Package Source Implementations**

### BA2Loader

Loads packaged BA2 archives with full metadata [bias/src/loader/mod.rs:151-534]():
- Reads pre-computed metadata and dependencies
- Streams components on-demand with zstd decompression
- Supports partitioned archives (multi-volume)

### ComponentSource

Wraps individual binary files as single-component packages [bias/src/loader/platform/component.rs:37-253]():
- Detects platform from file content (using `goblin` for binary parsing)
- Generates metadata on-the-fly
- Creates minimal package structure for compatibility

### BNDBSource

Integrates Binary Ninja databases [bias-loader-bndb/src/source.rs:35-418]():
- Extracts original binary from `.bndb` file
- Preserves Binary Ninja analysis information
- Uses `BNDBLoadedBinary` for guided analysis with pre-computed CFG

### EFIFirmwareSource

Parses firmware images and extracts all components [bias/src/loader/platform/efi.rs:71-523]():
- Uses `bias-loader-uefi` to parse UEFI firmware structure
- Extracts modules, NVRAM variables, microcode updates, raw sections
- Builds complete dependency graph (firmware contains modules)
- Optional deduplication of identical modules

**Sources:** [bias/src/loader/mod.rs:151-534](), [bias/src/loader/platform/component.rs:37-253](), [bias-loader-bndb/src/source.rs:35-418](), [bias/src/loader/platform/efi.rs:71-523]()

## Loading Pipeline

### File to LoadedComponent Flow

The complete loading pipeline transforms files into analyzable components:

```mermaid
graph TD
    Input["Input File"] --> Detect["Platform Detection<br/>should_analyse()"]
    
    Detect --> BA2["BA2Loader"]
    Detect --> Comp["ComponentSource"]
    Detect --> BNDB["BNDBSource"]
    Detect --> EFI["EFIFirmwareSource"]
    
    BA2 --> Stream["stream_package_components()"]
    Comp --> Stream
    BNDB --> Stream
    EFI --> Stream
    
    Stream --> Queue["PackageComponentItemQueue"]
    Queue --> Fetch["fetch_component_if()"]
    
    Fetch --> CompData["PackageComponentData<br/>{id, bytes, platform}"]
    
    CompData --> Load["ComponentLoader.load_with()"]
    
    Load --> BinLoader["PlatformComponentBinaryLoader"]
    BinLoader --> Lifter["Binary → IR<br/>EFILoader, ELFLoader, PELoader"]
    
    Lifter --> Loaded["LoadedComponent::Binary<br/>{lifter, loaded_binary}"]
    
    CompData --> DataLoader["PlatformComponentDataLoader"]
    DataLoader --> DataLoaded["LoadedComponent::Data<br/>{bytes, attributes}"]
```

**Diagram: Complete Loading Pipeline from File to LoadedComponent**

Key stages:

1. **Source Selection** [bias/src/loader/platform/mod.rs:73-92]():
   - `PlatformLoader::BA2` - For `.ba2` archives
   - `PlatformLoader::Component` - For individual binaries
   - `PlatformLoader::UEFI` - For firmware images

2. **Package Streaming** [bias/src/pipeline/source.rs:103-108]():
   - Async streaming of package metadata
   - Component filtering by analysis groups
   - Parallel component processing

3. **Component Fetching** [bias/src/pipeline/source.rs:83-94]():
   - Lazy loading of component bytes
   - Platform validation against analysis groups
   - Optional data-only mode (no binary analysis)

4. **Binary Loading** [bias/src/component/loader.rs:1-200]():
   - Platform-specific loaders (EFI, ELF, PE, TE)
   - Lifter creation for architecture
   - Memory region extraction

**Sources:** [bias/src/loader/platform/mod.rs:73-213](), [bias/src/pipeline/source.rs:82-123](), [bias/src/component/loader.rs:1-200]()

## Package Dependency Graph

The `PackageDependencyGraph` tracks relationships between components:

```mermaid
graph TB
    subgraph Graph["PackageDependencyGraph"]
        Nodes["Nodes: Uuid → PackageComponentMeta"]
        Edges["Edges: (Source, Target, Kind)"]
    end
    
    subgraph DependencyKinds["Dependency Kinds"]
        Contains["Contains<br/>metadata/relation/contains"]
        Duplicate["Duplicate<br/>metadata/relation/duplicate-of"]
    end
    
    subgraph Example["Example: Firmware Package"]
        FW["Firmware Image<br/>firmware-abc.bin"]
        M1["EFI Module 1<br/>driver.efi"]
        M2["EFI Module 2<br/>driver.efi (duplicate)"]
        M3["EFI Module 3<br/>app.efi"]
        
        FW -->|Contains| M1
        FW -->|Contains| M2
        FW -->|Contains| M3
        M2 -->|Duplicate| M1
    end
```

**Diagram: Package Dependency Graph Structure**

The graph enables:
- **Hierarchical organization**: Track which firmware contains which modules
- **Deduplication**: Link duplicate instances to primary components
- **Filtering**: Select components by platform for analysis
- **Reporting**: Associate findings with containing packages

Methods for graph manipulation [bias/src/pipeline/source.rs:373-532]():
- `add_entity()` / `add_entity_with()` - Register component with platform type
- `add_dependency()` - Create typed edge between components
- `entities()` - Iterate nodes with metadata
- `dependencies_of()` - Query outgoing edges

**Sources:** [bias/src/pipeline/source.rs:373-532](), [bias/src/loader/mod.rs:477-487]()

## Component Hashing

The `BA2ComponentHashes` structure stores multiple hash algorithms:

| Algorithm | Size | Usage |
|-----------|------|-------|
| MD5 | 128-bit | Legacy compatibility, quick comparison |
| SHA1 | 160-bit | Git-style content addressing |
| SHA256 | 256-bit | Primary content hash, security |

Hashes are computed during component extraction and stored in metadata [bias/src/loader/meta/hashes.rs:1-150]():

```rust
BA2ComponentHashes::new(bytes: &[u8])
  → BA2ComponentHashes { md5, sha1, sha256 }
```

These hashes serve distinct purposes:
- **Content verification**: Ensure component integrity during extraction/storage
- **Deduplication**: Quick comparison before computing full identity
- **Reporting**: Reference components by stable content hash in findings

**Sources:** [bias/src/loader/meta/hashes.rs:1-150](), [bias/src/package/mod.rs:1-200]()

## Platform Detection

Binary format detection occurs through multi-stage inspection:

```mermaid
graph LR
    Bytes["Raw Bytes"] --> Magic["Magic Number Check<br/>goblin::Object::parse()"]
    
    Magic --> PE["PE Header"]
    Magic --> ELF["ELF Header"]
    Magic --> TE["TE Header"]
    Magic --> Mach["Mach-O Header"]
    
    PE --> SubSys["Subsystem Check"]
    SubSys --> EFI["subsystem >= 10<br/>→ EFI Module"]
    SubSys --> Windows["subsystem < 10<br/>→ Windows Binary"]
    
    ELF --> POSIX["POSIX Binary"]
    TE --> EFTE["EFI PEI Module"]
    
    Attrs["Attributes<br/>(from context)"] --> Override["Override Detection"]
    Override --> Final["Final Platform"]
```

**Diagram: Platform Detection Process**

The detection process [bias/src/platform/efi/mod.rs:35-73]():

1. Parse binary with `goblin::Object`
2. Check PE subsystem field for EFI (10-12)
3. Identify TE format as EFI PEI modules
4. Apply attribute overrides if provided
5. Create appropriate platform type and attributes

Attributes can override detection [bias/src/loader/meta/mod.rs:1-300]():
```rust
BA2ComponentMetadata::from_bytes_and_attrs_with(
    bytes: &[u8],
    path: PathBuf,
    attrs: Option<PlatformAttributeMap>
)
```

This allows manual classification when automatic detection is insufficient (e.g., stripped binaries, non-standard formats).

**Sources:** [bias/src/platform/efi/mod.rs:35-73](), [bias-core/src/loader/efi.rs:535-577](), [bias/src/loader/meta/mod.rs:1-300]()

---

