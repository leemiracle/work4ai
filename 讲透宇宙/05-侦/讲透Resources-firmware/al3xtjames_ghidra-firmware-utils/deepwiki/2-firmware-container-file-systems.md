<!-- source: DeepWiki mcp.deepwiki.com · repo al3xtjames/ghidra-firmware-utils · page 2 Firmware Container File Systems · fetched 2026-11-16 -->

# Firmware Container File Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/firmware/cbfs/CBFSFileSystem.java](src/main/java/firmware/cbfs/CBFSFileSystem.java)
- [src/main/java/firmware/fmap/FlashMapFileSystem.java](src/main/java/firmware/fmap/FlashMapFileSystem.java)
- [src/main/java/firmware/ifd/IntelFlashDescriptor.java](src/main/java/firmware/ifd/IntelFlashDescriptor.java)
- [src/main/java/firmware/ifd/IntelFlashDescriptorConstants.java](src/main/java/firmware/ifd/IntelFlashDescriptorConstants.java)
- [src/main/java/firmware/ifd/IntelFlashFileSystem.java](src/main/java/firmware/ifd/IntelFlashFileSystem.java)

</details>



## Purpose and Scope

The `ghidra-firmware-utils` extension leverages Ghidra's `GFileSystem` API to parse and navigate complex, nested firmware container formats. Instead of treating firmware images as flat binary blobs, the extension provides specialized file system providers that unpack flash layouts, bootloaders, microcode containers, and option ROMs into virtual directory hierarchies. 

Every container parser follows a consistent architectural pattern built around `ByteProvider`, `GFileSystemFactory`, `FileSystemIndexHelper`, and `GFileSystem`. This section presents a high-level overview of these container file systems and how they integrate with Ghidra's virtual file system layer.

For detailed breakdowns of each specific format, refer to the child pages linked in the sections below.

---

## The Common Mount, Lookup, and ByteProvider Pattern

All container file systems in the extension adhere to Ghidra’s pluggable `GFileSystem` contract. When a file is opened in Ghidra, registered factories inspect the underlying byte stream, instantiate the corresponding file system, and index its contents using `FileSystemIndexHelper`.

```mermaid
graph TD
    BP["ByteProvider"] --> F["GFileSystemFactory"]
    F --> FS["GFileSystem Implementation"]
    FS --> |"mount()"| IH["FileSystemIndexHelper"]
    IH --> |"storeFileWithParent()"| IDX["Virtual File Index"]
    FS --> |"getByteProvider()"| BPW["ByteProviderWrapper"]

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
    class BP,F,FS,IH,IDX,BPW default;
```
*Figure 2.1: General GFileSystem lifecycle and indexing pattern.*

### Core Components and Lifecycle

- **`GFileSystemFactory`**: Inspects container magic bytes and creates the `GFileSystem` instance.
- **`mount()`**: Reads header structures, extracts entry offsets/lengths, and registers individual regions or files into the file system index.
- **`lookup()`**: Resolves virtual paths via `FileSystemIndexHelper`.
- **`getByteProvider()`**: Wraps underlying regions or extracted payloads inside a `ByteProviderWrapper`, allowing nested filesystems or loaders to recurse seamlessly.

```java
// Common pattern across file systems like IntelFlashFileSystem, FlashMapFileSystem, and CBFSFileSystem
public void mount(ByteProvider provider, TaskMonitor monitor) throws IOException {
    this.provider = provider;
    BinaryReader reader = new BinaryReader(provider, true);
    // Parse headers, discover entries, and index them:
    fsih.storeFileWithParent(name, null, -1, false, length, metadata);
}
```
*[src/main/java/firmware/ifd/IntelFlashFileSystem.java:40-57](), [src/main/java/firmware/fmap/FlashMapFileSystem.java:42-51](), [src/main/java/cbfs/CBFSFileSystem.java:44-73]()*

