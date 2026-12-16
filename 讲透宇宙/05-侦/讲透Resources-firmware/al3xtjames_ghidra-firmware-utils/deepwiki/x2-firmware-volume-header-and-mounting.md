<!-- source: DeepWiki mcp.deepwiki.com · repo al3xtjames/ghidra-firmware-utils · extra page Firmware Volume Header and Mounting · fetched 2026-11-16 -->

# Firmware Volume Header and Mounting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/firmware/uefi_fv/UEFIFirmwareVolumeConstants.java](src/main/java/firmware/uefi_fv/UEFIFirmwareVolumeConstants.java)
- [src/main/java/firmware/uefi_fv/UEFIFirmwareVolumeFileSystem.java](src/main/java/firmware/uefi_fv/UEFIFirmwareVolumeFileSystem.java)
- [src/main/java/firmware/uefi_fv/UEFIFirmwareVolumeFileSystemFactory.java](src/main/java/firmware/uefi_fv/UEFIFirmwareVolumeFileSystemFactory.java)
- [src/main/java/firmware/uefi_fv/UEFIFirmwareVolumeHeader.java](src/main/java/firmware/uefi_fv/UEFIFirmwareVolumeHeader.java)

</details>



## Purpose and Scope
This section covers the technical implementation of UEFI Firmware Volume (FV) parsing and mounting within the `firmware.uefi_fv` package. It details `_FVH` signature scanning, header layout validation, attribute parsing (including legacy and V2 attributes), revision handling, extended headers, NVRAM volume recognition, and how `UEFIFirmwareVolumeFileSystem` exposes firmware volumes and FFS contents through Ghidra's `GFileSystem` framework.

---

## 1. _FVH Signature Scanning and Discovery
UEFI firmware volumes do not necessarily start at offset zero of a binary container (they may be embedded within Intel Flash Descriptors or Flash Maps). Discovery relies on scanning a `ByteProvider` for the ASCII signature `_FVH` (`0x4856465f` in little-endian representation) located at offset 40 (`SIGNATURE_OFFSET`) within the volume header.

The scanning logic is implemented in `UEFIFirmwareVolumeHeader.findNext()`, which iterates through the provider, checks task monitor cancellation, matches the signature offset, and validates that the remaining stream length can accommodate the minimum header size [src/main/java/firmware/uefi_fv/UEFIFirmwareVolumeHeader.java:100-126](). 

This scanning mechanism is leveraged by `UEFIFirmwareVolumeFileSystemFactory.probe()` to quickly determine whether a given file or byte stream contains a valid UEFI firmware volume [src/main/java/firmware/uefi_fv/UEFIFirmwareVolumeFileSystemFactory.java:31-36]().

```mermaid
graph TD
    A["ByteProvider"] --> B["UEFIFirmwareVolumeFileSystemFactory.probe"]
    B --> C["UEFIFirmwareVolumeHeader.findNext"]
    C --> D["BinaryReader"]
    D --> E{"Match _FVH at offset 40?"}
    E -->|Yes| F["Return Header Offset"]
    E -->|No| G["Continue Scan / Return -1"]

    sub5["Sources: src/main/java/firmware/uefi_fv/UEFIFirmwareVolumeHeader.java, src/main/java/firmware/uefi_fv/UEFIFirmwareVolumeFileSystemFactory.java"]
    style sub5 fill:none,stroke:none
```
Sources: [src/main/java/firmware/uefi_fv/UEFIFirmwareVolumeHeader.java:100-126](), [src/main/java/firmware/uefi_fv/UEFIFirmwareVolumeFileSystemFactory.java:28-36]()

---

## 2. Header Fields, Revisions, and Attributes
Once a valid signature offset is located, `UEFIFirmwareVolumeHeader` constructs the volume metadata by reading sequential fields from a `BinaryReader` [src/main/java/firmware/uefi_fv/UEFIFirmwareVolumeHeader.java:156-166]().

