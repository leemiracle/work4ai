<!-- source: DeepWiki mcp.deepwiki.com · repo al3xtjames/ghidra-firmware-utils · page 7 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [ghidra_scripts/README.txt](ghidra_scripts/README.txt)
- [ghidra_scripts/UEFIHelper.java](ghidra_scripts/UEFIHelper.java)
- [src/main/java/firmware/ifd/IntelFlashDescriptor.java](src/main/java/firmware/ifd/IntelFlashDescriptor.java)
- [src/main/java/firmware/ifd/IntelFlashDescriptorConstants.java](src/main/java/firmware/ifd/IntelFlashDescriptorConstants.java)
- [src/main/java/firmware/ifd/IntelFlashFileSystem.java](src/main/java/firmware/ifd/IntelFlashFileSystem.java)
- [src/main/java/firmware/uefi_fv/UEFIFirmwareVolumeConstants.java](src/main/java/firmware/uefi_fv/UEFIFirmwareVolumeConstants.java)
- [src/main/java/firmware/uefi_fv/UEFIFirmwareVolumeFileSystem.java](src/main/java/firmware/uefi_fv/UEFIFirmwareVolumeFileSystem.java)
- [src/main/java/firmware/uefi_fv/UEFIFirmwareVolumeHeader.java](src/main/java/firmware/uefi_fv/UEFIFirmwareVolumeHeader.java)

</details>



This page provides technical definitions and architectural context for firmware and Ghidra terms referenced across the `ghidra-firmware-utils` codebase. Each entry details the core definition, its role in firmware specifications or Ghidra internals, and pointers to corresponding implementation code.

---

## 1. Firmware Container and Layout Terms

### UEFI (Unified Extensible Firmware Interface)
The modern industry-standard specification for a PC boot firmware interface, replacing legacy BIOS. In `ghidra-firmware-utils`, UEFI components—such as Firmware Volumes, FFS files, and TE executables—are parsed, mounted as filesystems, or loaded directly into Ghidra programs.
- Sources: [README.md:1-31]()

### FV (Firmware Volume)
A container format defined by the UEFI specification used to store firmware filesystem files (FFS). Firmware volumes are identified by the `_FVH` signature and contain attributes, block maps, and an optional extended header [src/main/java/firmware/uefi_fv/UEFIFirmwareVolumeHeader.java:34-88]().
- Key code entity: `firmware.uefi_fv.UEFIFirmwareVolumeHeader` and `firmware.uefi_fv.UEFIFirmwareVolumeFileSystem` [src/main/java/firmware/uefi_fv/UEFIFirmwareVolumeFileSystem.java:32-42]()
- Sources: [src/main/java/firmware/uefi_fv/UEFIFirmwareVolumeHeader.java:34-88](), [src/main/java/firmware/uefi_fv/UEFIFirmwareVolumeFileSystem.java:32-42]()

### FFS (Firmware File System)
The hierarchical file system format used inside UEFI Firmware Volumes. FFS files contain uniform headers, integrity checksums, file GUIDs, and encapsulated data sections (e.g., PE images, raw data, UI names, or compressed sections).
- Sources: [README.md:15-22]()

### IFD (Intel Flash Descriptor)
A proprietary structural layout located at the very beginning of Intel SPI flash chips. It partitions the flash storage into discrete regions (e.g., Flash Descriptor, BIOS, Management Engine, Gigabit Ethernet) controlled by access permissions and base/limit address registers [src/main/java/firmware/ifd/IntelFlashDescriptor.java:30-134]().
- Key code entity: `firmware.ifd.IntelFlashDescriptor` and `firmware.ifd.IntelFlashFileSystem` [src/main/java/firmware/ifd/IntelFlashFileSystem.java:28-38]()
- Sources: [src/main/java/firmware/ifd/IntelFlashDescriptor.java:30-134](), [src/main/java/firmware/ifd/IntelFlashFileSystem.java:28-38]()

### FLMAP0 (Flash Map Register 0)
An Intel Flash Descriptor register that encodes the base addresses and counts for both the Component Section and the Region Section within an IFD image [src/main/java/firmware/ifd/IntelFlashDescriptor.java:30-60]().
- Sources: [src/main/java/firmware/ifd/IntelFlashDescriptor.java:30-60]()