Sources: 
- `src/main/java/firmware/ifd/IntelFlashFileSystem.java`
- `src/main/java/firmware/fmap/FlashMapFileSystem.java`
- `src/main/java/cbfs/CBFSFileSystem.java`

---

## Container File System Implementations

The extension implements several domain-specific container parsers. Each exposes specific structural regions or file payloads to Ghidra's analysis engine.

```mermaid
graph TD
    Root["Firmware Image ByteProvider"] --> IFD["IntelFlashFileSystem"]
    Root --> FMAP["FlashMapFileSystem"]
    Root --> CBFS["CBFSFileSystem"]
    Root --> FV["UEFIFirmwareVolumeFileSystem"]
    Root --> ROM["OptionROMFileSystem"]

    IFD --> Reg["IntelFlashRegion"]
    FMAP --> Area["FlashMapArea"]
    CBFS --> CBF["CBFSFile"]
    FV --> FFS["UEFIFFSFile"]
    ROM --> Opt["OptionROMHeader"]

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
    class Root,IFD,FMAP,CBFS,FV,ROM,Reg,Area,CBF,FFS,Opt default;
```
*Figure 2.2: Mapping of firmware container file system classes to their underlying metadata units.*

### Intel Flash Descriptor (IFD)
The Intel Flash Descriptor container parses master flash configurations, component parameters, and region address maps (such as BIOS, Management Engine, and Gigabit Ethernet regions) found at the base of modern Intel platform firmware images.

- **Key Classes**: `IntelFlashDescriptor`, `IntelFlashRegion`, `IntelFlashFileSystem`, `IntelFlashFileSystemFactory`
- **For details, see [Intel Flash Descriptor (IFD)](#2.1)**

Sources:
- `src/main/java/firmware/ifd/IntelFlashDescriptor.java`
- `src/main/java/firmware/ifd/IntelFlashFileSystem.java`

### Coreboot Filesystem (CBFS)
CBFS is a lightweight archive format used by coreboot to store boot payloads, configuration files, and option ROMs. The parser handles master headers, file alignment rules, decompression attributes, and metadata structures.

- **Key Classes**: `CBFSHeader`, `CBFSFile`, `CBFSFileSystem`, `CBFSFileSystemFactory`
- **For details, see [Coreboot Filesystem (CBFS)](#2.2)**

Sources:
- `src/main/java/cbfs/CBFSFileSystem.java`

### Flash Map (FMAP)
The Flash Map format defines contiguous partition layouts across flash chips, commonly used in coreboot and ChromeOS environments. The filesystem exposes these named physical areas as virtual files.

- **Key Classes**: `FlashMapHeader`, `FlashMapArea`, `FlashMapFileSystem`, `FlashMapFileSystemFactory`
- **For details, see [Flash Map (FMAP)](#2.3)**

Sources:
- `src/main/java/fmap/FlashMapFileSystem.java`

### UEFI Firmware Volumes and FFS
UEFI Firmware Volumes (FV) contain Firmware File System (FFS) files, which in turn encapsulate section streams (such as PE32 executables, UI names, and compressed data). The `uefi_fv` package provides robust signature scanning (`_FVH`), checksum validation, and hierarchical section decomposition.

- **Key Classes**: `UEFIFirmwareVolumeHeader`, `UEFIFFSFile`, `FFSSection`, `UEFIFirmwareVolumeFileSystem`
- **For details, see [UEFI Firmware Volumes and FFS](#2.4)**

Sources:
- `src/main/java/firmware/uefi_fv/`

### PCI Option ROMs
Option ROMs contain legacy x86 real-mode code, UEFI execution drivers, or hybrid containers. The `option_rom` package processes PCI Data Structures, header dispatching, and device lists.

- **Key Classes**: `OptionROMHeader`, `OptionROMHeaderFactory`, `OptionROMFileSystem`
- **For details, see [PCI Option ROMs](#2.5)**

Sources:
- `src/main/java/firmware/option_rom/`

---

