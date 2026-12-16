# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [XVDTool.sln](XVDTool.sln)
- [xvd_info.md](xvd_info.md)

</details>



## Purpose and Scope

`xvdtool` is a C# command-line utility and library designed for inspecting, manipulating, decrypting, and extracting Xbox One `XVD` (Xbox Virtual Disk) and `XVC` container packages, as well as `XBFS` (Xbox Boot File System) NAND images [README.md:8-15](). It provides developers and researchers with tooling to analyze package header structures, verify cryptographic signatures and data integrity hash trees, perform AES-XTS decryption, convert decrypted packages to standard VHD files, and extract embedded filesystems [README.md:8-15]().

Sources: [README.md:8-15](), [xvd_info.md:1-16]()

---

## Repository Layout & Architecture

The solution is structured around a central core library (`LibXboxOne`) that implements the binary serialization, cryptographic engines, hash tree verification, and filesystem wrappers, accompanied by three specialized command-line interface (CLI) applications and a test suite [XVDTool.sln:6-15]().

```mermaid
graph TD
    subgraph "CLI Front-Ends"
        XVD["XVDTool CLI\n(XVDTool/Program.cs)"]
        XBFS["XBFSTool CLI\n(XBFSTool/Program.cs)"]
        Ext["DurangoKeyExtractor\n(DurangoKeyExtractor/Program.cs)"]
    end

    subgraph "Core Library Space"
        Lib["LibXboxOne\n(LibXboxOne/)"]
        Tests["LibXboxOne.Tests\n(LibXboxOne.Tests/)"]
    end

    XVD --> Lib
    XBFS --> Lib
    Ext --> Lib
    Tests --> Lib
```
*Figure 1: High-level architectural mapping between front-end CLIs and the core `LibXboxOne` codebase.*

Sources: [XVDTool.sln:6-15]()

The core components of the repository layout include:
- **`LibXboxOne`**: The core library containing all binary layout definitions, encryption/decryption routines (`AES-XTS`), hash tree validation (`HashUtils`), key stores (`DurangoKeys`), and filesystem mounting wrappers (`XvdFilesystem`) [XVDTool.sln:10]().
- **`XVDTool`**: The primary CLI front-end for XVD/XVC file inspection, metadata writing, mounting, hashing, signing, and file extraction [README.md:20-69](), [XVDTool.sln:6]().
- **`XBFSTool`**: A dedicated utility for parsing, extracting, and rehashing Xbox Boot File System (`XBFS`) images from console NAND dumps [README.md:15](), [XVDTool.sln:8]().
- **`DurangoKeyExtractor`**: A utility tool designed to scan binaries (such as `GamingServices`) to automatically locate and extract known cryptographic keys [README.md:13](), [XVDTool.sln:14]().
- **`LibXboxOne.Tests`**: An xUnit test suite validating core parsing, cryptographic, and hashing operations [XVDTool.sln:12]().

Sources: [README.md:13-15](), [XVDTool.sln:6-15]()

---

## Child Pages & Detailed Documentation

For deeper technical specifications, refer to the following child pages:

- **[Getting Started & Configuration](#1.1)** — Covers building the solution with .NET 8, running the tools, global versus local configuration directories, and key autoloading layouts [README.md:116-133]().
- **[Project Structure & Dependencies](#1.2)** — Details project configurations, NuGet dependencies (`DiscUtils`, `BouncyCastle`, `NDesk.Options`), and third-party helper utilities.

Sources: [README.md:116-133](), [XVDTool.sln:6-15]()

---

# Page: Getting Started & Configuration

# Getting Started & Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LibXboxOne.Tests/DurangoKeysTests.cs](LibXboxOne.Tests/DurangoKeysTests.cs)
- [LibXboxOne/AppDirs.cs](LibXboxOne/AppDirs.cs)
- [LibXboxOne/Crypto/BCryptRsaImport.cs](LibXboxOne/Crypto/BCryptRsaImport.cs)
- [LibXboxOne/Keys/KeyType.cs](LibXboxOne/Keys/KeyType.cs)
- [LibXboxOne/LibXboxOne.csproj](LibXboxOne/LibXboxOne.csproj)
- [README.md](README.md)
- [xvd_info.md](xvd_info.md)

</details>



## Purpose & Scope
This page details the prerequisites, compilation process using .NET 8, command-line usage, and directory configuration schemes required to run `xvdtool`. It outlines how the runtime resolves global and local file locations via `AppDirs` and explains the folder structures used to autoload cryptographic keys (`KeyType`) such as CIKs, ODKs, and signing keys.

---

## Building with .NET 8
`xvdtool` and its core library `LibXboxOne` are targeted at **.NET 8** (`net8.0`). The solution relies on several third-party NuGet packages for cryptography, filesystem parsing, and virtual disk management.

The core project definition specifies the target framework and dependency bindings:
- Target Framework: `net8.0` [LibXboxOne/LibXboxOne.csproj:4-4]()
- Cryptography: `Portable.BouncyCastle` [LibXboxOne/LibXboxOne.csproj:16-16]()
- Filesystem & VHD Management: `DiscUtils.Ntfs`, `DiscUtils.Vhd` [LibXboxOne/LibXboxOne.csproj:17-18]()
- Packaging & Utilities: `System.IO.Packaging` [LibXboxOne/LibXboxOne.csproj:13-13]()

To build the project from source, invoke the .NET CLI:
```bash
dotnet build -c Release
```

Sources: `[LibXboxOne/LibXboxOne.csproj:1-25]()`

---

## Running xvdtool & Command-Line Front-End
The primary command-line utility executes with parameters pointing to target XVD/XVC containers, key files, or operational flags [README.md:18-69](). 

Key selection can be performed either by supplying explicit paths or by referencing loaded keys by name, ID, or GUID:
- Explicit file overrides: `-signfile`, `-odkfile`, `-cikfile` [README.md:34-36]()
- Named / indexed selection: `-signkey <name>`, `-odkid <id>`, `-cikguid <GUID>` [README.md:38-40]()
- Informational flags: `-h`, `-i`, `-listkeys` [README.md:23-32]()

Sources: `[README.md:18-69]()`

---

## Configuration & Key Directories (Global vs. Local)
`xvdtool` searches for configuration and key materials across two primary scopes: a **Global Configuration Directory** managed by `AppDirs` [LibXboxOne/AppDirs.cs:44-53]() and a **Local Configuration Directory** anchored to the executable's base path [README.md:124-124]().

### Platform Path Resolution (`AppDirs`)
The static class `AppDirs` handles cross-platform configuration base paths [LibXboxOne/AppDirs.cs:7-53]():
- **Windows**: Resolves to `Environment.SpecialFolder.LocalApplicationData` (`C:\Users\<username>\AppData\Local\<appName>`) [LibXboxOne/AppDirs.cs:18-18](), [README.md:120-120]()
- **macOS**: Resolves to `Environment.SpecialFolder.ApplicationData` (`/Users/<username>/.config/<appName>`) [LibXboxOne/AppDirs.cs:26-26](), [README.md:122-122]()
- **Linux**: Resolves to `Environment.SpecialFolder.UserProfile` combined with `.config` (`/home/<username>/.config/<appName>`) [LibXboxOne/AppDirs.cs:37-38](), [README.md:121-121]()

Diagram: Configuration Directory Resolution Architecture
```mermaid
graph TD
    Start["GetApplicationConfigDirectory(string appName)"] --> CheckOS{OS Platform?}
    CheckOS -->|Windows| Win["Environment.SpecialFolder.LocalApplicationData"]
    CheckOS -->|macOS| Mac["Environment.SpecialFolder.ApplicationData"]
    CheckOS -->|Linux| Lin["Path.Combine(UserProfile, .config)"]
    Win --> Combine["Path.Combine(baseDir, appName)"]
    Mac --> Combine
    Lin --> Combine
    Combine --> Output["Return Global Config Path"]

    style Start fill:none,stroke:#000,stroke-width:2px
    style Output fill:none,stroke:#000,stroke-width:2px
```
Sources: `[LibXboxOne/AppDirs.cs:7-53](), [README.md:116-124]()`

---

## Key Autoloading Layout
Both global configuration directories and local execution paths are scanned for cryptographic assets categorized by `KeyType` [LibXboxOne/Keys/KeyType.cs:3-8](). 

The expected directory layout within the configuration folders is structured as follows:

- XVD Signing Keys: `<config dir>/XvdSigningKey/` [README.md:128-128]()
- Content Instance Keys (CIK): `<config dir>/Cik/` [README.md:129-129]()
- Offline Distribution Keys (ODK): `<config dir>/Odk/` [README.md:130-130]()

Diagram: Key Autoloading Directory Architecture
```mermaid
graph TD
    ConfigRoot["Config Root Directory (Global or Local)"] --> SignDir["XvdSigningKey/"]
    ConfigRoot --> CikDir["Cik/"]
    ConfigRoot --> OdkDir["Odk/"]
    
    SignDir --> KeyTypeSign["KeyType.XvdSigningKey"]
    CikDir --> KeyTypeCik["KeyType.Cik (Guid + AES256)"]
    OdkDir --> KeyTypeOdk["KeyType.Odk (AES256)"]

    style ConfigRoot fill:none,stroke:#000,stroke-width:2px
    style KeyTypeSign fill:none,stroke:#000,stroke-width:2px
    style KeyTypeCik fill:none,stroke:#000,stroke-width:2px
    style KeyTypeOdk fill:none,stroke:#000,stroke-width:2px
```
Sources: `[LibXboxOne/Keys/KeyType.cs:1-8](), [README.md:116-133]()`

---

# Page: Project Structure & Dependencies

# Project Structure & Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DurangoKeyExtractor/DurangoKeyExtractor.csproj](DurangoKeyExtractor/DurangoKeyExtractor.csproj)
- [LibXboxOne/LibXboxOne.csproj](LibXboxOne/LibXboxOne.csproj)
- [LibXboxOne/ThirdParty/ProgressBar.cs](LibXboxOne/ThirdParty/ProgressBar.cs)
- [LibXboxOne/ThirdParty/TableParserExtensions.cs](LibXboxOne/ThirdParty/TableParserExtensions.cs)
- [XBFSTool/XBFSTool.csproj](XBFSTool/XBFSTool.csproj)
- [XVDTool/XVDTool.csproj](XVDTool/XVDTool.csproj)

</details>



## Purpose and Scope
This page details the repository layout, solution organization, project definitions, external NuGet dependencies, and embedded third-party helpers that form the `xvdtool` codebase. It outlines how the core library (`LibXboxOne`) interacts with the command-line interfaces and external packages targeting .NET 8.

---

## Solution & Project Architecture

The `xvdtool` solution is structured around a central core library (`LibXboxOne`) containing all binary format parsers, cryptographic routines, filesystem drivers, and storage abstractions. Three standalone command-line executable projects consume this library to provide specific utility functions.

### Project Composition

* **`LibXboxOne`**: The core library handling XVD, XVC, XBFS, cryptographic key management, AES-XTS transforms, hash trees, and DiscUtils integrations. Defined in `[LibXboxOne/LibXboxOne.csproj]()`.
* **`XVDTool`**: The primary CLI front-end for inspecting, extracting, decrypting, and modifying XVD/XVC container images. Defined in `[XVDTool/XVDTool.csproj]()`.
* **`XBFSTool`**: A specialized utility for parsing, extracting, and re-signing Xbox Boot File System (XBFS) images. Defined in `[XBFSTool/XBFSTool.csproj]().`
* **`DurangoKeyExtractor`**: A security tool designed to scan binaries and memory dumps for known Xbox One cryptographic keys. Defined in `[DurangoKeyExtractor/DurangoKeyExtractor.csproj]()`.

### Solution Layout Diagram

```mermaid
graph TD
    Solution["xvdtool.sln"] --> LibXboxOne["LibXboxOne (LibXboxOne.csproj)"]
    Solution --> XVDTool["XVDTool CLI (XVDTool.csproj)"]
    Solution --> XBFSTool["XBFSTool CLI (XBFSTool.csproj)"]
    Solution --> DurangoKeyExtractor["DurangoKeyExtractor (DurangoKeyExtractor.csproj)"]
    XVDTool --> LibXboxOne
    XBFSTool --> LibXboxOne
    DurangoKeyExtractor --> LibXboxOne
```
*Sources: [LibXboxOne/LibXboxOne.csproj:1-25](), [XVDTool/XVDTool.csproj:1-13](), [XBFSTool/XBFSTool.csproj:1-13](), [DurangoKeyExtractor/DurangoKeyExtractor.csproj:1-13]()*

---

## NuGet Dependencies & External Packages

All projects target the `.NET 8.0` runtime (`net8.0`). The core library and executables rely on a carefully selected set of NuGet packages to handle low-level cryptography, filesystem emulation, virtual disk formatting, and command-line option parsing.

| Package Name | Version | Target Project | Purpose |
| :--- | :--- | :--- | :--- |
| `Portable.BouncyCastle` | `1.9.0` | `LibXboxOne` | Cryptographic primitives, RSA signing, and AES block ciphers. |
| `DiscUtils.Ntfs` | `0.16.13` | `LibXboxOne` | Parsing and mounting NTFS filesystems within XVD images. |
| `DiscUtils.Vhd` | `0.16.13` | `LibXboxOne` | Exporting XVD disk layouts into standard Virtual Hard Disk (VHD) files. |
| `System.IO.Packaging` | `7.0.0` | `LibXboxOne` | Handling container packaging formats and zip-based structures. |
| `NDesk.Options.Core` | `1.2.5` | `XVDTool`, `XBFSTool`, `DurangoKeyExtractor` | POSIX/GNU-style command-line option parsing for CLI tools. |

### External Dependency Mapping Diagram

```mermaid
graph TD
    LibXboxOne["LibXboxOne.csproj"] --> DiscUtilsNtfs["DiscUtils.Ntfs v0.16.13"]
    LibXboxOne --> DiscUtilsVhd["DiscUtils.Vhd v0.16.13"]
    LibXboxOne --> BouncyCastle["Portable.BouncyCastle v1.9.0"]
    LibXboxOne --> Packaging["System.IO.Packaging v7.0.0"]
    
    XVDTool["XVDTool.csproj"] --> NDesk1["NDesk.Options.Core v1.2.5"]
    XBFSTool["XBFSTool.csproj"] --> NDesk2["NDesk.Options.Core v1.2.5"]
    DurangoKeyExtractor["DurangoKeyExtractor.csproj"] --> NDesk3["NDesk.Options.Core v1.2.5"]
    
    XVDTool --> LibXboxOne
    XBFSTool --> LibXboxOne
    DurangoKeyExtractor --> LibXboxOne
```
*Sources: [LibXboxOne/LibXboxOne.csproj:12-19](), [XVDTool/XVDTool.csproj:7-9](), [XBFSTool/XBFSTool.csproj:7-9](), [DurangoKeyExtractor/DurangoKeyExtractor.csproj:7-9]()*

---

## Internal Visibility & Testing Support

To facilitate comprehensive unit testing without exposing internal implementation details publicly, `LibXboxOne` makes use of the `InternalsVisibleTo` assembly attribute. This grants the test project access to internal classes, methods, and properties:

```xml
<ItemGroup>
  <AssemblyAttribute Include="System.Runtime.CompilerServices.InternalsVisibleTo">
    <_Parameter1>$(MSBuildProjectName).Tests</_Parameter1>
  </AssemblyAttribute>
</ItemGroup>
```
*Sources: [LibXboxOne/LibXboxOne.csproj:20-24]*

---

## Third-Party Helpers

In addition to external NuGet packages, `LibXboxOne` embeds lightweight utility classes derived from third-party sources to handle console feedback and data presentation.

### ProgressBar (`ProgressBar.cs`)
An ASCII-based progress bar implementation (`LibXboxOne.ProgressBar`) that implements `IDisposable` and `IProgress<long>`. It updates dynamically during long-running extraction, decryption, or verification pipelines.
* Automatically checks `Console.IsOutputRedirected` to suppress progress rendering when output is piped to a file `[LibXboxOne/ThirdParty/ProgressBar.cs:35-37]()`.
* Utilizes a thread-safe `Timer` callback to redraw progress blocks and animation indicators `[LibXboxOne/ThirdParty/ProgressBar.cs:44-62]()`.

*Sources: [LibXboxOne/ThirdParty/ProgressBar.cs:1-100]*

### TableParserExtensions (`TableParserExtensions.cs`)
Extension methods (`LibXboxOne.ThirdParty.TableParserExtensions`) adapted from `TableParser` to format collections and tabular data into clean, padded ASCII tables `[LibXboxOne/ThirdParty/TableParserExtensions.cs:11-12]()`.
* Provides `ToStringTable<T>()` overloads using LINQ expression trees to extract property names as column headers `[LibXboxOne/ThirdParty/TableParserExtensions.cs:97-102]()`.
* Computes maximum column widths dynamically to format grid alignments [LibXboxOne/ThirdParty/TableParserExtensions.cs:77-95]().

*Sources: [LibXboxOne/ThirdParty/TableParserExtensions.cs:1-117]*

---

# Page: XVD/XVC Format

# XVD/XVC Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LibXboxOne/XVD/XVDStructs.cs](LibXboxOne/XVD/XVDStructs.cs)
- [LibXboxOne/XVD/XvcRegionId.cs](LibXboxOne/XVD/XvcRegionId.cs)
- [README.md](README.md)
- [xvd_info.md](xvd_info.md)

</details>



## Purpose and Scope
This section covers the structural organization and on-disk layout of Xbox One XVD (Xbox Virtual Disk) and XVC (Xbox Virtual Container) packages. XVD files encapsulate system images, whereas XVC files package game titles and assets with enhanced segmentation and distribution features. This parent page outlines the major structural components, cryptographic context, and container layouts. For deep technical specifications, refer to the child pages.

Sources: [README.md:8-10](), [xvd_info.md:1-3]()

---

## High-Level Container Architecture

The container architecture bridges high-level disk structures to their corresponding programmatic representations within `LibXboxOne`. The primary entry point for parsing and manipulating these packages is `XvdFile`, which interprets the `XvdHeader` and manages region lookups via `XvcRegionId`.

Title: Figure 1: XVD/XVC Container Processing Architecture
```mermaid
graph TD
    Container["XvdFile"] --> Header["XvdHeader"]
    Container --> Regions["XvcRegionId"]
    Header --> Flags["XvdVolumeFlags"]
    Header --> Ext["XvdExtEntry"]
    Regions --> Meta["MetadataXvc / MetadataFilesystem"]
    Regions --> Emb["EmbeddedXvd"]
    Regions --> Mut["MutableData"]
```
Sources: [LibXboxOne/XVD/XVDStructs.cs:10-112](), [LibXboxOne/XVD/XvcRegionId.cs:3-11]()

---

## 2.1. Header & Metadata Structures

The initial 0x200 to 0xE00 region of an XVD/XVC package is occupied by the `XvdHeader` structure [LibXboxOne/XVD/XVDStructs.cs:10-112](). This structure contains metadata such as the package signature, magic bytes (`msft-xvd`), drive dimensions (`DriveSize`), unique identifiers (`VDUID`, `UDUID`, `PDUID`), content types, and block dimensions. Additionally, it defines extension entries (`XvdExtEntry`) and key material references.

For full structural layouts, field offsets, update segments, region specifiers, license blocks, and validation routines, see [Header & Metadata Structures](#2.1).

Sources: [LibXboxOne/XVD/XVDStructs.cs:10-145](), [xvd_info.md:4-5]()

---

## 2.2. Enums, Flags & Constants

Package behavior, encryption modes, and layout parsing are governed by various enumerations and flags defined across the library. These include `XvdType` and `XvdContentType` specifying container classes, `XvdVolumeFlags` controlling sector sizes and layout properties, `XvcRegionId` defining distinct partitions within an XVC [LibXboxOne/XVD/XvcRegionId.cs:3-11](), and `OdkIndex` mapping Offline Distribution Key slots.

For a comprehensive catalog of volume flags, region identifiers, cryptographic constants, and key slots, see [Enums, Flags & Constants](#2.2).

Sources: [LibXboxOne/XVD/XVDStructs.cs:18-35](), [LibXboxOne/XVD/XvcRegionId.cs:1-12]()

---

## 2.3. Disk Layout Specification

The on-disk sequence of an XVD/XVC file follows a strict hierarchical ordering. It begins with an RSA signature block and the master header, followed optionally by an embedded XVD, the multi-level SHA-256 hash tree, persistent local storage (user data), and finally the XVC descriptor and filesystem payload. 

Title: Figure 2: On-Disk Container Layout Mapping
```mermaid
graph LR
    Sig["RSAHeaderSignature0x0"] --> Hdr["XvdHeader0x200"]
    Hdr --> Exvd["EmbeddedXVDOptional"]
    Exvd --> Hash["HashTreeArea"]
    Hash --> User["UserDataPLS"]
    User --> Data["XvcDescriptorAndFilesystem"]
```

The Platform Security Processor (PSP) layer interacts with the package header to resolve instance keys (`CIK`) via the `psp.sys` driver interface [xvd_info.md:33-41]().

For the detailed narrative of byte offsets, hash tree validation layers, and PSP security roles, see [Disk Layout Specification](#2.3).

Sources: [xvd_info.md:4-16](), [xvd_info.md:33-41]()

---

# Page: Header & Metadata Structures

# Header & Metadata Structures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LibXboxOne/MiscStructs.cs](LibXboxOne/MiscStructs.cs)
- [LibXboxOne/XVD/XVDLicenseBlock.cs](LibXboxOne/XVD/XVDLicenseBlock.cs)
- [LibXboxOne/XVD/XVDStructs.cs](LibXboxOne/XVD/XVDStructs.cs)
- [LibXboxOne/XVD/XvcRegionId.cs](LibXboxOne/XVD/XvcRegionId.cs)

</details>



## Purpose and Scope
This page details the binary layout, structures, and parsing logic for the primary metadata containers used in Xbox One (Durango) virtual disk (`.xvd`) and container (`.xvc`) files. It covers the root `XvdHeader`, `XvcInfo` region structures, region specifiers (`XvcRegionId`), update segments, license blocks (`XvcLicenseBlock`), extension entries (`XvdExtEntry`), and supplementary header formats like `XviHeader` and `EkbFile`.

---

## 1. Root Header: `XvdHeader`
The `XvdHeader` structure sits at the very beginning of an XVD container (offset `0x0` through `0xE00`) [LibXboxOne/XVD/XVDStructs.cs:10-112](). It uses sequential layout with byte packing (`Pack = 1`) to ensure correct binary alignment when marshalling raw file streams into managed structures [LibXboxOne/XVD/XVDStructs.cs:9]().

### Key Fields and Offsets
- **`Signature`** (`0x0`, `0x200` bytes): RSA signature covering the portion of the header from `0x200` to `0xE00` [LibXboxOne/XVD/XVDStructs.cs:12-13]().
- **`Magic`** (`0x0` inside signature offset, `8` chars): ASCII magic string identifying the file format (`msft-xvd`) [LibXboxOne/XVD/XVDStructs.cs:15-16]().
- **`VolumeFlags`** (`0x8`, 4 bytes): Flags governing sector size and volume behavior [LibXboxOne/XVD/XVDStructs.cs:18]().
- **`FormatVersion`** (`0xc`, 4 bytes): Format version identifier (typically `3` in modern XVDs) [LibXboxOne/XVD/XVDStructs.cs:19]().
- **`DriveSize`** (`0x18`, 8 bytes): Total virtual size of the XVD drive [LibXboxOne/XVD/XVDStructs.cs:21]().
- **`VDUID` / `UDUID`** (`0x20` and `0x30`, 16 bytes each): Virtual Drive ID (Content ID) and User ID [LibXboxOne/XVD/XVDStructs.cs:23-27]().
- **`Type` / `ContentType`** (`0x80` and `0x84`): Enums defining the XVD type and content classification [LibXboxOne/XVD/XVDStructs.cs:35-36]().
- **`BlockSize`** (`0x98`, 4 bytes): Fixed page block size, always `0x000AA000` (688,128 bytes), utilized during `xvdsign` encryption and decryption routines [LibXboxOne/XVD/XVDStructs.cs:41]().
- **`ExtEntries`** (`0x9C`, 4 entries): Array of `XvdExtEntry` structures [LibXboxOne/XVD/XVDStructs.cs:43-44]().
- **`KeyMaterial`** (`0x14C`, 0x20 bytes): Encrypted Content Index Key (CIK) utilized in non-XVC XVDs, decrypted via ODK material [LibXboxOne/XVD/XVDStructs.cs:60-62]().
- **`ODKKeyslotID`** (`0x29C`): Key slot index selecting the appropriate Object Development Key (ODK) [LibXboxOne/XVD/XVDStructs.cs:105]().
- **`ResilientDataOffset` / `ResilientDataLength`** (`0xDF4` / `0xDFC`): Pointers to resilient region data near the end of the `0xE00` header block [LibXboxOne/XVD/XVDStructs.cs:109-110]().

```mermaid
graph TD
    sub5["XvdHeader (0x0 - 0xE00)"]
    sub5 --> sig["Signature (0x0 - 0x200)"]
    sub5 --> mag["Magic 'msft-xvd' (0x0)"]
    sub5 --> flags["VolumeFlags (0x8) & FormatVersion (0xC)"]
    sub5 --> ids["VDUID (0x20) & UDUID (0x30)"]
    sub5 --> core["DriveSize (0x18) & BlockSize (0x98)"]
    sub5 --> keys["KeyMaterial / CIK (0x14C) & ODKKeyslotID (0x29C)"]
    sub5 --> resilient["ResilientDataOffset (0xDF4)"]
```
Sources: `LibXboxOne/XVD/XVDStructs.cs`

---

## 2. Region Specifiers: `XvcRegionId`
XVC containers and multi-region XVD packages partition their internal layout using typed region identifiers defined in `XvcRegionId` [LibXboxOne/XVD/XvcRegionId.cs:3-11]().

| Region Name | Hex Value | Purpose |
| :--- | :--- | :--- |
| `MetadataXvc` | `0x40000001` | XVC metadata and descriptors [LibXboxOne/XVD/XvcRegionId.cs:5]() |
| `MetadataFilesystem` | `0x40000002` | Filesystem allocation and mapping metadata [LibXboxOne/XVD/XvcRegionId.cs:6]() |
| `Unknown` | `0x40000003` | Unspecified or reserved region [LibXboxOne/XVD/XvcRegionId.cs:7]() |
| `EmbeddedXvd` | `0x40000004` | Embedded inner XVD package data [LibXboxOne/XVD/XvcRegionId.cs:8]() |
| `Header` | `0x40000005` | Primary or secondary header region [LibXboxOne/XVD/XvcRegionId.cs:9]() |
| `MutableData` | `0x40000006` | Mutable Data Update (MDU) region for persistent local storage [LibXboxOne/XVD/XvcRegionId.cs:10]() |

```mermaid
graph LR
    sub2["XvcRegionId Enum"] --> r1["MetadataXvc (0x40000001)"]
    sub2 --> r2["MetadataFilesystem (0x40000002)"]
    sub2 --> r3["EmbeddedXvd (0x40000004)"]
    sub2 --> r4["Header (0x40000005)"]
    sub2 --> r5["MutableData (0x40000006)"]
```
Sources: `LibXboxOne/XVD/XvcRegionId.cs`

---

## 3. License & Entitlement Blocks: `XvcLicenseBlock`
Package decryption and entitlement verification rely on nested tag-length-value blocks parsed by `XvcLicenseBlock` [LibXboxOne/XVD/XVDLicenseBlock.cs:36-116](). This class handles both Xbox One Entitlement Key Blob (`.ekb`) files and SP License Blocks embedded inside XVC containers [LibXboxOne/XVD/XVDLicenseBlock.cs:35]().

### Parsing Flow
1. **Magic Inspection**: Inspects the stream prefix to determine whether it uses 2-byte EKB block IDs or 4-byte SP License Block IDs [LibXboxOne/XVD/XVDLicenseBlock.cs:54-73]().
2. **TLV Extraction**: Reads `BlockId` and `BlockSize`, extracting `BlockData` into memory [LibXboxOne/XVD/XVDLicenseBlock.cs:75-82]().
3. **Chaining**: Remaining buffer data is wrapped into `NextBlockData` recursively, enabling traversal via `GetBlockWithId()` [LibXboxOne/XVD/XVDLicenseBlock.cs:84-115]().

```mermaid
graph TD
    sub3["XvcLicenseBlock Constructor"] --> check["Inspect Prefix / Magic"]
    check -->|EKB Format| parse2["Read 2-byte BlockId & 4-byte Size"]
    check -->|SP License| parse4["Read 4-byte BlockId & 4-byte Size"]
    parse2 --> extract["Extract BlockData Buffer"]
    parse4 --> extract
    extract --> hasMore{"More Bytes Remain?"}
    hasMore -->|Yes| recurse["Instantiate NextBlockData (Recursive Chain)"]
    hasMore -->|No| finished["Parsing Complete"]
```
Sources: `LibXboxOne/XVD/XVDLicenseBlock.cs`

---

## Summary of Supplementary Metadata Structures
- **`XviHeader`**: Positioned at `0x0` in `.xvi` index files, containing unknown metadata fields alongside `ContentId` (`0x240`) and `VDUID` (`0x250`) [LibXboxOne/MiscStructs.cs:6-23]().
- **`EkbFile`**: Struct mapping raw EKB binary layouts including magic `EKB1`, header length, key identification hex characters, and encrypted payload data (`0x180` bytes) [LibXboxOne/MiscStructs.cs:25-77]().

```mermaid
graph TD
    sub4["Misc Structs"] --> xvi["XviHeader: ContentId & VDUID pointers"]
    sub4 --> ekb["EkbFile: Magic 'EKB1' & EncryptedData block"]
```
Sources: `LibXboxOne/MiscStructs.cs`

---

# Page: Enums, Flags & Constants

# Enums, Flags & Constants

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LibXboxOne/Keys/OdkIndex.cs](LibXboxOne/Keys/OdkIndex.cs)
- [LibXboxOne/XVD/XVDEnums.cs](LibXboxOne/XVD/XVDEnums.cs)
- [LibXboxOne/XVD/XvcConstants.cs](LibXboxOne/XVD/XvcConstants.cs)

</details>



This section details the fundamental enumerations, bit flags, and constant definitions used across the `LibXboxOne` library to interpret Xbox One virtual disk (`.xvd`) containers, storage layouts, region metadata, and cryptographic key indices.

---

## 1. Storage & Content Enums (`XvdType` & `XvdContentType`)

Xbox One storage volumes are classified by their storage allocation model and their intended system context. 

* `XvdType`: Determines whether the virtual disk uses a fixed pre-allocated layout or a dynamic (sparse/thin-provisioned) block allocation strategy [LibXboxOne/XVD/XVDEnums.cs:5-9]().
* `XvdContentType`: Specifies the operational domain or package type of the volume, distinguishing between standard data payloads, title execution environments, system operating systems, updates, and specialized download content (DLC) [LibXboxOne/XVD/XVDEnums.cs:11-53]().

```mermaid
graph TD
  XVDContainer["XVD Container"] --> XvdTypeNode["XvdType"]
  XvdTypeNode --> Fixed["Fixed = 0"]
  XvdTypeNode --> Dynamic["Dynamic = 1"]
  XVDContainer --> ContentTypeNode["XvdContentType"]
  ContentTypeNode --> Data["Data = 0x00"]
  ContentTypeNode --> Title["Title = 0x01"]
  ContentTypeNode --> SystemOS["SystemOS = 0x02"]
  ContentTypeNode --> OtherContent["... (Others up to 0x27)"]
```
Sources: [LibXboxOne/XVD/XVDEnums.cs:1-53]()

---

## 2. Volume & Region Flags

Flags control runtime behavior, cryptographic enforcement, and integrity checking for both the entire volume and individual streaming/XVC regions.

### Volume Flags (`XvdVolumeFlags`)
Bitflags defining global constraints and configuration overrides for an `XvdFile` instance [LibXboxOne/XVD/XVDEnums.cs:67-78](). Key options include disabling encryption (`EncryptionDisabled`) for raw extraction, disabling hash validation (`DataIntegrityDisabled`), and handling legacy sector formats or resiliency tracking.

### Region Flags & Presence (`XvcRegionFlags` & `XvcRegionPresenceInfo`)
Used within XVC container descriptors to manage on-demand installation states, residency, and multi-disc allocations [LibXboxOne/XVD/XVDEnums.cs:55-65](), [LibXboxOne/XVD/XVDEnums.cs:67-102]().

```mermaid
graph TD
  XVCDescriptor["XVC Region Descriptor"] --> RegFlags["XvcRegionFlags"]
  RegFlags --> Resident["Resident = 1"]
  RegFlags --> InitialPlay["InitialPlay = 2"]
  RegFlags --> OnDemand["OnDemand = 0x20"]
  XVCDescriptor --> Presence["XvcRegionPresenceInfo"]
  Presence --> IsPresent["IsPresent = 1"]
  Presence --> DiscEncoding["DiscNum shift (Disc1..Disc15)"]
```
Sources: [LibXboxOne/XVD/XVDEnums.cs:55-102]()

---

## 3. Cryptographic Key Indices & Constants

Key management relies on explicit index specifiers to select between retail, development, and custom internal keys during decryption routines.

* `OdkIndex`: Identifies the Off-Disk Key (ODK) slot used to unwrap or derive container encryption keys [LibXboxOne/Keys/OdkIndex.cs:3-9]().
* `XvcConstants`: Defines magic fallback values such as `XVC_KEY_NONE` (`0xFFFF`) indicating unencrypted or missing key bindings [LibXboxOne/XVD/XvcConstants.cs:3-6]().

```mermaid
graph TD
  KeyResolver["Key Resolution Engine"] --> Odk["OdkIndex"]
  Odk --> Standard["StandardOdk = 0"]
  Odk --> Green["GreenOdk = 1"]
  Odk --> Red["RedOdk = 2"]
  Odk --> Invalid["Invalid = 0xFFFFFFFF"]
  KeyResolver --> Constants["XvcConstants"]
  Constants --> KeyNone["XVC_KEY_NONE = 0xFFFF"]
```
Sources: [LibXboxOne/Keys/OdkIndex.cs:1-10](), [LibXboxOne/XVD/XvcConstants.cs:1-7]()

---

# Page: Disk Layout Specification

# Disk Layout Specification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [xvd_info.md](xvd_info.md)

</details>



## Purpose and Scope

This page details the physical and logical on-disk layout of Xbox One XVD (Xbox Virtual Disk) and XVC (Xbox Virtual Container) packages as implemented and analyzed in `xvdtool`. Understanding the byte layout, region sequencing, and cryptographic boundaries is essential for traversing, validating, extracting, and modifying package contents without breaking the container integrity or signature validation chains.

Sources: `xvd_info.md:1-17]`, `README.md:8-15`

---

## On-Disk Layout Hierarchy

An XVD/XVC package is structured sequentially from offset zero to the end of the file. The layout encompasses a signed header, optional embedded partitions, multi-level cryptographic hash trees, persistent user storage, descriptor regions (for XVCs), and the primary NTFS filesystem data.

```mermaid
graph TD
    subgraph "On-Disk Regions"
        A["HeaderAndSignature (0h - 200h)"] --> B["EmbeddedXVD (Optional)"]
        B --> C["HashTreeArea (Optional)"]
        C --> D["UserDataArea (PersistentLocal)"]
        D --> E["XvcDescriptor (XVC only, first 3 blocks)"]
        E --> F["FilesystemData (NTFS / CIK Encrypted)"]
    end

    subgraph "Code Entities / Spec Mapping"
        A --- S1["XvdHeader Struct"]
        C --- S2["VerifyHashTree / HashUtils"]
        E --- S3["XvcInfo / Region Descriptors"]
        F --- S4["XvdFilesystem / DiscUtils NTFS"]
    end
```
*Figure 1: High-level XVD/XVC on-disk layout bridging natural language region descriptions to core structural components.*

Sources: `xvd_info.md:4-16]`, `README.md:8-10`

---

## Header and Signature Region (`0h` to `200h`)

The beginning of every XVD package contains a fixed-size header and signature block spanning from offset `0h` to `200h`. 

* **Header Contents**: Contains metadata including the content ID, content type, sandbox ID, product ID, flags, encrypted Content Instance Key (CIK) for non-XVC packages, and the 256-bit root hash of the top-level hash table.
* **Signature**: The header itself is hashed, and that hash is signed using Microsoft's private RSA key. The resulting signature occupies the initial bytes of the file, allowing the system or `xvdtool` to verify authenticity before processing further regions.

```mermaid
graph LR
    H1["RawFileBuffer"] --> H2["HeaderData (0h-200h)"]
    H2 --> H3["RSA Signature Verification"]
    H2 --> H4["Root Hash Extraction"]
    H4 --> H5["HashTree Verification"]
```
*Figure 2: Header verification data flow showing signature validation and root hash extraction.*

Sources: `xvd_info.md:4-5]`, `xvd_info.md:19-28`

---

## Embedded XVD and Hash Tree Regions

Immediately following the header region, the package layout accommodates auxiliary sections:

1. **Embedded XVD**: An optional embedded partition (typically housing GameOS partitions inside XVC containers). This is stored as a raw, unaltered copy of another XVD package.
2. **Hash Tree Area**: A multi-level array of cryptographic hashes computed using SHA-256. 
   * The lowest level contains hashes of the data blocks.
   * Intermediate levels contain hashes of the block hashes in the level directly beneath them.
   * The topmost level collapses into a single hash block whose 256-bit hash matches the root hash stored in the XVD header.
   * Hash values are typically truncated or formatted to `18h` bytes, subject to XVD header flags and region specifications.

Sources: `xvd_info.md:6-9]`, `xvd_info.md:19-27`

---

## User Data and XVC Descriptors

Further down the file layout reside user-specific storage and container-specific descriptors:

* **User Data (Persistent Local Storage)**: An optional reserved area following the hash tree, utilized by games or system packages to store local-only mutable data.
* **XVC Descriptor**: For XVC containers, the first three blocks of the data area are reserved for an unencrypted descriptor (`XvcInfo`). This descriptor specifies:
  * Content IDs and encryption key identifiers.
  * Chunk definitions for incremental or chunk-based updates.
  * Offsets, lengths, and key IDs for distinct XVC regions.
  * Region-specific AES-128-XTS encryption tweaks incorporating the XVC Region ID.

Sources: `xvd_info.md:10-13]`

---

## Filesystem and PSP Role

The final major component of the disk layout is the payload data stream, protected by cryptographic keys and structured for filesystem mounting:

* **Filesystem Data**: Encrypted with the CIK (either derived via the Offline Distribution Key from the header's encrypted CIK, or resolved via XVC key GUIDs). The underlying filesystem is standard NTFS, which `xvdtool` can parse, extract, or convert to VHD.
* **Platform Security Processor (PSP) Integration**: 
  * The PSP is an isolated ARM core on the Xbox CPU running custom firmware.
  * During hardware-accelerated decryption on the console, HostOS (`psp.sys`) passes the XVD header to the PSP.
  * The PSP decrypts the CIK field securely within its protected keyslots and returns it to the host for data decryption.

Sources: `xvd_info.md:12-16]`, `xvd_info.md:33-41`

---

# Page: XvdFile Core Engine

# XvdFile Core Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LibXboxOne/XVD/XVDFile.cs](LibXboxOne/XVD/XVDFile.cs)

</details>



The `XvdFile` core engine serves as the primary abstraction layer in `libxboxone` for parsing, inspecting, modifying, and serializing Xbox Virtual Disk (`.xvd`) and container (`.xvc`) files. It coordinates low-level binary layout parsing, address translation, cryptographic verification, hash tree validation, mutable data management, and filesystem extraction.

For details on the underlying file structure, see [XVD/XVC Format](#2).

## Architecture & Subsystem Orchestration

The `XvdFile` class acts as a central coordinator (`[LibXboxOne/XVD/XVDFile.cs:13-14]()`), managing header metadata (`[LibXboxOne/XVD/XVDFile.cs:43-50]`) and dispatching operations to specialized subsystems such as mathematical block calculations, cryptographic decryption, integrity verification, and virtual filesystem mounting.

```mermaid
graph TD
    sub:XvdFile[""XvdFile""] --> math[""XvdMath"" ]
    sub:XvdFile --> hash[""HashUtils"" ]
    sub:XvdFile --> crypto[""AesXts"" ]
    sub:XvdFile --> fs[""XvdFilesystem"" ]
    
    sub:XvdFile --> io[""IO (Stream Management)""]
    sub:XvdFile --> hdr[""XvdHeader & Metadata Structures""]

    style sub:XvdFile fill:#f9f,stroke:#333,stroke-width:2px
```
*Figure 1: XvdFile subsystem integration and architectural dependencies.*

**Sources:**
- `[LibXboxOne/XVD/XVDFile.cs:13-71]()`

---

## 3.1 Offsets, Math & Address Translation

XVD files manage data across fixed and dynamic layouts using rigid page (`0x1000` bytes) and block (`0xAA000` bytes) alignments [LibXboxOne/XVD/XVDFile.cs:21-22](). The engine relies on helper functions to map virtual sector requests to physical disk offsets, handle Block Allocation Tables (BAT) for dynamically sized containers, and calculate region boundaries.

For details, see [Offsets, Math & Address Translation](#3.1).

**Sources:**
- `[LibXboxOne/XVD/XVDFile.cs:15-37]()`
- `[LibXboxOne/XVD/XVDFile.cs:142-154]()`

---

## 3.2 Hash Trees & Integrity

To ensure block-level data integrity, XVD files employ multi-level hash trees. The core engine verifies page hashes against root certificates and data blocks using specialized verification routines (`VerifyHashTree` and `VerifyDataHashTree`), supporting dynamic rehash and tree generation operations.

For details, see [Hash Trees & Integrity](#3.2).

**Sources:**
- `[LibXboxOne/XVD/XVDFile.cs:51-53]()`
- `[LibXboxOne/XVD/XVDFile.cs:97-114]()`

---

## 3.3 Encryption & Decryption

Encrypted XVD volumes utilize AES-XTS crypt sections with computed sector tweaks derived from virtual block addresses and Content Integrity Keys (CIK) or Offline Download Keys (ODK). The engine handles CIK unwrapping via Durango key storage and transparently decrypts/encrypts pages during read and write operations.

For details, see [Encryption & Decryption](#3.3).

**Sources:**
- `[LibXboxOne/XVD/XVDFile.cs:55-55]()`
- `[LibXboxOne/XVD/XVDFile.cs:82-83]()`
- `[LibXboxOne/XVD/XVDFile.cs:128-128]()`

---

## 3.4 Mutable Data & Structural Edits

Mutable Data Units (MDUs) allow containers to store delta changes, updates, or metadata overlays without rewriting the underlying static image layers. The `XvdFile` engine manages MDU insertion, removal, data purging, and signature resigning under save-once lifecycle semantics.

For details, see [Mutable Data & Structural Edits](#3.4).

**Sources:**
- `[LibXboxOne/XVD/XVDFile.cs:92-93]()`
- `[LibXboxOne/XVD/XVDFile.cs:95-95]()`

---

## 3.5 Filesystem Extraction, VHD Conversion & Mounting

By integrating with DiscUtils, `XvdFilesystem` and `XvdFilesystemStream` expose the contents of NTFS-formatted XVD partitions directly to the host operating system. This subsystem enables file extraction, VHD image export, and live virtual disk mounting via `xsapi.dll` interop.

For details, see [Filesystem Extraction, VHD Conversion & Mounting](#3.5).

**Sources:**
- `[LibXboxOne/XVD/XVDFile.cs:70-70]()`

---

# Page: Offsets, Math & Address Translation

# Offsets, Math & Address Translation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LibXboxOne/XVD/XVDFile.cs](LibXboxOne/XVD/XVDFile.cs)
- [LibXboxOne/XVD/XvdFilesystem.cs](LibXboxOne/XVD/XvdFilesystem.cs)
- [LibXboxOne/XVD/XvdFilesystemStream.cs](LibXboxOne/XVD/XvdFilesystemStream.cs)
- [LibXboxOne/XVD/XvdMath.cs](LibXboxOne/XVD/XvdMath.cs)

</details>



## Purpose and Scope

This wiki page covers the address calculation primitives, alignment logic, hash tree size computations, and virtual-to-logical address translation mechanisms used within the `LibXboxOne` XVD/XVC engine. It details how `XvdMath` static helpers [LibXboxOne/XVD/XvdMath.cs:5-187] and `XvdFile` layout properties [LibXboxOne/XVD/XVDFile.cs:90-131] map file offsets, pages, blocks, and Block Allocation Tables (BAT) for both fixed and dynamic XVD images via `XvdFilesystemStream` [LibXboxOne/XVD/XvdFilesystemStream.cs:7-151].

Sources: `[LibXboxOne/XVD/XvdMath.cs:5-187]`, `[LibXboxOne/XVD/XVDFile.cs:90-131]`, `[LibXboxOne/XVD/XvdFilesystemStream.cs:7-151]`

---

## Constants and Basic Alignment Helpers

`XvdFile` defines standard sizing constraints for Xbox One virtual disks, primarily centered around 4KB pages and 680KB blocks (0xAA pages per block):

* `PAGE_SIZE`: `0x1000` bytes (4096) [LibXboxOne/XVD/XVDFile.cs:21]
* `BLOCK_SIZE`: `0xAA000` bytes (696,320 bytes; 0xAA pages) [LibXboxOne/XVD/XVDFile.cs:22]
* `SECTOR_SIZE`: `4096` bytes (modern logical sector) [LibXboxOne/XVD/XVDFile.cs:23]
* `LEGACY_SECTOR_SIZE`: `512` bytes [LibXboxOne/XVD/XVDFile.cs:24]
* `INVALID_SECTOR`: `0xFFFFFFFF` [LibXboxOne/XVD/XVDFile.cs:25]

`XvdMath` provides foundational static methods for page alignment, block rounding, and unit conversions [LibXboxOne/XVD/XvdMath.cs:5-76]:
* `PagesAligned(ulong page)`: Checks if a page offset is aligned to `PAGE_SIZE` [LibXboxOne/XVD/XvdMath.cs:7-10].
* `PageAlign(ulong offset)`: Masks an offset to the nearest lower page boundary [LibXboxOne/XVD/XvdMath.cs:12-15].
* `InBlockOffset(ulong offset)` / `InPageOffset(ulong offset)`: Computes intra-block or intra-page residuals [LibXboxOne/XVD/XvdMath.cs:17-25].
* `BlockNumberToOffset` / `PageNumberToOffset`: Converts block or page indices to byte counts [LibXboxOne/XVD/XvdMath.cs:27-35].
* `BytesToBlocks`, `PagesToBlocks`, `BytesToPages`: Ceiling division helpers for block/page allocation sizing [LibXboxOne/XVD/XvdMath.cs:37-50].

Sources: `[LibXboxOne/XVD/XVDFile.cs:15-37]`, `[LibXboxOne/XVD/XvdMath.cs:5-76]`

---

## Structural Offset Calculations in XvdFile

An XVD container is laid out sequentially on disk, where each section's starting offset is derived dynamically from preceding header fields and page counts using `XvdFile` properties [LibXboxOne/XVD/XVDFile.cs:90-131].

### Container Layout & Code Entities

```mermaid
graph TD
    Signature["HeaderSignature(0x200)"] --> XvdHeader["XvdHeader(0x2E00)"]
    XvdHeader --> EmbeddedXvd["EmbeddedXvdOffset(0x3000)"]
    EmbeddedXvd --> MduOffset["MduOffset(Mutable Data Unit)"]
    MduOffset --> HashTreeOffset["HashTreeOffset"]
    HashTreeOffset --> UserDataOffset["UserDataOffset"]
    UserDataOffset --> XvcInfoOffset["XvcInfoOffset"]
    XvcInfoOffset --> DynamicHeaderOffset["DynamicHeaderOffset(BAT)"]
    DynamicHeaderOffset --> DriveDataOffset["DriveDataOffset(File Payload)"]

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```

* `EmbeddedXvdOffset`: Set to `XVD_HEADER_INCL_SIGNATURE_SIZE` (`0x3000`) [LibXboxOne/XVD/XVDFile.cs:90].
* `MduOffset`: Position of the Mutable Data Unit, calculated via `XvdMath.PageNumberToOffset(Header.EmbeddedXvdPageCount) + EmbeddedXvdOffset` [LibXboxOne/XVD/XVDFile.cs:92-93].
* `HashTreeOffset`: `Header.MutableDataLength + MduOffset` [LibXboxOne/XVD/XVDFile.cs:95].
* `UserDataOffset`: Incorporates hash tree page sizing if `IsDataIntegrityEnabled` [LibXboxOne/XVD/XVDFile.cs:112-114].
* `XvcInfoOffset`: Maps user data page counts to the XVC info descriptor [LibXboxOne/XVD/XVDFile.cs:116-118].
* `DynamicHeaderOffset`: Houses the Block Allocation Table (BAT) for dynamic XVDs [LibXboxOne/XVD/XVDFile.cs:120-122].
* `DriveDataOffset`: The ultimate backing base offset for filesystem read operations [LibXboxOne/XVD/XVDFile.cs:124-126].

Sources: `[LibXboxOne/XVD/XVDFile.cs:90-131]`

---

## Hash Tree Math and Level Calculations

Hash trees secure XVD pages hierarchically using 4-level integrity blocks where each node handles `0xAA` entries. `XvdMath` implements routines to calculate tree dimensions and locate hash blocks for specific data blocks [LibXboxOne/XVD/XVDFile.cs:27-36, LibXboxOne/XVD/XvdMath.cs:91-186]:

* `CalculateNumberHashPages(out ulong hashTreeLevels, ulong hashedPagesCount, bool resilient)`: Computes the total page count required for the hash tree hierarchy, iterating through tree levels until block counts stabilize, doubling size if resiliency flags are active [LibXboxOne/XVD/XvdMath.cs:166-186].
* `CalculateNumHashBlocksInLevel(ulong size, ulong hashLevel, bool resilient)`: Determines the number of hash blocks in a specific tree level (0 through 3) [LibXboxOne/XVD/XvdMath.cs:140-164].
* `CalculateHashBlockNumForBlockNum(...)`: Maps a data block number to its corresponding hash block index at a given hash level and calculates the entry offset within that block [LibXboxOne/XVD/XvdMath.cs:91-138].

Sources: `[LibXboxOne/XVD/XVDFile.cs:27-36]`, `[LibXboxOne/XVD/XvdMath.cs:91-186]`

---

## Virtual-to-Logical Address Translation and BAT Lookups

When reading from an XVD file, `XvdFilesystemStream` translates virtual stream offsets into physical file offsets depending on whether the volume is `Fixed` or `Dynamic` [LibXboxOne/XVD/XvdFilesystemStream.cs:104-123].

### Dynamic XVD Address Translation Flow

```mermaid
graph TD
    StreamRead["XvdFilesystemStream.Read()"] --> CheckType{"Header.Type"}
    CheckType -->|Fixed| ReadFixed["InternalRead(count)"]
    CheckType -->|Dynamic| ReadDynamic["ReadDynamic(count)"]
    
    ReadDynamic --> CheckStatic{"Position < StaticDataLength?"}
    CheckStatic -->|Yes| ReadStatic["InternalRead(length)"]
    CheckStatic -->|No| CalcVirtual["Compute Virtual Block & InBlockOffset"]
    
    CalcVirtual --> ReadBat["XvdFile.ReadBat(blockNumber)"]
    ReadBat --> CheckValid{"Target Page == INVALID_SECTOR?"}
    
    CheckValid -->|Yes| ZeroFill["Return Zero/Unallocated Buffer & Advance Position"]
    CheckValid -->|No| CalcPhysical["Compute targetPhysicalOffset = DynamicBaseOffset + PageOffset + InBlockOffset"]
    
    CalcPhysical --> ReadAbs["InternalReadAbsolute(targetPhysicalOffset, length)"]

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```

### BAT Lookup Implementation
* `XvdFile.ReadBat(ulong requestedBlock)`: Reads a 32-bit physical page index from the dynamic header region based on the requested block index [LibXboxOne/XVD/XVDFile.cs:142-154]:
  ```csharp
  ulong absoluteAddress = DynamicHeaderOffset + (requestedBlock * sizeof(uint));
  ```
  It validates bounds against `DynamicHeaderLength` before seeking and reading the underlying stream [LibXboxOne/XVD/XVDFile.cs:144-153].
* **Unallocated Blocks**: If `ReadBat` returns `XvdFile.INVALID_SECTOR` (`0xFFFFFFFF`), the engine treats the block as unallocated, returning zero-filled data without issuing physical disk reads [LibXboxOne/XVD/XvdFilesystemStream.cs:79-86].

Sources: `[LibXboxOne/XVD/XvdFilesystemStream.cs:7-151]`, `[LibXboxOne/XVD/XVDFile.cs:142-154]`

---

# Page: Hash Trees & Integrity

# Hash Trees & Integrity

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LibXboxOne.Tests/AesCipherTests.cs](LibXboxOne.Tests/AesCipherTests.cs)
- [LibXboxOne.Tests/HashUtilsTests.cs](LibXboxOne.Tests/HashUtilsTests.cs)
- [LibXboxOne.Tests/XvdHashBlockTests.cs](LibXboxOne.Tests/XvdHashBlockTests.cs)
- [LibXboxOne/Crypto/HashUtils.cs](LibXboxOne/Crypto/HashUtils.cs)
- [LibXboxOne/XVD/XVDFile.cs](LibXboxOne/XVD/XVDFile.cs)

</details>



## Purpose & Scope

This page documents the structural layout and verification logic of hash trees within the `LibXboxOne` library (`xvdtool`). It covers multi-level hash tree math, block/page sizing constants, integrity verification flows (`VerifyHashTree` and `VerifyDataHashTree`), rehash routines, and cryptographic utility functions implemented in `HashUtils`.

---

## 1. Hash Tree Structure & Constants

Xbox Virtual Disks (`XVD`) use a hierarchical hash tree structure to ensure block-level data integrity across storage pages and blocks. The geometry of the hash tree is defined by fixed paging constants and block sizes set in `XvdFile`.

### Core Constants and Geometry

The layout relies on standard page sizes (`0x1000` bytes) and block sizes (`0xAA000` bytes), yielding specific entry counts per page and hierarchical data block thresholds [LibXboxOne/XVD/XVDFile.cs:15-37]():

* `PAGE_SIZE`: `0x1000` [LibXboxOne/XVD/XVDFile.cs:21]()
* `BLOCK_SIZE`: `0xAA000` [LibXboxOne/XVD/XVDFile.cs:22]()
* `HASH_ENTRY_LENGTH`: `0x18` (standard) / `0x14` (encrypted) [LibXboxOne/XVD/XVDFile.cs:27-28]()
* `HASH_ENTRIES_IN_PAGE`: `0xAA` entries per hash page [LibXboxOne/XVD/XVDFile.cs:30]()
* Multi-level data block capacities (`DATA_BLOCKS_IN_LEVEL0_HASHTREE` through `DATA_BLOCKS_IN_LEVEL3_HASHTREE`) dictate how many child data blocks are covered per tree level [LibXboxOne/XVD/XVDFile.cs:33-36]().

### Hash Tree Offsets and Properties

`XvdFile` exposes calculated properties to locate and measure the hash tree within the container [LibXboxOne/XVD/XVDFile.cs:95-110]():
* `HashTreeOffset`: Dynamically computed using mutable data length and embedded XVD offsets [LibXboxOne/XVD/XVDFile.cs:95]()
* `HashTreePageCount`: Calculated via `XvdMath.CalculateNumberHashPages` based on hashed page counts and resiliency flags [LibXboxOne/XVD/XVDFile.cs:97-100]()
* `HashTreeLevels`: Retrieves the depth of the hash tree [LibXboxOne/XVD/XVDFile.cs:102-110]()

```mermaid
graph TD
    A["XvdFile"] --> B["HashTreeOffset"]
    A --> C["HashTreePageCount"]
    A --> D["HashTreeLevels"]
    C --> E["XvdMath.CalculateNumberHashPages"]
    D --> E
    
    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
```
*Sources: [LibXboxOne/XVD/XVDFile.cs:15-110](), [LibXboxOne.Tests/XvdHashBlockTests.cs:7-56]()*

---

## 2. Verification Flow: Hash Tree & Data Integrity

Integrity verification checks the cryptographic consistency of the container via boolean validation flags stored directly on the `XvdFile` instance [LibXboxOne/XVD/XVDFile.cs:51-54]():

* `HashTreeValid`: Indicates whether the structural hash tree nodes match their parent hashes.
* `DataHashTreeValid`: Indicates whether the underlying user data blocks match the leaves of the hash tree.
* `DisableDataHashChecking`: Global override flag to bypass data hash checks during high-speed operations [LibXboxOne/XVD/XVDFile.cs:39]().

```mermaid
graph TD
    Start["VerifyHashTree"] --> CheckResiliency["CheckIsResiliencyEnabled"]
    CheckResiliency --> TraverseLevels["TraverseHashTreeLevels"]
    TraverseLevels --> ValidateNodes["ValidateNodeHashes"]
    ValidateNodes --> SetFlag1["HashTreeValid = true/false"]
    SetFlag1 --> CheckDataIntegrity["IsDataIntegrityEnabled"]
    CheckDataIntegrity --> VerifyData["VerifyDataHashTree"]
    VerifyData --> SetFlag2["DataHashTreeValid = true/false"]

    style Start fill:#fff,stroke:#333,stroke-width:2px
    style CheckResiliency fill:#fff,stroke:#333,stroke-width:2px
    style TraverseLevels fill:#fff,stroke:#333,stroke-width:2px
    style ValidateNodes fill:#fff,stroke:#333,stroke-width:2px
    style SetFlag1 fill:#fff,stroke:#333,stroke-width:2px
    style CheckDataIntegrity fill:#fff,stroke:#333,stroke-width:2px
    style VerifyData fill:#fff,stroke:#333,stroke-width:2px
    style SetFlag2 fill:#fff,stroke:#333,stroke-width:2px
```
*Sources: [LibXboxOne/XVD/XVDFile.cs:39-54](), [LibXboxOne.Tests/XvdHashBlockTests.cs:7-56]()*

---

## 3. Rehash, Addition, and Removal Operations

When mutating XVD files or adjusting block structures, hash trees must be recalculated or re-anchored. 
* **Rehash**: Re-evaluates hashes across modified pages, propagating leaf hashes upward through each level of the tree.
* **Add/Remove Hash Tree**: Controlled by volume flags (`XvdVolumeFlags.DataIntegrityDisabled`) which dictate whether hash tree regions are allocated between the mutable data area and user data blocks [LibXboxOne/XVD/XVDFile.cs:84, 112-114]().

Mathematical block calculations are verified via unit tests in `XvdHashBlockTests`, which validate block entry positions and hash block counts using `XvdMath.CalculateNumHashBlocksInLevel` and `XvdMath.CalculateHashBlockNumForBlockNum` [LibXboxOne.Tests/XvdHashBlockTests.cs:7-55]().

*Sources: [LibXboxOne/XVD/XVDFile.cs:84-114](), [LibXboxOne.Tests/XvdHashBlockTests.cs:7-55]()*

---

## 4. Utility Infrastructure (`HashUtils`)

Cryptographic hashing and signature operations are centralized in `HashUtils` [LibXboxOne/Crypto/HashUtils.cs:9-68](). It provides wrappers for standard hashing algorithms and BouncyCastle-backed RSA PSS signing/verification.

### Key Functions in `HashUtils`

* `ComputeSha256(byte[] data)` / `ComputeSha256(Stream stream)`: Generates SHA-256 digests [LibXboxOne/Crypto/HashUtils.cs:11-19]().
* `ComputeSha1(byte[] data)` / `ComputeSha1(Stream stream)`: Generates SHA-1 digests [LibXboxOne/Crypto/HashUtils.cs:26-34]().
* `SignData(byte[] key, string keyType, byte[] data, out byte[] signature)`: Signs data using `RSAFULLPRIVATEBLOB` inputs converted via `BCryptRsaImport` and BouncyCastle's `SHA256withRSA/PSS` signer [LibXboxOne/Crypto/HashUtils.cs:41-55]().
* `VerifySignature(byte[] key, byte[] signature, byte[] data)`: Verifies RSA signatures against public or private key blobs [LibXboxOne/Crypto/HashUtils.cs:57-67]().

```mermaid
graph TD
    HW["HashUtils"] --> SHA256["ComputeSha256"]
    HW --> SHA1["ComputeSha1"]
    HW --> Sign["SignData"]
    HW --> Verify["VerifySignature"]
    
    Sign --> BCrypt["BCryptRsaImport.BlobToParameters"]
    Verify --> BCrypt
    BCrypt --> BouncyCastle["DotNetUtilities / BouncyCastle ISigner"]

    style HW fill:#fff,stroke:#333,stroke-width:2px
    style SHA256 fill:#fff,stroke:#333,stroke-width:2px
    style SHA1 fill:#fff,stroke:#333,stroke-width:2px
    style Sign fill:#fff,stroke:#333,stroke-width:2px
    style Verify fill:#fff,stroke:#333,stroke-width:2px
    style BCrypt fill:#fff,stroke:#333,stroke-width:2px
    style BouncyCastle fill:#fff,stroke:#333,stroke-width:2px
```
*Sources: [LibXboxOne/Crypto/HashUtils.cs:9-68](), [LibXboxOne.Tests/HashUtilsTests.cs:31-97]()*

---

# Page: Encryption & Decryption

# Encryption & Decryption

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LibXboxOne.Tests/AesXtsTests.cs](LibXboxOne.Tests/AesXtsTests.cs)
- [LibXboxOne.Tests/Resources/DataBlobs/xts_cipher.bin](LibXboxOne.Tests/Resources/DataBlobs/xts_cipher.bin)
- [LibXboxOne.Tests/Resources/DataBlobs/xts_plain.bin](LibXboxOne.Tests/Resources/DataBlobs/xts_plain.bin)
- [LibXboxOne/Crypto/AesXts.cs](LibXboxOne/Crypto/AesXts.cs)
- [LibXboxOne/XVD/XVDFile.cs](LibXboxOne/XVD/XVDFile.cs)

</details>



## Purpose and Scope
This page documents the cryptographic subsystems used within `libxboxone` and `xvdtool` for securing Xbox One virtual disk containers (`.xvd` / `.xvc`). It details the implementation of the AES-XTS cipher mode (`AesXtsTransform`), tweak generation and Galois field multiplication (`MultiplyTweak`), Content Integrity Key (CIK) and Online Decryption Key (ODK) resolution workflows, header key unwrapping, and data unit transformation flows.

Sources: `LibXboxOne/Crypto/AesXts.cs:1-105]`, `LibXboxOne/XVD/XVDFile.cs:1-175]()`

---

## 1. AES-XTS Cryptographic Subsystem (`AesXtsTransform`)
Xbox One virtual disk encryption relies on the AES-XTS (Xor-Ciphertext-Stealing) mode of operation, implemented in `LibXboxOne/Crypto/AesXts.cs` via the `AesXtsTransform` class. 

The cipher uses two independent 128-bit AES keys: a **data AES key** (`dataAesKey`) used for encrypting/decrypting the primary payload blocks, and a **tweak AES key** (`tweakAesKey`) used to encrypt the sector/data-unit tweak value. Both keys operate under ECB mode with zeroed IVs, letting `AesXtsTransform` manually apply tweak masking per block.

```csharp
public AesXtsTransform(byte[] tweakBytes, byte[] dataAesKey, byte[] tweakAesKey, bool encrypt)
```
*Defined in `LibXboxOne/Crypto/AesXts.cs:15-36`()*

Sources: `LibXboxOne/Crypto/AesXts.cs:1-105]()`

---

## 2. Tweak Construction and Galois Field Multiplication
XTS encryption incorporates a "tweak" value derived from the logical sector or data unit index to ensure that identical plaintext blocks across different blocks or disks cipher into distinct ciphertext blocks.

### Tweak Update Flow
Within `TransformDataUnit`, the base tweak has its lower 4 bytes overwritten with the current `dataUnit` index. This value is encrypted using the tweak AES key and then iteratively multiplied across blocks using GF(2^128) arithmetic.

```csharp
public int TransformDataUnit(byte[] inputBuffer, int inputOffset, int inputCount, byte[] outputBuffer, int outputOffset, uint dataUnit)
```
*Defined in `LibXboxOne/Crypto/AesXts.cs:58-97`()*

### Galois Field Multiplication (`MultiplyTweak`)
To compute the subsequent tweak for multi-block data units, `MultiplyTweak` performs a shift operation across the 16-byte array, applying a conditional XOR with the primitive polynomial constant `0x87` if a carry out occurs from the most significant byte.

```csharp
internal static byte[] MultiplyTweak(byte[] tweak)
```
*Defined in `LibXboxOne/Crypto/AesXts.cs:38-56`()*

```mermaid
graph TD
    Start["MultiplyTweak(byte[] tweak)"] --> Init["Initialize carry dl = 0, newTweak[0..16]"]
    Init --> Loop["Iterate i from 0 to 15"]
    Loop --> Shift["Double byte with carry al = (tweak[i] * 2) | dl"]
    Shift --> UpdateDl["dl = tweak[i] >> 7, newTweak[i] = al"]
    UpdateDl --> CheckLoop{"i < 16?"}
    CheckLoop -- Yes --> Loop
    CheckLoop -- No --> CheckCarry{"dl != 0?"}
    CheckCarry -- Yes --> XorPoly["newTweak[0] = newTweak[0] ^ 0x87"]
    CheckCarry -- No --> Return["Return newTweak"]
    XorPoly --> Return
```
Sources: `LibXboxOne/Crypto/AesXts.cs:38-56]()`, `LibXboxOne/Crypto/AesXts.cs:58-97]()`

---

## 3. CIK, ODK, and Key Resolution
XVD files secure their contents using hierarchical key structures:
- **CIK (Content Integrity Key / Content Encryption Key):** Encrypts the actual volume sectors and hashed data blocks.
- **ODK (Online Decryption Key):** Used in digital rights management (DRM) or title packaging contexts to unwrap or substitute CIKs based on runtime entitlements.

`XvdFile` evaluates flags such as `IsEncrypted` (`[LibXboxOne/XVD/XVDFile.cs:82-82]()`) to determine if data units require XTS transformation. When loading an encrypted XVD, the container header provides an encrypted CIK wrapped using asymmetric RSA encryption or Durango-specific key containers. The key management subsystem unwraps this CIK utilizing loaded Durango keys (`DurangoKeys`) before instantiating `AesXtsTransform` for read and write streams.

Sources: `LibXboxOne/XVD/XVDFile.cs:80-88]`, `LibXboxOne/Crypto/AesXts.cs:15-36]()`

---

## 4. Encrypt/Decrypt Data Flows
The encryption and decryption pipelines operate on fixed-size data units (typically 4096 bytes per page). The data unit transformation sequence applies input-tweak XOR masking, AES block transformation, and output-tweak XOR masking.

### Data Unit Transformation Flow (Code Entity Mapping)

```mermaid
graph TD
    Input["Input Buffer Data"] --> ReadUnit["AesXtsTransform.TransformDataUnit()"]
    ReadUnit --> EncTweak["Encrypt Tweak with tweakAesKey via ECB"]
    EncTweak --> ApplyInputTweak["XOR input blocks with encrypted tweak"]
    ApplyInputTweak --> DataTransform["AES TransformBlock using dataAesKey"]
    DataTransform --> ApplyOutputTweak["XOR transformed blocks with original encrypted tweak"]
    ApplyOutputTweak --> Multiply["MultiplyTweak() for subsequent blocks"]
    Multiply --> Output["Output Buffer Ciphertext/Plaintext"]
```
Sources: `LibXboxOne/Crypto/AesXts.cs:58-97]()`, `LibXboxOne/Crypto/AesXts.cs:38-56]()`

### XVD File Read/Write Pipeline Architecture

```mermaid
graph TD
    XvdFileIO["XvdFile.ReadPage() / WritePage()"] --> CheckEnc{"IsEncrypted?"}
    CheckEnc -- No --> PassThrough["Read/Write raw bytes directly"]
    CheckEnc -- Yes --> ResolveKey["Resolve CIK / OdkIndex"]
    ResolveKey --> InitXts["Instantiate AesXtsTransform"]
    InitXts --> TransmitTransform["TransformDataUnit(..., dataUnit)"]
    TransmitTransform --> StreamIO["Underlying IO Stream"]
```
Sources: `LibXboxOne/XVD/XVDFile.cs:72-175]`, `LibXboxOne/Crypto/AesXts.cs:15-105]()`

---

# Page: Mutable Data & Structural Edits

# Mutable Data & Structural Edits

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [LibXboxOne/XVD/XVDFile.cs](LibXboxOne/XVD/XVDFile.cs)

</details>



## Purpose & Scope

This leaf page details the mechanisms within `LibXboxOne` responsible for structural transformations of Xbox Virtual Disk (`.xvd`) files. Specifically, it covers the manipulation of Mutable Data Units (MDUs), data removal operations, structural resizing offsets, and the "save-once" session lifecycle semantics implemented by `XvdFile`. These operations allow tools to inject, remove, or modify mutable configuration storage areas within containers while maintaining correct alignment, offsets, and cryptographic integrity.

Sources: `[LibXboxOne/XVD/XVDFile.cs:92-95]()`, `[CHANGELOG.md:19-36]()`

---

## Mutable Data Unit (MDU) Offsets & Structural Positioning

An XVD container's internal layout depends heavily on whether mutable data, hash trees, and resiliency are enabled. The `XvdFile` class calculates structural boundaries dynamically based on header page counts and configuration flags. 

The mutable data region begins immediately after the embedded XVD header and its signature, offset by the embedded XVD page count:

```
[Embedded XVD Header & Sig] ---> [Embedded XVD Data] ---> [MDU Region] ---> [Hash Tree] ---> [User Data]
```

Key offset properties computed by `XvdFile`:
- `EmbeddedXvdOffset`: Fixed offset right after the primary header signature (`[LibXboxOne/XVD/XVDFile.cs:90-90]()`).
- `MduOffset`: Position of the Mutable Data Unit, calculated from page counts and embedded offsets (`[LibXboxOne/XVD/XVDFile.cs:92-94]()`).
- `HashTreeOffset`: Located directly after the mutable data length (`[LibXboxOne/XVD/XVDFile.cs:95-95]()`).
- `UserDataOffset`: Positioned following the hash tree pages if data integrity is enabled (`[LibXboxOne/XVD/XVDFile.cs:112-114]()`).

### Diagram: Structural Layout and Offset Shifts

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Layout Shift Logic"]
        A["Embedded XVD"] --> B["Mutable Data Unit MDU"]
        B --> C["Hash Tree"]
        C --> D["User Data XVC / VHD"]
    end

    subgraph CodeEntitySpace["Code Entity Mappings in XvdFile.cs"]
        E["EmbeddedXvdOffset"] --> F["MduOffset"]
        F --> G["HashTreeOffset"]
        G --> H["UserDataOffset"]
    end

    A --- E
    B --- F
    C --- G
    D --- H
```

Sources: `[LibXboxOne/XVD/XVDFile.cs:90-118](), [CHANGELOG.md:27-28]()`

---

## Structural Modification Operations

Structural edits to an `XvdFile` instance involve resizing or relocating internal file streams to accommodate adding or stripping components. 

### Core Edit Methods

- **`AddMutableData` / `-addmdu`**: Injects or expands the mutable data block within the container. This adjusts `Header.MutableDataLength` and shifts all subsequent offsets (Hash Tree, User Data, XvcInfo, Dynamic Header, and Drive Data) downstream, rewriting BAT entries or padding blocks as required (`[CHANGELOG.md:19](), [CHANGELOG.md:27]()`).
- **`RemoveMutableData` / `-removemdu`**: Strips the mutable data section, shifting upstream offsets backward to close the gap (`[CHANGELOG.md:27]()`).
- **`RemoveData`**: Separated from hash tree destruction to isolate the stripping of user payload data from integrity metadata removal (`[CHANGELOG.md:28]()`).

### Diagram: Structural Edit Flow

```mermaid
graph TD
    Start["CLI Request (-addmdu / -removemdu)"] --> Load["XvdFile.Load()"]
    Load --> CheckType{"Operation Type?"}
    CheckType -->|Add MDU| AddMDU["XvdFile.AddMutableData()"]
    CheckType -->|Remove MDU| RemMDU["XvdFile.RemoveMutableData()"]
    CheckType -->|Remove Payload| RemData["XvdFile.RemoveData()"]
    
    AddMDU --> Recalc["Recalculate Offsets & BAT"]
    RemMDU --> Recalc
    RemData --> Recalc
    
    Recalc --> SaveOnce["Trigger Save-Once Lifecycle"]
    SaveOnce --> End["Flush Stream to Disk"]
```

Sources: `[CHANGELOG.md:19-35](), [LibXboxOne/XVD/XVDFile.cs:92-127]()`

---

## Save-Once Lifecycle Semantics

To prevent performance degradation and accidental corruption caused by multiple intermediate flushes during complex transformation pipelines, `XvdFile` and the `XVDTool` CLI enforce a strict **save-once lifecycle**.

### Lifecycle Implementation

1. **In-Memory Modification**: All structural changes (`AddMutableData`, `RemoveMutableData`, re-encryption, re-hashing) mutate internal structures and stream buffers in memory.
2. **Flag Protection**: Global or instance flags such as `DisableSaveAfterModification` govern whether automated writes occur (`[LibXboxOne/XVD/XVDFile.cs:41-41]()`).
3. **Batched Execution**: The `XVDTool` front-end guarantees that `Save()` is invoked exactly once per session after all options (such as key injection, MDU changes, and rehashing) have been applied to the parse tree (`[CHANGELOG.md:35-35]()`).

Sources: `[LibXboxOne/XVD/XVDFile.cs:41-41](), [CHANGELOG.md:35-35]()`

---

## Resigning & Integrity Propagation

When structural edits alter the layout or content of an XVD container, cryptographic signatures and hash trees must be updated to prevent verification failures on target consoles or mounting utilities.

- **Hash Tree Rebuilding**: Adding or removing mutable data invalidates existing hash roots. Functions in `XvdFile` recompute page hashes across affected block ranges (`[LibXboxOne/XVD/XVDFile.cs:97-101]()`).
- **Header Resigning**: Once offsets and hash trees are updated, the file header signature (located within the initial `HEADER_SIGNATURE_SIZE` region) is recalculated using BouncyCastle RSA signers and private keys loaded from the Durango key store (`[LibXboxOne/XVD/XVDFile.cs:17-18]()`, `[CHANGELOG.md:69-69]()`).

Sources: `[LibXboxOne/XVD/XVDFile.cs:17-18](), [CHANGELOG.md:69-69]()`

---

# Page: Filesystem Extraction, VHD Conversion & Mounting

# Filesystem Extraction, VHD Conversion & Mounting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LibXboxOne/XVD/XVDMount.cs](LibXboxOne/XVD/XVDMount.cs)
- [LibXboxOne/XVD/XvdFilesystem.cs](LibXboxOne/XVD/XvdFilesystem.cs)
- [LibXboxOne/XVD/XvdFilesystemStream.cs](LibXboxOne/XVD/XvdFilesystemStream.cs)
- [LibXboxOne/XVD/XvdMath.cs](LibXboxOne/XVD/XvdMath.cs)

</details>



## Purpose and Scope
This section covers the mechanisms used by `libxboxone` to read, interpret, parse, and export filesystems contained within Xbox Virtual Disks (XVD). It details the `XvdFilesystemStream` stream abstraction layer [LibXboxOne/XVD/XvdFilesystemStream.cs:7-151](), the `XvdFilesystem` utility class interacting with DiscUtils for partition and NTFS parsing [LibXboxOne/XVD/XvdFilesystem.cs:13-198](), raw/VHD image dumping [LibXboxOne/XVD/XvdFilesystem.cs:184-197](), and host OS mounting interop via `xsapi.dll` through `XvdMount` [LibXboxOne/XVD/XVDMount.cs:15-79]().

---

## 1. XvdFilesystemStream: Virtual Stream Abstraction

`XvdFilesystemStream` inherits from the core .NET `Stream` class to provide a contiguous, seekable read stream across both fixed-size and dynamic XVD volumes [LibXboxOne/XVD/XvdFilesystemStream.cs:7-17](). Because writing is unsupported in this context, `CanWrite` returns `false` and methods like `Write` and `SetLength` throw `NotImplementedException` [LibXboxOne/XVD/XvdFilesystemStream.cs:13-14, 142-150]().

The stream manages data resolution differently depending on the underlying `XvdType` [LibXboxOne/XVD/XvdFilesystemStream.cs:113-116]():
* **`XvdType.Fixed`**: Translates read requests directly through `InternalRead`, adding the base offset of the drive data [LibXboxOne/XVD/XvdFilesystemStream.cs:36-40, 113-114]().
* **`XvdType.Dynamic`**: Routes read requests through `ReadDynamic`, which inspects whether the requested virtual position falls within the static metadata region or the dynamic allocation pool [LibXboxOne/XVD/XvdFilesystemStream.cs:54-102, 115-116](). For dynamic blocks, it queries the Block Allocation Table (BAT) using `_xvdFile.ReadBat(blockNumber)` to resolve virtual block numbers to physical page numbers [LibXboxOne/XVD/XvdFilesystemStream.cs:72-92](). If a BAT entry resolves to `XvdFile.INVALID_SECTOR`, it yields a zero-filled buffer without performing a physical read [LibXboxOne/XVD/XvdFilesystemStream.cs:79-85]().

### Diagram: Stream Read Architecture (`XvdFilesystemStream`)

```mermaid
graph TD
    A["XvdFilesystemStream.Read"] --> B{"_xvdFile.Header.Type"}
    B -- "Fixed" --> C["InternalRead"]
    C --> D["_xvdFile.ReadBytes"]
    B -- "Dynamic" --> E["ReadDynamic"]
    E --> F{"Position < StaticDataLength"}
    F -- "True" --> C
    F -- "False" --> G["_xvdFile.ReadBat"]
    G --> H{"Is INVALID_SECTOR"}
    H -- "True" --> I["Zero-fill buffer & advance position"]
    H -- "False" --> J["InternalReadAbsolute"]
    J --> D
```
*Sources: [LibXboxOne/XVD/XvdFilesystemStream.cs:36-123]()*, *[LibXboxOne/XVD/XvdFilesystem.cs:15-30]()*

---

## 2. Partition Parsing and Filesystem Extraction (DiscUtils Integration)

`XvdFilesystem` encapsulates `XvdFile` and an instance of `XvdFilesystemStream` to expose high-level filesystem operations [LibXboxOne/XVD/XvdFilesystem.cs:13-30](). It instantiates a disk geometry calculation based on the header's drive size and sector size [LibXboxOne/XVD/XvdFilesystem.cs:19-22]().

### Partition Table Detection
The engine looks up partition structures via DiscUtils partition classes:
* `GetGptPartitionTable`: Attempts to construct a `GuidPartitionTable` over the `XvdFilesystemStream` using `DiskGeometry` [LibXboxOne/XVD/XvdFilesystem.cs:32-51]().
* `GetMbrPartitionTable`: Fallback method that attempts to construct a `BiosPartitionTable` [LibXboxOne/XVD/XvdFilesystem.cs:53-72]().
* `OpenDisk`: Combines GPT and MBR inspection to return a valid `PartitionTable` containing one or more accessible partitions [LibXboxOne/XVD/XvdFilesystem.cs:74-100]().

### Filesystem Iteration and Extraction
Filesystem contents are recursively traversed via `IterateFilesystem`, which opens a specific partition stream and mounts an `NtfsFileSystem` instance provided by DiscUtils [LibXboxOne/XVD/XvdFilesystem.cs:102-145](). 

The `ExtractFilesystem` method walks this iterator, constructs matching directory hierarchies on the host filesystem using `Directory.CreateDirectory`, and writes out file streams in 16MB chunks (`CHUNK_SIZE`) [LibXboxOne/XVD/XvdFilesystem.cs:24, 147-182]().

### Diagram: Filesystem Extraction Pipeline (`XvdFilesystem`)

```mermaid
graph TD
    A["XvdFilesystem.ExtractFilesystem"] --> B["IterateFilesystem"]
    B --> C["OpenDisk"]
    C --> D{"GetGptPartitionTable"}
    D -- "Success" --> E["GuidPartitionTable"]
    D -- "Failure" --> F["GetMbrPartitionTable"]
    F -- "Success" --> G["BiosPartitionTable"]
    F -- "Failure" --> H["Return null"]
    E --> I["PartitionTable.Partitions[partitionNumber].Open"]
    G --> I
    I --> J["DiscUtils.Ntfs.NtfsFileSystem"]
    J --> K["IterateSubdir (fs.Root)"]
    K --> L["ExtractFilesystem loop (CHUNK_SIZE = 16MB)"]
```
*Sources: [LibXboxOne/XVD/XvdFilesystem.cs:13-182]()*

---

## 3. Raw and VHD Image Export

In addition to extracting individual files, `XvdFilesystem` supports dumping the entire virtual filesystem stream to a raw or VHD-compatible sector image via `ExtractFilesystemImage` [LibXboxOne/XVD/XvdFilesystem.cs:184-197](). 

The method loops through the virtual stream page-by-page (using `XvdFile.PAGE_SIZE`) and flushes the read buffers directly into a target file handle [LibXboxOne/XVD/XvdFilesystem.cs:186-196]().

*Sources: [LibXboxOne/XVD/XvdFilesystem.cs:184-197]()*

---

## 4. XvdMount Interop with xsapi.dll

Operating system integration for mounting XVD files is handled through the `XvdMount` class, which wraps native calls exported by the Xbox system integration library (`xsapi.dll`) [LibXboxOne/XVD/XVDMount.cs:15-79]().

### Mount Flags
The `XvdMountFlags` enum defines behavior parameters passed to the native mounting layer [LibXboxOne/XVD/XVDMount.cs:5-13]():
* `None` (`0x0`) [LibXboxOne/XVD/XVDMount.cs:8]()
* `ReadOnly` (`0x1`) [LibXboxOne/XVD/XVDMount.cs:9]()
* `Boot` (`0x2`) [LibXboxOne/XVD/XVDMount.cs:10]()
* `MountEmbeddedXvd` (`0x8`) [LibXboxOne/XVD/XVDMount.cs:11]()
* `AsRemovable` (`0x20`) [LibXboxOne/XVD/XVDMount.cs:12]()

### Mount and Unmount Flow
* `MountXvd`: Calls `Natives.XvdOpenAdapter` to retrieve an adapter handle, invokes `Natives.XvdMount` with the target file path and mount point, checks HRESULT error codes (such as `0x80070002` for missing files or `0xC0000043` for files in use), and finally closes the adapter via `Natives.XvdCloseAdapter` [LibXboxOne/XVD/XVDMount.cs:17-49]().
* `UnmountXvd`: Opens the adapter and invokes `Natives.XvdUnmountFile` before cleaning up the adapter handle [LibXboxOne/XVD/XVDMount.cs:52-78]().

*Sources: [LibXboxOne/XVD/XVDMount.cs:1-80]()*

---

# Page: Cryptography & Key Management

# Cryptography & Key Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LibXboxOne.Tests/AesXtsTests.cs](LibXboxOne.Tests/AesXtsTests.cs)
- [LibXboxOne.Tests/Resources/DataBlobs/xts_cipher.bin](LibXboxOne.Tests/Resources/DataBlobs/xts_cipher.bin)
- [LibXboxOne.Tests/Resources/DataBlobs/xts_plain.bin](LibXboxOne.Tests/Resources/DataBlobs/xts_plain.bin)
- [LibXboxOne/Crypto/AesXts.cs](LibXboxOne/Crypto/AesXts.cs)
- [LibXboxOne/Keys/DurangoKeys.cs](LibXboxOne/Keys/DurangoKeys.cs)
- [LibXboxOne/Keys/KeyEntry.cs](LibXboxOne/Keys/KeyEntry.cs)

</details>



## Purpose & Scope

The `LibXboxOne` cryptography and key management subsystem handles the cryptographic operations, key stores, signature verification, and certificate parsing required to validate, decrypt, and modify Xbox One (Durango) containers, XVD images, and system packages. This page provides a high-level overview of cryptographic primitives (such as AES-XTS block transformations) and Durango key handling, linking to child pages for specialized implementations.

For full implementation details, see the child pages:
- [Durango Key Store](#4.1) — Covers `DurangoKeys`, `DurangoKeyEntry`, `KeyType`, recursive key loading, and default test/red keys [LibXboxOne/Keys/DurangoKeys.cs:1-169]().
- [RSA Signing & BCrypt Blob Import](#4.2) — Covers BouncyCastle-based header signature verification/resigning and `BCryptRsaImport` formats.
- [Certificates](#4.3) — Covers `PspConsoleCert`, `BootCapability`, and `BootCapabilityCert` parsing.

Sources: `[LibXboxOne/Keys/DurangoKeys.cs:1-169]()`, `[LibXboxOne/Keys/KeyEntry.cs:1-56]()`

---

## Cryptographic Architecture & Primitives

The core cryptographic pipeline utilizes symmetric block ciphers for data encryption/decryption and asymmetric primitives for container verification. The library implements AES-XTS (Xor-Ciphertext-Stealing) via `AesXtsTransform` to secure XVD volume data units [LibXboxOne/Crypto/AesXts.cs:7-105]().

```mermaid
graph TD
    sub:CryptoSpace["LibXboxOne Cryptography Space"]
        AesXts["AesXtsTransform<br/>LibXboxOne/Crypto/AesXts.cs"] --> SymAlg["SymmetricAlgorithm / Aes<br/>ECB Mode"]
        AesXts --> Tweak["MultiplyTweak()<br/>Data Unit Tweak Handling"]
        DurangoKeys["DurangoKeys<br/>LibXboxOne/Keys/DurangoKeys.cs"] --> KeyEntry["DurangoKeyEntry<br/>LibXboxOne/Keys/KeyEntry.cs"]
        DurangoKeys --> CikStore["CikStorage / OdkStorage / SignkeyStorage"]
        KeyEntry --> IKeyKey["IKeyEntry Interface"]
    end

    Sources: "LibXboxOne/Crypto/AesXts.cs:7-105, LibXboxOne/Keys/DurangoKeys.cs:1-48, LibXboxOne/Keys/KeyEntry.cs:1-16"
```

### AES-XTS Transformations

Volume data within XVD files is encrypted using AES-XTS with separate data and tweak AES keys [LibXboxOne/Crypto/AesXts.cs:15-36](). The `AesXtsTransform` class manages ECB-mode AES instances to process fixed-size data units:

- **Tweak Construction:** The data unit number is embedded into the tweak buffer (`BitConverter.GetBytes(dataUnit)`) and processed through the tweak encryptor [LibXboxOne/Crypto/AesXts.cs:63-67]().
- **Galois Field Multiplication:** `MultiplyTweak` propagates carry bits across the 16-byte tweak vector, applying the primitive polynomial constant `0x87` when overflow occurs [LibXboxOne/Crypto/AesXts.cs:38-56]().
- **Data Unit Transformation:** `TransformDataUnit` applies the input tweak, performs the AES data block transformation (`_dataTransform.TransformBlock`), and re-applies the output tweak across all blocks in the data unit [LibXboxOne/Crypto/AesXts.cs:58-97]().

Sources: `[LibXboxOne/Crypto/AesXts.cs:7-105]()`, `[LibXboxOne.Tests/AesXtsTests.cs:25-93]()`

---

## Durango Key Store Overview

The Durango key management system centralizes known cryptographic keys used across Xbox One containers, including Content Integrity Keys (CIKs), Online Disk Keys (ODKs), and XVD signing private/public keys [LibXboxOne/Keys/DurangoKeys.cs:8-28](). 

Key entries are wrapped by the `DurangoKeyEntry` class, which implements `IKeyEntry` to track key sizes, SHA-256 hashes, and raw key material [LibXboxOne/Keys/KeyEntry.cs:5-56]().

```mermaid
graph TD
    sub:KeySpace["Key Management Code Space"]
        DK["DurangoKeys<br/>LibXboxOne/Keys/DurangoKeys.cs"] -->|Maintains| SS["SignkeyStorage"]
        DK -->|Maintains| OS["OdkStorage"]
        DK -->|Maintains| CS["CikStorage"]
        CS -->|Stores| KE["DurangoKeyEntry<br/>LibXboxOne/Keys/KeyEntry.cs"]
        KE -->|Implements| IKE["IKeyEntry<br/>LibXboxOne/Keys/KeyEntry.cs"]
    end

    Sources: "LibXboxOne/Keys/DurangoKeys.cs:8-28, LibXboxOne/Keys/KeyEntry.cs:5-56"
```

For details on recursive key loading logic, test CIKs (such as `TestCIK` with GUID `33EC8436-5A0E-4F0D-B1CE-3F29C3955039`), and red private key defaults, see [Durango Key Store](#4.1).

Sources: `[LibXboxOne/Keys/DurangoKeys.cs:8-48](), [LibXboxOne/Keys/KeyEntry.cs:5-56]()`

---

## RSA Signing & BCrypt Blob Import

Image headers and manifests rely on RSA signatures to establish chain of trust. `LibXboxOne` integrates BouncyCastle primitives to verify and generate signatures, handling low-level RSA public/private key representations as well as `BCryptRsaImport` binary blob structures.

For details on BouncyCastle signature verification routines, header resigning workflows, and BCrypt blob parsing, see [RSA Signing & BCrypt Blob Import](#4.2).

Sources: `[LibXboxOne/Keys/DurangoKeys.cs:13-18]()`

---

## Certificates

Xbox One console and boot certificates—such as `PspConsoleCert`, `BootCapability`, and `BootCapabilityCert`—define execution permissions and console ownership boundaries. These binary structures are parsed during container validation and inspection CLIs.

For details on certificate binary layouts, parsing routines, and console capability printing, see [Certificates](#4.3).

Sources: `[LibXboxOne/Keys/DurangoKeys.cs:1-169]()`

---

# Page: Durango Key Store

# Durango Key Store

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LibXboxOne.Tests/DurangoKeysTests.cs](LibXboxOne.Tests/DurangoKeysTests.cs)
- [LibXboxOne/AppDirs.cs](LibXboxOne/AppDirs.cs)
- [LibXboxOne/Crypto/BCryptRsaImport.cs](LibXboxOne/Crypto/BCryptRsaImport.cs)
- [LibXboxOne/Keys/DurangoKeys.cs](LibXboxOne/Keys/DurangoKeys.cs)
- [LibXboxOne/Keys/KeyEntry.cs](LibXboxOne/Keys/KeyEntry.cs)
- [LibXboxOne/Keys/KeyType.cs](LibXboxOne/Keys/KeyType.cs)

</details>



## Purpose and Scope
This section details the cryptographic key management infrastructure for Xbox One (Durango) containers, filesystems, and packages within `LibXboxOne`. It covers the core storage implementation in `DurangoKeys`, entry abstraction via `IKeyEntry` and `DurangoKeyEntry`, key typing via `KeyType`, bulk and recursive key loading mechanisms, and built-in default keys such as the Test CIK and Red private/public signing keys.

---

## Key Types and Storage Abstraction

The key store relies on a unified representation of cryptographic assets categorized by `KeyType` [LibXboxOne/Keys/KeyType.cs:1-8]() and wrapped by the `IKeyEntry` interface [LibXboxOne/Keys/KeyEntry.cs:5-15]().

### `IKeyEntry` and `DurangoKeyEntry`

`DurangoKeyEntry` implements `IKeyEntry` to encapsulate metadata such as the expected data size, SHA-256 hash validation, raw key bytes, and `KeyType` [LibXboxOne/Keys/KeyEntry.cs:17-56]().

```csharp
public class DurangoKeyEntry : IKeyEntry
{
    public bool HasKeyData => KeyData != null && KeyData.Length == DataSize;
    public byte[] SHA256Hash { get; }
    public int DataSize { get; }
    public byte[] KeyData { get; private set; }
    public KeyType KeyType { get; }
    // ...
}
```

*   `KeyType.XvdSigningKey`: Used for verifying and signing XVD volume headers.
*   `KeyType.Odk` (Offline Distribution Key): AES-256 (32-byte) keys used for offline package decryption.
*   `KeyType.Cik` (Content Instance Key): Guid (16-byte) paired with an AES-256 (32-byte) key for content instance decryption.

### Sources
* `LibXboxOne/Keys/KeyType.cs:1-8`()
* `LibXboxOne/Keys/KeyEntry.cs:5-56`()

---

## Default Keys and Pre-Populated Storage

The `DurangoKeys` static class initializes internal dictionaries containing known development and retail cryptographic assets [LibXboxOne/Keys/DurangoKeys.cs:8-28](). 

### Default Constants
*   `TestCIK`: A default test Content Instance Key Guid (`33EC8436-5A0E-4F0D-B1CE-3F29C3955039`) [LibXboxOne/Keys/DurangoKeys.cs:10]().
*   `RedXvdPrivateKey`: Identifier string (`"RedXvdPrivateKey"`) mapped to the internal red XVD signing key [LibXboxOne/Keys/DurangoKeys.cs:11]().

### Pre-Populated Dictionaries
```csharp
static readonly Dictionary<string,DurangoKeyEntry> SignkeyStorage = new Dictionary<string,DurangoKeyEntry>(){
    {"RedXvdPrivateKey", new DurangoKeyEntry(KeyType.XvdSigningKey, sha256Hash: "8E2B60377006D87EE850334C42FC200081386A838C65D96D1EA52032AA9628C5", dataSize: 0x91B)},
    {"GreenXvdPublicKey", new DurangoKeyEntry(KeyType.XvdSigningKey, sha256Hash: "618C5FB1193040AF8BC1C0199B850B4B5C42E43CE388129180284E4EF0B18082", dataSize: 0x21B)},
    {"GreenGamesPublicKey", new DurangoKeyEntry(KeyType.XvdSigningKey, sha256Hash: "183F0AE05431E4AD91554E88946967C872997227DBE6C85116F5FD2FD2D1229E", dataSize: 0x21B)},
};
```

| Storage Dictionary | Key Identifier Type | Description |
| :--- | :--- | :--- |
| `SignkeyStorage` | `string` | RSA public/private signing keys for XVD validation (`RedXvdPrivateKey`, `GreenXvdPublicKey`, etc.) [LibXboxOne/Keys/DurangoKeys.cs:13-18]() |
| `OdkStorage` | `OdkIndex` | Offline Distribution Keys (e.g., `RedOdk`) [LibXboxOne/Keys/DurangoKeys.cs:20-22]() |
| `CikStorage` | `Guid` | Content Instance Keys mapped by unique GUID [LibXboxOne/Keys/DurangoKeys.cs:24-28]() |

### Sources
* `LibXboxOne/Keys/DurangoKeys.cs:8-28`()

---

## Key Loading, Parsing, and Verification

`DurangoKeys` exposes methods to load binary key payloads, validate hashes against known records, and parse ODK string representations.

### Key Loading Implementation

The `LoadCikKeys` method parses binary buffers structured as an array of 0x30-byte records (0x10-byte GUID followed by a 0x20-byte AES key) [LibXboxOne/Keys/DurangoKeys.cs:107-143]().

```mermaid
title "Durango Key Store Architecture"
graph TD
    subgraph "Natural Language & Config Space"
        AppConfig["App Configuration Directory AppDirs.cs"]
        RawKeyFile["Raw Binary Key File .bin"]
    end

    subgraph "Code Entity Space: LibXboxOne.Keys"
        DurangoKeys["DurangoKeys Static Class"]
        DurangoKeyEntry["DurangoKeyEntry Class"]
        IKeyEntry["IKeyEntry Interface"]
        KeyType["KeyType Enum"]
        OdkIndex["OdkIndex Enum"]
    end

    subgraph "Storage Dictionaries"
        SignkeyStorage["SignkeyStorage Dictionary"]
        OdkStorage["OdkStorage Dictionary"]
        CikStorage["CikStorage Dictionary"]
    end

    AppConfig --> DurangoKeys
    RawKeyFile --> DurangoKeys
    DurangoKeys --> DurangoKeyEntry
    DurangoKeyEntry -.-|implements| IKeyEntry
    DurangoKeyEntry --> KeyType
    DurangoKeys --> SignkeyStorage
    DurangoKeys --> OdkStorage
    DurangoKeys --> CikStorage
    OdkIndex --> OdkStorage
```
*Sources: [LibXboxOne/Keys/DurangoKeys.cs:8-28](), [LibXboxOne/Keys/KeyEntry.cs:5-56](), [LibXboxOne/Keys/KeyType.cs:1-8](), [LibXboxOne/AppDirs.cs:44-52]()*

### ODK String Parsing
`GetOdkIndexFromString` attempts to parse a string identifier into an `OdkIndex` enum value (case-insensitive) or falls back to parsing a numeric unsigned integer [LibXboxOne/Keys/DurangoKeys.cs:91-105](). Unit tests validate this conversion behavior [LibXboxOne.Tests/DurangoKeysTests.cs:9-34]().

```mermaid
title "CIK Binary Loading and Validation Flow"
graph TD
    Start([LoadCikKeys payload]) --> CheckLen{Length < 0x30 or misaligned?}
    CheckLen -- Yes --> ThrowEx[Throw Exception]
    CheckLen -- No --> ReadLoop[Read 0x10 GUID & 0x20 Key Bytes]
    ReadLoop --> ComputeHash[Compute SHA256 Hash via HashUtils]
    ComputeHash --> CheckKnown{KnowsCikSHA256 matches?}
    CheckKnown -- Yes, but GUID differs --> LogConflict[Log Warning / Skip]
    CheckKnown -- Yes, already loaded --> LogDuplicate[Log Duplicate / Skip]
    CheckKnown -- No match or empty slot --> StoreKey[Assign to CikStorage Guid]
    StoreKey --> Increment[Increment foundCount]
    Increment --> MoreKeys{More entries?}
    MoreKeys -- Yes --> ReadLoop
    MoreKeys -- No --> ReturnCount([Return foundCount])
```
*Sources: [LibXboxOne/Keys/DurangoKeys.cs:107-143]()*

### Sources
* `LibXboxOne/Keys/DurangoKeys.cs:91-143`()
* `LibXboxOne.Tests/DurangoKeysTests.cs:9-34`()

---

## Application Directory Resolution

To support autoloading keys from local and global user directories, `AppDirs` determines configuration paths across Windows, macOS, and Linux platforms [LibXboxOne/AppDirs.cs:7-53]().

*   **Windows**: Resolves to `%LOCALAPPDATA%\<appName>` (`Environment.SpecialFolder.LocalApplicationData`) [LibXboxOne/AppDirs.cs:12-19]().
*   **macOS**: Resolves to `~/Library/Application Support/<appName>` or `~/.config/<appName>` [LibXboxOne/AppDirs.cs:20-27]().
*   **Linux**: Resolves to `~/.config/<appName>` using `Environment.SpecialFolder.UserProfile` [LibXboxOne/AppDirs.cs:28-40]().

### Sources
* `LibXboxOne/AppDirs.cs:7-53`()

---

# Page: RSA Signing & BCrypt Blob Import

# RSA Signing & BCrypt Blob Import

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LibXboxOne.Tests/BCryptImportTests.cs](LibXboxOne.Tests/BCryptImportTests.cs)
- [LibXboxOne.Tests/DurangoKeysTests.cs](LibXboxOne.Tests/DurangoKeysTests.cs)
- [LibXboxOne/AppDirs.cs](LibXboxOne/AppDirs.cs)
- [LibXboxOne/Crypto/BCryptRsaImport.cs](LibXboxOne/Crypto/BCryptRsaImport.cs)
- [LibXboxOne/Keys/KeyType.cs](LibXboxOne/Keys/KeyType.cs)

</details>



## Purpose and Scope

This page documents the implementation of Windows CNG (`BCrypt`) RSA key blob parsing and its integration with .NET cryptographic structures (`RSAParameters`) within `LibXboxOne`. Specifically, it covers the decoding of binary RSA public, private, and full private key blobs via `BCryptRsaImport`, the underlying binary layout defined by `BCRYPT_RSAKEY_BLOB`, and how these keys support header signature verification and resigning workflows for Xbox One XVD containers using `KeyType.XvdSigningKey`.

Sources: 
- `LibXboxOne/Crypto/BCryptRsaImport.cs:1-67`
- `LibXboxOne/Keys/KeyType.cs:1-8`

---

## BCrypt RSA Key Blob Architecture

Xbox One tooling often encounters keys serialized in Windows CNG BCrypt blob formats. `LibXboxOne` implements a dedicated parser to convert these binary blobs into standard .NET `RSAParameters` structures without requiring native Windows cryptographic API calls.

### Magic Constants and Blob Header

The parsing process begins by reading a `BCRYPT_RSAKEY_BLOB` header structure [LibXboxOne/Crypto/BCryptRsaImport.cs:17-26]() which identifies the type of key blob and the dimensional parameters of the RSA modulus and exponents.

| Magic Enum Member | Hex Value | Description |
| :--- | :--- | :--- |
| `BCRYPT_RSABLOB_MAGIC.RSAPUBLIC` | `0x31415352` | RSA public key blob (`RSA1`) [LibXboxOne/Crypto/BCryptRsaImport.cs:7-15]() |
| `BCRYPT_RSABLOB_MAGIC.RSAPRIVATE` | `0x32415352` | RSA private key blob (`RSA2`) [LibXboxOne/Crypto/BCryptRsaImport.cs:7-15]() |
| `BCRYPT_RSABLOB_MAGIC.RSAFULLPRIVATE` | `0x33415352` | Full RSA private key blob containing all CRT parameters (`RSA3`) [LibXboxOne/Crypto/BCryptRsaImport.cs:7-15]() |

Sources:
- `LibXboxOne/Crypto/BCryptRsaImport.cs:7-26`

---

## Blob Parsing Data Flow

The `BCryptRsaImport.BlobToParameters` method coordinates the extraction of RSA components based on the header magic value.

```mermaid
graph TD
    Start["BlobToParameters(byte[] blobData)"] --> ReadHeader["BinaryReader reads BCRYPT_RSAKEY_BLOB"]
    ReadHeader --> CheckMagic{Header.Magic}
    
    CheckMagic -->|RSAPUBLIC| ParsePublic["Read Exponent & Modulus"]
    CheckMagic -->|RSAPRIVATE| ParsePrivate["Read Exponent, Modulus, Prime1 (P), Prime2 (Q)"]
    CheckMagic -->|RSAFULLPRIVATE| ParseFull["Read Exponent, Modulus, P, Q, DP, DQ, InverseQ, D"]
    
    ParsePublic --> ReturnParams["Return RSAParameters"]
    ParsePrivate --> ReturnParams
    ParseFull --> ReturnParams

    Sources["Sources: LibXboxOne/Crypto/BCryptRsaImport.cs:30-66"]
```

Sources:
- `LibXboxOne/Crypto/BCryptRsaImport.cs:30-66`

---

## Implementation Details

The core parsing logic resides in `LibXboxOne/Crypto/BCryptRsaImport.cs`. The method `BlobToParameters` initializes a `BinaryReader` over a `MemoryStream` containing the raw blob bytes [LibXboxOne/Crypto/BCryptRsaImport.cs:30-33]().

1. **Header Validation**: The header struct `BCRYPT_RSAKEY_BLOB` is read to determine `BitLength`, `cbPublicExp`, `cbModulus`, `cbPrime1`, and `cbPrime2` [LibXboxOne/Crypto/BCryptRsaImport.cs:35](). An `InvalidDataException` is thrown if the magic value does not match one of the supported CNG types [LibXboxOne/Crypto/BCryptRsaImport.cs:41-42]().
2. **Public Parameters**: Exponent and Modulus bytes are read sequentially using lengths specified in the header [LibXboxOne/Crypto/BCryptRsaImport.cs:46-47]().
3. **Private Parameters**: If the blob is `RSAPRIVATE` or `RSAFULLPRIVATE`, primes `P` and `Q` are extracted [LibXboxOne/Crypto/BCryptRsaImport.cs:52-54]().
4. **Full Private CRT Parameters**: If the blob is `RSAFULLPRIVATE`, the CRT coefficients (`DP`, `DQ`, `InverseQ`, and private exponent `D`) are read [LibXboxOne/Crypto/BCryptRsaImport.cs:59-64]().

Sources:
- `LibXboxOne/Crypto/BCryptRsaImport.cs:30-67`

---

## Test Coverage & Key Strengths

The correctness of `BCryptRsaImport` is validated across multiple standard RSA key lengths (512, 1024, 2048, 3072, and 4096 bits) and blob types within the test suite.

```mermaid
graph TD
    TestRunner["BCryptImportTests"] --> TestPub["ImportRsaPublicBlob(int keyStrength)"]
    TestRunner --> TestPriv["ImportRsaPrivateBlob(int keyStrength)"]
    TestRunner --> TestFull["ImportRsaFullPrivateBlob(int keyStrength)"]
    TestRunner --> TestCompare["ImportAndComparePrivateBlobs(int keyStrength)"]
    TestRunner --> TestCAPI["ImportInvalidPublicBlobCAPI(int keyStrength)"]

    TestPub --> Helper["BCryptRsaHelper.GetRsa()"]
    TestPriv --> Helper
    TestFull --> Helper
    TestCompare --> Helper

    Helper --> Impl["BCryptRsaImport.BlobToParameters()"]

    Sources["Sources: LibXboxOne.Tests/BCryptImportTests.cs:8-166"]
```

Sources:
- `LibXboxOne.Tests/BCryptImportTests.cs:8-166`

---

## Integration with Key Management

RSA signing keys loaded via `BCryptRsaImport` are categorized under `KeyType.XvdSigningKey` within the `LibXboxOne.Keys` infrastructure [LibXboxOne/Keys/KeyType.cs:5](). These keys are utilized during XVD container maintenance and modification operations (such as header updates and mutable data unit management) where cryptographic signatures must be recalculated or verified.

Sources:
- `LibXboxOne/Keys/KeyType.cs:1-8`

---

# Page: Certificates

# Certificates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LibXboxOne/Certificates/BootCapability.cs](LibXboxOne/Certificates/BootCapability.cs)
- [LibXboxOne/Certificates/BootCapabilityCert.cs](LibXboxOne/Certificates/BootCapabilityCert.cs)
- [LibXboxOne/Certificates/PspConsoleCert.cs](LibXboxOne/Certificates/PspConsoleCert.cs)

</details>



## Purpose and Scope
This section covers the technical implementation of Xbox One Platform Security Processor (PSP) console certificates and boot capability certificates within the `LibXboxOne` library. It details binary structures, unmanaged layout attributes, timestamp and expiration decodings, capability enumerations, and string formatting routines used for inspection and debugging.

---

## 1. PSP Console Certificates (`PspConsoleCert`)

The `PspConsoleCert` structure represents the console-specific certificate issued by Microsoft to validate hardware identity, attestation public keys, and factory configuration hashes.

The structure is defined with sequential layout and byte packing (`Pack = 1`) to map directly onto raw binary buffers:
* **Struct ID**: Identified by `StructID` equal to `0x4343` (ASCII `CC`), indicating a console certificate [LibXboxOne/Certificates/PspConsoleCert.cs:7-10]().
* **Timestamps**: `IssueDate` provides POSIX time, converted to a `DateTime` object via the `IssueDateTime` property [LibXboxOne/Certificates/PspConsoleCert.cs:18-26]().
* **Hardware Identifiers**: Includes `SocId` (16 bytes), `GenerationId`, `ConsoleRegion`, `VendorId` (8 bytes), and `ConsoleSku` [LibXboxOne/Certificates/PspConsoleCert.cs:30-54]().
* **Cryptographic Keys & Signatures**: Contains `AttestationPubKey` (256 bytes), `ReservedPublicKey` (256 bytes), and an `RsaSignature` (384 bytes) [LibXboxOne/Certificates/PspConsoleCert.cs:44-66]().
* **Metadata**: Encapsulates `ConsoleSerialNumber` (12 chars), `ConsolePartNumber` (12 chars), and `ConsoleSettingsHash` (32 bytes SHA-256 hash) [LibXboxOne/Certificates/PspConsoleCert.cs:50-62]().

Formatting and printing are implemented in `ToString(bool formatted)`, which serializes fields into a structured string output [LibXboxOne/Certificates/PspConsoleCert.cs:89-118]().

### PSP Console Certificate Parsing Flow

```mermaid
graph TD
    RawBuffer["Raw Certificate Buffer"] --> StructLayout["PspConsoleCert [StructLayout(Pack=1)]"]
    StructLayout --> CodeEntity["LibXboxOne.Certificates.PspConsoleCert"]
    CodeEntity --> PropTime["IssueDateTime [LibXboxOne/Certificates/PspConsoleCert.cs:20-26]"]
    CodeEntity --> PropSerial["ConsoleSerialNumberString [LibXboxOne/Certificates/PspConsoleCert.cs:68-74]"]
    CodeEntity --> PropPart["ConsolePartNumberString [LibXboxOne/Certificates/PspConsoleCert.cs:76-82]"]
    CodeEntity --> Printer["ToString(bool formatted) [LibXboxOne/Certificates/PspConsoleCert.cs:89-118]"]
```
Sources: `[LibXboxOne/Certificates/PspConsoleCert.cs:7-118]()`

---

## 2. Boot Capabilities (`BootCapability`)

The `BootCapability` enumeration defines the capability flags (`ushort`) that can be granted or restricted by a boot capability certificate [LibXboxOne/Certificates/BootCapability.cs:6-102](). These range from standard developer and test environment flags to hardware debugging and restricted manufacturing flags.

Key capability ranges include:
* **Special Restricted Access (SRA)**: `CERT_CAP_SRA_DEVKIT` (`0x2001`) through `CERT_CAP_SRA_JS_PROFILING` (`0x2008`) [LibXboxOne/Certificates/BootCapability.cs:11-18]().
* **Diagnostics & Tools**: `CERT_CAP_RECOVERY` (`0x3001`) through `CERT_CAP_NETWORK_FIDDLER` (`0x300B`) [LibXboxOne/Certificates/BootCapability.cs:19-29]().
* **Enterprise/Era & Hardware Debug**: `CERT_CAP_ERA_DEVKIT` (`0x4001`) through `CERT_CAP_ERA_PROFILING` (`0x4009`) and hardware debugging flags [LibXboxOne/Certificates/BootCapability.cs:30-42]().
* **Special / Test Boosts**: `CERT_CAP_MEMENC_DISABLED` (`0x6005`), `CERT_CAP_CERT_MTE_BOOST` (`0x6008`), `CERT_CAP_RED_CPU_CODE` (`0x600C`), and `CERT_CAP_KIOSK_MODE` (`0x6022`) [LibXboxOne/Certificates/BootCapability.cs:43-72]().

Sources: `[LibXboxOne/Certificates/BootCapability.cs:6-102]()`

---

## 3. Boot Capability Certificates (`BootCapabilityCert`)

The `BootCapabilityCert` structure governs system capabilities, allowed boot states, minimum version thresholds, and certificate expiration dates [LibXboxOne/Certificates/BootCapabilityCert.cs:7-55]().

### Struct Layout & Parsing Details
* **Header Fields**: `StructId`, `Size`, `ProtocolVersion`, and `IssuerKeyId` [LibXboxOne/Certificates/BootCapabilityCert.cs:10-13]().
* **Issue Date**: Stored as an 8-byte Win32 FILETIME array, decoded via `IssueDateTime` using `DateTime.FromFileTime` [LibXboxOne/Certificates/BootCapabilityCert.cs:15-25]().
* **Expiration Date Components**: Broken down into `ExpireCentury`, `ExpireYear`, `ExpireMonth`, `ExpireDayOfMonth`, `ExpireHour`, `ExpireMinute`, and `ExpireSecond` [LibXboxOne/Certificates/BootCapabilityCert.cs:34-40](). If `ExpireCentury` equals `255`, the expiration is evaluated as "never" [LibXboxOne/Certificates/BootCapabilityCert.cs:85-86]().
* **Version Enforcement**: `MinimumSpVersion` (byte) and `Minimum2blVersion` (ulong) [LibXboxOne/Certificates/BootCapabilityCert.cs:41-42]().
* **Capabilities Array**: An array of size `0x100` containing `BootCapability` enum values [LibXboxOne/Certificates/BootCapabilityCert.cs:50-51](). During printing (`ToString`), entries matching `CERT_CAP_NONE` or `CERT_CAP_DELETED` are omitted [LibXboxOne/Certificates/BootCapabilityCert.cs:101-105]().
* **Signature**: Sealed with an `RsaSignature` buffer of 384 bytes (`0x180`) [LibXboxOne/Certificates/BootCapabilityCert.cs:53-54]().

### Boot Capability Certificate Structure & Capability Extraction

```mermaid
graph TD
    Buffer["Raw Capability Cert Buffer"] --> Struct["BootCapabilityCert struct [LibXboxOne/Certificates/BootCapabilityCert.cs:7-55]"]
    Struct --> TimeParser["IssueDateTime Property [LibXboxOne/Certificates/BootCapabilityCert.cs:18-25]"]
    Struct --> Expiry["Expiration Decoder [LibXboxOne/Certificates/BootCapabilityCert.cs:84-87]"]
    Struct --> CapArray["Capabilities[] Array (Size 0x100) [LibXboxOne/Certificates/BootCapabilityCert.cs:50-51]"]
    CapArray --> EnumMap["LibXboxOne.Certificates.BootCapability Enum [LibXboxOne/Certificates/BootCapability.cs:6-102]"]
    EnumMap --> Printer["ToString(bool formatted) [LibXboxOne/Certificates/BootCapabilityCert.cs:61-111]"]
```
Sources: `[LibXboxOne/Certificates/BootCapabilityCert.cs:7-112](), [LibXboxOne/Certificates/BootCapability.cs:6-102]()`

---

# Page: NAND / XBFS Support

# NAND / XBFS Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LibXboxOne/NAND/XbfsFile.cs](LibXboxOne/NAND/XbfsFile.cs)

</details>



## Purpose and Scope

The NAND / XBFS subsystem provides capabilities for parsing, inspecting, and extracting files from Xbox One and Xbox Series NAND flash images. The core logic centers around the `XbfsFile` class [LibXboxOne/NAND/XbfsFile.cs:22-304], which handles storage layout detection, header traversal, file table parsing, and cryptographic certificate extraction (such as PSP console certificates and boot capability certificates).

This is a parent page providing a high-level architectural overview of XBFS handling. For granular details, consult the following child pages:
- [XbfsFile Parsing & Extraction](#5.1) — Details on file loading, filetable parsing, extraction routines, and header rehash/resign operations.
- [XBFS Structures](#5.2) — Binary layouts and semantics of `XbfsHeader`, `XbfsEntry`, and related metadata structures.

---

## Architecture & Subsystems

The NAND image architecture differs between generations, spanning eMMC-based storage for Xbox One and NVMe-based storage for Xbox Series. The `XbfsFile` class coordinates this by identifying the `XbfsFlavor` based on the input image size [LibXboxOne/NAND/XbfsFile.cs:81-88] and applying the corresponding header offset tables [LibXboxOne/NAND/XbfsFile.cs:154-159].

```mermaid
graph TD
    A["User CLI / Tool"] -->|Instantiates| B[XbfsFile]
    B -->|Calls FlavorFromSize| C[NandSize]
    B -->|Reads Headers At Offset| D[XbfsHeader]
    B -->|Resolves File By Index| E[XbfsFilenames]
    B -->|Extracts Certs| F[PspConsoleCert]
    
    subclass A,B,C,D,E,F codeNode;
```
*Figure 1: High-level code entity relationships for XBFS file handling.*

Sources: [LibXboxOne/NAND/XbfsFile.cs:22-169]()

---

## Flavors and Storage Layouts

Xbox NAND images are categorized into distinct flavors via the `XbfsFlavor` enumeration [LibXboxOne/NAND/XbfsFile.cs:9-13], driven by the total container size mapped in `NandSize` [LibXboxOne/NAND/XbfsFile.cs:15-20]:

| Flavor | Size Criteria | Header Offsets |
| :--- | :--- | :--- |
| `XboxOne` | `EMMC_LOGICAL` (`0x13B000000`), `EMMC_PHYSICAL` (`0x13C000000`) [LibXboxOne/NAND/XbfsFile.cs:17-18, 84] | `0x10000`, `0x810000`, `0x820000` [LibXboxOne/NAND/XbfsFile.cs:26] |
| `XboxSeries` | `NVME_SERIES` (`0x40000000`) [LibXboxOne/NAND/XbfsFile.cs:19, 85] | `0x0`, `0x18008000` [LibXboxOne/NAND/XbfsFile.cs:27] |

Sources: [LibXboxOne/NAND/XbfsFile.cs:9-27](), [LibXboxOne/NAND/XbfsFile.cs:81-88]()

---

## Certificate and Key Extraction

`XbfsFile` exposes helper routines to parse internal security structures directly from standard system config files stored within the XBFS file table (such as `sp_s.cfg` and `certkeys.bin`):

- **PSP Console Certificates**: Read via `ReadPspConsoleCertificate()` by seeking into the secured processor configuration file (`sp_s.cfg`) [LibXboxOne/NAND/XbfsFile.cs:114-136].
- **Boot Capability Certificates**: Read via `ReadBootcapCertificate()` by locating `certkeys.bin` [LibXboxOne/NAND/XbfsFile.cs:138-148].

```mermaid
graph TD
    G["XbfsFile"] -->|SeekToFile sp_s.cfg| H["ReadPspConsoleCertificate"]
    G -->|SeekToFile certkeys.bin| I["ReadBootcapCertificate"]
    H -->|ReadStruct| J["PspConsoleCert"]
    I -->|ReadStruct| K["BootCapabilityCert"]
```
*Figure 2: Certificate extraction pipeline from XBFS partitions.*

Sources: [LibXboxOne/NAND/XbfsFile.cs:114-148]()

---

# Page: XbfsFile Parsing & Extraction

# XbfsFile Parsing & Extraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LibXboxOne.Tests/Resources/DataBlobs/xbfs_header.bin](LibXboxOne.Tests/Resources/DataBlobs/xbfs_header.bin)
- [LibXboxOne.Tests/XbfsTests.cs](LibXboxOne.Tests/XbfsTests.cs)
- [LibXboxOne/NAND/XbfsFile.cs](LibXboxOne/NAND/XbfsFile.cs)

</details>



## Purpose and Scope

This page documents the implementation of the `XbfsFile` class (`[LibXboxOne/NAND/XbfsFile.cs:22-192]()`), which handles parsing, loading, and file extraction from Xbox Boot File System (XBFS) images found within Xbox One and Xbox Series NAND layouts. It covers flavor detection based on file size, header discovery at architecture-specific offsets, file table lookups, and specialized secure processor certificate extraction.

Sources: `[LibXboxOne/NAND/XbfsFile.cs:22-192]()`

---

## Initialization & Flavor Detection

The `XbfsFile` lifecycle begins by instantiating `XbfsFile` with a file path pointing to a NAND image (`[LibXboxOne/NAND/XbfsFile.cs:75-79]()`). The `Load()` method determines the target console architecture (`XbfsFlavor`) by matching the physical or logical file size against known `NandSize` enumeration members (`[LibXboxOne/NAND/XbfsFile.cs:81-88]()`, `[LibXboxOne/NAND/XbfsFile.cs:150-158]`).

Once the `XbfsFlavor` is identified, `Load()` reads the `XbfsHeader` structures from predefined header offsets (`XbfsOffsetsXboxOne` or `XbfsOffsetsXboxSeries`) into the `XbfsHeaders` collection (`[LibXboxOne/NAND/XbfsFile.cs:26-27]`, `[LibXboxOne/NAND/XbfsFile.cs:154-167]()`).

```mermaid
graph TD
    A["XbfsFile(string path)"] --> B["Load()"]
    B --> C["FlavorFromSize(long size)"]
    C -->|EMMC_LOGICAL / EMMC_PHYSICAL| D["XbfsFlavor.XboxOne"]
    C -->|NVME_SERIES| E["XbfsFlavor.XboxSeries"]
    C -->|Default| F["XbfsFlavor.Invalid"]
    D --> G["HeaderOffsets = XbfsOffsetsXboxOne"]
    E --> H["HeaderOffsets = XbfsOffsetsXboxSeries"]
    G --> I["_io.Reader.ReadStruct<XbfsHeader>()"]
    H --> I
    I --> J["XbfsHeaders.Add(header)"]

    classDef default stroke:#000,fill:none;
```
*Figure 1: `XbfsFile` loading and flavor resolution pipeline connecting `Load()` to architecture-specific header parsing.*

Sources: `[LibXboxOne/NAND/XbfsFile.cs:75-88]`, `[LibXboxOne/NAND/XbfsFile.cs:150-169]()`

---

## Filetable Parsing and Extraction

The XBFS format embeds a catalog of known files indexed via `XbfsFilenames` (`[LibXboxOne/NAND/XbfsFile.cs:28-64]()`). The `SeekToFile(string fileName)` method performs the following translation steps:
1. Resolves the target `fileName` to an array index via `GetFileindexForName(string name)` (`[LibXboxOne/NAND/XbfsFile.cs:109-112]`, `[LibXboxOne/NAND/XbfsFile.cs:174-175]`).
2. Iterates through the parsed `XbfsHeaders` to find a valid header entry (`[LibXboxOne/NAND/XbfsFile.cs:179-182]()`).
3. Validates that the file index is within bounds of the header's file array and that `BlockCount` is non-zero (`[LibXboxOne/NAND/XbfsFile.cs:183-187]()`).
4. Computes the absolute stream position using `ent.Offset(Flavor)` and updates the underlying `_io` stream position to prepare for extraction (`[LibXboxOne/NAND/XbfsFile.cs:188-189]()`).

```mermaid
graph TD
    A["SeekToFile(string fileName)"] --> B["GetFileindexForName(fileName)"]
    B --> C{"idx >= 0?"}
    C -->|No| D["Return 0"]
    C -->|Yes| E["Iterate XbfsHeaders"]
    E --> F{"Header IsValid & Idx in Bounds?"}
    F -->|No| E
    F -->|Yes| G{"ent.BlockCount > 0?"}
    G -->|No| E
    G -->|Yes| H["_io.Stream.Position = ent.Offset(Flavor)"]
    H --> I["Return ent.Length"]

    classDef default stroke:#000,fill:none;
```
*Figure 2: File lookup and stream positioning flow inside `SeekToFile()`.*

Sources: `[LibXboxOne/NAND/XbfsFile.cs:105-112]`, `[LibXboxOne/NAND/XbfsFile.cs:171-192]()`

---

## Certificate Parsing

`XbfsFile` exposes helper routines to parse specific embedded boot and console certificates directly from NAND partitions:
* `ReadPspConsoleCertificate()`: Seeks to `sp_s.cfg`, advances past the encrypted secure processor data region to offset `0x5400`, and reads the `Certificates.PspConsoleCert` structure (`[LibXboxOne/NAND/XbfsFile.cs:114-136]()`).
* `ReadBootcapCertificate()`: Seeks to `certkeys.bin` and reads the `Certificates.BootCapabilityCert` structure (`[LibXboxOne/NAND/XbfsFile.cs:138-148]()`).

Sources: `[LibXboxOne/NAND/XbfsFile.cs:114-148]()`

---

## Header Integrity and Rehash Tests

Integrity verification and header rehashing are validated in the test suite (`[LibXboxOne.Tests/XbfsTests.cs:31-39]()`). When header fields (such as file entry `BlockCount`) are modified, `header.IsHashValid` reflects a mismatch until `header.Rehash()` is explicitly invoked to recalculate cryptographic integrity hashes over the header block (`[LibXboxOne.Tests/XbfsTests.cs:31-39]()`).

Sources: `[LibXboxOne.Tests/XbfsTests.cs:31-39]()`

---

# Page: XBFS Structures

# XBFS Structures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LibXboxOne/NAND/XbfsEntry.cs](LibXboxOne/NAND/XbfsEntry.cs)
- [LibXboxOne/NAND/XbfsHeader.cs](LibXboxOne/NAND/XbfsHeader.cs)

</details>



## Purpose and Scope

This page specifies the binary layouts, field semantics, integrity mechanisms, and address translation rules for the `XbfsHeader` and `XbfsEntry` structures. These components are core parts of the `LibXboxOne.Nand` namespace, responsible for parsing and validating Xbox Boot File System (XBFS) containers located within NAND flash images.

Sources: `LibXboxOne/NAND/XbfsHeader.cs:1-10`(), `LibXboxOne/NAND/XbfsEntry.cs:1-10`()

---

## XbfsHeader Binary Layout

The `XbfsHeader` structure is packed sequentially (`Pack = 1`) with ANSI character sets, typically located at offsets such as `0x10000`, `0x810000`, or `0x820000` in the NAND image. 

| Offset | Field Name | Type | Description |
| :--- | :--- | :--- | :--- |
| `0x0` | `Magic` | `char[]` (Size: 4) | Magic signature, expected to match `"SFBX"` (`XbfsMagic`) |
| `0x4` | `FormatVersion` | `byte` | Format version of the XBFS header |
| `0x5` | `SequenceNumber` | `byte` | Indicates the latest filesystem, wrapping around (`0xFF -> 0x00`) |
| `0x6` | `LayoutVersion` | `ushort` | Layout version (typically `3`) |
| `0x8` | `Reserved08` | `ulong` | Reserved field (`0`) |
| `0x10` | `Reserved10` | `ulong` | Reserved field (`0`) |
| `0x18` | `Reserved18` | `ulong` | Reserved field (`0`) |
| `0x20` | `Files` | `XbfsEntry[]` (Size: `0x3A`) | Array of file entries contained in the XBFS image |
| `0x3C0` | `Reserved3C0` | `byte[]` (Size: `0x10`) | Reserved block |
| `0x3D0` | `SystemXVID` | `Guid` | System XVID GUID |
| `0x3E0` | `XbfsHash` | `byte[]` (Size: `0x20`) | SHA-256 hash of header bytes from `0x0` to `0x3E0` (`DataToHash`) |

The class exposes validation helpers such as `IsValid` (checking the magic string) and `IsHashValid` (verifying the SHA-256 checksum).

Sources: `LibXboxOne/NAND/XbfsHeader.cs:8-40`()

---

## XbfsEntry Binary Layout

Each entry in the `XbfsHeader.Files` array represents a file or partition region within the XBFS volume.

| Offset | Field Name | Type | Description |
| :--- | :--- | :--- | :--- |
| `0x0` | `LBA` | `uint` | Logical Block Address of the file entry |
| `0x4` | `BlockCount` | `uint` | Number of blocks allocated to the entry |
| `0x8` | `Reserved` | `ulong` | Reserved field |

The `Length` property computes the total byte length by multiplying `BlockCount` by `XbfsFile.BlockSize`.

Sources: `LibXboxOne/NAND/XbfsEntry.cs:6-14`()

---

## Integrity & Hashing Semantics

The integrity of `XbfsHeader` is protected by a SHA-256 hash stored in `XbfsHash`. The hashing scope covers exactly `0x3E0` bytes (`DataToHash`) from the start of the structure.

```mermaid
title "XBFS Header Hashing and Validation Flow"
graph TD
    Struct["XbfsHeader Struct"] -->|"Shared.StructToBytes(this)"| RawBytes["Raw Byte Array"]
    RawBytes -->|"HashUtils.ComputeSha256(data, 0, 0x3E0)"| ComputedHash["Computed SHA-256 Hash"]
    ComputedHash -->|"Compared with"| StoredHash["XbfsHash Field"]
    StoredHash -->|"IsHashValid"| ValidationResult["Boolean Validation Result"]
    
    subgraph "Rehash Operation"
    CallRehash["Rehash()"] --> RunCalc["CalculateHash()"]
    RunCalc --> AssignHash["XbfsHash = Calculated Hash"]
    end
```

Sources: `LibXboxOne/NAND/XbfsHeader.cs:41-50`(), `LibXboxOne/NAND/XbfsEntry.cs:1-36`()

---

## Address Translation and Flavor Handling

`XbfsEntry` provides an `Offset(XbfsFlavor flavor)` method that translates the raw `LBA` into a byte offset based on whether the target platform is `XboxOne` or `XboxSeries`. For `XboxSeries`, if the calculated offset exceeds `XbfsFile.SeriesOffsetDiff`, a platform-specific offset adjustment is applied.

```mermaid
title "XBFS Entry Offset Translation Architecture"
graph TD
    Entry["XbfsEntry"] -->|"LBA * XbfsFile.BlockSize"| BaseOffset["Base Byte Offset"]
    BaseOffset --> CheckFlavor{"flavor == XbfsFlavor.XboxSeries?"}
    CheckFlavor -->|Yes| CheckDiff{Offset >= SeriesOffsetDiff?}
    CheckDiff -->|Yes| SubtractDiff["Offset -= XbfsFile.SeriesOffsetDiff"]
    CheckDiff -->|No| FinalOffset["Return Base Offset"]
    CheckFlavor -->|No| FinalOffset
    SubtractDiff --> FinalOffset
```

Sources: `LibXboxOne/NAND/XbfsEntry.cs:15-20`()

---

# Page: Command-Line Tools

# Command-Line Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [XBFSTool/Program.cs](XBFSTool/Program.cs)
- [XVDTool/Program.cs](XVDTool/Program.cs)

</details>



## Purpose and Scope

The `xvdtool` repository provides three command-line interface (CLI) front-ends built on top of the `LibXboxOne` core library. These tools handle package manipulation, extraction, formatting, decryption, encryption, and cryptographic key extraction for Xbox One file containers and firmware images. 

This page serves as a high-level overview of the CLI utilities. For deep technical implementation details, option sets, and execution pipelines, refer to the child pages:
- [XVDTool CLI](#6.1)
- [XBFSTool CLI](#6.2)
- [DurangoKeyExtractor](#6.3)

Sources:
- `XVDTool/Program.cs:1-121` [XVDTool/Program.cs:1-121]()
- `XBFSTool/Program.cs:1-82` [XBFSTool/Program.cs:1-82]()

---

## Architecture Overview

The command-line tools act as thin entry points that parse command-line arguments using `NDesk.Options` and delegate heavy lifting to `LibXboxOne` subsystems such as `XvdFile`, `XbfsFile`, and key management stores.

```mermaid
graph TD
    subgraph "CLI Front-Ends (Natural Language / Command Space)"
        A["XVDTool CLI"] -->|Program.Main| B["LibXboxOne.XvdFile"]
        C["XBFSTool CLI"] -->|Program.Main| D["LibXboxOne.Nand.XbfsFile"]
        E["DurangoKeyExtractor"] -->|Program.Main| F["LibXboxOne.Keys.DurangoKeys"]
    end

    subgraph "Code Entity Space"
        B:::code
        D:::code
        F:::code
    end

    classDef code font-family:monospace;
```
*Figure 1: CLI Front-Ends and Core Library Mapping.*

Sources:
- `XVDTool/Program.cs:73-121` [XVDTool/Program.cs:73-121]()
- `XBFSTool/Program.cs:19-24` [XBFSTool/Program.cs:19-24]()

---

## 6.1 XVDTool CLI

`XVDTool` is the primary utility for inspecting, modifying, mounting, decrypting, and encrypting Xbox Virtual Disk (`.xvd` / `.xvc`) packages. It supports batch processing via file lists or directories, key initialization, and a comprehensive action pipeline (`PerformActions`).

For detailed information on option definitions, key resolution logic, routing pipelines, and mounting behavior, see [XVDTool CLI](#6.1).

Sources:
- `XVDTool/Program.cs:28-121` [XVDTool/Program.cs:28-121]()

---

## 6.2 XBFSTool CLI

`XBFSTool` is a dedicated utility for parsing Xbox Boot File System (`XBFS`) NAND container dumps. It supports printing container metadata (`XbfsFile`), extracting boot components, and inspecting `PspConsoleCertificate` and `BootCapabilityCertificate` structures.

For detailed parsing steps, extraction mechanisms, and certificate formatting, see [XBFSTool CLI](#6.2).

Sources:
- `XBFSTool/Program.cs:12-80` [XBFSTool/Program.cs:12-80]()

---

## 6.3 DurangoKeyExtractor

`DurangoKeyExtractor` scans binary files (such as system updates, hypervisor binaries, or executables) to locate and extract known Xbox One (Durango) cryptographic keys, such as Offline Distribution Keys (ODKs) and Content Instance Keys (CIKs).

For details on the scanning heuristic, signature matching, and key recovery logic, see [DurangoKeyExtractor](#6.3).

Sources:
- `XVDTool/Program.cs:1-160` [XVDTool/Program.cs:1-160]()

---

# Page: XVDTool CLI

# XVDTool CLI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [XVDTool/Program.cs](XVDTool/Program.cs)
- [xvd_info.md](xvd_info.md)

</details>



The `XVDTool` CLI front-end (`XVDTool/Program.cs`) serves as the primary command-line interface for interacting with Xbox One XVD/XVC packages. It handles command-line option parsing via `NDesk.Options`, initialization of cryptographic keys and configuration directories, target routing (single file, folder scans, or file lists), and executes the data manipulation pipeline (such as decryption, re-signing, hashing, extraction, and mounting).

Sources: `[XVDTool/Program.cs:1-160]()`, `[README.md:1-69]()`

---

## Option Set & Parameter Parsing

The CLI argument parsing is driven by an `NDesk.Options.OptionSet` instance defined in `Program.Main` (`[XVDTool/Program.cs:73-121]()`). It maps short and long option flags to execution flags, file paths, and cryptographic specifiers.

```
                  +-------------------------------------------------+
                  |                  Program.Main                   |
                  |             (XVDTool/Program.cs)                |
                  +-------------------------------------------------+
                                           |
                                           v
                  +-------------------------------------------------+
                  |                 NDesk.Options                   |
                  |                 OptionSet.Parse                 |
                  +-------------------------------------------------+
                         |                 |                 |
                         v                 v                 v
                  +-------------+   +-------------+   +-------------+
                  | Action Flags|   | Key Config  |   | Target Spec |
                  | (-eu, -r, -i|   | (-sk, -odk) |   | (-f, -l, arg)|
                  +-------------+   +-------------+   +-------------+
```

### Supported Parameters

* **Information & Help**: `-h`, `-?`, `--help` (`[XVDTool/Program.cs:74]`), `-i`, `--info` (`[XVDTool/Program.cs:75]`), `-wi`, `--writeinfo` (`[XVDTool/Program.cs:76]`).
* **Mounting**: `-m`, `--mount` (`[XVDTool/Program.cs:79]`), `-um`, `--unmount` (`[XVDTool/Program.cs:80]`), `-mp`, `--mountpoint` (`[XVDTool/Program.cs:81]`).
* **Key Management**: `-lk`, `--listkeys` (`[XVDTool/Program.cs:83]`), `-signfile`, `-odkfile`, `-cikfile` (`[XVDTool/Program.cs:85-87]`), `-sk`, `-odk`, `-cik` (`[XVDTool/Program.cs:89-99]`).
* **Package Modification**: `-r`, `--rehash` (`[XVDTool/Program.cs:103]`), `-rs`, `--resign` (`[XVDTool/Program.cs:104]`), `-eu`, `--decrypt` (`[XVDTool/Program.cs:106]`), `-ee`, `--encrypt` (`[XVDTool/Program.cs:107]`), `-hd`, `--removehash` (`[XVDTool/Program.cs:108]`), `-he`, `--addhash` (`[XVDTool/Program.cs:109]`), `-md`, `--removemdu` (`[XVDTool/Program.cs:110]`), `-ma`, `--addmdu` (`[XVDTool/Program.cs:111]`).
* **Extraction**: `-xe` (`[XVDTool/Program.cs:113]`), `-xu` (`[XVDTool/Program.cs:114]`), `-xv` (`[XVDTool/Program.cs:115]`), `-xi` (`[XVDTool/Program.cs:116]`), `-xf` (`[XVDTool/Program.cs:117]`).
* **Batch Routing**: `-l`, `--filelist` (`[XVDTool/Program.cs:119]`), `-f`, `--folder` (`[XVDTool/Program.cs:120]`).

Sources: `[XVDTool/Program.cs:73-121]()`, `[README.md:19-69]()`

---

## Key Initialization & Configuration Structure

Before executing operations on packages, `XVDTool` ensures that local configuration and key directory structures exist for each member of the `KeyType` enumeration (`[XVDTool/Program.cs:18-26]`).

```
          +-------------------------------------------+
          |           EnsureConfigDirectory           |
          |           (XVDTool/Program.cs)            |
          +-------------------------------------------+
                                |
                                v
          +-------------------------------------------+
          |           Enum.GetNames(KeyType)          |
          +-------------------------------------------+
                     |                |
                     v                v
          +-------------------+ +-------------------+
          |    <base>/Cik     | |    <base>/Odk     | ...
          +-------------------+ +-------------------+
```

The application looks for keys in two main locations:
1. **Global Configuration Directory**: Located in user app data (e.g., `C:\Users\<username>\AppData\Local\xvdtool` on Windows, or `~/.config/xvdtool` on POSIX systems) (`[README.md:119-123]()`).
2. **Local Configuration Directory**: The current working directory of the executable (`[README.md:124]()`).

Subdirectories corresponding to `KeyType` (such as `Cik`, `Odk`, and `XvdSigningKey`) are automatically created if missing (`[XVDTool/Program.cs:18-26]()`, `[README.md:128-131]()`).

Sources: `[XVDTool/Program.cs:18-26]`, `[README.md:117-133]()`

---

## Command Routing Pipeline

The CLI routes execution based on the target inputs provided: a folder scan (`-f`), a file list (`-l`), or a single positional filename argument (`extraArgs`) (`[XVDTool/Program.cs:137]()`).

```
                +---------------------------------------+
                |                Main                   |
                |         (XVDTool/Program.cs)          |
                +---------------------------------------+
                                    |
            +-----------------------+-----------------------+
            |                       |                       |
            v                       v                       v
    +---------------+       +---------------+       +---------------+
    |   listkeys    |       |   folder (-f) |       | filelist (-l) |
    |   (-lk)       |       |               |       |               |
    +---------------+       +---------------+       +---------------+
            |                       |                       |
            +-----------------------+-----------------------+
                                    |
                                    v
                +---------------------------------------+
                |           Single File Target          |
                |           (extraArgs[0])              |
                +---------------------------------------+
                                    |
                                    v
                +---------------------------------------+
                |           XvdFile Pipeline            |
                |     (Info, Decrypt, Rehash, etc.)     |
                +---------------------------------------+
```

### Routing Logic Summary
1. **Key Listing**: If `-lk` is specified, the CLI dumps available keys and their availability hashes, then exits (`[README.md:103]`).
2. **Folder Scan**: If `-f <folder>` is provided, the engine scans the directory for XVD files, processing each through the action pipeline and optionally writing summary reports (`[README.md:66]()`).
3. **File List**: If `-l <filelist>` is provided, it reads line-delimited file paths and processes each entry (`[README.md:65]()`).
4. **Single File**: If a positional argument is passed in `extraArgs`, it targets that individual package file for inspection, modification, extraction, or mounting (`[README.md:20]()`).

Sources: `[XVDTool/Program.cs:137-160]()`, `[README.md:63-69]()`

---

# Page: XBFSTool CLI

# XBFSTool CLI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [XBFSTool/Program.cs](XBFSTool/Program.cs)
- [XBFSTool/XBFSTool.csproj](XBFSTool/XBFSTool.csproj)

</details>



## Purpose and Scope

The `XBFSTool` command-line utility provides administrative and extraction capabilities for Xbox Boot File System (`XBFS`) images and NAND components. Built on top of the core routines provided by `LibXboxOne`, `XBFSTool` enables developers and analysts to inspect container layouts, extract embedded file tables, read cryptographic console and boot capability certificates, and dump raw or processed firmware volumes [XBFSTool/Program.cs:44-79]().

Sources: [XBFSTool/XBFSTool.csproj:1-13](), [XBFSTool/Program.cs:1-82]()

---

## Project Structure & Dependencies

`XBFSTool` is structured as a standalone .NET 8 executable project targeting `net8.0`. It relies on external argument parsing libraries and integrates closely with the shared `LibXboxOne` assembly to perform binary marshalling and filesystem traversal.

* **Target Framework**: `.NET 8.0` (`net8.0`) [XBFSTool/XBFSTool.csproj:5]()
* **CLI Option Parser**: `NDesk.Options.Core` (v1.2.5) for POSIX-compliant command-line option processing [XBFSTool/XBFSTool.csproj:8]()
* **Core Library Reference**: `LibXboxOne` (`..\LibXboxOne\LibXboxOne.csproj`) [XBFSTool/XBFSTool.csproj:11]()

Sources: [XBFSTool/XBFSTool.csproj:1-13]()

---

## Command-Line Interface & Option Set

The entry point of the CLI application is defined in `XBFSTool/Program.cs`. Command-line arguments are parsed using an `OptionSet` container, mapping short and long flags to internal control flags [XBFSTool/Program.cs:12-36]().

```
+-------------------------------------------------------------+
|                     XBFSTool CLI (Main)                     |
|                   [XBFSTool/Program.cs:12]                  |
+-------------------------------------------------------------+
                               |
                               v
+-------------------------------------------------------------+
|                      OptionSet Parser                       |
|                  [XBFSTool/Program.cs:19-24]                |
+-------------------------------------------------------------+
         |                     |                     |
         v                     v                     v
[printHelp / -h]       [printInfo / -i]      [printCertInfo / -c]  [outputFolder / -x]
```

Sources: [XBFSTool/Program.cs:12-36]()

### Supported Arguments

| Flag | Long Flag | Description | Code Variable / Handler |
| :--- | :--- | :--- | :--- |
| `-h`, `-?` | `--help` | Displays usage instructions and available parameters | `printHelp` [XBFSTool/Program.cs:20]() |
| `-i` | `--info` | Prints metadata and layout info about the NAND/XBFS dump | `printInfo` [XBFSTool/Program.cs:21]() |
| `-c` | `--certinfo` | Prints PSP console and boot capability certificate details | `printCertInfo` [XBFSTool/Program.cs:22]() |
| `-x` | `--extract=` | Specifies the output directory for extracted filesystem contents | `outputFolder` [XBFSTool/Program.cs:23]() |

If parsing fails due to an `OptionException`, the tool outputs the error message and reference usage guidelines to the standard error stream before exiting [XBFSTool/Program.cs:27-36]().

Sources: [XBFSTool/Program.cs:19-36]()

---

## Execution Pipeline & Action Routing

Once parameters are parsed and a valid file path is captured from `extraArgs[0]`, `XBFSTool` instantiates an `XbfsFile` instance and invokes its loader [XBFSTool/Program.cs:56-58](). Depending on the flags provided during invocation, the execution pipeline routes through certificate reading, metadata dumping, and payload extraction [XBFSTool/Program.cs:60-79]().

```mermaid
graph TD
    A["Main(string[] args)"] --> B["OptionSet.Parse(args)"]
    B --> C{{"extraArgs.Count > 0?"}}
    C -->|No| D["PrintUsage()"]
    C -->|Yes| E["XbfsFile(filePath)"]
    E --> F["xbfs.Load()"]
    F --> G{{"printCertInfo?"}}
    G -->|Yes| H["xbfs.ReadPspConsoleCertificate() & ReadBootcapCertificate()"]
    H --> I{{"printInfo?"}}
    G -->|No| I
    I -->|Yes| J["xbfs.ToString()"]
    I -->|No| K{{"outputFolder != String.Empty?"}}
    J --> K
    K -->|Yes| L["xbfs.ExtractXbfsData(outputFolder)"]
    K -->|No| M["Exit"]
    L --> M
```
Sources: [XBFSTool/Program.cs:12-81]()

### Pipeline Steps

1. **Initialization**: `XbfsFile` is initialized with the target file path and loaded into memory [XBFSTool/Program.cs:56-58]().
2. **Certificate Extraction (`-c`)**: If requested, `ReadPspConsoleCertificate()` and `ReadBootcapCertificate()` are invoked, printing their string representations or falling back to notification strings if missing [XBFSTool/Program.cs:60-67]().
3. **Information Dump (`-i`)**: The `ToString()` method of `XbfsFile` is invoked to print structural summary data about the XBFS layout [XBFSTool/Program.cs:69-73]().
4. **Filesystem Extraction (`-x`)**: If an output folder is passed, `ExtractXbfsData(outputFolder)` unpacks the embedded file table structures to disk [XBFSTool/Program.cs:75-79]().

Sources: [XBFSTool/Program.cs:56-79]()

---

# Page: DurangoKeyExtractor

# DurangoKeyExtractor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DurangoKeyExtractor/DurangoKeyExtractor.csproj](DurangoKeyExtractor/DurangoKeyExtractor.csproj)
- [DurangoKeyExtractor/Extractor.cs](DurangoKeyExtractor/Extractor.cs)
- [DurangoKeyExtractor/Program.cs](DurangoKeyExtractor/Program.cs)
- [LibXboxOne/Common.cs](LibXboxOne/Common.cs)

</details>



## Purpose and Scope

`DurangoKeyExtractor` is a command-line utility designed to scan raw binary files (such as executables, system images, or firmware dumps) for embedded Xbox One (Durango) cryptographic keys. By iterating through binary payloads and matching SHA-256 hashes against known key signatures defined in `LibXboxOne`, the tool automatically identifies, extracts, and serializes cryptographic assets—including XVD signing keys, Content Integrity Keys (CIK), and Operator Deployment Keys (ODK).

Sources:
- `[DurangoKeyExtractor/DurangoKeyExtractor.csproj:1-13]()`
- `[DurangoKeyExtractor/Program.cs:1-82]()`
- `[DurangoKeyExtractor/Extractor.cs:1-154]()`

---

## Project Structure & Dependencies

The project targets .NET 8 (`net8.0`) as an executable application (`OutputType` set to `Exe`) and relies on `NDesk.Options.Core` for command-line parsing, alongside a project reference to `LibXboxOne` for core cryptographic key registries and hash utilities.

```mermaid
graph TD
    A["DurangoKeyExtractor.csproj"] -->|"References NuGet"| B["NDesk.Options.Core"]
    A -->|"Project Reference"| C["LibXboxOne.csproj"]
```
Sources:
- `[DurangoKeyExtractor/DurangoKeyExtractor.csproj:1-13]()`

---

## CLI Entry Point & Argument Parsing (`Program.cs`)

The application entry point is located in `Program.Main(string[] args)` [DurangoKeyExtractor/Program.cs:12](). It uses `NDesk.Options.OptionSet` [DurangoKeyExtractor/Program.cs:17-21]() to handle input flags:
- `-h`, `-?`, `--help`: Prints usage information and option descriptions.
- `-o`, `--output`: Specifies the destination directory for extracted keys (defaulting to a local `extracted` directory inside the base execution path).

If parsing fails or required parameters (such as the target `filepath`) are missing, it outputs usage instructions and exits. Otherwise, it instantiates `KeyExtractor` and initiates the scanning pipeline [DurangoKeyExtractor/Program.cs:61-80]().

```mermaid
graph TD
    A["Program.Main(string[] args)"] -->|"Parse args via OptionSet"| B{{"Valid Arguments?"}}
    B -->|No / Help| C["Print Usage & Exit"]
    B -->|Yes| D["KeyExtractor(string filePath)"]
    D -->|"Call"| E["KeyExtractor.PullKeysFromFile()"]
    E -->|Found > 0| F["KeyExtractor.SaveFoundKeys(string outputFolder)"]
    E -->|Found == 0| G["Print No Keys Found"]
```
Sources:
- `[DurangoKeyExtractor/Program.cs:1-82]()`
- `[LibXboxOne/Common.cs:1-13]()`

---

## Key Extraction & Scanning Logic (`Extractor.cs`)

The core extraction mechanism resides in the `KeyExtractor` class [DurangoKeyExtractor/Extractor.cs:8-154](). 

### File Validation & Initialization
Upon construction, `KeyExtractor` checks if the target file exists on disk, throwing an `InvalidOperationException` if verification fails [DurangoKeyExtractor/Extractor.cs:12-18]().

### Byte-by-Byte Scanning Loop
The `PullKeysFromFile()` method reads the entire binary file into a byte array (`exeData`) and iterates through it byte-by-byte (up to `exeData.Length - 32`) [DurangoKeyExtractor/Extractor.cs:22-25](). At each offset `i`:
1. It computes a 32-byte SHA-256 hash using `HashUtils.ComputeSha256(exeData, i, 32)` [DurangoKeyExtractor/Extractor.cs:27]().
2. It evaluates three separate dictionaries of known keys from `LibXboxOne.Keys.DurangoKeys`:
   - **XVD Signing Keys**: Checks matching data size and secondary hash verification against `DurangoKeys.GetAllXvdSigningKeys()` [DurangoKeyExtractor/Extractor.cs:29-51]().
   - **Operator Deployment Keys (ODK)**: Compares 32-byte hashes against `DurangoKeys.GetAllODK()` [DurangoKeyExtractor/Extractor.cs:53-71]().
   - **Content Integrity Keys (CIK)**: Matches hashes against `DurangoKeys.GetAllCIK()`, constructing a combined 48-byte key block containing the 16-byte `Guid` key ID and key payload [DurangoKeyExtractor/Extractor.cs:73-92]().

```mermaid
graph TD
    A["KeyExtractor.PullKeysFromFile()"] -->|"Read All Bytes"| B["For i = 0 to Length - 32"]
    B --> C["HashUtils.ComputeSha256()"]
    C --> D{{"Match Type"}}
    D -->|XVD Signing Keys| E["DurangoKeys.LoadSignKey()"]
    D -->|ODK Keys| F["DurangoKeys.LoadOdkKey()"]
    D -->|CIK Keys| G["DurangoKeys.LoadCikKeys()"]
```
Sources:
- `[DurangoKeyExtractor/Extractor.cs:8-96]()`

---

## Persistence & File Serialization (`SaveFoundKeys`)

Once keys are identified and loaded into the `DurangoKeys` repository, `SaveFoundKeys(string destinationDirectory)` serializes them to disk [DurangoKeyExtractor/Extractor.cs:98-153]().

The method dynamically generates subdirectories based on the `KeyType` enumeration (`XvdSigningKey`, `Odk`, `Cik`) [DurangoKeyExtractor/Extractor.cs:102-109]() and writes out discovered assets:
- **XVD Signing Keys**: Saved as `.rsa` blobs under the `XvdSigningKey` directory [DurangoKeyExtractor/Extractor.cs:112-121]().
- **Operator Deployment Keys**: Saved as `.odk` files under the `Odk` directory [DurangoKeyExtractor/Extractor.cs:123-133]().
- **Content Integrity Keys**: Assembles a 48-byte buffer combining the 16-byte GUID and 32-byte key data, saving them as `.cik` files under the `Cik` directory [DurangoKeyExtractor/Extractor.cs:135-150]().

Sources:
- `[DurangoKeyExtractor/Extractor.cs:98-154]()`

---

# Page: Shared Utilities & Infrastructure

# Shared Utilities & Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LibXboxOne/Shared.cs](LibXboxOne/Shared.cs)

</details>



## Purpose & Scope

The Shared Utilities & Infrastructure layer provides cross-cutting helper functions, native OS interop bindings, streaming I/O wrappers, the automated test suite, and continuous integration workflows for `xvdtool`. These components unify binary manipulation, cryptographic testing, and build automation across the `LibXboxOne` core library and command-line interfaces.

For deeper technical specifications, see the child pages below:
- **[Shared Helpers](#7.1)** — Byte-struct marshalling, binary stream helpers, hex utilities, and path management in `LibXboxOne/Shared.cs`.
- **[Test Suite](#7.2)** — xUnit project structure, `ResourcesProvider`, and verification tests for `XvdFile`, `XbfsFile`, `AesXts`, and `HashUtils`.
- **[CI/CD & Release](#7.3)** — GitHub Actions build pipelines, GitVersion integration, release publishing, and repository configuration files.

---

```mermaid
graph TD
    sub:Infrastructure["Infrastructure & Utilities Layer"]
    sub:Shared["Shared Helpers LibXboxOne/Shared.cs"]
    sub:Test["Test Suite xUnit Project"]
    sub:CI["CI/CD GitHub Actions build.yml"]

    sub:Infrastructure --> sub:Shared
    sub:Infrastructure --> sub:Test
    sub:Infrastructure --> sub:CI

    sub:Shared -->|"Provides Natives & IO"| Code1["LibXboxOne.Natives & LibXboxOne.IO"]
    sub:Test -->|"Verifies Engines"| Code2["LibXboxOne.Tests"]
    sub:CI -->|"Automates Build"| Code3["GitVersion & dotnet publish"]

    click sub:Shared href "#7.1"
    click sub:Test href "#7.2"
    click sub:CI href "#7.3"
```
*Sources: [LibXboxOne/Shared.cs:1-187]()*, *[LibXboxOne/Shared.cs:9-63]()*, *[LibXboxOne/Shared.cs:65-166]()*

---

## 7.1 Shared Helpers

The core library establishes common primitives for stream management, native dynamic library bindings, and utility functions in `LibXboxOne/Shared.cs`. The `Natives` class provides P/Invoke declarations for `xsapi.dll` volume-mounting operations such as `XvdMount` and `XvdOpenAdapter` [LibXboxOne/Shared.cs:9-63](). Concurrently, the `IO` helper class wraps `BinaryReader`, `BinaryWriter`, and `Stream` to simplify sequential and random-access binary parsing, including stream reallocation helpers like `AddBytes` and `DeleteBytes` [LibXboxOne/Shared.cs:65-166]().

For detailed information on byte-struct marshalling, structure conversion templates, hex formatters, and configuration directory resolution, refer to **Shared Helpers** (Child Page).

```mermaid
graph TD
    sub:SharedHelpers["Shared Helpers Architecture"]
    sub:Natives["Native Interop Natives Class"]
    sub:IOStream["Binary Stream Helper IO Class"]
    sub:Utils["File & Hex Utilities Shared Class"]

    sub:SharedHelpers --> sub:Natives
    sub:SharedHelpers --> sub:IOStream
    sub:SharedHelpers --> sub:Utils

    sub:Natives -->|"P/Invoke xsapi.dll"| CodeNatives["LibXboxOne.Natives"]
    sub:IOStream -->|"Wraps BinaryReader & BinaryWriter"| CodeIO["LibXboxOne.IO"]
    sub:Utils -->|"Resolves Paths"| CodeShared["LibXboxOne.Shared"]
```
*Sources: [LibXboxOne/Shared.cs:9-63](), [LibXboxOne/Shared.cs:65-166](), [LibXboxOne/Shared.cs:167-187]()*

---

## 7.2 Test Suite

The verification infrastructure utilizes xUnit to validate container parsing, hash tree validation, XBFS file tables, and AES-XTS cryptographic block transforms. Test resources (such as test RSA keys, encrypted data blobs, and sample headers) are managed through a centralized `ResourcesProvider` to ensure reproducible test runs across environments.

For detailed breakdown of unit tests, cryptographic vector verification, and asset loading mechanisms, refer to **Test Suite** (Child Page).

---

## 7.3 CI/CD & Release

Automation and release workflows are governed by GitHub Actions configurations (`build.yml`), which handle multi-platform builds, dependency restoration, test execution via `dotnet test`, versioning through GitVersion, and artifact bundling. Repository hygiene is maintained via standard `.gitignore` rules and licensing files.

For complete workflow steps, artifact publishing scripts, and project settings, refer to **CI/CD & Release** (Child Page).

---

# Page: Shared Helpers

# Shared Helpers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LibXboxOne.Tests/DurangoKeysTests.cs](LibXboxOne.Tests/DurangoKeysTests.cs)
- [LibXboxOne/AppDirs.cs](LibXboxOne/AppDirs.cs)
- [LibXboxOne/Crypto/BCryptRsaImport.cs](LibXboxOne/Crypto/BCryptRsaImport.cs)
- [LibXboxOne/Keys/KeyType.cs](LibXboxOne/Keys/KeyType.cs)
- [LibXboxOne/Shared.cs](LibXboxOne/Shared.cs)

</details>



## Purpose and Scope

This page documents the foundational utility infrastructure provided by the `LibXboxOne` library (`[LibXboxOne/Shared.cs]()`, `[LibXboxOne/AppDirs.cs]()`). These helpers provide cross-platform configuration path resolution, stream-based binary serialization, byte-struct marshalling, and native P/Invoke bindings for XVD mounting and adapter management.

---

## 1. Stream Manipulation and Binary IO (`IO`)

The `IO` class (`[LibXboxOne/Shared.cs:65-166]`) wraps standard .NET `Stream`, `BinaryReader`, and `BinaryWriter` instances to simplify binary parsing and support structural stream editing operations.

### Key Capabilities
* **Automatic Initialization**: Initializes reader and writer wrappers around file paths or existing streams (`[LibXboxOne/Shared.cs:71-87]()`).
* **Dynamic Space Allocation (`AddBytes`)**: Shifts data forward in a stream to insert new uninitialized space in blocks (`[LibXboxOne/Shared.cs:96-129]()`).
* **Data Removal (`DeleteBytes`)**: Shifts subsequent stream data backward to truncate or remove a specific byte range (`[LibXboxOne/Shared.cs:131-159]()`).

```mermaid
graph TD
    sub:IO["IO Stream Manager (LibXboxOne/Shared.cs)"] --> Stream["Stream BaseStream"]
    sub:IO --> Reader["BinaryReader Reader"]
    sub:IO --> Writer["BinaryWriter Writer"]
    Stream --> AddBytes["AddBytes(long numBytes)"]
    Stream --> DeleteBytes["DeleteBytes(long numBytes)"]

    sub:IO --> CodeEntity["Class: LibXboxOne.IO"]
    Stream --> CodeEntity
    
    style sub:IO fill:none,stroke:#000,stroke-width:1px
```
*Figure 1: `IO` class structural composition mapping.*

Sources: `[LibXboxOne/Shared.cs:65-166]()`

---

## 2. Cross-Platform Configuration Paths (`AppDirs`)

The `AppDirs` static class (`[LibXboxOne/AppDirs.cs:7-53]`) handles platform-agnostic application directory resolution to locate configuration files, keys, and metadata across Windows, macOS, and Linux systems.

### Resolution Logic
* **Windows**: Resolves to `Environment.SpecialFolder.LocalApplicationData` (`C:\Users\<username>\AppData\Local`) (`[LibXboxOne/AppDirs.cs:12-19]()`).
* **macOS**: Resolves to `Environment.SpecialFolder.ApplicationData` (`/Users/<username>/.config`) (`[LibXboxOne/AppDirs.cs:20-27]()`).
* **Linux / Other**: Falls back to `Environment.SpecialFolder.UserProfile` combined with `.config` (`/home/<username>/.config`) (`[LibXboxOne/AppDirs.cs:28-40]()`).

```mermaid
graph TD
    AppDirs["AppDirs.GetApplicationConfigDirectory(string appName)"] --> CheckOS{"OS Platform?"}
    CheckOS -->|Windows| Win["Environment.SpecialFolder.LocalApplicationData"]
    CheckOS -->|macOS| Mac["Environment.SpecialFolder.ApplicationData"]
    CheckOS -->|Linux| Lin["UserProfile/.config"]
    Win --> Result["Path.Combine(baseDir, appName)"]
    Mac --> Result
    Lin --> Result

    style AppDirs fill:none,stroke:#000,stroke-width:1px
```
*Figure 2: Configuration directory path resolution logic.*

Sources: `[LibXboxOne/AppDirs.cs:7-53]()`

---

## 3. Native P/Invoke Interoperability (`Natives`)

The `Natives` class (`[LibXboxOne/Shared.cs:9-63]`) exposes unmanaged exports from `xsapi.dll` and `kernel32.dll` to support direct XVD virtual disk mounting, unmounting, and adapter management.

### Functions Exposed
* **XVD Mounting**: `XvdMount`, `XvdMountContentType`, and `XvdVmMount` for attaching virtual hard disk containers (`[LibXboxOne/Shared.cs:11-37]()`).
* **XVD Unmounting**: `XvdUnmountDiskNumber`, `XvdUnmountFile`, and `XvdVmUnmountFile` for cleanly detaching disks (`[LibXboxOne/Shared.cs:40-50]()`).
* **Adapter Control**: `XvdOpenAdapter` and `XvdCloseAdapter` for managing communication with the XVD driver subsystem (`[LibXboxOne/Shared.cs:52-56]()`).
* **Device Control**: `DeviceIoControl` from `kernel32.dll` for low-level device operations (`[LibXboxOne/Shared.cs:58-62]()`).

```mermaid
graph TD
    Natives["Class: LibXboxOne.Natives"] --> XSAPI["xsapi.dll Exports"]
    Natives --> KERNEL["kernel32.dll Exports"]
    
    XSAPI --> XvdMount["XvdMount / XvdVmMount"]
    XSAPI --> XvdUnmount["XvdUnmountFile / XvdUnmountDiskNumber"]
    XSAPI --> XvdAdapter["XvdOpenAdapter / XvdCloseAdapter"]
    
    KERNEL --> DeviceIoControl["DeviceIoControl"]

    style Natives fill:none,stroke:#000,stroke-width:1px
```
*Figure 3: P/Invoke native integration architecture.*

Sources: `[LibXboxOne/Shared.cs:9-63]()`

---

# Page: Test Suite

# Test Suite

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LibXboxOne.Tests/LibXboxOne.Tests.csproj](LibXboxOne.Tests/LibXboxOne.Tests.csproj)
- [LibXboxOne.Tests/Resources/DataBlobs/xbfs_header.bin](LibXboxOne.Tests/Resources/DataBlobs/xbfs_header.bin)
- [LibXboxOne.Tests/ResourcesProvider.cs](LibXboxOne.Tests/ResourcesProvider.cs)
- [LibXboxOne.Tests/XbfsTests.cs](LibXboxOne.Tests/XbfsTests.cs)
- [LibXboxOne.Tests/XvdFileTests.cs](LibXboxOne.Tests/XvdFileTests.cs)

</details>



The `LibXboxOne.Tests` project serves as the automated verification suite for the `LibXboxOne` core library. Built on the xunit testing framework and targeting .NET 8.0, the test suite exercises structural parsing, integrity checking, encryption/decryption routines, and filesystem layout validations for Xbox One container formats (XVD and XBFS).

Sources: `LibXboxOne.Tests/LibXboxOne.Tests.csproj:1-20` [LibXboxOne.Tests/LibXboxOne.Tests.csproj]()

---

## xUnit Project Setup & Configuration

The test project is structured as a standard non-packable, non-publishable unit test library configured via `LibXboxOne.Tests.csproj`. It relies on xUnit version 2.5.0 alongside the Visual Studio test runner and Microsoft Test SDK integration.

```xml
<Project Sdk="Microsoft.NET.Sdk">
  <PropertyGroup>
    <TargetFramework>net8.0</TargetFramework>
    <IsTestProject>true</IsTestProject>
    <IsPackable>false</IsPackable>
    <IsPublishable>false</IsPublishable>
  </PropertyGroup>
  <ItemGroup>
    <PackageReference Include="xunit" Version="2.5.0" />
    <PackageReference Include="xunit.runner.visualstudio" Version="2.5.0" />
    <PackageReference Include="Microsoft.NET.Test.Sdk" Version="17.7.1" />
  </ItemGroup>
  <ItemGroup>
    <ProjectReference Include="..\LibXboxOne\LibXboxOne.csproj" />
  </ItemGroup>
</Project>
```

Sources: `LibXboxOne.Tests/LibXboxOne.Tests.csproj:1-20` [LibXboxOne.Tests/LibXboxOne.Tests.csproj]()

---

## ResourcesProvider & Test Assets

To support unit tests requiring raw binary payloads, cryptographic keys, and structured file headers, `LibXboxOne` implements the `ResourcesProvider` utility class. This helper resolves file assets relative to the test execution base directory (`AppDomain.CurrentDomain.BaseDirectory`) under a centralized `Resources` folder structure categorized by `ResourceType`.

### Resource Categories & Methods

The `ResourceType` enumeration defines distinct asset storage subdirectories:

| `ResourceType` Member | Target Subdirectory | Typical Contents |
| :--- | :--- | :--- |
| `RsaKeys` | `Resources/RsaKeys` | RSA public/private key blobs |
| `AesKeys` | `Resources/AesKeys` | CIK, ODK, and AES keys |
| `Rc4Keys` | `Resources/Rc4Keys` | RC4 configuration keys |
| `DataBlobs` | `Resources/DataBlobs` | Raw binary headers (e.g., `xbfs_header.bin`) |
| `TestFiles` | `Resources/TestFiles` | Miniature sample containers |
| `Misc` | `Resources/Misc` | Miscellaneous test payloads |

`ResourcesProvider` provides synchronous and asynchronous file-loading methods:

```csharp
public class ResourcesProvider
{
    static readonly string ResourcePath = Path.Combine(AppDomain.CurrentDomain.BaseDirectory, "../../../Resources");

    public static byte[] GetBytes(string fileName, ResourceType type = ResourceType.Misc) { ... }
    public static async Task<byte[]> GetBytesAsync(string fileName, ResourceType type = ResourceType.Misc) { ... }
    public static string GetString(string fileName, ResourceType type = ResourceType.Misc) { ... }
}
```

Sources: `LibXboxOne.Tests/ResourcesProvider.cs:1-56` [LibXboxOne.Tests/ResourcesProvider.cs]()

---

## XvdFile & Cryptographic Test Suite

The `XvdFileTests` class validates the full lifecycle of Xbox Virtual Disk (`XvdFile`) instances, covering header loading, data integrity verification trees, decryption, re-encryption, and hash validation.

### Key Test Cases

*   `Dev_Signed_ValidHash_Test`: Loads a development-signed XVD image and verifies that `HashTreeValid` and `DataHashTreeValid` evaluate to `true` [LibXboxOne.Tests/XvdFileTests.cs:8-23]().
*   `Dev_Signed_InvalidHashTree_Test`: Validates that corrupted primary hash trees correctly fail validation (`HashTreeValid == false`) [LibXboxOne.Tests/XvdFileTests.cs:25-39]().
*   `Dev_Signed_InvalidDataHashTree_Test`: Confirms that data hash tree anomalies are detected by `VerifyDataHashTree()` [LibXboxOne.Tests/XvdFileTests.cs:41-56]().
*   `Dev_Signed_XVC_Decrypt_Test`: Decrypts a sample container, verifies structural integrity, validates filesystem magic bytes (`NTFS`), and checks resulting SHA-256 hashes against a known-good reference file [LibXboxOne.Tests/XvdFileTests.cs:59-103]().
*   `Dev_Signed_XVC_Encrypt_Test`: Re-encrypts a decrypted image and compares the resulting binary hash against the original source [LibXboxOne.Tests/XvdFileTests.cs:106-144]().

Note that many complex data integration tests are marked with `[Fact(Skip="Relies on xvd data blob")]` because they require multi-gigabyte external XVD binary blobs that are excluded from public source repositories.

Sources: `LibXboxOne.Tests/XvdFileTests.cs:1-184` [LibXboxOne.Tests/XvdFileTests.cs]()

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        TestRunner["xUnit Test Runner"] -->|Executes| XvdTests["XVD File Integrity Tests"]
        XvdTests -->|Loads Container| XvdContainer["Encrypted XVD Image File"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        XvdTests -->|Calls| XvdFileLoad["XvdFile.Load()"]
        XvdFileLoad -->|Validates Tree| HashUtilsVerify["HashUtils.VerifyHashTree()"]
        HashUtilsVerify -->|Decrypts Blocks| AesXtsDecrypt["AesXts.Decrypt()"]
    end

    XvdContainer -.-> XvdFileLoad

  classDef default fill:#FFFFFF,stroke:#000000,stroke-width:1px;
```

Sources: `LibXboxOne.Tests/XvdFileTests.cs:1-184`, `LibXboxOne.Tests/ResourcesProvider.cs:1-56` [LibXboxOne.Tests/XvdFileTests.cs:1-184](), [LibXboxOne.Tests/ResourcesProvider.cs:1-56]()

---

## XBFS & Subsystem Tests

The `XbfsTests` class validates Xbox Boot File System (`XBFS`) header parsing, hash recalculation, and out-of-bounds boundary safety without requiring large external binary dependencies. It directly utilizes embedded binary assets via `ResourcesProvider`.

### Test Implementations

*   `TestXbfsHeaderParsing`: Loads `xbfs_header.bin` from `ResourceType.DataBlobs`, marshals it into an `XbfsHeader` struct using `Shared.BytesToStruct<T>()`, and asserts version fields, format correctness, and initial hash validity [LibXboxOne.Tests/XbfsTests.cs:8-27]().
*   `TestXbfsHeaderRehash`: Mutates a file block count within an XBFS entry, asserts that `IsHashValid` becomes `false`, invokes `header.Rehash()`, and confirms that hash validity is restored [LibXboxOne.Tests/XbfsTests.cs:29-39]().
*   `TestXbfsOutOfBounds`: Injects an out-of-bounds file entry beyond the bounds of `XbfsFilenames` and ensures string formatting routines (`header.ToString()`) handle unknown filenames gracefully [LibXboxOne.Tests/XbfsTests.cs:41-55]().

Sources: `LibXboxOne.Tests/XbfsTests.cs:1-55`, `LibXboxOne.Tests/Resources/DataBlobs/xbfs_header.bin:1-3` [LibXboxOne.Tests/XbfsTests.cs:1-55](), [LibXboxOne.Tests/Resources/DataBlobs/xbfs_header.bin:1-3]()

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        XBFSExecution["XBFS Unit Tests"] -->|Requests Header Asset| AssetLoader["ResourcesProvider.GetBytes"]
        AssetLoader -->|Reads Binary File| BinaryBlob["xbfs_header.bin"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        BinaryBlob -->|Passed to Marshaller| SharedBytes["Shared.BytesToStruct<XbfsHeader>"]
        SharedBytes -->|Yields Struct| XbfsHeaderObj["LibXboxOne.Nand.XbfsHeader"]
        XbfsHeaderObj -->|Evaluates Integrity| HeaderIsValid["XbfsHeader.IsValid"]
        XbfsHeaderObj -->|Recalculates Hashes| HeaderRehash["XbfsHeader.Rehash()"]
    end

  classDef default fill:#FFFFFF,stroke:#000000,stroke-width:1px;
```

Sources: `LibXboxOne.Tests/XbfsTests.cs:1-55`, `LibXboxOne.Tests/ResourcesProvider.cs:17-29` [LibXboxOne.Tests/XbfsTests.cs:1-55](), [LibXboxOne.Tests/ResourcesProvider.cs:17-29]()

---

# Page: CI/CD & Release

# CI/CD & Release

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.gitignore](.gitignore)
- [LICENSE](LICENSE)

</details>



## Purpose and Scope
This page details the continuous integration, continuous deployment (CI/CD), and release infrastructure for `xvdtool`. It covers the GitHub Actions workflow definition (`build.yml`), versioning via GitVersion, build, test, and publish procedures, artifact packaging, release automation upon tagging, repository exclusion configuration (`.gitignore`), and the project's licensing terms (`LICENSE`).

---

## 1. GitHub Actions Build Workflow (`build.yml`)

The CI/CD pipeline is defined in `[.github/workflows/build.yml]()` and runs on `ubuntu-latest` for pushes and pull requests. It is structured into three interdependent jobs: `prepare`, `build_and_test`, and `create_release`.

### Workflow Job Structure

```mermaid
graph TD
    sub:prepare["prepare (.github/workflows/build.yml:6-24)"]
    sub:build["build_and_test (.github/workflows/build.yml:25-52)"]
    sub:release["create_release (.github/workflows/build.yml:53-71)"]

    sub:prepare -->|"outputs: SemVer, ShortSha, AssemblySemVer"| sub:build
    sub:build -->|"uploads artifact (XVDTool-...)"| sub:release
    
    classDef default font-family:monospace;
```
*Sources: [.github/workflows/build.yml:1-70]()*

### Job Details

1. **`prepare` Job** (`[.github/workflows/build.yml:6-24]()`):
   - Checks out the repository with full history (`fetch-depth: 0`) to allow GitVersion to accurately compute semantic versions (`[.github/workflows/build.yml:14-16]()`).
   - Sets up GitVersion via `gittools/actions/gitversion/setup` (`[.github/workflows/build.yml:17-20]`).
   - Executes GitVersion (`[.github/workflows/build.yml:21-24]()`) to expose version metadata (`assemblySemFileVer`, `assemblySemVer`, `semVer`, `shortSha`) as job outputs (`[.github/workflows/build.yml:8-12]()`).

2. **`build_and_test` Job** (`[.github/workflows/build.yml:25-52]()`):
   - Depends on `prepare` (`[.github/workflows/build.yml:29]()`).
   - Sets up .NET 8 SDK (`[.github/workflows/build.yml:31-33]()`).
   - Builds the solution in `Release` configuration (`dotnet build -c Release`, `[.github/workflows/build.yml:35-36]()`).
   - Executes the unit test suite (`dotnet test --no-restore`, `[.github/workflows/build.yml:37-38]()`).
   - Publishes binaries to the `release` directory, injecting GitVersion semantic versioning properties into assembly attributes (`[.github/workflows/build.yml:39-40]()`).
   - Copies documentation (`README.md`, `xvd_info.md`, `CHANGELOG.md`) into the release folder and generates a dynamic artifact name based on semantic version and short commit hash (`[.github/workflows/build.yml:41-45]()`).
   - Uploads the release artifact using `actions/upload-artifact@v4` (`[.github/workflows/build.yml:46-51]()`).

3. **`create_release` Job** (`[.github/workflows/build.yml:53-70]()`):
   - Runs only on pushes where the reference starts with `refs/tags` (`[.github/workflows/build.yml:56]()`).
   - Depends on both `prepare` and `build_and_test` (`[.github/workflows/build.yml:55]()`).
   - Downloads built artifacts (`[.github/workflows/build.yml:58-59]()`), packages them into a `.zip` archive (`[.github/workflows/build.yml:60-61]()`), and publishes a GitHub Release using `softprops/action-gh-release@v2` (`[.github/workflows/build.yml:62-70]()`).

---

## 2. Versioning Strategy

Version generation is fully automated via **GitVersion**, which inspects git tags, branches, and commit history to derive semantic versioning properties. 

These properties are passed directly to the `dotnet publish` command via MSBuild properties (`[.github/workflows/build.yml:40]()`):
- `/p:AssemblyVersion=${{ steps.gitversion.outputs.assemblySemFileVer }}`
- `/p:FileVersion=${{ steps.gitversion.outputs.assemblySemFileVer }}`
- `/p:InformationalVersion=${{ steps.gitversion.outputs.SemVer }}-${{ steps.gitversion.outputs.ShortSha }}`

---

## 3. Repository Ignore Rules (`.gitignore`)

The repository uses a standard Visual Studio/CLI ignore file [.gitignore]() tailored for .NET development. Key ignored patterns include:
- **Build Outputs:** `[Dd]ebug/`, `[Rr]elease/`, `bin/`, `obj/`, `artifacts/` (`[.gitignore:19-30]`, `[.gitignore:60]()`)
- **User-Specific & IDE Files:** `.vs/`, `*.user`, `*.suo`, `.idea/` (`[.gitignore:7-8]`, `[.gitignore:34]`, `[.gitignore:300]()`)
- **NuGet & Package Files:** `packages/`, `*.nupkg` (`[.gitignore:187-189]()`)
- **Binary Logs & Test Results:** `*.binlog`, `TestResult.xml` (`[.gitignore:47]`, `[.gitignore:333]()`)

---

## 4. Licensing (`LICENSE`)

The project is licensed under the **GNU General Public License v2.0 (GPLv2)** as specified in the root [LICENSE]() file. This ensures that any derivative works or redistributions of `xvdtool` must also be open-source under the same terms.

---
Sources:
- `[.github/workflows/build.yml]()`
- `[.gitignore]()`
- `[LICENSE]()`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LibXboxOne/Keys/DurangoKeys.cs](LibXboxOne/Keys/DurangoKeys.cs)
- [LibXboxOne/Keys/KeyEntry.cs](LibXboxOne/Keys/KeyEntry.cs)
- [LibXboxOne/XVD/XVDFile.cs](LibXboxOne/XVD/XVDFile.cs)
- [LibXboxOne/XVD/XVDStructs.cs](LibXboxOne/XVD/XVDStructs.cs)
- [LibXboxOne/XVD/XvcRegionId.cs](LibXboxOne/XVD/XvcRegionId.cs)
- [README.md](README.md)
- [xvd_info.md](xvd_info.md)

</details>



This page serves as a technical glossary for the `xvdtool` codebase (`https://github.com/emoose/xvdtool`), defining core terminology, acronyms, data structures, and cryptographic components used across the `LibXboxOne` library and command-line interfaces. Each entry connects conceptual terminology to code entities and implementation files.

---

## Terminology & Acronyms

### XVD (Xbox Virtual Disk)
* **Definition:** A secured, block-structured container format used by the Xbox One operating system to store system images, app packages, and data partitions (similar to Xbox 360 STFS packages).
* **Code Entities:** Managed via `LibXboxOne.XvdFile` (`LibXboxOne/XVD/XVDFile.cs:13-1255`) and represented by header structures like `XvdHeader` (`LibXboxOne/XVD/XVDStructs.cs:10-112`).
* **Sources:** `LibXboxOne/XVD/XVDFile.cs:13-1255`, `LibXboxOne/XVD/XVDStructs.cs:10-112`, `README.md:8`, `xvd_info.md:1-5`

### XVC (Xbox Virtual Container / Content)
* **Definition:** A modified variant of the XVD format utilized specifically for distributing and storing game titles and downloadable content (DLC). XVC files incorporate an unencrypted XVC descriptor, region specifiers, update segments, and chunk-based or region-based encryption.
* **Code Entities:** `XvdFile.IsXvcFile` (`LibXboxOne/XVD/XVDFile.cs:80-80`), `XvcInfo`, `XvcRegionHeader`, `XvcUpdateSegment`, `XvcRegionSpecifier` (`LibXboxOne/XVD/XVDFile.cs:44-48`).
* **Sources:** `LibXboxOne/XVD/XVDFile.cs:44-80`, `README.md:8`, `xvd_info.md:2-12`

### CIK (Content Instance Key)
* **Definition:** A 256-bit AES cryptographic key used to encrypt and decrypt the actual filesystem data blocks inside an XVD/XVC package. In non-XVC packages, the CIK is stored encrypted in the header (`XvdHeader.KeyMaterial`) and unwrapped using the ODK. In XVC packages, it corresponds to a specific GUID-indexed key entry.
* **Code Entities:** `DurangoKeys.TestCIK` (`LibXboxOne/Keys/DurangoKeys.cs:10-10`), `DurangoKeys.CikStorage` (`LibXboxOne/Keys/DurangoKeys.cs:24-28`), `XvdFile` CIK decryption routines.
* **Sources:** `LibXboxOne/XVD/XVDStructs.cs:58-62`, `LibXboxOne/Keys/DurangoKeys.cs:10-28`, `README.md:73-75`, `xvd_info.md:43-44`

### ODK (Offline Distribution Key)
* **Definition:** A 256-bit cryptographic key used offline by development kits or software tools to decrypt the encrypted CIK stored within an XVD package header.
* **Code Entities:** `OdkIndex` enum, `DurangoKeys.OdkStorage` (`LibXboxOne/Keys/DurangoKeys.cs:20-22`), `DurangoKeyEntry` (`LibXboxOne/Keys/KeyEntry.cs:17-56`).
* **Sources:** `LibXboxOne/Keys/DurangoKeys.cs:20-22`, `README.md:71-72`, `xvd_info.md:45-46`

### MDU (Mutable Data Unit / Mutable Data Area)
* **Definition:** An optional, writable region within an XVD package positioned after the embedded XVD and before the hash tree, used for storing persistent dynamic data or metadata modifications.
* **Code Entities:** `XvdFile.MduOffset` (`LibXboxOne/XVD/XVDFile.cs:92-93`), `XvdHeader.MutableDataPageCount` (`LibXboxOne/XVD/XVDStructs.cs:91-91`), `XvdFile.MutableDataLength` (`LibXboxOne/XVD/XVDStructs.cs:114-114`).
* **Sources:** `LibXboxOne/XVD/XVDFile.cs:92-93`, `LibXboxOne/XVD/XVDStructs.cs:91-114`, `README.md:52`

### BAT (Block Allocation Table)
* **Definition:** An allocation table structure found within dynamic/sparse XVD or XVC packages that maps virtual disk blocks to physical block offsets within the data region.
* **Code Entities:** `XvdFile.ReadBat(ulong requestedBlock)` (`LibXboxOne/XVD/XVDFile.cs:142-154`).
* **Sources:** `LibXboxOne/XVD/XVDFile.cs:142-154`

### PDUID / VDUID
* **Definition:** Identifiers embedded within XVD headers. `PDUID` represents the Package/Build ID (changing with every compilation), while `VDUID` represents the Volume/Drive or Content ID.
* **Code Entities:** `XvdHeader.PDUID` (`LibXboxOne/XVD/XVDStructs.cs:173-173`), `XvdHeader.VDUID` (`LibXboxOne/XVD/XVDStructs.cs:24-24`).
* **Sources:** `LibXboxOne/XVD/XVDStructs.cs:24-73`

### XBFS (Xbox Boot File System)
* **Definition:** The specialized filesystem format used inside Xbox One NAND flash memory and firmware containers to store early boot binaries, configuration files, and system modules.
* **Code Entities:** `XbfsFile`, `XbfsHeader`, `XbfsEntry` parser implementations across the codebase.
* **Sources:** `README.md:15-16`

### PSP (Platform Security Processor)
* **Definition:** A hardware security co-processor embedded on the Xbox One CPU die running custom firmware to manage secure key slots, cryptographic operations, and hardware-enforced un-wrapping (accessed via the host driver `psp.sys`).
* **Sources:** `xvd_info.md:33-38`

### Hash Tree
* **Definition:** A multi-level hierarchical tree of SHA-256 cryptographic hashes verifying the integrity of underlying data blocks. The root hash (`TopHashBlockHash`) is stored directly in the `XvdHeader`.
* **Code Entities:** `XvdFile.HashTreeOffset` (`LibXboxOne/XVD/XVDFile.cs:95-95`), `XvdFile.HashTreePageCount` (`LibXboxOne/XVD/XVDFile.cs:97-100`), `HashUtils`.
* **Sources:** `LibXboxOne/XVD/XVDFile.cs:95-100`, `xvd_info.md:8-10, 18-27`

### AES-XTS
* **Definition:** The Xor-Ciphertext-Xor with Ciphertext Stealing mode of operation used with AES-128 to encrypt XVD data blocks. In XVC packages, the tweak value incorporates the region ID (`XvcRegionId`) and block offsets.
* **Sources:** `xvd_info.md:12, 29`

### DiscUtils
* **Definition:** An external .NET library utilized within `xvdtool` to parse, mount, and extract filesystems (specifically NTFS and GPT partition tables) contained within raw or decrypted XVD images.
* **Code Entities:** `XvdFilesystem` (`LibXboxOne/XVD/XVDFile.cs:70-70`).
* **Sources:** `LibXboxOne/XVD/XVDFile.cs:70-70`, `README.md:8`

### Red Key (Red Private Key / Red Odk)
* **Definition:** The software development kit (SDK) signing key and distribution key pair used by Microsoft developer tools and devkits to sign XVD packages and decrypt test packages.
* **Code Entities:** `DurangoKeys.RedXvdPrivateKey` (`LibXboxOne/Keys/DurangoKeys.cs:11-11`), `DurangoKeys.OdkStorage` (`LibXboxOne/Keys/DurangoKeys.cs:20-22`).
* **Sources:** `README.md:90-101`, `LibXboxOne/Keys/DurangoKeys.cs:11-22`

---

## Architecture to Code Entity Mapping

The following diagram bridges the conceptual high-level system modules and structures to their concrete C# class and file definitions in `LibXboxOne`.

```mermaid
graph TD
    subgraph Conceptual Space
        A["XVD Container"] --> B["XvdHeader Struct"]
        A --> C["Hash Tree Integrity"]
        A --> D["Filesystem Stream"]
        E["Key Management"] --> F["Offline Distribution Key (ODK)"]
        E --> G["Content Instance Key (CIK)"]
    end

    subgraph Code Entity Space
        B --> H["LibXboxOne.XvdHeader\nLibXboxOne/XVD/XVDStructs.cs"]
        C --> I["LibXboxOne.XvdFile\nLibXboxOne/XVD/XVDFile.cs"]
        D --> J["LibXboxOne.XvdFilesystem\nDiscUtils Integration"]
        F --> K["DurangoKeys.OdkStorage\nLibXboxOne/Keys/DurangoKeys.cs"]
        G --> L["DurangoKeys.CikStorage\nLibXboxOne/Keys/DurangoKeys.cs"]
    end
```
**Sources:** `LibXboxOne/XVD/XVDFile.cs:13-75`, `LibXboxOne/XVD/XVDStructs.cs:10-112`, `LibXboxOne/Keys/DurangoKeys.cs:8-29`

---

## Cryptographic & Key Lookup Flow

The relationship between key files, memory structures, and verification lookups follows a deterministic resolution path managed by `DurangoKeys` and `XvdFile`.

```mermaid
sequenceDiagram
    participant CLI as XVDTool CLI
    participant Keys as DurangoKeys
    participant File as XvdFile
    
    CLI->>Keys: LoadCikKeys() / LoadOdkKey()
    Keys->>Keys: Compute SHA256 Hash
    Keys->>Keys: Match against CikStorage / OdkStorage
    CLI->>File: Load Package (path)
    File->>File: Parse XvdHeader
    alt IsEncrypted and Non-XVC
        File->>Keys: Resolve ODK via OdkIndex
        File->>File: Decrypt Header KeyMaterial -> CIK
    else Is XVC
        File->>Keys: Query CIK by GUID
    end
    File->>File: Initialize AES-XTS Decryption Context
```
**Sources:** `LibXboxOne/XVD/XVDFile.cs:135-140`, `LibXboxOne/Keys/DurangoKeys.cs:107-169`, `README.md:103-109`

---
**Sources:** `LibXboxOne/XVD/XVDFile.cs:1-1255`, `LibXboxOne/XVD/XVDStructs.cs:1-112`, `LibXboxOne/Keys/DurangoKeys.cs:1-304`, `LibXboxOne/Keys/KeyEntry.cs:1-56`, `README.md:1-180`, `xvd_info.md:1-46`