### CBFS (Coreboot Filesystem)
The simple flat file system used by coreboot to store payload components, bootloaders, and configuration data. Parsed by the codebase to display files and manage embedded compression attributes [README.md:15-19]().
- Sources: [README.md:15-19]()

### FMAP (Flash Map)
A metadata structure used in coreboot and modern firmware layouts to describe physical regions of flash memory in a standardized, machine-parsable map format [README.md:15-17]().
- Sources: [README.md:15-17]()

### Option ROM & PCIR
A firmware image stored on an expansion card (such as a GPU or network controller) executed during system initialization. Option ROMs can be legacy x86 real-mode binaries or UEFI driver images. The **PCIR** (PCI Data Structure) header immediately follows the ROM header to define image types, manufacturer IDs, and multi-image chaining flags [README.md:8-14]().
- Sources: [README.md:8-14]()

---

## 2. Binary Executable and Runtime Contexts

### TE (Terse Executable)
A stripped-down PE/COFF derivative format optimized for UEFI pre-EFI initialization (PEI) and driver phases. It strips standard PE headers to save space and relies on a `TerseExecutableHeader` and base relocation data.
- Key code entity: `firmware.uefi_te.TELoader` and `firmware.uefi_te.TerseExecutableHeader` [ghidra_scripts/UEFIHelper.java:19-20]()
- Sources: [README.md:23-25](), [ghidra_scripts/UEFIHelper.java:19-20]()

### PE (Portable Executable)
The standard binary execution format for Win32 and UEFI applications/drivers (`.efi`). Loaded into Ghidra via standard loaders or unpacked from FFS sections.
- Sources: [README.md:70-76]()

### gBS / gRT / gST
Global pointers defined in the UEFI specification representing foundational system services:
- `gST`: Pointer to the `EFI_SYSTEM_TABLE`.
- `gBS`: Pointer to `EFI_BOOT_SERVICES` (memory allocation, protocol handlers, event services).
- `gRT`: Pointer to `EFI_RUNTIME_SERVICES` (time, variables, system reset).
- These pointers are automatically located, typed, and referenced by the `UEFIHelper.java` analysis script [README.md:26-30]().
- Sources: [README.md:26-30](), [ghidra_scripts/UEFIHelper.java:48-52]()

---

## 3. Compression and Interoperability Subsystems

### Tiano / EFI Compression
A custom LZ77-variant compression algorithm utilized across UEFI firmware volumes and coreboot payloads to compress FFS sections and executables. Decompressed natively via JNI bindings (`efidecompress` library) [README.md:111-118]().
- Sources: [README.md:111-118]()

### JNI (Java Native Interface)
The bridge mechanism allowing Java-side classes (such as `EFIDecompressor`) to invoke native C routines (`efidecompress.c`) for high-performance firmware stream decompression.
- Sources: [README.md:111-118]()

---

## 4. Ghidra Framework Architecture Terms

### GFileSystem
Ghidra's extensible virtual file system API (`ghidra.formats.gfilesystem.GFileSystem`). The extension implements several custom filesystem providers (`IntelFlashFileSystem`, `UEFIFirmwareVolumeFileSystem`) to let analysts browse nested binary containers natively inside Ghidra [src/main/java/firmware/ifd/IntelFlashFileSystem.java:28-38](), [src/main/java/firmware/uefi_fv/UEFIFirmwareVolumeFileSystem.java:32-42]().
- Sources: [src/main/java/firmware/ifd/IntelFlashFileSystem.java:28-38](), [src/main/java/firmware/uefi_fv/UEFIFirmwareVolumeFileSystem.java:32-42]()

### ByteProvider
An abstraction interface (`ghidra.app.util.bin.ByteProvider`) providing random-access read operations over underlying firmware streams or file segments.
- Sources: [src/main/java/firmware/uefi_fv/UEFIFirmwareVolumeHeader.java:94-102]()

### FSRL (FileSystem Representation Language)
Ghidra's uniform locator string format (`ghidra.formats.gfilesystem.FSRLRoot`) used to reference files nested inside archive hierarchies and container images.
- Sources: [src/main/java/firmware/ifd/IntelFlashFileSystem.java:30-38]()