### Header Structure Layout
- **Reset Vector**: 16 bytes of zero padding (`zeroVector`) [src/main/java/firmware/uefi_fv/UEFIFirmwareVolumeHeader.java:44, 159]()
- **File System GUID**: 16-byte unique identifier (`fileSystemGuid`) parsed via `UUIDUtils.fromBinaryReader()` [src/main/java/firmware/uefi_fv/UEFIFirmwareVolumeHeader.java:45, 161]()
- **Volume Size**: 64-bit integer (`size`) representing the total size of the firmware volume [src/main/java/firmware/uefi_fv/UEFIFirmwareVolumeHeader.java:46, 162]()
- **Signature**: 4-byte ASCII value (`_FVH`) [src/main/java/firmware/uefi_fv/UEFIFirmwareVolumeHeader.java:47]()
- **Attributes**: 32-bit bitmask (`attributes`) defining volume capabilities and alignment [src/main/java/firmware/uefi_fv/UEFIFirmwareVolumeHeader.java:48]()
- **Header Size**: 16-bit integer (`headerSize`) specifying the size of the FV header structure [src/main/java/firmware/uefi_fv/UEFIFirmwareVolumeHeader.java:49]()
- **Checksum**: 16-bit header checksum (`checksum`) [src/main/java/firmware/uefi_fv/UEFIFirmwareVolumeHeader.java:50]()
- **Extended Header Offset**: 16-bit offset (`extendedHeaderOffset`) used in Revision 2 headers [src/main/java/firmware/uefi_fv/UEFIFirmwareVolumeHeader.java:51]()
- **Revision**: 8-bit revision identifier (`revision`) [src/main/java/firmware/uefi_fv/UEFIFirmwareVolumeHeader.java:53]()

### Attributes and V2 Constants
Attributes are defined in `UEFIFirmwareVolumeConstants`. Legacy attributes (`Attributes`) cover basic alignment, fixed positioning, and memory mapping flags [src/main/java/firmware/uefi_fv/UEFIFirmwareVolumeConstants.java:37-41](). Expanded attributes (`AttributesV2`) introduce fine-grained capabilities such as read/write disabled/enabled statuses, lock capabilities, erase polarity, weak alignments, and specific alignment boundaries ranging from 1 byte up to 2GB (`ALIGNMENT_1` through `ALIGNMENT_2G`) [src/main/java/firmware/uefi_fv/UEFIFirmwareVolumeConstants.java:44-94]().

Sources: [src/main/java/firmware/uefi_fv/UEFIFirmwareVolumeHeader.java:34-88](), [src/main/java/firmware/uefi_fv/UEFIFirmwareVolumeConstants.java:24-94]()

---

## 3. Extended Headers and NVRAM Volumes
Depending on the header revision, firmware volumes may include an extended header structure.

### Extended Headers
If the revision indicates support for extended headers, `extendedHeaderOffset` points relative to the start of the FV header. The extended header provides:
- **Firmware Volume Name**: A 16-byte `UUID` (`fvName`) identifying the specific volume [src/main/java/firmware/uefi_fv/UEFIFirmwareVolumeHeader.java:79, 142]()
- **Extended Header Size**: A 32-bit integer (`extendedHeaderSize`) [src/main/java/firmware/uefi_fv/UEFIFirmwareVolumeHeader.java:80, 143]()

### NVRAM Volumes
Firmware volumes acting as variable storage stores are identified by comparing their file system GUID against `EFI_SYSTEM_NV_DATA_FV_GUID` (`FFF12B8D-7696-4C8B-A985-2747075B4F50`), defined in `UEFIFirmwareVolumeConstants` [src/main/java/firmware/uefi_fv/UEFIFirmwareVolumeConstants.java:96-98]().

