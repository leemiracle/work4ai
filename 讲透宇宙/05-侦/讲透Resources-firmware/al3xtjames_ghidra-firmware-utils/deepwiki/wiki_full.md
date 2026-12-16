# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.editorconfig](.editorconfig)
- [Module.manifest](Module.manifest)
- [README.md](README.md)
- [extension.properties](extension.properties)

</details>



## Purpose and Scope

`ghidra-firmware-utils` is a specialized Ghidra extension designed to facilitate PC firmware reverse engineering [README.md:1-4](). Firmware analysis often involves navigating complex container formats, proprietary filesystem structures, compressed binary payloads, and hardware-specific boot stages (such as Intel Flash Descriptors, coreboot, and UEFI firmware volumes). This extension integrates parsers, binary loaders, native decompression utilities, and automated analysis scripts directly into Ghidra's workflow [README.md:7-31](). 

The extension requires Ghidra 12.0 or newer and JDK 21 or newer [README.md:33](). For details on installation, environment configuration, and GUI workflows, see [Installation and Usage](#1.1). For details on the repository's directory layout and how Ghidra discovers modules, loaders, and filesystem factories, see [Module Layout and Ghidra Integration Points](#1.2).

Sources: [README.md:1-33]()

## High-Level Architecture

The extension is organized into several distinct subsystems that hook into Ghidra's loader, filesystem (`GFileSystem`), and script manager frameworks [README.md:7-31](). 

Diagram: Architecture Component Mapping

```mermaid
graph TD
    subgraph "Extension Subsystems"
        A[""Container File Systems"" --> B[""IntelFlashFileSystem (firmware.ifd)""]
        A --> C[""CBFSFileSystem (firmware.cbfs)""]
        A --> D[""UEFIFirmwareVolumeFileSystem (firmware.uefi_fv)""]
        A --> E[""FlashMapFileSystem (firmware.fmap)""]
        A --> F[""OptionROMFileSystem (firmware.optionrom)""]
        
        G[""Binary Loaders"" --> H[""TELoader (loaders.te)""]
        G --> I[""LegacyOptionROMLoader (loaders.optionrom)""]
        
        J[""Decompression Subsystem"" --> K[""EFIDecompressor / TianoDecompressor""]
        J --> L[""libefidecompress.so / .dll (efidecompress)""]
        
        M[""Analysis & Data"" --> N[""UEFIHelper.java (ghidra_scripts)""]
        M --> O[""guids.csv & .gdt Type Libraries (data)""]
    end
```

Sources: [README.md:7-31]()

### Core Subsystems

- **Firmware Container File Systems**: Implements `GFileSystem` providers to expose nested firmware volumes, flash maps, and files from container formats such as Intel Flash Descriptors (IFD), Flash Maps (FMAP), coreboot filesystems (CBFS), UEFI Firmware Volumes (FV/FFS), and PCI Option ROMs [README.md:15-21]().
- **Binary Loaders**: Implements Ghidra `AbstractLibrarySupportLoader` classes to parse and load specialized binary formats, including Terse Executable (TE) binaries and legacy x86 option ROMs [README.md:8-25]().
- **Decompression Subsystem**: Provides Java wrappers around a native C shared library (`efidecompress`) implementing UEFI/Tiano compression and decompression routines required for compressed FFS sections and CBFS files [README.md:11-19]().
- **UEFI Analysis Helpers and Data**: Supplies automated post-load helper scripts (`UEFIHelper.java`), a comprehensive GUID database (`guids.csv`), and pre-generated EDK2 data type libraries (`.gdt`) to restore type definitions, global pointers, and entry points [README.md:26-30]().

Sources: [README.md:7-31](), [extension.properties:1-5]()

## Child Pages and Documentation Structure

Detailed documentation for specific modules and subsystems is organized into the following child pages:

- [Installation and Usage](#1.1) — Instructions for building, installing, and utilizing loaders, filesystems, and scripts through the Ghidra user interface [README.md:32-102]().
- [Module Layout and Ghidra Integration Points](#1.2) — Structural breakdown of the source tree, integration descriptors, and Ghidra discovery mechanisms.
- Firmware Container File Systems [README.md:15-21]() — In-depth architectural coverage of IFD [README.md:119](), CBFS [README.md:18](), FMAP [README.md:16](), UEFI FV/FFS [README.md:20](), and PCI Option ROMs [README.md:8]().
- Binary Loaders [README.md:8-25]() — Technical documentation for TE loaders [README.md:23]() and legacy x86 Option ROM loaders [README.md:8]().
- Decompression Subsystem [README.md:11-19]() — Implementation details of the native JNI library and Java decompressor bindings.
- UEFI Analysis Helpers and Data [README.md:26-30]() — Walkthrough of `UEFIHelper.java` [README.md:94](), GUID lookup utilities [README.md:122](), and EDK2 data type library generation [README.md:124]().
- Build and CI [README.md:35-62]() — Gradle build configurations [README.md:35](), native library staging, and GitHub Actions CI pipelines.
- Glossary — Definitions of domain-specific firmware and Ghidra terms.

Sources: [README.md:8-130]()

---

# Page: Installation and Usage

# Installation and Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [ghidra_scripts/README.txt](ghidra_scripts/README.txt)
- [ghidra_scripts/UEFIHelper.java](ghidra_scripts/UEFIHelper.java)
- [lib/README.txt](lib/README.txt)

</details>



## Purpose and Scope

This page details the prerequisites, compilation workflow, installation procedure, and operational usage for the `ghidra-firmware-utils` extension. It covers setting up the development environment, building the extension module via Gradle, staging the extension within Ghidra, operating the firmware container file systems and loaders from the graphical user interface, and executing post-load analysis using the `UEFIHelper` script.

---

## Prerequisites and Version Compatibility

Building and running the extension requires specific runtime environments for both Java and Ghidra [README.md:33-62]():

- **Java Development Kit (JDK):** JDK 21 or newer. The extension must be compiled with the same Java runtime environment utilized by the local Ghidra installation to prevent native binding or runtime type mismatches [README.md:33-34,59-62]().
- **Ghidra:** Ghidra 12.0 or newer [README.md:33]().
- **Environment Configuration:** The build system requires the `GHIDRA_INSTALL_DIR` environment variable or project property to locate core Ghidra libraries and deployment scripts [README.md:35-48]().

```bash
# Setting environment variable prior to building
export GHIDRA_INSTALL_DIR="/path/to/ghidra"
./gradlew
``` [README.md:40-43]()

Alternatively, `GHIDRA_INSTALL_DIR` can be defined via a `gradle.properties` file in the repository root directory [README.md:45-48]():

```properties
GHIDRA_INSTALL_DIR=/path/to/ghidra
``` [README.md:47]()]

Sources:
- `README.md:33-62`

---

## Building and Installing the Extension

The build process uses Ghidra's standard Gradle infrastructure to compile Java classes, compile native JNI decompression libraries, stage resources, and package the entire module into a distributable archive [README.md:35-58]().

1. Execute the Gradle wrapper script in the root directory to build the extension [README.md:42]():
   ```bash
   ./gradlew
   ```
2. Locate the generated extension zip file inside the `dist/` directory [README.md:56]().
3. Open Ghidra, navigate to **File > Install Extensions**, click the green plus icon, and select the built extension zip file [README.md:56-57]().
4. Restart Ghidra when prompted to complete the installation [README.md:57]().

Sources:
- `README.md:35-62`

---

## GUI Usage of Loaders and Filesystems

### PCI Option ROM Loader

PCI option ROMs can contain legacy x86 code, UEFI executables, or hybrid configurations combining multiple images [README.md:9-13,65-76]().

- **Legacy x86 Option ROMs:** Import the binary directly into Ghidra and ensure the binary format is configured as **x86 PCI Option ROM** [README.md:66-68](). This triggers automatic markup of header structures, the `PCIR` data structure, device lists, and entry point creation [README.md:12-13,65-68]().
- **Hybrid and UEFI Option ROMs:** Import the binary and select **File system** when prompted for the import mode [README.md:70-73](). The filesystem provider exposes individual images contained within the ROM [README.md:73-75](). Legacy images route to the option ROM loader, while UEFI images route to the PE loader with integrated compression support [README.md:74-75](). Right-clicking an image and selecting **Get Info** displays metadata [README.md:75-76]().

Sources:
- `README.md:9-13`, `README.md:65-76`

### Firmware Image Loader

Firmware images containing Intel Flash Descriptors (IFD), Flash Maps (FMAP), Coreboot Filesystems (CBFS), or UEFI Firmware Volumes (FV) are supported [README.md:15-21,78-89]().

- **Container Inspection:** Import the firmware image using the **File system** import mode to inspect embedded regions, volumes, and files [README.md:80-83]().
- **Nested Firmware Volumes:** UEFI images frequently embed secondary firmware volumes inside freeform or raw files (or FFS sections) [README.md:84-86](). Right-clicking these nodes and choosing **Open File System** mounts the nested firmware volume [README.md:85-87](). If no volume parser matches, an error message (`No file system provider for...`) is thrown [README.md:87-89]().

Sources:
- `README.md:15-21`, `README.md:78-89`

---

## UEFI Helper Script Execution and Configuration

The `UEFIHelper` script executes post-load analysis passes on loaded binaries, fixing entry point signatures, resolving known GUIDs, and propagating global pointer tables [README.md:26-30,90-96]().

### Script Execution Flow

1. Open the Script Manager via **Window -> Script Manager** [README.md:94-95]().
2. Locate and execute `UEFIHelper.java` [README.md:94-95]().
3. The script retrieves data type managers, inspects the program environment, updates `_ModuleEntryPoint` signatures, parses binary data segments for GUID references, and propagates global variable types via decompiler analysis [ghidra_scripts/UEFIHelper.java:51-177]().

### Diagram: UEFIHelper Analysis Pipeline

```mermaid
graph TD
    A[StartScript: UEFIHelper.java] --> B[loadDataTypeLibrary: DataTypeManagerService]
    B --> C[Open uefi_*.gdt Archives]
    C --> D[Locate EntryPoint: _ModuleEntryPoint]
    D --> E[updateFunctionSignature: ParameterList]
    E --> F[defineData: GUID & Global Tables]
    F --> G[propagateGlobalVariables: ClangTokenGroup]
    G --> H[AutoAnalysisManager: Complete]

    style A fill:none,stroke:#000,stroke-width:2px
    style H fill:none,stroke:#000,stroke-width:2px
```
*Figure 1.1.1: Control flow and data operations during `UEFIHelper` execution [ghidra_scripts/UEFIHelper.java:51-177]().*

Sources:
- `README.md:26-30`, `README.md:90-101`, `ghidra_scripts/UEFIHelper.java:51-177`

### Modifying UEFI Data Type Libraries

To update or customize the data type libraries (`data/uefi_*.gdt`):
1. Modify the C preprocessor template configuration in `data/gen_prf.sh` [README.md:97-98]().
2. Generate new PRF intermediate files [README.md:98]().
3. Open the generated PRF file in Ghidra via **File -> Parse C Source** [README.md:98-99]().
4. Select **Parse to File...** to compile the updated archive, overwrite the original files in `data/`, and rebuild the module extension [README.md:99-101]().

Sources:
- `README.md:97-101`

---

## Architecture Integration Overview

```mermaid
graph TD
    sub-graph-gui[Ghidra GUI Workspace] --> |"File > Install Extensions"| A[Extension ZIP Module]
    sub-graph-gui --> |"Import File System"| B[Firmware Container Loaders]
    sub-graph-gui --> |"Script Manager"| C[UEFIHelper.java]

    A --> D[os/ Native Libraries]
    A --> E[data/ GUIDs & GDTs]
    B --> F[IntelFlashFileSystem]
    B --> G[CBFSFileSystem]
    B --> H[UEFIFirmwareVolumeFileSystem]
    B --> I[OptionROMFileSystem]
    C --> E

    style A fill:none,stroke:#000,stroke-width:2px
    style B fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
```
*Figure 1.1.2: Extension interaction paths mapping GUI operations to internal modules [README.md:32-101]().*

Sources:
- `README.md:32-101`, `ghidra_scripts/UEFIHelper.java:51-177`

---

# Page: Module Layout and Ghidra Integration Points

# Module Layout and Ghidra Integration Points

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.editorconfig](.editorconfig)
- [Module.manifest](Module.manifest)
- [extension.properties](extension.properties)
- [lib/README.txt](lib/README.txt)

</details>



The repository maps to a standard Ghidra extension module structure. Ghidra discovers modules, loaders, and file system providers through specific property files, manifests, and directory conventions. This page details the directory layout, metadata files, native binary staging areas, and the discovery mechanisms Ghidra uses to load custom firmware components.

---

## Extension Metadata and Manifests

Ghidra identifies an extension package using metadata files placed at the root of the module layout. 

* **`extension.properties`**: Defines the extension's identifier, description, author, and version string used by the Ghidra Front End when installing and displaying the extension [extension.properties:1-5]().
* **`Module.manifest`**: Specifies class path entries, native library dependencies, and module-level permissions required by the Ghidra ClassLoader during runtime initialization [Module.manifest:1-1]().

```
Sources: extension.properties:1-6, Module.manifest:1-1
```

---

## Directory Layout and Module Subdirectories

The repository uses a standard Ghidra module layout combined with Gradle build configurations to organize source code, data assets, native libraries, and scripts.

```
Sources: lib/README.txt:1-4
```

```mermaid
graph TD
    Root["ghidra-firmware-utils Root"] --> ExtProp["extension.properties"]
    Root --> Manifest["Module.manifest"]
    Root --> Src["src/main/java/"]
    Root --> Data["data/"]
    Root --> Lib["lib/"]
    Root --> OS["os/"]
    Root --> Scripts["ghidra_scripts/"]

    Src --> Loaders["ghidra/firmware/loader/"]
    Src --> FS["ghidra/firmware/filesystem/"]
    Src --> Decomp["ghidra/firmware/decompression/"]

    Data --> Guids["guids.csv"]
    Data --> Gdt["*.gdt"]

    Lib --> LibReadme["README.txt"]
    
    OS --> PlatformDirs["<platform>/"]
    PlatformDirs --> NativeLibs["libefidecompress.so / .dll / .dylib"]

    Scripts --> ScriptFiles["UEFIHelper.java"]
```

### Key Subdirectories
* **`src/main/java/`**: Houses the Java source code split across packages like `ghidra.firmware.loader`, `ghidra.firmware.filesystem`, and `ghidra.firmware.decompression`.
* **`data/`**: Contains auxiliary assets such as `guids.csv` for GUID resolution, pre-generated Ghidra Data Type libraries (`.gdt`), and script generation tools.
* **`lib/`**: Intended for third-party Java archive dependencies required by the module [lib/README.txt:1-3]().
* **`os/`**: Staging directory populated during the build process with platform-specific native decompression libraries (`libefidecompress` compiled for Windows, Linux, and macOS).
* **`ghidra_scripts/`**: Contains user-facing Ghidra scripts like `UEFIHelper.java` designed to run against loaded firmware binaries.

```
Sources: lib/README.txt:1-4, extension.properties:1-6, Module.manifest:1-1
```

---

## Ghidra Discovery Mechanisms

Ghidra uses classpath scanning via its extension mechanism to discover and load extension components at startup. The extension integrates into Ghidra through two primary extension points: **Binary Loaders** and **File System Factories**.

```mermaid
graph TD
    GhidraInit["Ghidra Application Startup"] --> Scan["Extension Classpath Scanner"]
    
    Scan --> LoaderDiscovery["Loader Extension Point"]
    LoaderDiscovery --> TELoader["TELoader"]
    LoaderDiscovery --> LegacyLoader["LegacyOptionROMLoader"]

    Scan --> FSDiscovery["GFileSystemFactory Extension Point"]
    FSDiscovery --> IFDFS["IntelFlashFileSystem"]
    FSDiscovery --> CBFSFS["CBFSFileSystem"]
    FSDiscovery --> FMAPFS["FlashMapFileSystem"]
    FSDiscovery --> UEFIFS["UEFIFirmwareVolumeFileSystem"]
    FSDiscovery --> OptionROMFS["OptionROMFileSystem"]
```

### Loader Discovery
Loaders extend Ghidra's `AbstractLibrarySupportLoader` class. During startup, Ghidra scans the extension classpath for classes extending `Loader`. 
* **`TELoader`**: Discovered and invoked when parsing Terse Executable binaries.
* **`LegacyOptionROMLoader`**: Discovered and invoked for legacy x86 option ROMs.

### File System Factory Discovery
File systems implement the `GFileSystemFactory` interface or integrate via Ghidra's file system service provider interface. When a container file (such as a Coreboot image, Intel Flash Descriptor, or UEFI Firmware Volume) is imported or dragged into the Ghidra project, the `GFileSystemService` iterates through registered `GFileSystem` implementations to test compatibility via `probe()`.
* **`IntelFlashFileSystem`**: Handles Intel Flash Descriptor images.
* **`CBFSFileSystem`**: Handles Coreboot Filesystems.
* **`FlashMapFileSystem`**: Handles FMAP regions.
* **`UEFIFirmwareVolumeFileSystem`**: Handles UEFI Firmware Volumes and FFS files.
* **`OptionROMFileSystem`**: Handles PCI Option ROM image containers.

```
Sources: extension.properties:1-6, Module.manifest:1-1
```

---

# Page: Firmware Container File Systems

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

# Page: Intel Flash Descriptor (IFD)

# Intel Flash Descriptor (IFD)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/firmware/ifd/IntelFlashDescriptor.java](src/main/java/firmware/ifd/IntelFlashDescriptor.java)
- [src/main/java/firmware/ifd/IntelFlashDescriptorConstants.java](src/main/java/firmware/ifd/IntelFlashDescriptorConstants.java)
- [src/main/java/firmware/ifd/IntelFlashFileSystem.java](src/main/java/firmware/ifd/IntelFlashFileSystem.java)
- [src/main/java/firmware/ifd/IntelFlashRegion.java](src/main/java/firmware/ifd/IntelFlashRegion.java)

</details>



## Purpose and Scope
The Intel Flash Descriptor (IFD) page documents the implementation of Intel Flash/Firmware Descriptor parsing, flash region extraction, and filesystem mounting provided by the `firmware.ifd` package. The IFD sits at the beginning of modern Intel-based firmware images, defining the physical layout, component attributes, and memory regions (such as BIOS, Intel Management Engine, and Gigabit Ethernet) [src/main/java/firmware/ifd/IntelFlashDescriptor.java:30-134](), [src/main/java/firmware/ifd/IntelFlashFileSystem.java:28-57]().

Sources: `[src/main/java/firmware/ifd/IntelFlashDescriptor.java:30-134]`, `[src/main/java/firmware/ifd/IntelFlashFileSystem.java:28-57]()`

---

## IFD Header, Signature, and FLMAP0 Parsing

The IFD parser expects a specific header layout at the start of the image. The header consists of a 16-byte reset vector (typically all `0xFF` bytes) followed by a 4-byte little-endian signature `0x0FF0A55A` [src/main/java/firmware/ifd/IntelFlashDescriptor.java:36-43](), [src/main/java/firmware/ifd/IntelFlashDescriptorConstants.java:22-26]().

Immediately following the signature is the flash descriptor map (`FLMAP0`). The `FLMAP0` register contains bitfields defining the base addresses and counts for the component and region sections:
* **Component Section Base Address**: 8 bits (multiplied by `0x10` for absolute offset) [src/main/java/firmware/ifd/IntelFlashDescriptor.java:50-63]()
* **Number of Flash Chips**: 2 bits [src/main/java/firmware/ifd/IntelFlashDescriptor.java:50-63]()
* **Region Section Base Address**: 8 bits (multiplied by `0x10` for absolute offset) [src/main/java/firmware/ifd/IntelFlashDescriptor.java:50-63]()
* **Number of Regions**: 3 bits [src/main/java/firmware/ifd/IntelFlashDescriptor.java:50-63]()

```mermaid
graph TD
            H1["Reset Vector (u8[16])"] --> H2["Signature (0x0FF0A55A)"]
            H2 --> H3["FLMAP0 Register"]
            H3 --> H4["Component Section Base"]
            H3 --> H5["Region Section Base"]
            H4 --> H6["IntelFlashDescriptor Constructor"]
            H5 --> H6
```
Sources: `[src/main/java/firmware/ifd/IntelFlashDescriptor.java:36-63]`, `[src/main/java/firmware/ifd/IntelFlashDescriptorConstants.java:22-26]()`

---

## Component and Region Sections

The component section defines flash chip parameters such as densities and read frequencies [src/main/java/firmware/ifd/IntelFlashDescriptor.java:65-82](). The read frequency field helps determine the IFD version (e.g., IFD v1 always uses a 20 MHz read frequency) [src/main/java/firmware/ifd/IntelFlashDescriptor.java:83-85]().

The region section defines base and limit addresses for various firmware components. Each base and limit address value is truncated and must be multiplied by `0x1000` to yield the absolute address [src/main/java/firmware/ifd/IntelFlashDescriptor.java:87-130](). Supported region types include:

| Region Type ID | Constant Name | Description |
|---|---|---|
| `0` | `FLASH_DESCRIPTOR` | Flash Descriptor |
| `1` | `BIOS` | BIOS Region |
| `2` | `MANAGEMENT_ENGINE` | Intel Management Engine |
| `3` | `GIGABIT_ETHERNET` | Gigabit Ethernet |
| `4` | `PLATFORM_DATA` | Platform Data |
| `5` | `DEVICE_EXPANSION_1` | Device Expansion 1 (IFD v2) |
| `6` | `SECONDARY_BIOS` | Secondary BIOS (IFD v2) |
| `7` | `MICROCODE` | CPU Microcode (IFD v2) |
| `8` | `EMBEDDED_CONTROLLER` | Embedded Controller (IFD v2) |
| `9` | `DEVICE_EXPANSION_2` | Device Expansion 2 (IFD v2) |
| `10` | `INNOVATION_ENGINE` | Intel Innovation Engine (IFD v2) |
| `11` | `TEN_GIGABIT_ETHERNET_1` | 10 Gigabit Ethernet 1 (IFD v2) |
| `12` | `TEN_GIGABIT_ETHERNET_2` | 10 Gigabit Ethernet 2 (IFD v2) |
| `15` | `PLATFORM_TRUST_TECHNOLOGY` | Platform Trust Technology (IFD v2) |

Sources: `[src/main/java/firmware/ifd/IntelFlashDescriptor.java:65-130]`, `[src/main/java/firmware/ifd/IntelFlashDescriptorConstants.java:28-78]()`

---

## Gigabyte Workaround and Version Detection

When mounting or parsing an IFD image, `IntelFlashFileSystem.mount()` checks if `offset >= 16` [src/main/java/firmware/ifd/IntelFlashFileSystem.java:40-47](). If true, it shifts the binary reader pointer back by 16 bytes (`offset - 16`) [src/main/java/firmware/ifd/IntelFlashFileSystem.java:45-47](). This accommodates images with prepended reset vectors or layout adjustments often found in Gigabyte motherboard BIOS dumps (commonly referred to in firmware utilities as the Gigabyte workaround).

Sources: `[src/main/java/firmware/ifd/IntelFlashFileSystem.java:40-49]()`

---

## IntelFlashRegion and IntelFlashFileSystem Mounting

`IntelFlashFileSystem` implements Ghidra's `GFileSystem` interface and is annotated with `@FileSystemInfo` for `ifd` type containers [src/main/java/firmware/ifd/IntelFlashFileSystem.java:28-29](). 

During the mount phase:
1. `IntelFlashFileSystem.mount()` instantiates an `IntelFlashDescriptor` using a `BinaryReader` [src/main/java/firmware/ifd/IntelFlashFileSystem.java:40-49]().
2. The descriptor retrieves a list of parsed `IntelFlashRegion` objects [src/main/java/firmware/ifd/IntelFlashFileSystem.java:50]().
3. Each region wraps its slice of the underlying image using `ByteProviderWrapper` [src/main/java/firmware/ifd/IntelFlashRegion.java:41-46]().
4. `FileSystemIndexHelper` indexes each region with names formatted as `Region XX - <Region Name>` [src/main/java/firmware/ifd/IntelFlashFileSystem.java:37,52-56]().

```mermaid
graph TD
            A["GFileSystemProvider"] -->|invokes factory| B["IntelFlashFileSystemFactory"]
            B -->|creates instance| C["IntelFlashFileSystem.mount()"]
            C -->|reads bytes| D["BinaryReader"]
            D -->|parses layout| E["IntelFlashDescriptor"]
            E -->|yields regions| F["IntelFlashRegion"]
            F -->|wraps provider| G["ByteProviderWrapper"]
            F -->|stores file metadata| H["FileSystemIndexHelper"]
```
Sources: `[src/main/java/firmware/ifd/IntelFlashFileSystem.java:28-57]`, `[src/main/java/firmware/ifd/IntelFlashRegion.java:28-46]()`

---

# Page: Coreboot Filesystem (CBFS)

# Coreboot Filesystem (CBFS)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/firmware/cbfs/CBFSCompressionAttribute.java](src/main/java/firmware/cbfs/CBFSCompressionAttribute.java)
- [src/main/java/firmware/cbfs/CBFSConstants.java](src/main/java/firmware/cbfs/CBFSConstants.java)
- [src/main/java/firmware/cbfs/CBFSFile.java](src/main/java/firmware/cbfs/CBFSFile.java)
- [src/main/java/firmware/cbfs/CBFSFileAttribute.java](src/main/java/firmware/cbfs/CBFSFileAttribute.java)
- [src/main/java/firmware/cbfs/CBFSFileAttributeFactory.java](src/main/java/firmware/cbfs/CBFSFileAttributeFactory.java)
- [src/main/java/firmware/cbfs/CBFSFileSystem.java](src/main/java/firmware/cbfs/CBFSFileSystem.java)
- [src/main/java/firmware/cbfs/CBFSHeader.java](src/main/java/firmware/cbfs/CBFSHeader.java)

</details>



## Purpose and Scope

The Coreboot Filesystem (CBFS) package provides parsing and mounting capabilities for Coreboot ROM images within Ghidra. It implements Ghidra's `GFileSystem` abstraction, enabling users to explore Coreboot firmware components, parse master headers, decode file entries and attributes, and transparently decompress compressed payloads (such as LZMA and LZ4) via Apache Commons Compress.

Sources:
- `src/main/java/firmware/cbfs/CBFSFileSystem.java:32-127`
- `src/main/java/firmware/cbfs/CBFSFile.java:38-190`

---

## Master Header Parsing (`CBFSHeader`)

The CBFS master header defines global filesystem parameters including ROM size, boot block size, file alignment, offset, and target architecture. The parser is implemented in `firmware.cbfs.CBFSHeader`, which extends `CBFSFile`.

The master header starts with the ASCII signature `"ORBC"` (`CBFSConstants.CBFS_HEADER_SIGNATURE`), followed by version, ROM size, boot block size, file alignment, offset from the start of the ROM, and architecture fields.

```mermaid
graph TD
    A["ByteProvider"] -->|BinaryReader| B["CBFSFileSystem.mount"]
    B -->|Reads First File| C["CBFSHeader"]
    C -->|Extends| D["CBFSFile"]
    C -->|Validates Signatures| E["ORBC Header & LARCHIVE File"]
    C -->|Extracts Parameters| F["getAlignment() / getROMSize() / getBootBlockSize()"]

    subclassDef default stroke:#000,fill:#fff;
```
*Figure 1: `CBFSHeader` and Master Header Extraction Flow*

Sources:
- `src/main/java/firmware/cbfs/CBFSHeader.java:44-124`
- `src/main/java/firmware/cbfs/CBFSConstants.java:24-30`

---

## File Records and Parsing (`CBFSFile`)

Individual files stored within a CBFS container are parsed by `firmware.cbfs.CBFSFile`. Each file record begins with the `"LARCHIVE"` byte array signature (`CBFSConstants.CBFS_FILE_SIGNATURE`), followed by metadata fields:

- File size (`u32`)
- File type (`u32`)
- File attributes offset (`u32`)
- Offset of file contents (`u32`)
- File name (null-terminated ASCII C string)

File types are enumerated in `CBFSConstants.FileType` (e.g., `BOOT_BLOCK`, `CBFS_HEADER`, `STAGE`, `PAYLOAD`, `OPTION_ROM`, `RAW`, `MICROCODE`, `NULL`) [src/main/java/firmware/cbfs/CBFSConstants.java:39-110](). Files marked with `FileType.NULL` represent padding and are skipped during filesystem indexing [src/main/java/firmware/cbfs/CBFSFileSystem.java:66-69]().

```mermaid
graph TD
    subcode["Code Entity Space"]
    BR["BinaryReader"] -->|readNextByteArray| SIG["CBFS_FILE_SIGNATURE 'LARCHIVE'"]
    BR -->|readNextInt| SZ["size"]
    BR -->|readNextInt| TP["type"]
    BR -->|readNextUnsignedInt| AO["attributesOffset"]
    BR -->|readNextUnsignedInt| OF["offset"]
    BR -->|readNextAsciiString| NM["name"]
    AO -->|nonzero| FATTR["CBFSFileAttributeFactory.parseCBFSFileAttribute"]
    OF -->|seek & read| DAT["data byte array"]

    subclassDef default stroke:#000,fill:#fff;
```
*Figure 2: `CBFSFile` Parsing Structure*

Sources:
- `src/main/java/firmware/cbfs/CBFSFile.java:38-100`
- `src/main/java/firmware/cbfs/CBFSConstants.java:38-110`

---

## File Attributes and Compression (`CBFSFileAttribute`, `CBFSCompressionAttribute`, `CBFSFileAttributeFactory`)

CBFS files can contain optional metadata structures known as file attributes, located at `attributesOffset` [src/main/java/firmware/cbfs/CBFSFile.java:89-95](). 

`firmware.cbfs.CBFSFileAttribute` parses the general structure comprising an attribute tag (`u32`), total size (`u32`), and attribute data (`u8[]`) [src/main/java/firmware/cbfs/CBFSFileAttribute.java:43-59](). 

`firmware.cbfs.CBFSFileAttributeFactory` inspects the attribute tag via `reader.peekNextInt()` to instantiate specialized subclasses [src/main/java/firmware/cbfs/CBFSFileAttributeFactory.java:37-47](). When the tag matches `CBFSConstants.AttributeTag.COMPRESSION` (`0x42435A4C`), a `firmware.cbfs.CBFSCompressionAttribute` is constructed [src/main/java/firmware/cbfs/CBFSCompressionAttribute.java:42-62]().

`CBFSCompressionAttribute` exposes:
- Compression Type (`CBFSConstants.CompressionAlgorithm.NONE`, `LZMA`, or `LZ4`)
- Uncompressed Size

Sources:
- `src/main/java/firmware/cbfs/CBFSFileAttribute.java:43-69`
- `src/main/java/firmware/cbfs/CBFSFileAttributeFactory.java:27-49`
- `src/main/java/firmware/cbfs/CBFSCompressionAttribute.java:42-81`
- `src/main/java/firmware/cbfs/CBFSConstants.java:112-128`

---

## Filesystem Mounting and Decompression Pipeline (`CBFSFileSystem`)

`firmware.cbfs.CBFSFileSystem` implements Ghidra's `GFileSystem` interface and is registered with the `@FileSystemInfo` annotation (`type = "cbfs"`, factory = `CBFSFileSystemFactory`) [src/main/java/firmware/cbfs/CBFSFileSystem.java:32-33]().

### Mounting Behavior
1. The mount process initializes a `BinaryReader` over the backing `ByteProvider` [src/main/java/firmware/cbfs/CBFSFileSystem.java:46]().
2. It reads the master `CBFSHeader` from the first entry and aligns the reader according to `header.getAlignment()` [src/main/java/firmware/cbfs/CBFSFileSystem.java:49-51]().
3. It iterates through the ROM image, parsing sequential `CBFSFile` entries, aligning the stream pointer after each file, and registering non-null files into `FileSystemIndexHelper` [src/main/java/firmware/cbfs/CBFSFileSystem.java:56-72]().

### Decompression Behavior
When a file is requested via `getByteProvider()`, `CBFSFile.getByteProvider()` checks if a compression attribute is present [src/main/java/firmware/cbfs/CBFSFile.java:107-109](). If compressed using LZMA or LZ4, the raw byte array is wrapped in a `ByteArrayInputStream`, passed to `LZMACompressorInputStream` or `FramedLZ4CompressorInputStream`, streamed into a temporary file cache via `FileSystemService.getInstance().createTempFile(-1)`, and returned as a named temp file `ByteProvider` [src/main/java/firmware/cbfs/CBFSFile.java:110-125](). Uncompressed files are wrapped directly in a `ByteArrayProvider` [src/main/java/firmware/cbfs/CBFSFile.java:124]().

Sources:
- `src/main/java/firmware/cbfs/CBFSFileSystem.java:32-127`
- `src/main/java/firmware/cbfs/CBFSFile.java:107-126`

---

# Page: Flash Map (FMAP)

# Flash Map (FMAP)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/firmware/fmap/FlashMapArea.java](src/main/java/firmware/fmap/FlashMapArea.java)
- [src/main/java/firmware/fmap/FlashMapConstants.java](src/main/java/firmware/fmap/FlashMapConstants.java)
- [src/main/java/firmware/fmap/FlashMapFileSystem.java](src/main/java/firmware/fmap/FlashMapFileSystem.java)
- [src/main/java/firmware/fmap/FlashMapHeader.java](src/main/java/firmware/fmap/FlashMapHeader.java)

</details>



The purpose of this section is to document the Flash Map (FMAP) container format parser and filesystem integration. FMAP is a metadata structure commonly used by coreboot and Chromium OS firmware images to describe the partitioning and layout of flash chips. The `firmware.fmap` package parses FMAP headers and areas, exposing individual firmware regions through Ghidra's `GFileSystem` API.

---

## FMAP Structure and Parsing

FMAP parsing relies on two primary data structures: `FlashMapHeader` and `FlashMapArea`, backed by constants defined in `FlashMapConstants`. 

The `FlashMapHeader` parses the FMAP preamble, verifying the magic signature (`__FMAP__`) and reading metadata such as major/minor version numbers, base address, firmware image name, and the number of flash areas [src/main/java/firmware/fmap/FlashMapHeader.java:65-84](). Directly following the header are `numAreas` instances of `FlashMapArea`, which define individual partitions or regions within the firmware image [src/main/java/firmware/fmap/FlashMapArea.java:58-65]().

### Data Layout Tables

#### Flash Map Header (`FlashMapHeader`)
| Type | Size (Bytes) | Description |
| :--- | :--- | :--- |
| `char[8]` | 8 | Signature (`__FMAP__`) [src/main/java/firmware/fmap/FlashMapHeader.java:35]() |
| `u8` | 1 | Major Version [src/main/java/firmware/fmap/FlashMapHeader.java:36]() |
| `u8` | 1 | Minor Version [src/main/java/firmware/fmap/FlashMapHeader.java:37]() |
| `u64` | 8 | Base Address [src/main/java/firmware/fmap/FlashMapHeader.java:38]() |
| `u32` | 4 | Size of firmware binary [src/main/java/firmware/fmap/FlashMapHeader.java:39]() |
| `char[32]` | 32 | Name of Firmware Binary [src/main/java/firmware/fmap/FlashMapHeader.java:40]() |
| `u16` | 2 | Number of flash areas (`numAreas`) [src/main/java/firmware/fmap/FlashMapHeader.java:41]() |

#### Flash Area Structure (`FlashMapArea`)
| Type | Size (Bytes) | Description |
| :--- | :--- | :--- |
| `u32` | 4 | Offset (Relative to Base Address in Flash Map Header) [src/main/java/firmware/fmap/FlashMapArea.java:35]() |
| `u32` | 4 | Size of Flash Area [src/main/java/firmware/fmap/FlashMapArea.java:36]() |
| `char[32]` | 32 | Name of Flash Area [src/main/java/firmware/fmap/FlashMapArea.java:37]() |
| `u16` | 2 | Flash Area Flags [src/main/java/firmware/fmap/FlashMapArea.java:38]() |

Sources: [src/main/java/firmware/fmap/FlashMapHeader.java:30-43](), [src/main/java/firmware/fmap/FlashMapArea.java:31-40]()

---

## FMAP Constants and Flags

`FlashMapConstants` provides central definitions for magic values and area attribute flags [src/main/java/firmware/fmap/FlashMapConstants.java:24-55]().

- **Signature**: `FMAP_SIGNATURE = "__FMAP__"` [src/main/java/firmware/fmap/FlashMapConstants.java:26]()
- **Name Length**: `FMAP_NAME_LEN = 32` (including null termination) [src/main/java/firmware/fmap/FlashMapConstants.java:29]()
- **Flash Area Flags** (`FlashMapConstants.FlashAreaFlags`) [src/main/java/firmware/fmap/FlashMapConstants.java:32-54]():
  - `STATIC` (`1 << 0`) [src/main/java/firmware/fmap/FlashMapConstants.java:33]()
  - `COMPRESSED` (`1 << 1`) [src/main/java/firmware/fmap/FlashMapConstants.java:34]()
  - `READ_ONLY` (`1 << 2`) [src/main/java/firmware/fmap/FlashMapConstants.java:35]()
  - `PRESERVE` (`1 << 3`) [src/main/java/firmware/fmap/FlashMapConstants.java:36]()

Sources: [src/main/java/firmware/fmap/FlashMapConstants.java:1-55]()

---

## FlashMapFileSystem and Region Exposure

`FlashMapFileSystem` implements Ghidra's `GFileSystem` interface, registered with the `@FileSystemInfo` annotation (`type = "fmap"`, description = "Flash Map", factory = `FlashMapFileSystemFactory`) [src/main/java/firmware/fmap/FlashMapFileSystem.java:30-31]().

When mounted via `mount(ByteProvider provider, long offset, TaskMonitor monitor)`, the filesystem initializes a `BinaryReader`, instantiates `FlashMapHeader`, and loops through all parsed `FlashMapArea` instances, registering them into the `FileSystemIndexHelper` [src/main/java/firmware/fmap/FlashMapFileSystem.java:42-51]().

```
+---------------------------------------------------------------+
|                      FlashMapFileSystem                       |
+---------------------------------------------------------------+
| - fsFSRL: FSRLRoot                                            |
| - fsih: FileSystemIndexHelper<FlashMapArea>                   |
| - provider: ByteProvider                                      |
+---------------------------------------------------------------+
| + mount(ByteProvider, long, TaskMonitor)                      |
| + lookup(String): GFile                                       |
| + getByteProvider(GFile, TaskMonitor): ByteProvider           |
| + getFileAttributes(GFile, TaskMonitor): FileAttributes       |
+---------------------------------------------------------------+
       |
       | parses via
       v
+---------------------------------------------------------------+
|                       FlashMapHeader                          |
+---------------------------------------------------------------+
| - signature: String                                           |
| - majorVersion: int                                           |
| - minorVersion: int                                           |
| - baseAddress: long                                           |
| - size: long                                                  |
| - name: String                                                |
| - areas: FlashMapArea[]                                       |
+---------------------------------------------------------------+
       |
       | contains 1..N
       v
+---------------------------------------------------------------+
|                        FlashMapArea                           |
+---------------------------------------------------------------+
| - offset: long                                                |
| - size: int                                                   |
| - name: String                                                |
| - flags: short                                                |
| - provider: ByteProvider                                      |
+---------------------------------------------------------------+
| + getByteProvider(): ByteProvider                             |
| + getFileAttributes(): FileAttributes                         |
+---------------------------------------------------------------+
```

Sources: [src/main/java/firmware/fmap/FlashMapFileSystem.java:30-104](), [src/main/java/firmware/fmap/FlashMapHeader.java:48-84](), [src/main/java/firmware/fmap/FlashMapArea.java:44-116]()

---

## Data Flow: FMAP Parsing to Filesystem Mounting

The following sequence diagram illustrates how a firmware binary containing an FMAP structure is opened, parsed, and exposed as virtual files within Ghidra:

```mermaid
sequenceDiagram
    participant Ghidra as GFileSystemService
    participant Factory as FlashMapFileSystemFactory
    participant FS as FlashMapFileSystem
    participant Header as FlashMapHeader
    participant Area as FlashMapArea
    participant Helper as FileSystemIndexHelper

    Ghidra->>Factory: create(FSRL, ByteProvider)
    Factory->>FS: new FlashMapFileSystem(FSRL)
    FS->>FS: mount(provider, offset, monitor)
    FS->>Header: new FlashMapHeader(BinaryReader)
    Header->>Header: validate "__FMAP__" signature
    loop For each area (numAreas)
        Header->>Area: new FlashMapArea(BinaryReader)
        Area->>Area: wrap sub-range into ByteProviderWrapper
    end
    Header-->>FS: return FlashMapArea[] areas
    loop For each FlashMapArea
        FS->>Helper: storeFileWithParent(name, null, size, area)
    end
    FS-->>Ghidra: mount complete
```

Sources: [src/main/java/firmware/fmap/FlashMapFileSystem.java:42-51](), [src/main/java/firmware/fmap/FlashMapHeader.java:65-84](), [src/main/java/firmware/fmap/FlashMapArea.java:58-65]()

---

## Sources

- [src/main/java/firmware/fmap/FlashMapFileSystem.java]()
- [src/main/java/firmware/fmap/FlashMapArea.java]()
- [src/main/java/firmware/fmap/FlashMapHeader.java]()
- [src/main/java/firmware/fmap/FlashMapConstants.java]()

---

# Page: UEFI Firmware Volumes and FFS

# UEFI Firmware Volumes and FFS

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/firmware/uefi_fv/UEFIFile.java](src/main/java/firmware/uefi_fv/UEFIFile.java)
- [src/main/java/firmware/uefi_fv/UEFIFirmwareVolumeConstants.java](src/main/java/firmware/uefi_fv/UEFIFirmwareVolumeConstants.java)
- [src/main/java/firmware/uefi_fv/UEFIFirmwareVolumeFileSystem.java](src/main/java/firmware/uefi_fv/UEFIFirmwareVolumeFileSystem.java)
- [src/main/java/firmware/uefi_fv/UEFIFirmwareVolumeFileSystemFactory.java](src/main/java/firmware/uefi_fv/UEFIFirmwareVolumeFileSystemFactory.java)
- [src/main/java/firmware/uefi_fv/UEFIFirmwareVolumeHeader.java](src/main/java/firmware/uefi_fv/UEFIFirmwareVolumeHeader.java)