### GDT (Ghidra Data Type Archive)
Precompiled archive files (`.gdt`) storing structured C type definitions, enums, and UEFI API signatures. Loaded programmatically via `DataTypeManagerService` inside helper workflows [ghidra_scripts/UEFIHelper.java:70-84]().
- Sources: [ghidra_scripts/UEFIHelper.java:70-84]()

### GUID (Globally Unique Identifier)
A 16-byte identifier used extensively throughout UEFI to uniquely tag firmware file systems, FFS files, protocols, and vendor attributes. Managed via `firmware.common.UUIDUtils` and looked up against `data/guids.csv` [README.md:122-122]().
- Sources: [README.md:122-122](), [src/main/java/firmware/uefi_fv/UEFIFirmwareVolumeHeader.java:158-162]()

---

## 5. Architectural Entity Mapping

The following diagrams bridge natural language concepts to concrete codebase entities.

### Diagram 1: Firmware Concept to Code Entity Mapping
```mermaid
graph TD
    FirmwareVolume["UEFI Firmware Volume (_FVH)"] --> UEFIFVH["UEFIFirmwareVolumeHeader"]
    FirmwareVolume --> UEFIFS["UEFIFirmwareVolumeFileSystem"]
    IntelFlash["Intel Flash Descriptor (IFD)"] --> IFDClass["IntelFlashDescriptor"]
    IntelFlash --> IFDFS["IntelFlashFileSystem"]
    Coreboot["Coreboot Filesystem (CBFS)"] --> CBFSHeader["CBFSHeader"]
    OptionROM["PCI Option ROM"] --> ROMHeader["OptionROMHeaderFactory"]
    TerseExec["Terse Executable (TE)"] --> TELoader["TELoader"]

    style UEFIFVH fill:none,stroke:#000,stroke-width:1px
    style UEFIFS fill:none,stroke:#000,stroke-width:1px
    style IFDClass fill:none,stroke:#000,stroke-width:1px
    style IFDFS fill:none,stroke:#000,stroke-width:1px
    style CBFSHeader fill:none,stroke:#000,stroke-width:1px
    style ROMHeader fill:none,stroke:#000,stroke-width:1px
    style TELoader fill:none,stroke:#000,stroke-width:1px
```
Sources: [README.md:8-30](), [src/main/java/firmware/ifd/IntelFlashDescriptor.java:30-134](), [src/main/java/firmware/uefi_fv/UEFIFirmwareVolumeHeader.java:34-88]()

### Diagram 2: Ghidra Extension Infrastructure Mapping
```mermaid
graph TD
    VirtualFS["GFileSystem Provider"] --> IFDSystem["IntelFlashFileSystem"]
    VirtualFS --> FVSystem["UEFIFirmwareVolumeFileSystem"]
    BinaryAccess["Byte Access Layer"] --> Provider["ByteProvider"]
    BinaryAccess --> Reader["BinaryReader"]
    ScriptAnalysis["Analysis Script"] --> Script["UEFIHelper.java"]
    ScriptAnalysis --> Archive["DataTypeManagerService"]
    NativeComp["Compression Subsystem"] --> JNI["JNILibraryLoader"]
    NativeComp --> CDecompress["efidecompress.c"]

    style IFDSystem fill:none,stroke:#000,stroke-width:1px
    style FVSystem fill:none,stroke:#000,stroke-width:1px
    style Provider fill:none,stroke:#000,stroke-width:1px
    style Reader fill:none,stroke:#000,stroke-width:1px
    style Script fill:none,stroke:#000,stroke-width:1px
    style Archive fill:none,stroke:#000,stroke-width:1px
    style JNI fill:none,stroke:#000,stroke-width:1px
    style CDecompress fill:none,stroke:#000,stroke-width:1px
```
Sources: [ghidra_scripts/UEFIHelper.java:48-84](), [src/main/java/firmware/ifd/IntelFlashFileSystem.java:28-38](), [src/main/java/firmware/uefi_fv/UEFIFirmwareVolumeFileSystem.java:32-42]()