```mermaid
graph TD
    A["UEFIFirmwareVolumeHeader"] --> B{"Revision Check"}
    B -->|Revision 2| C["Read extendedHeaderOffset"]
    C --> D["Parse fvName UUID"]
    C --> E["Parse extendedHeaderSize"]
    B -->|Standard/Rev 1| F["Skip Extended Header"]
    A --> G{"fileSystemGuid match?"}
    G -->|Match EFI_SYSTEM_NV_DATA_FV_GUID| H["Identify as NVRAM Volume"]
    G -->|Other GUID| I["Standard Firmware Volume"]

    sub1["Sources: src/main/java/firmware/uefi_fv/UEFIFirmwareVolumeHeader.java, src/main/java/firmware/uefi_fv/UEFIFirmwareVolumeConstants.java"]
    style sub1 fill:none,stroke:none
```
Sources: [src/main/java/firmware/uefi_fv/UEFIFirmwareVolumeHeader.java:130-146](), [src/main/java/firmware/uefi_fv/UEFIFirmwareVolumeConstants.java:96-98]()

---

## 4. UEFIFirmwareVolumeFileSystem Mounting and Indexing
The `UEFIFirmwareVolumeFileSystem` class implements Ghidra's `GFileSystem` interface to expose firmware volumes and their internal FFS files as a virtual file hierarchy [src/main/java/firmware/uefi_fv/UEFIFirmwareVolumeFileSystem.java:32-33]().

### Mounting Workflow
1. The `mount()` method initializes a task monitor and sets up a `BinaryReader` on the provided `ByteProvider` [src/main/java/firmware/uefi_fv/UEFIFirmwareVolumeFileSystem.java:44-50]().
2. It invokes `UEFIFirmwareVolumeHeader.findNext()` to locate firmware volumes sequentially [src/main/java/firmware/uefi_fv/UEFIFirmwareVolumeFileSystem.java:51]().
3. Each discovered volume header is parsed and added as a directory entry into the `FileSystemIndexHelper<UEFIFile>` (`fsih`) [src/main/java/firmware/uefi_fv/UEFIFirmwareVolumeFileSystem.java:53-59]().
4. Subsequent FFS files and sections contained within the volume are indexed under the volume directory.

### File Retrieval and Attributes
- **`lookup(String path)`**: Resolves virtual file paths through `fsih.lookup(path)` [src/main/java/firmware/uefi_fv/UEFIFirmwareVolumeFileSystem.java:62-65]().
- **`getByteProvider(GFile file, TaskMonitor monitor)`**: Extracts the underlying `ByteProvider` for `FFSSection` or `FFSRawFile` instances, wrapping them in a `ByteProviderWrapper` [src/main/java/firmware/uefi_fv/UEFIFirmwareVolumeFileSystem.java:83-97]().
- **`getFileAttributes(GFile file, TaskMonitor monitor)`**: Retrieves file attributes associated with the metadata object [src/main/java/firmware/uefi_fv/UEFIFirmwareVolumeFileSystem.java:99-103]().
- **`close()`**: Cleans up active references via `FileSystemRefManager`, closes the underlying `ByteProvider`, and clears the index helper [src/main/java/firmware/uefi_fv/UEFIFirmwareVolumeFileSystem.java:67-75]().

```mermaid
graph TD
    A["ByteProvider"] --> B["UEFIFirmwareVolumeFileSystem.mount"]
    B --> C["UEFIFirmwareVolumeHeader.findNext"]
    C --> D["UEFIFirmwareVolumeHeader Constructor"]
    D --> E["FileSystemIndexHelper.getRootDir"]
    E --> F["Populate Virtual Directory Tree"]
    F --> G["GFileSystem Ready for Listing/Lookup"]

    sub2["Sources: src/main/java/firmware/uefi_fv/UEFIFirmwareVolumeFileSystem.java, src/main/java/firmware/uefi_fv/UEFIFirmwareVolumeHeader.java"]
    style sub2 fill:none,stroke:none
```
Sources: [src/main/java/firmware/uefi_fv/UEFIFirmwareVolumeFileSystem.java:32-131]()

---