</details>



## Purpose and Scope

The `firmware.uefi_fv` package implements the parsing, validation, and container extraction logic for UEFI Firmware Volumes (FV) and Firmware File System (FFS) files within the `ghidra-firmware-utils` extension. It integrates directly with Ghidra's `GFileSystem` infrastructure to expose nested firmware volumes, FFS files, and encapsulated sections as navigable file hierarchies.

This page serves as a high-level parent overview of the `uefi_fv` module architecture. For detailed technical specifications, parsing rules, and structures, refer to the child pages:
- [Firmware Volume Header and Mounting](#2.4.1)
- [FFS Files and Section Types](#2.4.2)

---

## Architecture and Core Components

The UEFI parsing subsystem revolves around container discovery, header signature validation, and recursive file system traversal. The entry point for Ghidra is `UEFIFirmwareVolumeFileSystemFactory`, which probes byte streams for the UEFI firmware volume signature (`_FVH`) before initializing `UEFIFirmwareVolumeFileSystem`.

### Core Entity Mapping

```mermaid
graph TD
    ByteProvider["ByteProvider"] --> UEFIFirmwareVolumeFileSystemFactory["UEFIFirmwareVolumeFileSystemFactory"]
    UEFIFirmwareVolumeFileSystemFactory --> UEFIFirmwareVolumeFileSystem["UEFIFirmwareVolumeFileSystem"]
    UEFIFirmwareVolumeFileSystem --> UEFIFirmwareVolumeHeader["UEFIFirmwareVolumeHeader"]
    UEFIFirmwareVolumeHeader --> UEFIFile["UEFIFile"]
    UEFIFile --> FFSSection["FFSSection"]
    UEFIFile --> FFSRawFile["FFSRawFile"]
    
    classDef default fill:none,stroke:black,stroke-width:1px;
```
**Figure 1:** Component relationship and file system mounting flow in `firmware.uefi_fv`.

Sources:
- `src/main/java/firmware/uefi_fv/UEFIFirmwareVolumeFileSystemFactory.java:28-51`
- `src/main/java/firmware/uefi_fv/UEFIFirmwareVolumeFileSystem.java:33-131`
- `src/main/java/firmware/uefi_fv/UEFIFirmwareVolumeHeader.java:34-126`
- `src/main/java/firmware/uefi_fv/UEFIFile.java:25-46`

---

## 2.4.1. Firmware Volume Header and Mounting

UEFI firmware volumes are identified by scanning for the `_FVH` signature located at offset `40` of the firmware volume header structure. The `UEFIFirmwareVolumeHeader` class handles signature discovery, block maps, attribute bitmasks, and extended headers (such as NVRAM volumes).

`UEFIFirmwareVolumeFileSystem` manages the mounting lifecycle, exposing volumes as directories and registering files through Ghidra's `FileSystemIndexHelper`.

For deep technical details, checksum validation, attribute definitions, and NVRAM handling, see [Firmware Volume Header and Mounting](#2.4.1).

Sources:
- `src/main/java/firmware/uefi_fv/UEFIFirmwareVolumeHeader.java:34-166`
- `src/main/java/firmware/uefi_fv/UEFIFirmwareVolumeConstants.java:24-98`
- `src/main/java/firmware/uefi_fv/UEFIFirmwareVolumeFileSystem.java:33-60`

---

## 2.4.2. FFS Files and Section Types

Firmware File System (FFS) files reside inside firmware volumes and encapsulate executable code, compressed payloads, GUID-defined items, UI names, version strings, and raw data. The parsing layer handles standard FFS file headers, checksum verification, and FFSv3 large file support.

Sections inside FFS files are dispatched via a factory pattern into specific section types (`FFSSection` hierarchy), enabling transparent handling of compressed sections (using the Tiano/EFI decompression subsystem) and nested payloads.

For detailed breakdowns of FFS file parsing, attributes, and individual section handlers, see [FFS Files and Section Types](#2.4.2).

Sources:
- `src/main/java/firmware/uefi_fv/UEFIFirmwareVolumeFileSystem.java:83-97`
- `src/main/java/firmware/uefi_fv/UEFIFile.java:25-46`

---

# Page: Firmware Volume Header and Mounting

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

# Page: FFS Files and Section Types

# FFS Files and Section Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/firmware/uefi_fv/FFSCompressedSection.java](src/main/java/firmware/uefi_fv/FFSCompressedSection.java)
- [src/main/java/firmware/uefi_fv/FFSFreeformSubtypeSection.java](src/main/java/firmware/uefi_fv/FFSFreeformSubtypeSection.java)
- [src/main/java/firmware/uefi_fv/FFSGUIDDefinedSection.java](src/main/java/firmware/uefi_fv/FFSGUIDDefinedSection.java)
- [src/main/java/firmware/uefi_fv/FFSGenericSection.java](src/main/java/firmware/uefi_fv/FFSGenericSection.java)
- [src/main/java/firmware/uefi_fv/FFSRawFile.java](src/main/java/firmware/uefi_fv/FFSRawFile.java)
- [src/main/java/firmware/uefi_fv/FFSSection.java](src/main/java/firmware/uefi_fv/FFSSection.java)
- [src/main/java/firmware/uefi_fv/FFSSectionFactory.java](src/main/java/firmware/uefi_fv/FFSSectionFactory.java)
- [src/main/java/firmware/uefi_fv/FFSUISection.java](src/main/java/firmware/uefi_fv/FFSUISection.java)
- [src/main/java/firmware/uefi_fv/FFSVersionSection.java](src/main/java/firmware/uefi_fv/FFSVersionSection.java)
- [src/main/java/firmware/uefi_fv/FFSVolumeImageSection.java](src/main/java/firmware/uefi_fv/FFSVolumeImageSection.java)
- [src/main/java/firmware/uefi_fv/UEFIFFSConstants.java](src/main/java/firmware/uefi_fv/UEFIFFSConstants.java)
- [src/main/java/firmware/uefi_fv/UEFIFFSFile.java](src/main/java/firmware/uefi_fv/UEFIFFSFile.java)

</details>



## Purpose and Scope

This page documents the implementation of UEFI Firmware File System (FFS) file parsing and the section hierarchy within the `firmware.uefi_fv` package of `ghidra-firmware-utils`. It details how FFS file headers—including GUIDs, checksums, FFSv3 extended attributes, and padding—are decoded from a `BinaryReader`, how UI names are pre-scanned, and how the `FFSSectionFactory` dispatches byte streams into specific section implementations (`FFSSection` subclasses) such as compressed, GUID-defined, UI, version, volume image, freeform subtype, and raw sections.

Sources: `[src/main/java/firmware/uefi_fv/UEFIFFSFile.java:30-53]`, `[src/main/java/firmware/uefi_fv/FFSSection.java:28-43]()`

---

## UEFI FFS File Parsing (`UEFIFFSFile`)

UEFI Firmware Volumes contain Firmware File System (FFS) files. Each FFS file begins with a fixed header structure defining its file GUID, checksums, type, attributes, size, and operational state [src/main/java/firmware/uefi_fv/UEFIFFSFile.java:31-46]().

### Header Structure and Fields

The `UEFIFFSFile` constructor reads these fields sequentially from a `BinaryReader` [src/main/java/firmware/uefi_fv/UEFIFFSFile.java:75-89]():
- **File GUID**: A 16-byte `UUID` parsed via `UUIDUtils.fromBinaryReader(reader)` [src/main/java/firmware/uefi_fv/UEFIFFSFile.java:77]().
- **Header Checksum**: 1 byte (`headerChecksum`) [src/main/java/firmware/uefi_fv/UEFIFFSFile.java:78]().
- **File Checksum**: 1 byte (`fileChecksum`) [src/main/java/firmware/uefi_fv/UEFIFFSFile.java:79]().
- **Type**: 1 byte (`type`) indicating file categories such as `FileType.RAW`, `FileType.PEIM`, `FileType.DRIVER`, `FileType.APPLICATION`, or `FileType.PAD` [src/main/java/firmware/uefi_fv/UEFIFFSFile.java:80](), `[src/main/java/firmware/uefi_fv/UEFIFFSConstants.java:38-57]`.
- **Attributes**: 1 byte (`attributes`) containing flags such as `Attributes.LARGE_FILE` (`0x01`) [src/main/java/firmware/uefi_fv/UEFIFFSFile.java:81](), `[src/main/java/firmware/uefi_fv/UEFIFFSConstants.java:30-35]`.
- **Size**: 3 bytes (`u24`). If size equals `0xFFFFFF`, it denotes an FFSv3 large file [src/main/java/firmware/uefi_fv/UEFIFFSFile.java:83-84]().
- **State**: 1 byte (`state`) [src/main/java/firmware/uefi_fv/UEFIFFSFile.java:89]().
- **Extended Size**: 8 bytes (`u64`) read when `Attributes.LARGE_FILE` is set [src/main/java/firmware/uefi_fv/UEFIFFSFile.java:104-107]().

### Special File Handling

- **Padding Files**: If `type == UEFIFFSConstants.FileType.PAD`, the parser skips the file body by advancing the reader pointer to `baseIndex + size` [src/main/java/firmware/uefi_fv/UEFIFFSFile.java:90-96]().
- **Free Space Validation**: Files with all-ones (`ffffffff-ffff-ffff-ffff-ffffffffffff`) or all-zeros GUIDs are rejected as invalid FFS files [src/main/java/firmware/uefi_fv/UEFIFFSFile.java:98-102]().
- **UI Name Pre-scanning**: Before registering the `GFile` instance with `FileSystemIndexHelper`, non-raw files are scanned to locate a `SectionType.USER_INTERFACE` section. If found, its unicode text is extracted into `uiName` to establish a readable filesystem name [src/main/java/firmware/uefi_fv/UEFIFFSFile.java:112-129]().

Sources: `[src/main/java/firmware/uefi_fv/UEFIFFSFile.java:30-134]`, `[src/main/java/firmware/uefi_fv/UEFIFFSConstants.java:26-58]`

---

## FFS Section Hierarchy and Factory Dispatch

Following the FFS file header, non-raw files contain one or more encapsulated sections. The `FFSSection` abstract class parses the common 4-byte section header (`u24` size and `u8` type, with 4-byte extended size handling for FFSv3) [src/main/java/firmware/uefi_fv/FFSSection.java:29-71]().

### Section Factory Dispatch

`FFSSectionFactory` inspects the section type byte at offset `3` of the current reader position and instantiates the appropriate subclass [src/main/java/firmware/uefi_fv/FFSSectionFactory.java:29-79]().

```mermaid
graph TD
  UEFIFFSFile["UEFIFFSFile"] -->|parseSection| FFSSectionFactory["FFSSectionFactory"]
  FFSSectionFactory -->|COMPRESSION| FFSCompressedSection["FFSCompressedSection"]
  FFSSectionFactory -->|GUID_DEFINED| FFSGUIDDefinedSection["FFSGUIDDefinedSection"]
  FFSSectionFactory -->|VERSION| FFSVersionSection["FFSVersionSection"]
  FFSSectionFactory -->|USER_INTERFACE| FFSUISection["FFSUISection"]
  FFSSectionFactory -->|FIRMWARE_VOLUME_IMAGE| FFSVolumeImageSection["FFSVolumeImageSection"]
  FFSSectionFactory -->|FREEFORM_SUBTYPE_GUID| FFSFreeformSubtypeSection["FFSFreeformSubtypeSection"]
  FFSSectionFactory -->|default| FFSGenericSection["FFSGenericSection"]
```

Sources: `[src/main/java/firmware/uefi_fv/FFSSectionFactory.java:29-79]`, `[src/main/java/firmware/uefi_fv/FFSSection.java:29-71]`

---

### Section Implementations

| Section Class | Section Type Constant | Description & Specific Header Fields | Sources |
|---|---|---|---|
| `FFSGenericSection` | Default / Others | Parses only the common header and treats the remaining bytes as a generic binary body. | `[src/main/java/firmware/uefi_fv/FFSGenericSection.java:25-55]()` |
| `FFSCompressedSection` | `COMPRESSION` (`0x01`) | Contains a `u32` uncompressed size, `u8` compression type (`NOT_COMPRESSED`, `STANDARD_COMPRESSION`, or `CUSTOMIZED_COMPRESSION`), followed by compressed payload data. Decompresses data using EFI/Tiano or LZMA streams. | `[src/main/java/firmware/uefi_fv/FFSCompressedSection.java:35-118]()` |
| `FFSGUIDDefinedSection` | `GUID_DEFINED` (`0x02`) | Contains a 16-byte section definition `UUID`, `u16` data offset, and `u16` attributes. Handles specialized sub-payloads including Tiano compression, LZMA compression, and CRC-32 validation. | `[src/main/java/firmware/uefi_fv/FFSGUIDDefinedSection.java:38-151]()` |
| `FFSUISection` | `USER_INTERFACE` (`0x15`) | Contains a unicode string (`wchar_t[]`) representing the user-friendly name of the parent FFS file. | `[src/main/java/firmware/uefi_fv/FFSUISection.java:26-70]()` |
| `FFSVersionSection` | `VERSION` (`0x14`) | Contains a `u16` build number and a unicode version string (`wchar_t[]`). | `[src/main/java/firmware/uefi_fv/FFSVersionSection.java:26-64]()` |
| `FFSVolumeImageSection` | `FIRMWARE_VOLUME_IMAGE` (`0x17`) | Contains an embedded UEFI firmware volume image, parsed by invoking `UEFIFirmwareVolumeHeader`. | `[src/main/java/firmware/uefi_fv/FFSVolumeImageSection.java:26-50]()` |
| `FFSFreeformSubtypeSection` | `FREEFORM_SUBTYPE_GUID` (`0x18`) | Contains a 16-byte subtype `UUID` defining the structural format of the payload data. | `[src/main/java/firmware/uefi_fv/FFSFreeformSubtypeSection.java:30-68]()` |
| `FFSRawFile` | N/A (Raw FFS File) | Represents raw binary data streams within FFS files that lack standard section headers or contain nested firmware volumes. | `[src/main/java/firmware/uefi_fv/FFSRawFile.java:30-56]()` |

---

### Decompression and GUID-Defined Section Flow

When parsing `FFSGUIDDefinedSection`, the parser evaluates the section definition GUID to determine whether decompression or integrity validation is required [src/main/java/firmware/uefi_fv/FFSGUIDDefinedSection.java:73-151]().

```mermaid
graph TD
  FFSGUIDDefinedSection["FFSGUIDDefinedSection"] -->|Read GUID| GuidCheck{"Section Definition GUID"}
  GuidCheck -->|TIANO_COMPRESS_GUID| TianoBlock["EFIDecompressor / TianoDecompressor"]
  GuidCheck -->|LZMA_COMPRESS_GUID| LzmaBlock["LZMACompressorInputStream"]
  GuidCheck -->|CRC32_GUID| CrcBlock["Validate CRC-32 Checksum"]
  GuidCheck -->|Other GUID| DirectBlock["Parse Nested Sections Directly"]
  TianoBlock --> ParseUncompressed["parseNestedSections"]
  LzmaBlock --> ParseUncompressed
  CrcBlock --> ParseUncompressed
  DirectBlock --> ParseUncompressed
```

Sources: `[src/main/java/firmware/uefi_fv/FFSGUIDDefinedSection.java:73-151]`, `[src/main/java/firmware/uefi_fv/FFSCompressedSection.java:67-118]`

---

# Page: PCI Option ROMs

# PCI Option ROMs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/firmware/option_rom/LegacyOptionROMHeader.java](src/main/java/firmware/option_rom/LegacyOptionROMHeader.java)
- [src/main/java/firmware/option_rom/OptionROMConstants.java](src/main/java/firmware/option_rom/OptionROMConstants.java)
- [src/main/java/firmware/option_rom/OptionROMFileSystem.java](src/main/java/firmware/option_rom/OptionROMFileSystem.java)
- [src/main/java/firmware/option_rom/OptionROMHeader.java](src/main/java/firmware/option_rom/OptionROMHeader.java)
- [src/main/java/firmware/option_rom/OptionROMHeaderFactory.java](src/main/java/firmware/option_rom/OptionROMHeaderFactory.java)
- [src/main/java/firmware/option_rom/PCIDataStructureHeader.java](src/main/java/firmware/option_rom/PCIDataStructureHeader.java)
- [src/main/java/firmware/option_rom/UEFIOptionROMHeader.java](src/main/java/firmware/option_rom/UEFIOptionROMHeader.java)

</details>



The purpose and scope of this subsystem is to parse, inspect, and virtualize PCI Expansion ROM (Option ROM) binaries within Ghidra. Option ROMs frequently contain multiple concatenated image blocks combining legacy x86 PC-AT compatible code, Open Firmware, PA-RISC, or UEFI PE32+ driver images. The `firmware.option_rom` package implements custom `GFileSystem` container parsing and a polymorphic header parsing hierarchy to expose each internal image as a virtual file.

Sources: `src/main/java/firmware/option_rom/OptionROMFileSystem.java:1-114`

---

## OptionROMHeader Hierarchy and Legacy vs. UEFI Headers

Option ROM images begin with a standard 2-byte signature (`0xAA55`) followed by reserved fields and an offset pointing to the PCI Data Structure (`PCIR`). The codebase abstracts option ROM parsing through a class hierarchy rooted at `OptionROMHeader`.

`OptionROMHeader` performs initial validation of the ROM signature, locates the `PCIR` structure, reads the device list if present, and constructs a generic `ByteProvider` wrapper for the image length [src/main/java/firmware/option_rom/OptionROMHeader.java:33-159]().

Subclasses specialize behavior based on the image `CodeType`:
*   `LegacyOptionROMHeader`: Validates that the code type is `PC_AT_COMPATIBLE` (0). It extracts the 3-byte entry point instruction, decodes relative `CALL` (`0xE8`), `JMP rel8` (`0xEB`), or `JMP rel16` (`0xE9`) instructions to calculate the physical entry point offset, and implements `toDataType()` to generate Ghidra structures (`x86_option_rom_header_t`) [src/main/java/firmware/option_rom/LegacyOptionROMHeader.java:29-130]().
*   `UEFIOptionROMHeader`: Validates that the code type is `EFI` (3) and verifies the EFI signature (`0x00000EF1`). It parses EFI machine types, subsystems, and compression types. If the image is compressed (`efiCompressionType == 1`), it extracts the payload and passes it to `EFIDecompressor.decompress()`; otherwise, it wraps the uncompressed PE32+ executable using a `ByteProviderWrapper` [src/main/java/firmware/option_rom/UEFIOptionROMHeader.java:32-146]().

### Diagram: Option ROM Header Class Architecture

```mermaid
classDiagram
    class StructConverter {
        <<interface>>
    }
    class OptionROMHeader {
        -short signature
        -int pcirOffset
        -PCIDataStructureHeader pcirHeader
        -DeviceList deviceList
        -ByteProvider provider
        +OptionROMHeader(BinaryReader reader)
        +getByteProvider() ByteProvider
        +getPCIRHeader() PCIDataStructureHeader
        +toDataType() DataType
    }
    class LegacyOptionROMHeader {
        -byte imageSize
        -byte[] entryPointInstruction
        -int entryPointOffset
        +LegacyOptionROMHeader(BinaryReader reader)
        +getEntryPointOffset() int
        +getFileAttributes() FileAttributes
        +toDataType() DataType
    }
    class UEFIOptionROMHeader {
        -short imageSize
        -int efiSignature
        -short efiSubsystem
        -short efiMachineType
        -short efiCompressionType
        -short efiImageOffset
        -ByteProvider provider
        +UEFIOptionROMHeader(BinaryReader reader)
        +getByteProvider() ByteProvider
        +toDataType() DataType
    }

    StructConverter <|.. OptionROMHeader
    OptionROMHeader <|-- LegacyOptionROMHeader
    OptionROMHeader <|-- UEFIOptionROMHeader
```

Sources: `src/main/java/firmware/option_rom/OptionROMHeader.java:33-159](), [src/main/java/firmware/option_rom/LegacyOptionROMHeader.java:29-130](), [src/main/java/firmware/option_rom/UEFIOptionROMHeader.java:32-146`

---

## OptionROMHeaderFactory Dispatch

To handle hybrid Option ROM files containing multiple sequential images with differing architectures, `OptionROMHeaderFactory` inspects individual image headers on demand [src/main/java/firmware/option_rom/OptionROMHeaderFactory.java:23-57]().

`OptionROMHeaderFactory.parseOptionROM(BinaryReader)` checks the `0xAA55` ROM signature, reads the `pcirOffset` located at offset `0x18`, and reads the `codeType` byte located at `pcirOffset + 0x14` [src/main/java/firmware/option_rom/OptionROMHeaderFactory.java:37-47](). Based on the code type, it dispatches construction to the appropriate parser [src/main/java/firmware/option_rom/OptionROMHeaderFactory.java:48-56]():

```java
byte codeType = reader.readByte(pcirOffset + 0x14);
switch (codeType) {
    case OptionROMConstants.CodeType.PC_AT_COMPATIBLE:
        return new LegacyOptionROMHeader(reader);
    case OptionROMConstants.CodeType.EFI:
        return new UEFIOptionROMHeader(reader);
    default:
        return new OptionROMHeader(reader);
}
```

Constants governing these checks are defined in `OptionROMConstants`, including `ROM_SIGNATURE`, `PCIR_SIGNATURE`, `CodeType` enumerations (`PC_AT_COMPATIBLE`, `OPEN_FIRMWARE`, `PA_RISC`, `EFI`), `EFI_SIGNATURE`, `EFIImageSubsystem`, and `EFIImageMachineType` [src/main/java/firmware/option_rom/OptionROMConstants.java:19-117]().

Sources: `src/main/java/firmware/option_rom/OptionROMHeaderFactory.java:23-57](), [src/main/java/firmware/option_rom/OptionROMConstants.java:19-117`

---

## PCI Data Structure and Device List

The PCI Data Structure (`PCIR`) provides metadata regarding the vendor, device, compatibility, and sizing of the option ROM image. `PCIDataStructureHeader` parses this block [src/main/java/firmware/option_rom/PCIDataStructureHeader.java:30-169]().

Key fields parsed by `PCIDataStructureHeader`:
*   `signature`: ASCII string `"PCIR"` [src/main/java/firmware/option_rom/PCIDataStructureHeader.java:57-60]()
*   `vendorID` and `deviceID`: Target hardware identifiers [src/main/java/firmware/option_rom/PCIDataStructureHeader.java:62-63]()
*   `headerRevision`: Determines if revision 3 fields are present (such as `maxRuntimeSize`, `configUtilityCodeOffset`, and `dmtfClpOffset`) [src/main/java/firmware/option_rom/PCIDataStructureHeader.java:71-80]()
*   `imageLength`: Stored in units of 512 bytes, converted to total byte size via `OptionROMConstants.ROM_SIZE_UNIT` [src/main/java/firmware/option_rom/PCIDataStructureHeader.java:110-112]()
*   `lastImageIndicator`: Bit 7 indicates whether the current image is the final one in the expansion ROM container [src/main/java/firmware/option_rom/PCIDataStructureHeader.java:119-122]()

Sources: `src/main/java/firmware/option_rom/PCIDataStructureHeader.java:30-169`

---

## OptionROMFileSystem for Hybrid ROMs

`OptionROMFileSystem` implements Ghidra's `GFileSystem` interface and is registered via the `@FileSystemInfo` annotation with type identifier `"pcir"` [src/main/java/firmware/option_rom/OptionROMFileSystem.java:28-29]().

During mounting, `OptionROMFileSystem.mount(ByteProvider, TaskMonitor)` iterates through the container byte provider, parsing successive images using `OptionROMHeaderFactory` [src/main/java/firmware/option_rom/OptionROMFileSystem.java:40-49](). It computes image offsets using `PCIDataStructureHeader.getImageLength()` and stores each entry in the filesystem index via `FileSystemIndexHelper` until `PCIDataStructureHeader.isLastImage()` returns true [src/main/java/firmware/option_rom/OptionROMFileSystem.java:50-59]().

### Diagram: Option ROM Mounting Data Flow

```mermaid
sequenceDiagram
    participant GhidraGUI as GFileSystem
    participant OptionROMFileSystem as OptionROMFileSystem
    participant OptionROMHeaderFactory as OptionROMHeaderFactory
    participant OptionROMHeader as OptionROMHeader

    GhidraGUI->>OptionROMFileSystem: mount(ByteProvider provider, TaskMonitor monitor)
    loop Until Last Image
        OptionROMFileSystem->>OptionROMHeaderFactory: parseOptionROM(BinaryReader reader)
        OptionROMHeaderFactory->>OptionROMHeader: create Legacy/UEFI/Generic Header
        OptionROMHeader-->>OptionROMHeaderFactory: return header instance
        OptionROMHeaderFactory-->>OptionROMFileSystem: return OptionROMHeader
        OptionROMFileSystem->>OptionROMFileSystem: fsih.storeFileWithParent(...)
    end
    OptionROMFileSystem-->>GhidraGUI: mount complete
```

Sources: `src/main/java/firmware/option_rom/OptionROMFileSystem.java:1-114](), [src/main/java/firmware/option_rom/OptionROMHeaderFactory.java:23-57`

---

# Page: Binary Loaders

# Binary Loaders

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/firmware/option_rom/DeviceList.java](src/main/java/firmware/option_rom/DeviceList.java)
- [src/main/java/firmware/option_rom/LegacyOptionROMLoader.java](src/main/java/firmware/option_rom/LegacyOptionROMLoader.java)
- [src/main/java/firmware/uefi_te/TELoader.java](src/main/java/firmware/uefi_te/TELoader.java)

</details>



## Purpose and Scope

The `ghidra-firmware-utils` extension provides specialized Ghidra `AbstractLibrarySupportLoader` implementations to ingest non-standard firmware binary formats [src/main/java/firmware/uefi_te/TELoader.java:25](), [src/main/java/option_rom/LegacyOptionROMLoader.java:23](). Standard Ghidra analysis pipelines often fail to recognize stripped UEFI binaries or legacy real-mode option ROMs without custom header parsing, machine type mapping, and memory block registration.

This parent page outlines the shared loading workflow across loaders and introduces the specific formats supported by the extension. For deep technical details, see the respective child pages:
- [Terse Executable (TE) Loader](#3.1)
- [Legacy x86 Option ROM Loader](#3.2)

```mermaid
graph TD
  BinaryLoaders["Binary Loaders Module"] --> TELoaderNode["TELoader (src/main/java/firmware/uefi_te/TELoader.java)"]
  BinaryLoaders --> LegacyLoaderNode["LegacyOptionROMLoader (src/main/java/option_rom/LegacyOptionROMLoader.java)"]
  TELoaderNode --> TEChild["Child Page: Terse Executable (TE) Loader (#3.1)"]
  LegacyLoaderNode --> OptionROMChild["Child Page: Legacy x86 Option ROM Loader (#3.2)"]
```
Sources: `src/main/java/firmware/uefi_te/TELoader.java:25-50`(), `src/main/java/option_rom/LegacyOptionROMLoader.java:23-40`()

---

## Shared Load Pipeline

All loaders in the extension inherit from Ghidra's `AbstractLibrarySupportLoader` and adhere to a common two-phase execution lifecycle:

1. **Load Spec Discovery (`findSupportedLoadSpecs`)**: The loader inspects the incoming `ByteProvider` via a `BinaryReader` [src/main/java/firmware/uefi_te/TELoader.java:52-54](), [src/main/java/option_rom/LegacyOptionROMLoader.java:41-43](). If signature validation succeeds, it returns a collection of `LoadSpec` objects matching specific language and compiler specs [src/main/java/firmware/uefi_te/TELoader.java:62-75](), [src/main/java/option_rom/LegacyOptionROMLoader.java:50-51]().
2. **Program Ingestion (`load`)**: Once a user selects a load spec, the `load` method instantiates a `FlatProgramAPI` wrapper to construct memory blocks, apply data type structures over headers, and establish entry point functions [src/main/java/firmware/uefi_te/TELoader.java:81-150](), [src/main/java/option_rom/LegacyOptionROMLoader.java:56-91]().

```mermaid
graph TD
  Provider["ByteProvider"] --> FindSpecs["TELoader.findSupportedLoadSpecs() / LegacyOptionROMLoader.findSupportedLoadSpecs()"]
  FindSpecs --> CheckValid["Validate Header Signature"]
  CheckValid --> SpecList["Return LoadSpec Collection"]
  SpecList --> ExecLoad["load() Method Execution"]
  ExecLoad --> CreateMem["Create MemoryBlock via FlatProgramAPI"]
  CreateMem --> ApplyData["Apply Structure Data Types"]
  ApplyData --> SetEntry["Define Entry Point Function"]
```
Sources: `src/main/java/firmware/uefi_te/TELoader.java:52-151](), `src/main/java/option_rom/LegacyOptionROMLoader.java:41-91`()

---

## 3.1 Terse Executable (TE) Loader

The Terse Executable (TE) loader handles simplified PE/COFF executables used throughout the UEFI Platform Initialization (PI) firmware stage [src/main/java/firmware/uefi_te/TELoader.java:43-46](). It maps header machine types (such as `IMAGE_FILE_MACHINE_I386`, `IMAGE_FILE_MACHINE_AMD64`, and `IMAGE_FILE_MACHINE_ARM64`) to their respective Ghidra language specifications [src/main/java/firmware/uefi_te/TELoader.java:62-75]().

For detailed information regarding header parsing, section header mapping, memory block attributes, and `_ModuleEntryPoint` creation, see [Terse Executable (TE) Loader](#3.1).

Sources: `src/main/java/firmware/uefi_te/TELoader.java:43-157`()

---

## 3.2 Legacy x86 Option ROM Loader

The legacy option ROM loader processes 16-bit real-mode x86 option ROM binaries [src/main/java/option_rom/LegacyOptionROMLoader.java:39-53](). It maps the raw ROM image into memory at offset `0`, parses the legacy header, PCIR data structure, and device ID lists (`DeviceList`), and establishes the initial execution entry point [src/main/java/option_rom/LegacyOptionROMLoader.java:56-91](), [src/main/java/option_rom/DeviceList.java:31-82]().

For detailed information regarding real-mode segmentation, ROM memory mapping, and structure markup, see [Legacy x86 Option ROM Loader](#3.2).

Sources: `src/main/java/firmware/uefi_te/TELoader.java:43-157`(), `src/main/java/option_rom/LegacyOptionROMLoader.java:39-97`(), `src/main/java/option_rom/DeviceList.java:31-82`()

---

# Page: Terse Executable (TE) Loader

# Terse Executable (TE) Loader

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/firmware/option_rom/DeviceList.java](src/main/java/firmware/option_rom/DeviceList.java)
- [src/main/java/firmware/option_rom/LegacyOptionROMLoader.java](src/main/java/firmware/option_rom/LegacyOptionROMLoader.java)
- [src/main/java/firmware/uefi_te/EFIImageDataDirectory.java](src/main/java/firmware/uefi_te/EFIImageDataDirectory.java)
- [src/main/java/firmware/uefi_te/EFIImageSectionHeader.java](src/main/java/firmware/uefi_te/EFIImageSectionHeader.java)
- [src/main/java/firmware/uefi_te/TELoader.java](src/main/java/firmware/uefi_te/TELoader.java)
- [src/main/java/firmware/uefi_te/TerseExecutableConstants.java](src/main/java/firmware/uefi_te/TerseExecutableConstants.java)
- [src/main/java/firmware/uefi_te/TerseExecutableHeader.java](src/main/java/firmware/uefi_te/TerseExecutableHeader.java)

</details>



## Purpose and Scope

The Terse Executable (TE) Loader module provides support within Ghidra for parsing, recognizing, and loading simplified PE/COFF executable binaries (`Terse Executable`) commonly utilized during the UEFI Pre-EFI Initialization (PI) and boot phases. The subsystem handles machine type identification, data structure layout (`TerseExecutableHeader`, `EFIImageSectionHeader`, `EFIImageDataDirectory`), memory block construction with proper access permissions, UEFI subsystem property assignment, and entry point registration (`_ModuleEntryPoint`).

Sources: `[src/main/java/firmware/uefi_te/TELoader.java:43-46]()`, `[src/main/java/firmware/uefi_te/TerseExecutableHeader.java:28-51]()`

---

## 1. TE Header and Data Structures

Terse Executables consolidate fields from standard COFF headers and PE optional headers into a single compact structure designed to reduce overhead in firmware volumes. 

### `TerseExecutableHeader`
Parsed via `TerseExecutableHeader`, the header begins with a two-character ASCII signature (`VZ`), followed by machine type identifiers, section counts, subsystem flags, stripped size attributes, entry point offsets, code base fields, image base addresses, and image data directories (`EFIImageDataDirectory`) for base relocations and debug information.

Sources: `[src/main/java/firmware/uefi_te/TerseExecutableHeader.java:52-94]()`, `[src/main/java/firmware/uefi_te/TerseExecutableConstants.java:22-38]()`

### Section Headers and Data Directories
- `EFIImageSectionHeader`: Parses PE/TE section entries containing 8-byte ASCII names, virtual sizes, virtual addresses, raw data sizes, pointers, and section characteristics flags (`MEM_EXECUTE`, `MEM_READ`, `MEM_WRITE`).
- `EFIImageDataDirectory`: Parses 32-bit virtual addresses and sizes for image directories.
- `TerseExecutableConstants`: Defines structural boundary constants including `TE_SIGNATURE` (`VZ`), `TE_HEADER_SIZE` (40 bytes), `SECTION_HEADER_SIZE` (40 bytes), and `SectionCharacteristics` memory permission bits.

Sources: `[src/main/java/firmware/uefi_te/EFIImageSectionHeader.java:49-78](), [src/main/java/firmware/uefi_te/EFIImageDataDirectory.java:40-52](), [src/main/java/firmware/uefi_te/TerseExecutableConstants.java:22-38]()`

---

## 2. Load Specification Detection

`TELoader` extends Ghidra's `AbstractLibrarySupportLoader` to inspect candidate binaries (`[src/main/java/firmware/uefi_te/TELoader.java:47]()`). The `findSupportedLoadSpecs` method reads the underlying stream via `BinaryReader` and attempts to instantiate a `TerseExecutableHeader` (`[src/main/java/firmware/uefi_te/TELoader.java:52-60]()`). 

If validation succeeds, the loader evaluates the machine type field against known architecture constants to yield the appropriate Ghidra `LanguageCompilerSpecPair`:
- `IMAGE_FILE_MACHINE_I386`: Maps to `x86:LE:32:default` with the `windows` compiler spec (`[src/main/java/firmware/uefi_te/TELoader.java:62-66]()`).
- `IMAGE_FILE_MACHINE_AMD64`: Maps to `x86:LE:64:default` with the `windows` compiler spec (`[src/main/java/firmware/uefi_te/TELoader.java:67-70]()`).
- `IMAGE_FILE_MACHINE_ARM64`: Maps to `AARCH64:LE:64:v8A` with the `windows` compiler spec (`[src/main/java/firmware/uefi_te/TELoader.java:71-75]()`).

```mermaid
graph TD
  A["ByteProvider"] -->|BinaryReader| B["TELoader.findSupportedLoadSpecs"]
  B -->|instantiate| C["TerseExecutableHeader"]
  C -->|getSignature| D{"Signature == VZ?"}
  D -->|No| E["Return Empty Collection"]
  D -->|Yes| F["getMachineType"]
  F -->|IMAGE_FILE_MACHINE_I386| G["LoadSpec x86:LE:32:default windows"]
  F -->|IMAGE_FILE_MACHINE_AMD64| H["LoadSpec x86:LE:64:default windows"]
  F -->|IMAGE_FILE_MACHINE_ARM64| I["LoadSpec AARCH64:LE:64:v8A windows"]
```
Sources: `[src/main/java/firmware/uefi_te/TELoader.java:52-78]()`

---

## 3. Program Loading and Memory Layout Pipeline

When a load spec is confirmed, the `load` method executes the program import pipeline (`[src/main/java/firmware/uefi_te/TELoader.java:80-86]()`). Memory blocks and data types are populated using `FlatProgramAPI`:

1. **Header Block Creation**: Allocates a memory block named `Headers` corresponding to the TE header offset and size, stamping structures for `TerseExecutableHeader` and all associated `EFIImageSectionHeader` entries (`[src/main/java/firmware/uefi_te/TELoader.java:89-103]()`).
2. **Section Memory Blocks**: Iterates over section headers, skipping empty sections (`[src/main/java/firmware/uefi_te/TELoader.java:106-111]`). For valid sections, it creates memory blocks using section virtual addresses, assigns streams, and applies read/write/execute permissions parsed from section characteristics (`[src/main/java/firmware/uefi_te/TELoader.java:112-136]()`).
3. **UEFI Program Option Flag**: If the subsystem value falls within valid UEFI ranges (`IMAGE_SUBSYSTEM_EFI_APPLICATION` to `IMAGE_SUBSYSTEM_EFI_ROM`), the program option `UEFI` is set to `true` (`[src/main/java/firmware/uefi_te/TELoader.java:138-142]()`).
4. **Entry Point Setup**: Calculates the absolute entry point address using `getImageBase()` and `getEntryPointAddress()`, adds it to the program entry points, and creates a function labeled `_ModuleEntryPoint` (`[src/main/java/firmware/uefi_te/TELoader.java:144-147]()`).

```mermaid
graph TD
  J["TELoader.load"] -->|BinaryReader| K["TerseExecutableHeader"]
  K -->|getSections| L["EFIImageSectionHeader[]"]
  J -->|FlatProgramAPI| M["createMemoryBlock Headers"]
  J -->|createData| N["efi_image_te_hdr_t & Section Headers"]
  L -->|Iterate Sections| O{"Virtual Size > 0?"}
  O -->|Yes| P["FlatProgramAPI.createMemoryBlock"]
  P -->|setRead/Write/Execute| Q["EFIImageSectionHeader Characteristics"]
  J -->|getSubsystem| R{"Is UEFI Subsystem?"}
  R -->|Yes| S["program.getOptions setBoolean UEFI true"]
  J -->|getEntryPointAddress| T["FlatProgramAPI.addEntryPoint & createFunction _ModuleEntryPoint"]
```
Sources: `[src/main/java/firmware/uefi_te/TELoader.java:80-151]()`

---

# Page: Legacy x86 Option ROM Loader

# Legacy x86 Option ROM Loader

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/firmware/option_rom/DeviceList.java](src/main/java/firmware/option_rom/DeviceList.java)
- [src/main/java/firmware/option_rom/LegacyOptionROMHeader.java](src/main/java/firmware/option_rom/LegacyOptionROMHeader.java)
- [src/main/java/firmware/option_rom/LegacyOptionROMLoader.java](src/main/java/firmware/option_rom/LegacyOptionROMLoader.java)
- [src/main/java/firmware/uefi_te/TELoader.java](src/main/java/firmware/uefi_te/TELoader.java)

</details>



The purpose of this page is to detail the implementation of `LegacyOptionROMLoader`, which handles the parsing, memory mapping, structure markup, and entry point creation for legacy x86/PC-compatible PCI Option ROM images within Ghidra `[src/main/java/firmware/option_rom/LegacyOptionROMLoader.java]()`.

## Overview and Real-Mode Load Spec

`LegacyOptionROMLoader` extends Ghidra's `AbstractLibrarySupportLoader` to recognize and ingest legacy option ROM binaries `[src/main/java/firmware/option_rom/LegacyOptionROMLoader.java]()`. During the initial discovery phase (`findSupportedLoadSpecs`), the loader attempts to instantiate a `LegacyOptionROMHeader` using a `BinaryReader` configured for little-endian byte ordering `[src/main/java/firmware/option_rom/LegacyOptionROMLoader.java:41-53]()`.

If the header signature (`0xAA55`) and the code type (`PC_AT_COMPATIBLE`) are validated successfully, the loader registers a single `LoadSpec` targeting real-mode x86 execution (`x86:LE:16:Real Mode`) `[src/main/java/firmware/option_rom/LegacyOptionROMLoader.java:50-51]`, `[src/main/java/firmware/option_rom/LegacyOptionROMHeader.java:61-66]()`.

```mermaid
graph TD
    A["ByteProvider"] --> B["LegacyOptionROMLoader.findSupportedLoadSpecs"]
    B --> C["BinaryReader"]
    C --> D["LegacyOptionROMHeader"]
    D -->|Valid PC-AT ROM| E["LoadSpec(x86:LE:16:Real Mode)"]
    D -->|Invalid / Type Mismatch| F["Empty Collection"]

    subkey["Sources"]
    style subkey fill:none,stroke:none
    subkeys["- src/main/java/firmware/option_rom/LegacyOptionROMLoader.java:39-53
- src/main/java/firmware/option_rom/LegacyOptionROMHeader.java:60-66"]:::source
    style subkeys fill:none,stroke:none
```
Sources: `[src/main/java/firmware/option_rom/LegacyOptionROMLoader.java:39-53]`, `[src/main/java/firmware/option_rom/LegacyOptionROMHeader.java:60-66]()`

## ROM Memory Mapping and Structure Markup

When the user confirms the import, the `load` method executes `[src/main/java/firmware/option_rom/LegacyOptionROMLoader.java:56-91]`. It sets up a flat program API view and maps the entire option ROM into memory starting at address `0` (`[src/main/java/firmware/option_rom/LegacyOptionROMLoader.java:60-65]()`).

```mermaid
graph TD
    G["ImporterSettings"] --> H["LegacyOptionROMLoader.load"]
    H --> I["FlatProgramAPI"]
    H --> J["MemoryBlock ('Option ROM' at 0)"]
    H --> K["LegacyOptionROMHeader.toDataType"]
    H --> L["PCIDataStructureHeader.toDataType"]
    H --> M["DeviceList.toDataType"]

    subkeys2["Sources"]
    style subkeys2 fill:none,stroke:none
    subkeys3["- src/main/java/firmware/option_rom/LegacyOptionROMLoader.java:56-91"]:::source
    style subkeys3 fill:none,stroke:none
```
Sources: `[src/main/java/firmware/option_rom/LegacyOptionROMLoader.java:56-91]()`

### Header and Structure Hierarchy

The layout of a legacy option ROM is parsed through several composite structures:
- **`LegacyOptionROMHeader`**: Parses the `0xAA55` signature, image size (in 512-byte blocks), the entry point instruction, reserved fields, and the PCIR data structure offset `[src/main/java/firmware/option_rom/LegacyOptionROMHeader.java:34-130]()`.
- **`PCIDataStructureHeader`**: Located via the `pcir_offset` pointer from the main header, exposing the PCI Data Structure `[src/main/java/firmware/option_rom/LegacyOptionROMLoader.java:80-81]()`.
- **`DeviceList`**: Zero-terminated list of supported device IDs whose location is derived from the PCI data structure's device list offset `[src/main/java/firmware/option_rom/DeviceList.java:31-82]()`, `[src/main/java/firmware/option_rom/LegacyOptionROMLoader.java:83-87]()`.

The loader automatically applies these data type definitions to the program database at their respective offsets `[src/main/java/firmware/option_rom/LegacyOptionROMLoader.java:77-87]()`:
1. `LegacyOptionROMHeader` at offset `0` `[src/main/java/firmware/option_rom/LegacyOptionROMLoader.java:79]()`.
2. `PCIDataStructureHeader` at the offset specified by `getPCIRHeaderOffset()` `[src/main/java/firmware/option_rom/LegacyOptionROMLoader.java:80-81]()`.
3. `DeviceList` at the calculated device list offset, if present `[src/main/java/firmware/option_rom/LegacyOptionROMLoader.java:83-87]()`.

Sources: `[src/main/java/firmware/option_rom/LegacyOptionROMHeader.java:34-130]`, `[src/main/java/firmware/option_rom/LegacyOptionROMLoader.java:56-91]`, `[src/main/java/firmware/option_rom/DeviceList.java:31-82]()`

## Entry Point Resolution and Function Creation

The entry point for a legacy option ROM is not a fixed fixed-offset pointer; instead, the header contains a short instruction array (`entry_point_instruction`) starting at offset `0x2` which typically holds a relative jump (`JMP`) or call (`CALL`) instruction (`[src/main/java/firmware/option_rom/LegacyOptionROMHeader.java:39-89]()`).

`LegacyOptionROMHeader` inspects the opcode bytes to decode the target offset (`[src/main/java/firmware/option_rom/LegacyOptionROMHeader.java:74-94]()`):
- `0xE8`: `CALL rel16` relative to the next instruction `[src/main/java/firmware/option_rom/LegacyOptionROMHeader.java:75-79]()`.
- `0xEB`: `JMP rel8` relative to the next instruction `[src/main/java/firmware/option_rom/LegacyOptionROMHeader.java:80-84]()`.
- `0xE9`: `JMP rel16` relative to the next instruction `[src/main/java/firmware/option_rom/LegacyOptionROMHeader.java:85-89]()`.

`LegacyOptionROMLoader` retrieves this decoded entry point offset via `header.getEntryPointOffset()`, registers it as an entry point using `api.addEntryPoint()`, and creates a function named `entry` at that address (`[src/main/java/firmware/option_rom/LegacyOptionROMLoader.java:71-75]()`).

Sources: `[src/main/java/firmware/option_rom/LegacyOptionROMHeader.java:39-94]`, `[src/main/java/firmware/option_rom/LegacyOptionROMLoader.java:71-75]()`

---

# Page: Decompression Subsystem

# Decompression Subsystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE.txt](LICENSE.txt)
- [build.gradle](build.gradle)
- [src/efidecompress/c/efidecompress.c](src/efidecompress/c/efidecompress.c)
- [src/efidecompress/c/efidecompress.h](src/efidecompress/c/efidecompress.h)
- [src/main/java/firmware/common/EFIDecompressor.java](src/main/java/firmware/common/EFIDecompressor.java)
- [src/main/java/firmware/common/TianoDecompressor.java](src/main/java/firmware/common/TianoDecompressor.java)
- [src/main/java/util/JNILibraryLoader.java](src/main/java/util/JNILibraryLoader.java)

</details>



The decompression subsystem provides high-performance routines for unpacking firmware images compressed under the EFI and Tiano compression specifications. These compression formats are frequently utilized within UEFI Firmware Filesystem (FFS) sections and Coreboot Filesystem (CBFS) payloads to reduce storage footprint. The subsystem bridges Java-based Ghidra filesystem parsers with a optimized C native library via the Java Native Interface (JNI).

For a complete breakdown of child topics, refer to:
- [Native efidecompress Library](#4.1)
- [Java JNI Bindings](#4.2)

---

## High-Level Architecture

The decompression pipeline integrates Java-side wrapper classes with platform-specific native shared libraries compiled from C source code. When a parser encounters a compressed firmware section or file, it invokes the corresponding Java decompressor, which resolves the native library through Ghidra's runtime application environment and delegates the decoding process.

Title: Decompression Control Flow and Code Entities
```mermaid
graph TD
    subgraph "Java Code Entity Space"
        Parser["FFS / CBFS Parsers"] -->|Calls| EFI["EFIDecompressor.decompress()"]
        Parser -->|Calls| Tiano["TianoDecompressor.decompress()"]
        EFI -->|Delegates to| NativeCall["nativeDecompress()"]
        Tiano -->|Delegates to| NativeCall
        EFI -->|Invokes| JNI["JNILibraryLoader.loadLibrary()"]
        JNI -->|Queries| App["Application.getOSFile()"]
    end
    subgraph "Native Code Entity Space"
        NativeCall -->|Executes| CCode["efidecompress.c (SCRATCH_DATA)"]
        CCode -->|References| CHeader["efidecompress.h"]
    end
```

Sources: [src/main/java/firmware/common/EFIDecompressor.java:25-54](), [src/main/java/firmware/common/TianoDecompressor.java:25-53](), [src/main/java/util/JNILibraryLoader.java:37-40](), [src/efidecompress/c/efidecompress.c:70-92](), [src/efidecompress/c/efidecompress.h:12-59]()

---

## Native Library Build and Staging

The native library is defined and built through Gradle build scripts leveraging Gradle's native C compilation capabilities (`c` plugin). The build configuration configures platform-specific include paths for JNI headers and compiles `efidecompress.c` with the `CONFIG_JNI` preprocessor definition.

Title: Native Library Build and Staging Pipeline
```mermaid
graph LR
    Build["build.gradle"] -->|Applies plugin c| Spec["efidecompress (NativeLibrarySpec)"]
    Spec -->|Compiles sources| Source["src/efidecompress/c/efidecompress.c"]
    Spec -->|Sets compiler args| Flags["-DCONFIG_JNI"]
    Build -->|Task copyLibraries| Staging["os/mac_x86_64 / os/linux_x86_64 / os/win_x86_64"]
    Staging -->|Bundled into| Extension["Ghidra Extension"]
```

Sources: [build.gradle:37-88]()

---

## Subsystem Components

### Native efidecompress Library
The core decompression logic is implemented in C, ported from original Intel OPSD decompression routines (`Decomp.asm`). It manages state through a central `SCRATCH_DATA` structure, performing Huffman table generation, bit-stream manipulation (`FillBuf`, `GetBits`), and LZ sliding window decoding. 

For implementation details, memory management, and build configurations (`CONFIG_UTIL`, `CONFIG_JNI`, `CONFIG_FUZZ`), see [Native efidecompress Library](#4.1).

Sources: [src/efidecompress/c/efidecompress.c:70-289](), [src/efidecompress/c/efidecompress.h:1-59]()

### Java JNI Bindings
Java consumers access the native functions via `EFIDecompressor` and `TianoDecompressor`. Static blocks in these classes invoke `JNILibraryLoader.loadLibrary()`, which locates platform binaries using `Application.getOSFile()`. 

For details on static initialization, error handling, and invocation paths from parser components, see [Java JNI Bindings](#4.2).

Sources: [src/main/java/firmware/common/EFIDecompressor.java:25-34](), [src/main/java/firmware/common/TianoDecompressor.java:25-33](), [src/main/java/util/JNILibraryLoader.java:37-40]()

---

# Page: Native efidecompress Library

# Native efidecompress Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE.txt](LICENSE.txt)
- [build.gradle](build.gradle)
- [src/efidecompress/c/efidecompress.c](src/efidecompress/c/efidecompress.c)
- [src/efidecompress/c/efidecompress.h](src/efidecompress/c/efidecompress.h)

</details>



## Purpose and Scope

This page documents the internal architecture and implementation of the native decompression library (`efidecompress`), located in `src/efidecompress/c/efidecompress.c` and `src/efidecompress/c/efidecompress.h`. The library ports the original Intel OPSD compression/decompression algorithm (`Decomp.asm`) to C, supporting both EFI and Tiano compression formats used across UEFI firmware images, Firmware Volumes (FV), and Coreboot Filesystems (CBFS). It provides low-level bitstream management, Huffman table generation, and LZ77 sliding window decoding.

Sources: [src/efidecompress/c/efidecompress.c:1-21](), [src/efidecompress/c/efidecompress.h:1-10]()

---

## Build Modes and Compilation Configuration

The codebase supports three distinct compilation modes governed by preprocessor directives defined at compile time:
* `CONFIG_JNI`: Compiles the library with Java Native Interface bindings exposed to the Ghidra extension.
* `CONFIG_FUZZ`: Compiles the library in a harness-friendly mode for fuzz testing.
* `CONFIG_UTIL` (Default): Compiles the library as a standalone command-line utility when neither `CONFIG_FUZZ` nor `CONFIG_JNI` is explicitly defined [src/efidecompress/c/efidecompress.c:23-27].

The Gradle build script (`build.gradle`) applies the native `c` plugin, configures the `efidecompress` `NativeLibrarySpec` component, injects the `-DCONFIG_JNI` compiler flag, and resolves platform-specific JNI header paths for macOS, Linux, and Windows [build.gradle:37-76].

```mermaid
graph TD
    subcode["Build Configuration Space"]
        BG["build.gradle"] -->|"applies c plugin"| NLS["efidecompress NativeLibrarySpec"]
        NLS -->|"defines compiler args"| CJNI["-DCONFIG_JNI"]
        CJNI -->|"compiles target"| EC["src/efidecompress/c/efidecompress.c"]
    end
    subcode2["Preprocessor Mode Space"]
        EC -->|"checks flags"| CF{"CONFIG_JNI defined?"}
        CF -->|Yes| JNIM["JNI Native Library Mode"]
        CF -->|No| CF2{"CONFIG_FUZZ defined?"}
        CF2 -->|Yes| FUZZM["Fuzzing Harness Mode"]
        CF2 -->|No| UTILM["CONFIG_UTIL Standalone Mode"]
    end
```
*Figure 1: Build mode dispatch and compilation pipeline.*

Sources: [build.gradle:37-76](), [src/efidecompress/c/efidecompress.c:23-37]()

---

## Internal State Management: `SCRATCH_DATA`

Decompression execution relies on an internal state structure named `SCRATCH_DATA`. This structure encapsulates all source/destination pointers, sliding window parameters, bitstream buffers, and Huffman tree lookup tables required during decompression.

The `SCRATCH_DATA` structure contains:
* Buffer pointers: `mSrcBase` (source byte array base), `mDstBase` (destination byte array base), `mOutBuf`, and `mInBuf` [src/efidecompress/c/efidecompress.c:70-74].
* Bitstream tracking: `mBitCount`, `mBitBuf`, `mSubBitBuf`, `mBlockSize`, `mCompSize`, and `mOrigSize` [src/efidecompress/c/efidecompress.c:76-81].
* Error state flags: `mBadTableFlag` and `mBadAlgorithm` [src/efidecompress/c/efidecompress.c:83-84].
* Huffman decoding arrays and tables: `mLeft`, `mRight`, `mCLen`, `mPTLen`, `mCTable`, and `mPTTable` [src/efidecompress/c/efidecompress.c:86-91].

```mermaid
graph TD
    SD["SCRATCH_DATA struct"] --> Ptr["Pointers & Sizes: mSrcBase, mDstBase, mInBuf, mOutBuf, mCompSize, mOrigSize"]
    SD --> Bit["Bitstream State: mBitBuf, mSubBitBuf, mBitCount, mBlockSize"]
    SD --> Err["Flags: mBadTableFlag, mBadAlgorithm"]
    SD --> Tbl["Huffman & Tree Arrays: mLeft, mRight, mCLen, mPTLen, mCTable, mPTTable"]
```
*Figure 2: `SCRATCH_DATA` state encapsulation layout.*

Sources: [src/efidecompress/c/efidecompress.c:70-92]()

---

## Huffman and LZ Decoding Engine

The decoding engine processes compressed bitstreams using custom bit manipulation and table generation routines:

* `FillBuf(SCRATCH_DATA *Sd, uint16_t NumOfBits)`: Shifts `mBitBuf` left by `NumOfBits` and reads subsequent bits from the compressed source buffer (`mSrcBase`). If the source is exhausted, it pads zero bits [src/efidecompress/c/efidecompress.c:96-146].
* `GetBits(SCRATCH_DATA *Sd, uint16_t NumOfBits)`: Extracts `NumOfBits` from the high-order bits of `mBitBuf` and invokes `FillBuf` to advance the stream [src/efidecompress/c/efidecompress.c:148-185].
* `MakeTable(SCRATCH_DATA *Sd, uint16_t NumOfChar, const uint8_t *BitLen, uint16_t TableBits, uint16_t *Table)`: Constructs Huffman code mapping tables according to code length arrays (`BitLen`). Validates code lengths against maximum bounds and detects corrupted tables (`BAD_TABLE`) [src/efidecompress/c/efidecompress.c:187-289].

Sources: [src/efidecompress/c/efidecompress.c:96-289]()

---

## Error Handling and Status Codes

The library defines standard EFI return status codes in `efidecompress.h`. Errors are encoded using `ENCODE_ERROR(a)`, setting the upper bit (`0x8000000000000000LL`) to indicate failure [src/efidecompress/c/efidecompress.h:21-27].

Key status codes include:
* `RETURN_SUCCESS` (`0`) [src/efidecompress/c/efidecompress.h:28]
* `RETURN_INVALID_PARAMETER` (`ENCODE_ERROR(2)`) [src/efidecompress/c/efidecompress.h:30]
* `RETURN_BAD_BUFFER_SIZE` (`ENCODE_ERROR(4)`) [src/efidecompress/c/efidecompress.h:32]
* `RETURN_BUFFER_TOO_SMALL` (`ENCODE_ERROR(5)`) [src/efidecompress/c/efidecompress.h:33]
* `RETURN_VOLUME_CORRUPTED` (`ENCODE_ERROR(10)`) [src/efidecompress/c/efidecompress.h:38]

Sources: [src/efidecompress/c/efidecompress.h:21-58]()

---

# Page: Java JNI Bindings

# Java JNI Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/firmware/common/EFIDecompressor.class](src/main/java/firmware/common/EFIDecompressor.class)
- [src/main/java/firmware/common/EFIDecompressor.java](src/main/java/firmware/common/EFIDecompressor.java)
- [src/main/java/firmware/common/TianoDecompressor.java](src/main/java/firmware/common/TianoDecompressor.java)
- [src/main/java/util/JNILibraryLoader.java](src/main/java/util/JNILibraryLoader.java)

</details>



## Purpose and Scope
This page details the Java Native Interface (JNI) binding layer used to bridge Ghidra's Java environment with the native firmware decompression library (`libefidecompress`). It covers the implementation of `JNILibraryLoader`, the wrapper classes `EFIDecompressor` and `TianoDecompressor`, error handling mechanisms during library loading, and the invocation paths utilized by firmware container parsers such as FFS and CBFS.

---

## Static Loading and `JNILibraryLoader`

The `util.JNILibraryLoader` class provides a centralized mechanism for locating and loading native libraries packaged within the Ghidra extension structure [src/main/java/util/JNILibraryLoader.java:25-40](). 

Instead of relying on standard Java system property paths (`java.library.path`), the loader queries Ghidra's application environment to resolve platform-specific binaries located in the extension's `os/` directory [src/main/java/util/JNILibraryLoader.java:37-40]().

```mermaid
graph TD
    A["JNILibraryLoader.loadLibrary(String name)"] -->|System.mapLibraryName| B["Application.getOSFile"]
    B -->|File Object| C["System.load"]
    C -->|Native Library| D["libefidecompress"]

    subImageMap[Code Entities]
    click A "src/main/java/util/JNILibraryLoader.java:37-40"
    click B "ghidra.framework.Application.getOSFile"
    click C "System.load"
```
*Diagram 1: Native library loading pipeline mapping to code entities.*

Sources: `src/main/java/util/JNILibraryLoader.java:25-40`

---

## Decompressor Wrappers: `EFIDecompressor` and `TianoDecompressor`

Both `firmware.common.EFIDecompressor` and `firmware.common.TianoDecompressor` wrap the underlying native decompression capabilities [src/main/java/firmware/common/EFIDecompressor.java:22-54](), [src/main/java/firmware/common/TianoDecompressor.java:22-53]().

### Static Initialization and Error Handling
When either class is initialized, its static initializer block attempts to load the shared native library `efidecompress` via `JNILibraryLoader.loadLibrary("efidecompress")` [src/main/java/firmware/common/EFIDecompressor.java:26-34](), [src/main/java/firmware/common/TianoDecompressor.java:26-33](). 

If the library cannot be located or linked (e.g., missing binaries for the current operating system architecture), a `Throwable` is caught, and Ghidra's logging facility reports the failure through `Msg.showError` and `Msg.error` [src/main/java/firmware/common/EFIDecompressor.java:29-33](), [src/main/java/firmware/common/TianoDecompressor.java:29-32]().

### Native Method Signatures
The classes declare a private native method to interface with the C library, exposed via a clean public static wrapper method [src/main/java/firmware/common/EFIDecompressor.java:44-53](), [src/main/java/firmware/common/TianoDecompressor.java:43-52]():
* `private static native byte[] nativeDecompress(byte[] compressedImage)`
* `public static byte[] decompress(byte[] compressedImage)`

Sources: `src/main/java/firmware/common/EFIDecompressor.java:22-54`, `src/main/java/firmware/common/TianoDecompressor.java:22-53`

---

## Call Paths from FFS and CBFS Parsers

Firmware container parsers (such as those handling Coreboot Filesystem sections or UEFI Firmware File System compressed sections) encounter compressed blobs during file system traversal. When a compressed section or file payload is encountered, the parser extracts the raw byte array and invokes the appropriate decompressor class.

```mermaid
graph TD
    A["FFS/CBFS Parsers"] -->|Compressed Byte Array| B["EFIDecompressor.decompress"]
    A -->|Compressed Byte Array| C["TianoDecompressor.decompress"]
    B -->|JNI Call| D["nativeDecompress"]
    C -->|JNI Call| D
    D -->|Calls| E["efidecompress.c native functions"]
    E -->|Decompressed Byte Array| A

    subParserFlow[Code Entity Call Paths]
    click B "src/main/java/firmware/common/EFIDecompressor.java:51-53"
    click C "src/main/java/firmware/common/TianoDecompressor.java:50-52"
    click D "src/main/java/firmware/common/EFIDecompressor.java:44-44"
```
*Diagram 2: Decompression invocation data flow from container parsers.*

Sources: `src/main/java/firmware/common/EFIDecompressor.java:44-53`, `src/main/java/firmware/common/TianoDecompressor.java:43-52`, `src/main/java/util/JNILibraryLoader.java:37-40`

---

# Page: UEFI Analysis Helpers and Data

# UEFI Analysis Helpers and Data

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/README.txt](data/README.txt)
- [data/guids.csv](data/guids.csv)
- [ghidra_scripts/README.txt](ghidra_scripts/README.txt)
- [ghidra_scripts/UEFIHelper.java](ghidra_scripts/UEFIHelper.java)

</details>



## Purpose and Scope

This page provides an overview of the post-load analysis support infrastructure included in `ghidra-firmware-utils`. Once a UEFI or firmware binary is loaded into Ghidra, specialized automation scripts, global GUID mapping registries, and pre-compiled data type libraries are required to restore high-level semantics such as protocol interfaces, EFI service pointers, and standard entry point signatures. 

The analysis framework consists of three primary components:
1. The **`UEFIHelper`** script (`ghidra_scripts/UEFIHelper.java`), which performs automated post-load setup, signature fixing, and decompiler-based variable propagation.
2. The **GUID database** (`data/guids.csv`), which maps raw UUID byte sequences to recognizable EDK2 protocol, PPI, and file GUID names.
3. Architecture-specific **UEFI Data Type Libraries (`.gdt`)**, which supply EDK2 header definitions for structures like `EFI_BOOT_SERVICES`, `EFI_SYSTEM_TABLE`, and protocol interfaces.

For deeper technical details, refer to the child pages linked below.

Sources: `ghidra_scripts/UEFIHelper.java:48-51` (), `data/guids.csv:1-2` ()

---

## 5.1 UEFIHelper Script

The `UEFIHelper` script (`ghidra_scripts/UEFIHelper.java`) automates the tedious post-processing steps typically required when analyzing Ghidra programs imported from UEFI firmware volumes or Terse Executable (TE) images. It inspects the current program context, loads appropriate architecture-specific data type archives (`.gdt`), updates entry point signatures (such as `_ModuleEntryPoint`), and applies semantic markup via decompiler syntax trees [ghidra_scripts/UEFIHelper.java:51-177]().

Key capabilities implemented in `UEFIHelper` include:
- **Environment Detection & Archive Loading:** Locates and opens data type libraries from the plugin's data directory using Ghidra's `DataTypeManagerService` [ghidra_scripts/UEFIHelper.java:59-84]().
- **Function Signature Restoration:** Replaces generic or raw function definitions with proper parameter and return type specifications [ghidra_scripts/UEFIHelper.java:87-110]().
- **Global Variable Propagation:** Inspects decompiler token groups (`ClangTokenGroup`) to propagate data types from assignment sources to global destinations (`HighGlobal`) [ghidra_scripts/UEFIHelper.java:155-177]().

For details, see [UEFIHelper Script](#5.1).

Sources: `ghidra_scripts/UEFIHelper.java:51-177` ()

---

## 5.2 GUID Database and UUID Utilities

Firmware components rely heavily on Globally Unique Identifiers (GUIDs) to locate protocols, PPIs, event groups, and configuration tables. The extension maintains a comprehensive comma-separated value registry in `data/guids.csv` that correlates 128-bit UUID strings with symbolic names like `ZeroGuid` [data/guids.csv:1-1](), `EfiTcp4ServiceBindingProtocolGuid` [data/guids.csv:20-20](), and platform-specific drivers [data/guids.csv:2-128]().

This database is queried programmatically by binary parsers and helper utilities to automatically label GUID constants encountered in raw binary blobs, NVRAM stores, and driver headers, significantly reducing the cognitive load during reverse engineering.

For details, see [GUID Database and UUID Utilities](#5.2).

Sources: `data/guids.csv:1-128` ()

---

## 5.3 UEFI Data Type Libraries (.gdt)

Standard Ghidra installations lack the specialized UEFI/EDK2 data structures (such as EFI status codes, protocol GUID tables, EFI boot/runtime service tables, and PE/TE headers) needed to accurately decompile UEFI modules. The extension addresses this by packaging pre-compiled per-architecture data type archives (`uefi_*.gdt`).

These libraries are compiled using automated scripting (`data/gen_prf.sh`) that processes upstream EDK2 `MdePkg` headers via Ghidra's Parse C Source feature. The resulting archives are loaded dynamically by `UEFIHelper` to instantly type-cast global pointers and function arguments.

For details, see [UEFI Data Type Libraries (.gdt)](#5.3).

Sources: `ghidra_scripts/UEFIHelper.java:52-84` ()

---

## Analysis Subsystem Integration Architecture

The following diagram illustrates how the post-load analysis components interact within the Ghidra environment to transform raw imported firmware binaries into analyzed programs with restored type information.

```mermaid
graph TD
    UserScript["UEFIHelper.java"] --> LoadService["DataTypeManagerService"]
    LoadService --> GDTArchives["uefi_*.gdt"]
    UserScript --> GUIDStore["guids.csv"]
    UserScript --> Decompiler["AutoAnalysisManager / Decompiler"]
    Decompiler --> TokenGroups["ClangTokenGroup"]
    TokenGroups --> GlobalProp["propagateGlobalVariables"]
    GlobalProp --> ProgramDatabase["Ghidra Program Listing"]
    GDTArchives --> ProgramDatabase
    GUIDStore --> ProgramDatabase
```

Sources: `ghidra_scripts/UEFIHelper.java:51-177` (), `data/guids.csv:1-128` ()

---

# Page: UEFIHelper Script

# UEFIHelper Script

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ghidra_scripts/README.txt](ghidra_scripts/README.txt)
- [ghidra_scripts/UEFIHelper.java](ghidra_scripts/UEFIHelper.java)

</details>



The UEFIHelper script (`ghidra_scripts/UEFIHelper.java`) automates post-load analysis tasks for UEFI firmware modules within Ghidra. It performs format and subsystem detection, loads appropriate data type archives (`.gdt`), standardizes the `_ModuleEntryPoint` signature, applies decompiler-based global and parameter propagation, and executes GUID definition passes.

## Script Architecture and Initialization

`UEFIHelper` extends `GhidraScript` [ghidra_scripts/UEFIHelper.java:51-51] and manages UEFI type definitions through an internal `DataTypeManager` instance [ghidra_scripts/UEFIHelper.java:52-52]. 

The script resolves auxiliary data and type libraries using two primary helper methods:
* `loadDataFile(String name)`: Resolves files relative to the extension's `data` directory by traversing upwards from the script source directory [ghidra_scripts/UEFIHelper.java:59-62].
* `loadDataTypeLibrary(String name)`: Interacts with the `AutoAnalysisManager` and `DataTypeManagerService` to locate existing archive managers or open `.gdt` type archives [ghidra_scripts/UEFIHelper.java:70-84].

```mermaid
graph TD
    A["UEFIHelperScript"] -->|Calls| B["loadDataFile(String)"]
    A -->|Calls| C["loadDataTypeLibrary(String)"]
    B -->|Resolves| D["data/ Directory"]
    C -->|Queries| E["AutoAnalysisManager"]
    E -->|Retrieves| F["DataTypeManagerService"]
    F -->|Opens| G["DataType Archive .gdt"]

    classDef default fill:none,stroke:none;
```
Sources: [ghidra_scripts/UEFIHelper.java:51-84]()

## Function Signature and Data Definition

To ensure disassembly clarity and correct typing across UEFI binaries, `UEFIHelper` implements programmatic manipulation of functions and memory addresses:

* `updateFunctionSignature(Function function, FunctionDefinition definition)`: Replaces a target function's signature. It builds an `ArrayList` of parameters from `ParameterDefinition` entries, configures a `ReturnParameterImpl` return type [ghidra_scripts/UEFIHelper.java:92-105], and updates the function name and signature using `FunctionUpdateType.DYNAMIC_STORAGE_FORMAL_PARAMS` with `SourceType.ANALYSIS` [ghidra_scripts/UEFIHelper.java:106-110].
* `defineData(Address address, DataType dataType, String name, String comment)`: Clears conflicting instructions or data across the byte length of the requested `DataType` [ghidra_scripts/UEFIHelper.java:121-135], creates the typed data at the given `Address`, applies an optional symbol label [ghidra_scripts/UEFIHelper.java:137-141], and sets a plate comment [ghidra_scripts/UEFIHelper.java:143-146].

```mermaid
graph TD
    A["defineData(Address, DataType, Name, Comment)"] -->|Loops Length| B["Remove Existing Data/Instructions"]
    B -->|Invokes| C["createData(Address, DataType)"]
    C -->|Optional| D["createLabel(Address, Name)"]
    D -->|Optional| E["setPlateComment(Address, Comment)"]

    classDef default fill:none,stroke:none;
```
Sources: [ghidra_scripts/UEFIHelper.java:92-147]()

## Decompiler-Based Global and Parameter Propagation

`UEFIHelper` inspects high-level decompiler token trees to propagate data types from assignment sources to destination global variables.

The `propagateGlobalVariables(ClangTokenGroup root)` method traverses the token tree hierarchy [ghidra_scripts/UEFIHelper.java:155-158]. It identifies assignment statements starting with variable destination tokens (`ClangVariableToken`) [ghidra_scripts/UEFIHelper.java:159-163] and checks if the destination resolves to a `HighGlobal` variable instance fed by a variable or field token source [ghidra_scripts/UEFIHelper.java:166-172]. Once verified, the source data type is extracted and propagated to the global variable address [ghidra_scripts/UEFIHelper.java:173-177].

```mermaid
graph TD
    A["propagateGlobalVariables(ClangTokenGroup root)"] -->|Iterates Children| B["ClangTokenGroup"]
    B -->|Validates Assignment| C["ClangVariableToken Destination"]
    C -->|Checks HighVariable| D{"Destination is HighGlobal?"}
    D -->|Yes| E["Extract sourceDataType from ClangVariableToken/ClangFieldToken"]
    E -->|Propagates| F["Apply DataType to Global Address"]

    classDef default fill:none,stroke:none;
```
Sources: [ghidra_scripts/UEFIHelper.java:155-177]()

## Subsystem Detection and Integration

The script integrates with loader components such as `TELoader` and `TerseExecutableHeader` to handle UEFI PE/TE binaries [ghidra_scripts/UEFIHelper.java:19-20]. It coordinates with Ghidra's binary analysis utilities, Portable Executable structures (`PortableExecutable`, `NTHeader`, `PeSubsystem`) [ghidra_scripts/UEFIHelper.java:27-30], and UUID utilities (`UUIDUtils`) [ghidra_scripts/UEFIHelper.java:18] to apply correct environment structures post-load.

Sources: [ghidra_scripts/UEFIHelper.java:18-43]()

---

# Page: GUID Database and UUID Utilities

# GUID Database and UUID Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/README.txt](data/README.txt)
- [data/guids.csv](data/guids.csv)
- [data/uefi_ia32.gdt](data/uefi_ia32.gdt)
- [src/main/java/firmware/common/FileAttributeUtils.java](src/main/java/firmware/common/FileAttributeUtils.java)
- [src/main/java/firmware/common/UUIDUtils.java](src/main/java/firmware/common/UUIDUtils.java)

</details>



This section details the UEFI GUID database (`data/guids.csv`), the `UUIDUtils` parsing and lookup engine (`src/main/java/firmware/common/UUIDUtils.java`), and the `FileAttributeUtils` helper (`src/main/java/firmware/common/FileAttributeUtils.java`) used across the extension's filesystem and container parsers to manage file metadata.

---

## 1. GUID Database Format and Sourcing

The firmware extension relies on a comprehensive mapping of UEFI Globally Unique Identifiers (GUIDs) to human-readable protocol, driver, and module names. This dataset is maintained in `data/guids.csv`.

Each line in the comma-separated value file maps a canonical string representation of a UUID to its symbolic identifier:
- Column 1: Standard 36-character UUID string (e.g., `00000000-0000-0000-0000-000000000000`).
- Column 2: Symbolic name (e.g., `ZeroGuid`, `BSODDxeRuntime`, `NvmeRecovery`).

```csv
00000000-0000-0000-0000-000000000000,ZeroGuid
00000000-0ED6-4E09-BBF9-28325DB6BA30,BSODDxeRuntime
00026AEB-F334-4C15-A7F0-E1E897E9FE91,NvmeRecovery
000AC7B6-F44D-4220-BD8B-521D30DEA80F,HpGraphicsDetectDxe
```

These definitions are gathered from standard EDK2 packages (`MdePkg`, `IntelFrameworkPkg`, etc.) and vendor-specific firmware modules to assist analysts in identifying anonymous firmware volumes (FV), firmware file system (FFS) files, and NVRAM variables during reverse engineering. Because users may need to append custom entries or override project-specific GUIDs, the file resides in the module's `data/` directory rather than compiled resources (`data/README.txt`).

Sources:
- `data/guids.csv:1-128`
- `data/README.txt:1-16`

---

## 2. UUID Utilities (`UUIDUtils`)

The `firmware.common.UUIDUtils` class provides runtime management of the GUID database, binary parsing of UEFI GUID structures from byte streams, and name resolution capabilities.

### Key Methods and Fields

| Member | Type / Signature | Description |
| :--- | :--- | :--- |
| `guidMap` | `HashMap<UUID, String>` | Static in-memory map storing parsed UUID-to-name pairs [src/main/java/firmware/common/UUIDUtils.java:34](). |
| `dbContains(UUID)` | `boolean` | Checks whether a given `UUID` exists in the loaded database [src/main/java/firmware/common/UUIDUtils.java:61-63](). |
| `fromBinaryReader(BinaryReader)` | `UUID` | Parses a mixed-endian UEFI GUID structure from a `BinaryReader` [src/main/java/firmware/common/UUIDUtils.java:71-85](). |
| `getName(UUID)` | `String` | Returns the symbolic name for a `UUID`, falling back to `uuid.toString()` if unknown [src/main/java/firmware/common/UUIDUtils.java:93-100](). |

### Binary Parsing Implementation
UEFI GUIDs utilize a mixed-endian (mixed-field) binary layout: the first three fields (`Data1`, `Data2`, `Data3`) are stored in little-endian format, while the final field (`Data4`) is stored as a big-endian byte array. `UUIDUtils.fromBinaryReader()` handles this by explicitly swapping reader endianness during parsing [src/main/java/firmware/common/UUIDUtils.java:71-85]().

```java
public static UUID fromBinaryReader(BinaryReader reader) throws IOException {
    boolean wasReaderLittleEndian = reader.isLittleEndian();

    reader.setLittleEndian(true);
    long guidData1 = reader.readNextUnsignedInt() << 32;
    long guidData2 = (reader.readNextUnsignedShort() << 16) & 0xFFFFFFFFL;
    long guidData3 = reader.readNextUnsignedShort();
    long uuidMsb = guidData1 | guidData2 | guidData3;

    reader.setLittleEndian(false);
    long uuidLsb = reader.readNextLong();

    reader.setLittleEndian(wasReaderLittleEndian);
    return new UUID(uuidMsb, uuidLsb);
}
```

Sources:
- `src/main/java/firmware/common/UUIDUtils.java:33-100`

---

## 3. File Attribute Utilities (`FileAttributeUtils`)

The `firmware.common.FileAttributeUtils` class provides lightweight metadata helper functions used across various container parsers (`GFileSystem` implementations like CBFS, IFD, and UEFI FV) to aggregate and forward file information attributes.

```java
public class FileAttributeUtils {
    private FileAttributeUtils() {}

    public static void addAll(FileAttributes dest, FileAttributes src) {
        for (FileAttribute<?> attribute : src.getAttributes()) {
            dest.add(attribute.getAttributeType(), attribute.getAttributeDisplayName(),
                    attribute.getAttributeValue());
        }
    }
}
```

This helper iterates over all typed `FileAttribute` entries in a source `FileAttributes` container and injects them into a destination container without duplication or manual field unpacking [src/main/java/firmware/common/FileAttributeUtils.java:34-39]().

Sources:
- `src/main/java/firmware/common/FileAttributeUtils.java:25-40`

---

## 4. Architectural Integration and Data Flow

The following diagrams illustrate how `UUIDUtils` and `FileAttributeUtils` interact with the broader Ghidra firmware utilities ecosystem during parsing and analysis.

### Diagram: GUID Resolution and Lookup Flow
```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        CSV["guids.csv"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        App["ghidra.framework.Application"]
        Utils["firmware.common.UUIDUtils"]
        Reader["ghidra.app.util.bin.BinaryReader"]
        Parser["UEFI / FFS Parsers"]
    end

    CSV -->|"Application.getModuleDataFile"| App
    App -->|"Static Block Initialization"| Utils
    Reader -->|"fromBinaryReader"| Utils
    Parser -->|"getName / dbContains"| Utils
```

Sources:
- `data/guids.csv:1-128`
- `src/main/java/firmware/common/UUIDUtils.java:33-100`

### Diagram: File Attributes Aggregation Flow
```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        Container["Container Binary Stream"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        FS["GFileSystem Parsers"]
        FAUtils["firmware.common.FileAttributeUtils"]
        DestAttr["ghidra.formats.gfilesystem.fileinfo.FileAttributes"]
    end

    Container -->|"Parse Headers"| FS
    FS -->|"Extract Attributes"| FAUtils
    FAUtils -->|"addAll"| DestAttr
```

Sources:
- `src/main/java/firmware/common/FileAttributeUtils.java:25-40`

---

# Page: UEFI Data Type Libraries (.gdt)

# UEFI Data Type Libraries (.gdt)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/gen_prf.sh](data/gen_prf.sh)
- [data/uefi_aarch64.gdt](data/uefi_aarch64.gdt)
- [data/uefi_arm.gdt](data/uefi_arm.gdt)
- [data/uefi_ia32.gdt](data/uefi_ia32.gdt)
- [data/uefi_x64.gdt](data/uefi_x64.gdt)
- [src/main/java/firmware/common/UUIDUtils.java](src/main/java/firmware/common/UUIDUtils.java)

</details>



## Purpose and Scope
The `ghidra-firmware-utils` extension provides pre-compiled Ghidra Data Type Libraries (`.gdt`) to accelerate the reverse engineering of UEFI and Platform Initialization (PI) firmware binaries. These archives supply Ghidra with standard UEFI types, data structures, protocols, globally unique identifiers (GUIDs), and system table definitions (such as `EFI_BOOT_SERVICES` and `EFI_RUNTIME_SERVICES`) across multiple target architectures.

---

## Architecture-Specific GDT Archives
The repository bundles pre-generated data type libraries under the `data/` directory for four primary UEFI architectures:
- `data/uefi_ia32.gdt` [data/uefi_ia32.gdt:1-32]()
- `data/uefi_x64.gdt` [data/uefi_x64.gdt:1-32]()
- `data/uefi_arm.gdt` [data/uefi_arm.gdt:1-32]()
- `data/uefi_aarch64.gdt` [data/uefi_aarch64.gdt:1-35]()

Each `.gdt` file is a serialized Ghidra archive containing parsed C type definitions derived from the EDK2 development kit headers.

Sources:
- `data/uefi_ia32.gdt:1-32`
- `data/uefi_x64.gdt:1-32`
- `data/uefi_arm.gdt:1-32`
- `data/uefi_aarch64.gdt:1-35`

---

## Profile Generation Workflow (`data/gen_prf.sh`)
To generate or update the type libraries, the `data/gen_prf.sh` utility script constructs a Ghidra Parse C Source profile (`.prf`) by scanning an external EDK2 source tree [data/gen_prf.sh:1-33]().

### Environment Validation
The script requires two environment variables to be set before execution:
1. `EDK2_PATH`: The root directory of the EDK2 codebase.
2. `ARCH`: The target processor architecture (e.g., `IA32`, `X64`, `ARM`, `AARCH64`).

If either variable is missing, the script terminates with an error [data/gen_prf.sh:3-11]().

### Profile Construction
Once validated, `data/gen_prf.sh` writes a `.prf` configuration file named after the target architecture [data/gen_prf.sh:13-33](). This profile dictates which header files Ghidra's Parse C Source parser will ingest:

```text
Uefi/UefiBaseType.h
Uefi/UefiSpec.h
PiDxe.h
PiMm.h
PiPei.h
PiSmm.h
Library/DxeCoreEntryPoint.h
Library/PeiCoreEntryPoint.h
Library/PeimEntryPoint.h
Library/StandaloneMmDriverEntryPoint.h
Library/UefiApplicationEntryPoint.h
Library/UefiDriverEntryPoint.h
```
[data/gen_prf.sh:14-25]()

Additionally, the script recursively discovers and includes all headers within the `MdePkg` subdirectories:
- `Pi` [data/gen_prf.sh:26-26]()
- `Ppi` [data/gen_prf.sh:27-27]()
- `Protocol` [data/gen_prf.sh:28-28]()
- `IndustryStandard` [data/gen_prf.sh:29-29]()

Finally, it configures include directories (`-I`) pointing to the architecture-specific include folder and the global `MdePkg/Include` path [data/gen_prf.sh:31-32]().

Sources:
- `data/gen_prf.sh:1-33`

---

## Data Type Library Generation Pipeline

```mermaid
graph TD
    EDK2["EDK2 MdePkg Headers"] --> Script["data/gen_prf.sh"]
    Script --> Profile["Architecture Profile (.prf)"]
    Profile --> Parser["Ghidra Parse C Source Tool"]
    Parser --> Archive["Data Type Archive (.gdt)"]
```
Sources:
- `data/gen_prf.sh:1-33`
- `data/uefi_x64.gdt:1-32`

---

## Code Entity to Build Artifact Mapping

```mermaid
graph LR
    GenScript["gen_prf.sh"] --> PrfOutput["uefi_ia32.prf"]
    PrfOutput --> GdtOutput["uefi_ia32.gdt"]
    Edk2Source["EDK2_PATH/MdePkg"] --> GenScript
```
Sources:
- `data/gen_prf.sh:3-33`
- `data/uefi_ia32.gdt:1-32`

---

# Page: Build and CI

# Build and CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/main.yml](.github/workflows/main.yml)
- [LICENSE.txt](LICENSE.txt)
- [build.gradle](build.gradle)
- [os/linux_x86_64/README.txt](os/linux_x86_64/README.txt)
- [os/mac_x86_64/README.txt](os/mac_x86_64/README.txt)
- [os/win_x86_64/README.txt](os/win_x86_64/README.txt)
- [src/efidecompress/c/efidecompress.c](src/efidecompress/c/efidecompress.c)
- [src/efidecompress/c/efidecompress.h](src/efidecompress/c/efidecompress.h)

</details>



## Purpose and Scope

This page provides a high-level overview of the build toolchain and continuous integration (CI) architecture for the `ghidra-firmware-utils` project. The build system integrates Java compilation, Gradle extension packaging, and platform-specific native C library compilation for JNI decompression support. Automated validation and release publishing are handled via GitHub Actions pipelines.

For comprehensive technical details, refer to the following child pages:
- [Gradle Build and Wrapper](#6.1) — Covers `build.gradle` configuration, native C compilation, dependency management, and property handling.
- [GitHub Actions CI/CD](#6.2) — Covers the multi-platform matrix pipelines, artifact staging, and release publishing workflows.

Sources: [`build.gradle:1-105`](), `[.github/workflows/main.yml:1-118]()`

---

## Build System Overview

The project relies on Gradle to build a standard Ghidra extension. Because the extension includes native JNI bindings for EFI/Tiano decompression (`libefidecompress`), the build script combines Ghidra's built-in extension plugin with Gradle's native `c` plugin. 

```mermaid
graph TD
    subgraph "Gradle Build System"
        A["build.gradle"] --> B["buildExtension.gradle"]
        A --> C["efidecompress (NativeLibrarySpec)"]
        C --> D["copyLibraries"]
        D --> E["buildExtension"]
    end
    
    subgraph "Output Artifacts"
        E --> F["dist/*.zip"]
    end

    classDef default fill:none,stroke:#000,stroke-width:2px;
```
*Figure 1: High-level Gradle build pipeline connecting native library staging to extension packaging.*

Sources: [`build.gradle:1-105`]()

---

## Gradle Build and Wrapper

The build setup requires an absolute path to a valid Ghidra installation via the `GHIDRA_INSTALL_DIR` environment variable or project property [build.gradle:3-12](). 

Key aspects of the build script include:
- **Extension Integration**: Automatically applies Ghidra's extension build support from `${GHIDRA_INSTALL_DIR}/support/buildExtension.gradle` [build.gradle:30]().
- **Native C Compilation**: Utilizes Gradle's native component model (`NativeLibrarySpec`) to compile `src/efidecompress/c/efidecompress.c` with the `CONFIG_JNI` flag across multiple target operating systems [build.gradle:37-78]().
- **Library Staging**: Automatically copies compiled shared libraries (`.dylib`, `.so`, `.dll`) into platform-specific directories under the `os/` folder before invoking the extension assembly [build.gradle:80-90]().

For detailed configuration parameters, custom cleanup tasks, and wrapper setup, see [Gradle Build and Wrapper](#6.1).

Sources: [`build.gradle:1-105`]()

---

## GitHub Actions CI/CD Pipelines

Continuous integration and delivery are implemented using GitHub Actions workflows [`.github/workflows/main.yml:1-119]()`. The pipeline is split into distinct jobs to separate native compilation from Java extension packaging.

```mermaid
graph TD
    subgraph "CI Pipeline (.github/workflows/main.yml)"
        A["build-natives (Matrix)"] -->|Uploads Artifacts| B["os/mac_x86_64"]
        A -->|Uploads Artifacts| C["os/linux_x86_64"]
        A -->|Uploads Artifacts| D["os/win_x86_64"]
        B --> E["build-extension"]
        C --> E
        D --> E
        E -->|Publish on Release| F["release"]
    end

    classDef default fill:none,stroke:#000,stroke-width:2px;
```
*Figure 2: GitHub Actions CI workflow executing parallel native compilation matrices and packaging tasks.*

Key pipeline stages include:
- **`build-natives`**: Runs on a matrix of operating systems (`macos-latest`, `windows-latest`, `ubuntu-latest`) to compile platform-specific native libraries and stage them into `os/*` directories [`.github/workflows/main.yml:15-53]().
- **`build-extension`**: Downloads precompiled native artifacts, sets up the Ghidra test environment, and builds the final extension package [`.github/workflows/main.yml:54-98]().
- **`release`**: Automatically publishes the built zip archives to GitHub Releases upon publishing a new tag [`.github/workflows/main.yml:99-119]().

For comprehensive workflow job configurations and artifact passing rules, see [GitHub Actions CI/CD](#6.2).

Sources: `[.github/workflows/main.yml:1-118]()`

---

# Page: Gradle Build and Wrapper

# Gradle Build and Wrapper

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE.txt](LICENSE.txt)
- [build.gradle](build.gradle)
- [gradle/wrapper/gradle-wrapper.jar](gradle/wrapper/gradle-wrapper.jar)
- [gradle/wrapper/gradle-wrapper.properties](gradle/wrapper/gradle-wrapper.properties)
- [gradlew](gradlew)
- [gradlew.bat](gradlew.bat)
- [src/efidecompress/c/efidecompress.c](src/efidecompress/c/efidecompress.c)
- [src/efidecompress/c/efidecompress.h](src/efidecompress/c/efidecompress.h)

</details>



## Purpose and Scope
This page details the build system configuration and bootstrap infrastructure for the `ghidra-firmware-utils` extension. It covers the Groovy-based `build.gradle` script, integration with Ghidra's extension framework (`GHIDRA_INSTALL_DIR`), the Gradle C plugin configuration for compiling the native `efidecompress` JNI library across multiple operating systems, lifecycle management tasks (`copyLibraries` and `cleanLibraries`), the Gradle Wrapper bootstrapping scripts (`gradlew`, `gradlew.bat`), and project hygiene conventions via `.gitignore`.

---

## 1. Ghidra Extension Integration and `build.gradle` Configuration
The build process is orchestrated by [build.gradle]() [build.gradle:1-104](). To build the extension, an absolute path to a valid Ghidra installation directory must be supplied either via the `GHIDRA_INSTALL_DIR` environment variable or as a Gradle project property (`-PGHIDRA_INSTALL_DIR`) [build.gradle:3-11]().

The build script enforces the presence of this variable [build.gradle:20-34](). If defined, it dynamically loads Ghidra's built-in extension build script from `<GHIDRA_INSTALL_DIR>/Ghidra/support/buildExtension.gradle` [build.gradle:30](). This integration incorporates standard Ghidra extension packaging tasks, manifest validation, and module archiving.

```mermaid
graph TD
    Env["System.env.GHIDRA_INSTALL_DIR"] --> Check["build.gradle Check"]
    Prop["project.GHIDRA_INSTALL_DIR"] --> Check
    Check -->|Found| Import["apply from: buildExtension.gradle"]
    Check -->|Missing| Err["GradleException: GHIDRA_INSTALL_DIR is not defined"]
    Import --> Ext["Ghidra Extension Build Pipeline"]

    classDef default fill:none,stroke:#000,stroke-width:2px;
```
*Figure 1: `GHIDRA_INSTALL_DIR` resolution and `buildExtension.gradle` integration flow.*

Sources: [build.gradle:1-35]()

---

## 2. Native Library Compilation via Gradle C Plugin
In addition to the Java codebase and Ghidra extension tasks, [build.gradle]() applies Gradle's native C compilation plugin (`apply plugin: "c"`) to build the JNI decompression library [build.gradle:37](). 

### Platform and Component Modeling
The model block configures a default 64-bit target platform (`default64`) with platform-specific adjustments for Windows 32-bit architecture running on a 64-bit JVM [build.gradle:38-46](). The `efidecompress` component is defined as a `NativeLibrarySpec` [build.gradle:49]().

```mermaid
graph LR
    Src["src/efidecompress/c/efidecompress.c"] --> Comp["efidecompress NativeLibrarySpec"]
    Comp --> Bin["binaries.all"]
    Bin --> Flags["cCompiler.args -DCONFIG_JNI"]
    Bin --> OS["Platform Specific Include & Linker Args"]
    OS --> Mac["macOS: darwin includes, -mmacosx-version-min=10.9"]
    OS --> Lin["Linux: linux includes, -D_FILE_OFFSET_BITS=64"]
    OS --> Win["Windows: win32 includes"]

    classDef default fill:none,stroke:#000,stroke-width:2px;
```
*Figure 2: Native compilation pipeline for `efidecompress` across target platforms.*

### Compiler and Linker Flags
The source files are restricted to `efidecompress.c` located in `src/efidecompress/c/` [build.gradle:53-56](). For all binaries, `-DCONFIG_JNI` is passed to the C compiler to expose the Java Native Interface wrappers [build.gradle:61](). Platform-specific header include directories and linker parameters are injected depending on the target operating system:
* **macOS**: Adds Java framework headers (`include/darwin`), sets minimum deployment target to `10.9` for both compiler and linker [build.gradle:62-66]().
* **Linux**: Adds Linux JNI headers (`include/linux`) and defines `_FILE_OFFSET_BITS=64` [build.gradle:67-70]().
* **Windows**: Adds Windows JNI headers (`include\win32`) [build.gradle:71-74]().

Sources: [build.gradle:37-78](), [src/efidecompress/c/efidecompress.c:24-36]()

---

## 3. Staging and Cleanup Lifecycle Tasks
To integrate the compiled native binaries into the directory structure expected by Ghidra extensions, [build.gradle]() implements staging and cleanup tasks [build.gradle:80-104]().

### Staging with `copyLibraries`
The `copyLibraries` task runs with type `Copy` and depends on `efidecompressSharedLibrary` [build.gradle:80](). Using Apache Ant OS condition helpers (`org.apache.tools.ant.taskdefs.condition.Os`), it locates the compiled shared library artifact under `$buildDir/libs/efidecompress/shared/` and copies it into the appropriate target directory under `os/`:
* **macOS**: Copies `libefidecompress.dylib` to `os/mac_x86_64` [build.gradle:81-82]().
* **Linux**: Copies `libefidecompress.so` to `os/linux_x86_64` [build.gradle:83-84]().
* **Windows**: Copies `efidecompress.dll` to `os/win_x86_64` [build.gradle:85-87]().

The core extension build task (`buildExtension`) is explicitly configured to depend on `copyLibraries` (`buildExtension.dependsOn "copyLibraries"`) [build.gradle:90]().

### Cleanup with `cleanLibraries`
The `cleanLibraries` task (type `Delete`) purges generated build artifacts from the repository tracking boundaries [build.gradle:92-102](). It removes all `.jar` files from the `lib/` directory and all platform-specific shared libraries (`*.dylib`, `*.so`, `*.dll`) from `os/mac_x86_64`, `os/linux_x86_64`, and `os/win_x86_64` respectively [build.gradle:93-101](). The standard `clean` lifecycle task is bound to `cleanLibraries` (`clean.dependsOn "cleanLibraries"`) [build.gradle:104]().

Sources: [build.gradle:80-104]()

---

## 4. Gradle Wrapper and Bootstrap Infrastructure
To ensure build reproducibility across different environments without requiring a pre-installed Gradle distribution, the repository includes the Gradle Wrapper.

### Gradle Wrapper Properties
The wrapper is pinned to Gradle version `9.3.1` via `gradle/wrapper/gradle-wrapper.properties` [gradle/wrapper/gradle-wrapper.properties:3](). It points to the official distribution distribution URL (`https\://services.gradle.org/distributions/gradle-9.3.1-bin.zip`), configures base installation directories (`GRADLE_USER_HOME`), enforces network timeouts, and enables distribution URL validation [gradle/wrapper/gradle-wrapper.properties:1-7]().

### Bootstrap Scripts
* **`gradlew` (POSIX Shell Script)**: Implements POSIX-compliant shell startup logic [gradlew:1-65](). It resolves symbolic links to determine `APP_HOME` [gradlew:67-90](), checks for a valid `JAVA_HOME` or falls back to the system `java` executable [gradlew:120-142](), manages maximum file descriptors (`ulimit`) [gradlew:144-161](), and executes `gradle-wrapper.jar` with proper argument handling.
* **`gradlew.bat` (Windows Batch Script)**: Provides equivalent bootstrapping for Windows NT command interpreters [gradlew.bat:1-93](), resolving paths [gradlew.bat:29-37](), configuring default JVM memory options (`-Xmx64m -Xms64m`) [gradlew.bat:39](), locating `java.exe` via `JAVA_HOME` or system path [gradlew.bat:41-68](), and invoking the wrapper JAR [gradlew.bat:76]().

Sources: [gradle/wrapper/gradle-wrapper.properties:1-7](), [gradlew:1-192](), [gradlew.bat:1-91]()

---

## 5. Repository Hygiene Conventions
The repository relies on standard ignore files to keep the working tree clean of build outputs and IDE metadata.

The [.gitignore]() file suppresses untracked files across development workflows [.gitignore:1-15]():
* **Build and Dependency Directories**: `.gradle/`, `build/`, `bin/`, `dist/` [.gitignore:1, 4-6]().
* **IDE Configurations**: `.idea/`, `.settings/`, `.antProperties.xml`, `.project`, `.pydevproject`, `.classpath` [.gitignore:2-3, 7-10]().
* **Properties and Compiled Binaries**: `gradle.properties`, `*.dll`, `*.dylib`, `*.jar`, `*.so` [.gitignore:11-15]().

Sources: [.gitignore:1-15]()

---

# Page: GitHub Actions CI/CD

# GitHub Actions CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/main.yml](.github/workflows/main.yml)
- [os/linux_x86_64/README.txt](os/linux_x86_64/README.txt)
- [os/mac_x86_64/README.txt](os/mac_x86_64/README.txt)
- [os/win_x86_64/README.txt](os/win_x86_64/README.txt)

</details>



## Purpose and Scope
This page details the continuous integration and deployment (CI/CD) pipeline defined for the `ghidra-firmware-utils` repository [.github/workflows/main.yml:1-118](). The GitHub Actions workflow automates the multi-platform compilation of native JNI decompression libraries (`libefidecompress`), staging of platform-specific binaries into `os/*` directories, packaging of the Ghidra extension module, and automated release publishing.

Sources: [.github/workflows/main.yml:1-118]()

---

## Workflow Triggers and Permissions
The CI/CD pipeline is governed by the workflow configuration in [.github/workflows/main.yml:1-13](). It triggers on code pushes across all branches, pull requests, manual workflow dispatches, and release publications [.github/workflows/main.yml:3-9]().

```yaml
name: Java CI
on:
  push:
    branches: ['**']
  pull_request:
  workflow_dispatch:
  release:
    types: [published]

permissions:
  contents: write
```

The `contents: write` permission is allocated to enable the release publishing job to attach release artifacts directly to GitHub releases.

Sources: [.github/workflows/main.yml:1-13]()

---

## Native Compilation Matrix (`build-natives`)
The first job in the pipeline, `build-natives`, compiles the native JNI library across three host operating system architectures in parallel [.github/workflows/main.yml:15-53]().

### Matrix Configuration and Steps
* **Matrix OS Targets**: `macos-latest`, `windows-latest`, `ubuntu-latest` [.github/workflows/main.yml:16-21]()
* **Environment Setup**: Provisions Eclipse Temurin JDK 21 [.github/workflows/main.yml:29-33]() and installs Ghidra using the `antoniovazquezblanco/setup-ghidra` action [.github/workflows/main.yml:35-39]().
* **Build Execution**: Invokes the Gradle wrapper to compile the native shared library and copy it into the appropriate target platform folder [.github/workflows/main.yml:43-44]():
  ```bash
  ./gradlew efidecompressSharedLibrary copyLibraries -PGHIDRA_INSTALL_DIR=${{ env.GHIDRA_INSTALL_DIR }}
  ```
* **Artifact Upload**: Staged binaries residing under `os/*/*` (excluding the placeholder `README.txt` files) are bundled as platform-specific artifacts [.github/workflows/main.yml:46-53]().

```mermaid
graph TD
    sub5[""os/linux_x86_64/README.txt""]
    sub6[""os/mac_x86_64/README.txt""]
    sub7[""os/win_x86_64/README.txt""]

    sub1[""ubuntu-latest""] --> |"efidecompressSharedLibrary"| act1[""Build Native (Linux)""]
    sub2[""macos-latest""] --> |"efidecompressSharedLibrary"| act2[""Build Native (macOS)""]
    sub3[""windows-latest""] --> |"efidecompressSharedLibrary"| act3[""Build Native (Windows)""]

    act1 --> up1[""upload-artifact libefidecompress_ubuntu-latest""]
    act2 --> up2[""upload-artifact libefidecompress_macos-latest""]
    act3 --> up3[""upload-artifact libefidecompress_windows-latest""]
```
Sources: [.github/workflows/main.yml:15-53](), [os/linux_x86_64/README.txt:1-3](), [os/mac_x86_64/README.txt:1-3](), [os/win_x86_64/README.txt:1-3]()

---

## Extension Packaging and Build (`build-extension`)
The `build-extension` job depends on the successful completion of all `build-natives` jobs [.github/workflows/main.yml:60](). It runs on `ubuntu-latest` and targets Ghidra version `12.0` [.github/workflows/main.yml:56-61]().

### Integration and Flow
1. **Repository Checkout**: Clones the repository with a full commit history (`fetch-depth: 0`) required for version inspection [.github/workflows/main.yml:64-67]().
2. **Environment Setup**: Installs Temurin JDK 21 and Ghidra version `12.0` [.github/workflows/main.yml:69-80]().
3. **Artifact Merging**: Downloads all precompiled native binaries from the `build-natives` matrix jobs and merges them back into the local `os/` directory structure [.github/workflows/main.yml:84-89]().
4. **Plugin Build**: Executes Gradle without specific targets to build the full extension bundle [.github/workflows/main.yml:90-92]():
  ```bash
  ./gradlew -PGHIDRA_INSTALL_DIR=${{ env.GHIDRA_INSTALL_DIR }}
  ```
5. **Artifact Publishing**: Uploads the resulting distribution zip (`dist/*.zip`) as `firmware_utils_ghidra_12.0` [.github/workflows/main.yml:93-98]().

```mermaid
graph TD
    art1[""libefidecompress_macos-latest""] --> down[""download-artifact merge-multiple""]
    art2[""libefidecompress_windows-latest""] --> down
    art3[""libefidecompress_ubuntu-latest""] --> down
    
    down -->|""Populate os/ directory""| grad[""run ./gradlew"""]
    grad -->|""Produce distribution""| dist[""dist/*.zip""]
    dist --> upExt[""upload-artifact firmware_utils_ghidra_12.0""]
```
Sources: [.github/workflows/main.yml:54-98]()

---

## Release Publishing (`release`)
The final job in the workflow pipeline handles automatic deployment when a formal release is published [.github/workflows/main.yml:99-118]().

* **Execution Condition**: Runs only when `github.event_name == 'release'` and depends on `build-extension` [.github/workflows/main.yml:101-102]().
* **Binaries Download**: Collects all extension archives matching `firmware_utils_ghidra_*` into the local `dist/` directory using `actions/download-artifact` [.github/workflows/main.yml:105-110]().
* **Release Action**: Uses `svenstaro/upload-release-action` to attach the zipped extension binaries to the GitHub release matching the tag reference [.github/workflows/main.yml:112-118]().

```mermaid
graph TD
    rel[""github.event_name == release""] --> getBin[""actions/download-artifact firmware_utils_ghidra_*""]
    getBin --> stageDist[""dist/*.zip""]
    stageDist --> uplRel[""svenstaro/upload-release-action""]
```
Sources: [.github/workflows/main.yml:99-118]()

---

# Page: Glossary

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