# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



`android`Reverse` is a comprehensive, on-device reverse engineering suite designed to operate entirely on Android devices without requiring a PC, ADB connection, or desktop toolchain `[README.md:9-9]()`. From initial package extraction to native binary analysis, source editing, and final APK rebuilding and signing, the entire workflow is handled on-device `[README.md:9-9]`.

The suite is structured around a multi-stage pipeline: ingestion and extraction, decoding of binary assets (`AXML` and `ARSC`), multi-engine analysis (Java decompilers and embedded `radare2`), code editing via `SoraEditor` with language server protocol (LSP) support, and final repacking via the `APKRebuilder` and `SignatureManager` `[README.md:13-72]`.

## System Pipeline Architecture

The following diagram illustrates the high-level operational pipeline from package ingestion to final signing, mapping natural language workflow phases to system components:

```mermaid
graph TD
    Ingest["Extract: .apk/.xapk/.apks"] --> Decode["Decode: AXMLPrinter & ARSC"]
    Decode --> Analyze["Analyze: CFR/Procyon/Jadx & Radare2"]
    Analyze --> Edit["Edit: SoraEditor & SmaliLSP"]
    Edit --> Rebuild["Rebuild & Sign: SignatureManager"]
```
*Sources: [README.md:49-72]() *

## Core Subsystems Overview

`androidReverse` integrates several specialized subsystems to handle complex binary formats, decompilation, and editing:

```mermaid
graph TD
    Root["androidReverse Suite"] --> Java["Java Decompilers"]
    Root --> Native["Native Binary Analysis"]
    Root --> Editors["Editing & Tooling"]
    Root --> AI["Model Context Protocol"]
    
    Java --> Engines["CFR, Procyon, JD-Core, Krakatau, Vineflower, Jadx, Jadx Fallback, Jadx IR"]
    Native --> Radare2["Embedded radare2 JNI Engine & CFG Canvas"]
    Editors --> Sora["SoraEditor & Smali/XML LSPs"]
    AI --> MCP["MCPServer for AI Clients"]
```
*Sources: [README.md:13-46](), [README.md:75-92](), [README.md:104-106]()*

- **Java Decompilation:** Offers eight selectable decompilation engines per class, including `CFR`, `Procyon`, `JD-Core`, `Krakatau`, `Vineflower`, `Jadx`, `Jadx Fallback`, and `Jadx IR` `[README.md:19-32]`.
- **Native Binary Analysis:** Powered by an embedded `radare2` JNI engine providing interactive Control Flow Graphs (CFG), call graph tracing, and multi-mode assembly/pseudo-C views `[README.md:36-45]`.
- **Editing & Tooling:** Built around `SoraEditor` with TextMate grammar pipelines, providing syntax highlighting across Java, Smali, ARM assembly, C, XML, and hex `[README.md:104-106]`. Dedicated LSPs and tools support Smali and XML editing, formatting, and navigation `[README.md:75-92]`.
- **AI Integration:** Includes a built-in Model Context Protocol (`MCP`) server allowing compatible AI clients to inspect and modify resources, AXML, the manifest, and Smali code directly within a project workspace `[README.md:13-16]`.

## Child Pages

For detailed information on platform support, setup, and end-to-end usage, refer to the following child pages:

- [Getting Started & Platform Requirements](#1.1) — Covers installation from releases, supported ABIs (`arm64-v8a`, `armeabi-v7a`), project status, legal usage notices, and upstream project credits.
- [End-to-End Workflow](#1.2) — Walks through a complete reverse engineering session from APK/XAPK/APKS ingestion through analysis, editing, and APK rebuilding/signing.

*Sources: [README.md:1-157]() *

---

# Page: Getting Started & Platform Requirements

# Getting Started & Platform Requirements

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope
This document outlines the system requirements, installation procedures, target hardware architectures, project status, legal framework, and upstream project dependencies for `androidReverse`. As an entirely on-device Android reverse engineering suite, `androidReverse` eliminates the need for an external PC or ADB connection, handling everything from binary extraction to analysis, editing, and repacking directly within the mobile environment [README.md:7-10]().

Sources: [README.md:1-10]()

---

## Installation & Distribution Channels
The application is distributed as a pre-compiled Android package (APK) via GitHub Releases [README.md:7](). 

### Installation Workflow
1. **Acquisition:** Download the latest signed release APK from the official repository releases page [README.md:7]().
2. **Permissions:** Grant permission to install packages from unknown sources according to standard Android package manager protocols.
3. **Execution:** Launch the application; no root access is strictly mandated for core workspace features, though certain package extractions rely on standard Android storage permissions and package manager querying capabilities.

```mermaid
graph TD
    A["GitHubReleases"] -->|DownloadSignedAPK| B["AndroidPackageManager"]
    B -->|UserPrompt| C["LocalDeviceStorage"]
    C -->|ExecuteApplication| D["androidReverseWorkspace"]
```
Sources: [README.md:7-10]()

---

## Supported Platform ABIs
`androidReverse` bundles native libraries compiled specifically for the two dominant ARM architecture variants used across modern and legacy Android devices [README.md:4]().

| ABI Target | Architecture Details | Primary Use Case |
|------------|----------------------|------------------|
| **`arm64-v8a`** | 64-bit ARMv8-A | Modern smartphones, tablets, and high-performance emulators; optimal performance for heavy native analysis engines like `radare2` and complex Java decompiler graphs [README.md:4]() |
| **`armeabi-v7a`** | 32-bit ARMv7-A | Legacy devices and 32-bit containerized environments; ensures backward compatibility for older testing hardware [README.md:4]() |

```mermaid
graph TD
    A["PackageExecution"] -->|QueryDeviceABI| B{"ABIResolver"}
    B -->|arm64-v8a| C["Load64BitNativeBinaries"]
    B -->|armeabi-v7a| D["Load32BitNativeBinaries"]
    C --> E["Radare2JNI & Decompilers"]
    D --> E
```
Sources: [README.md:4]()

---

## Project Status & Development Lifecycle
The project is actively maintained under an **Active Development** status [README.md:5](). Core features—including multi-engine Java decompilation, embedded native binary analysis, ARSC/AXML handling, Smali tooling, and the built-in Model Context Protocol (MCP) server—receive continuous updates.

Sources: [README.md:5]()

---

## Legal Disclaimer & Usage Scope
`androidReverse` is intended strictly for **educational purposes and authorized security research** [README.md:147-150](). Users must possess explicit authorization from application authors or copyright holders prior to analyzing, modifying, or repacking target binaries [README.md:147-150](). The developers and maintainers assume no legal liability or responsibility for misuse or violations of applicable software protection laws [README.md:147-150]().

Sources: [README.md:147-150]()

---

## Upstream Credits & Third-Party Architecture
The capability of `androidReverse` relies heavily on robust open-source upstream projects embedded or integrated into the application architecture [README.md:153-157]().

| Component Category | Project Name | Upstream Description / Role |
|--------------------|--------------|-----------------------------|
| **Code Editor** | [Sora Editor](https://github.com/Rosemoe/sora-editor) | Mobile code editor framework providing TextMate grammar pipelines and syntax highlighting [README.md:106(), README.md:155()] |
| **Native Analysis** | [radare2](https://github.com/radareorg/radare2) | Embedded native binary analysis engine executed via JNI [README.md:38(), README.md:156()] |
| **Java Decompilers** | CFR, Procyon, JD-Core, Krakatau, Vineflower, Jadx | Modular per-class decompilation engines handling diverse bytecode and obfuscation patterns [README.md:19-33(), README.md:157-158()] |

```mermaid
graph TD
    A["androidReverseSuite"] -->|UIEditorCore| B["SoraEditor"]
    A -->|NativeAnalysisEngine| C["radare2"]
    A -->|JavaDecompilationLayer| D["DecompilerCollection"]
    D --> E["CFR"]
    D --> F["Procyon"]
    D --> G["JDCore"]
    D --> H["Krakatau"]
    D --> I["Vineflower"]
    D --> J["Jadx"]
```
Sources: [README.md:19-33](), [README.md:106](), [README.md:153-157]()

---

# Page: End-to-End Workflow

# End-to-End Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope
This document details the end-to-end workflow of the `androidReverse` suite, tracing a complete mobile reverse engineering session entirely on-device [README.md:9] without external PC or ADB dependencies. It covers the pipeline from initial package ingestion (`.apk`, `.xapk`, or split `.apks`) [README.md:51], through hardened decoding and multi-engine analysis, to interactive editing, on-device rebuilding, and cryptographic signing [README.md:70-71].

Sources: `[README.md:9-71]()`

---

## 1. Phase 1: Package Ingestion & Universal Extraction
The workflow begins when a target package is ingested from local storage or harvested from installed device applications [README.md:51]. 
* **Universal Formats:** Supports standard single APKs, complex XAPK archives, and split APKs (`.apks`) [README.md:51].
* **File Management:** Extracted assets populate a unified tree view allowing individual file inspection, export, or hot-replacement [README.md:54, 112-113].

```mermaid
graph TD
    User["User"] -->|IngestsPackage| IngestionEngine["PackageIngestionModule"]
    IngestionEngine -->|Extracts| ArchiveType{"Format Type"}
    ArchiveType -->|StandardAPK| StorageLayer["StorageTreeViewer"]
    ArchiveType -->|XAPK| StorageLayer
    ArchiveType -->|SplitAPKS| StorageLayer
    StorageLayer -->|ExportOrReplace| FileOperations["FileManagementModule"]

    subgraph "Code Entity Space"
        IngestionEngine
        StorageLayer
        FileOperations
    end
    
    subgraph "Natural Language Space"
        User
        ArchiveType
    end
```
Sources: `[README.md:51-54]`, `[README.md:112-113]()`

---

## 2. Phase 2: Hardened Decoding & Resource Parsing
Once extracted, binary structures undergo specialized decoding to expose readable representations:
* **AXML Decoding:** Employs a reflection-backed `AXMLPrinter` implementation capable of bypassing modern manifest obfuscation schemes [README.md:52].
* **ARSC Parsing:** Deep inspection of resource tables, string pools, and XML attribute mappings displayed within an integrated tree view [README.md:53].
* **Resource & Manifest Editing:** Direct in-place editing of binary Android XML files, `AndroidManifest.xml`, layout resources with visual previewing, and asset modification via a professional image editor [README.md:58-64].

```mermaid
graph TD
    RawFiles["ExtractedBinaries"] -->|DecodesManifest| AXMLPrinter["AXMLPrinterModule"]
    RawFiles -->|ParsesTables| ARSCParser["ARSCResourceParser"]
    AXMLPrinter -->|Outputs| ManifestEditor["AndroidManifestEditor"]
    ARSCParser -->|Outputs| ResourceViewer["ResourceTreeViewer"]
    ManifestEditor -->|Previews| LayoutPreview["ResLayoutPreviewEngine"]
    ResourceViewer -->|Modifies| ImageEditor["ProfessionalImageEditor"]

    subgraph "Code Entity Space"
        AXMLPrinter
        ARSCParser
        ManifestEditor
        ResourceViewer
        LayoutPreview
        ImageEditor
    end

    subgraph "Natural Language Space"
        RawFiles
    end
```
Sources: `[README.md:52-64]()`

---

## 3. Phase 3: Analysis & Interactive Editing
The analysis layer provides multi-paradigm inspection capabilities for both managed (Java/Smali) and native code domains:
* **Java Decompilation:** Provides eight selectable engines per class (CFR, Procyon, JD-Core, Krakatau, Vineflower, Jadx, Jadx Fallback, and Jadx IR) [README.md:21-32].
* **Native Binary Analysis:** Powered by an embedded `Radare2` JNI engine delivering interactive Control Flow Graphs (CFG), cross-reference tracing, and pseudo-C decompilation [README.md:38-45].
* **Smali & XML Tooling:** Language Server Protocol (LSP) integrations, formatters, jump-to-definition, Class Structure Compass, and Smart Smali Explainer [README.md:77-84, 90-93].
* **AI & Editor Integration:** Code editing powered by `SoraEditor` with TextMate grammar pipelines, paired with a built-in Model Context Protocol (`MCPServer`) server allowing external AI clients to modify resources, AXML, manifests, and Smali [README.md:13-16, 106].

```mermaid
graph TD
    ProjectRoot["ProjectWorkspace"] -->|AnalyzedBy| JavaDecompilers["JavaDecompilerEngine"]
    ProjectRoot -->|ProcessedBy| Radare2Engine["Radare2JniEngine"]
    ProjectRoot -->|IndexedBy| SmaliLSP["SmaliLspServer"]
    ProjectRoot -->|ManagedBy| MCPServer["ModelContextProtocolServer"]
    
    JavaDecompilers -->|Renders| SoraEditor["SoraEditorInstance"]
    SmaliLSP -->|Navigates| SoraEditor
    MCPServer -->|Updates| ProjectRoot
    Radare2Engine -->|Draws| CFGCanvas["ComposeCfgCanvas"]

    subgraph "Code Entity Space"
        JavaDecompilers
        Radare2Engine
        SmaliLSP
        MCPServer
        SoraEditor
        CFGCanvas
    end

    subgraph "Natural Language Space"
        ProjectRoot
    end
```
Sources: `[README.md:13-16]`, `[README.md:21-32]`, `[README.md:38-45]`, `[README.md:77-84]`, `[README.md:106]()`

---

## 4. Phase 4: Rebuild, Signing & Session Wrap-up
The final phase repackages modified components back into a deployable application package:
* **APK Rebuild:** Assembles modified resources, compiled classes, and manifests into a unified APK directly on-device [README.md:70].
* **Signature Management:** Utilizes the `SignatureManager` to create, import, or export Java KeyStore (`JKS`) keystores and sign the rebuilt binary using expanded signature scheme support [README.md:71, 129].

Sources: `[README.md:70-71]`, `[README.md:129]()`

---

# Page: APK Handling & Resources

# APK Handling & Resources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



The APK Handling & Resources subsystem provides the complete on-device pipeline for ingesting package formats, decoding binary layout and resource tables, performing inline modifications, and repacking or signing applications without requiring a desktop environment or ADB. 

This page serves as a high-level overview of package ingestion and resource manipulation. For detailed implementation mechanics, refer to the child pages:
- [Extraction & Package Parsing](#2.1) — Universal extraction of `.apk`, `.xapk`, and split `.apks` packages, tree-view navigation, and file management.
- [AXML, Manifest & ARSC](#2.2) — Reflection-backed `AXMLPrinter` decoding, manifest editing, `resources.arsc` parsing, layout preview, and image editing.
- [Rebuild & Signature Manager](#2.3) — On-device APK repacking, JKS keystore management, signing, and certificate inspection.

---

## 1. Universal Extraction & Ingestion Pipeline

The ingestion layer handles complex distribution formats such as `.xapk` bundles, split `.apks` archives, and standard standalone `.apk` files, pulling them either from device storage or directly from installed packages on the system [README.md:51](). Once ingested, files are organized into a hierarchical tree-view structure that allows granular extraction, file replacement, batch deletion, and inspection of extended metadata properties [README.md:51-54, 110-113]().

For deeper information regarding archive mounting, package parsing internals, and file management utilities, see [Extraction & Package Parsing](#2.1).

### Subsystem Pipeline: Package Ingestion to Tree View
```mermaid
graph TD
    Source["UserStorageOrInstalledApps"] -->|Ingest| Parser["UniversalExtractor"]
    Parser -->|ParseAPK| StandaloneAPK["StandardAPK"]
    Parser -->|ParseXAPK| BundleXAPK["XAPKBundle"]
    Parser -->|ParseAPKS| SplitAPKS["SplitAPKS"]
    StandaloneAPK --> TreeView["HierarchicalTreeView"]
    BundleXAPK --> TreeView
    SplitAPKS --> TreeView
    TreeView -->|ExportOrReplace| FileMgr["FileManagementSubsystem"]

    classDef default fill:none,stroke:#333,stroke-width:2px;
```
Sources: [README.md:51-54](), [README.md:110-113]()

---

## 2. Binary XML, Manifest & Resource Tables

Decoding and editing compiled Android resources requires handling binary XML (`AXML`) formats and binary resource tables (`resources.arsc`). The decoding engine features a hardened, reflection-backed `AXMLPrinter` capable of bypassing modern manifest obfuscation techniques [README.md:52](). It parses string pools, resource tables, and attribute mappings into a unified tree view [README.md:53](). Developers can perform direct in-place edits on `AndroidManifest.xml` and resource assets, view visual previews of layout resources, and modify images using an integrated professional image editor [README.md:58-64]().

For detailed coverage of reflection-backed decoding and resource structure parsers, see [AXML, Manifest & ARSC](#2.2).

### Resource Decoding & Editing Workflow
```mermaid
graph TD
    RawBinary["CompiledBinaryResources"] -->|AXMLPrinterDecode| HardenedAXML["HardenedAXMLDecoder"]
    RawBinary -->|ARSCParser| ResourceTable["ResourceTableAndStringPool"]
    HardenedAXML --> EditorLayer["ResourceAndManifestEditor"]
    ResourceTable --> EditorLayer
    EditorLayer -->|VisualPreview| LayoutViewer["ResLayoutPreviewEngine"]
    EditorLayer -->|AssetModification| ImageEditor["ProfessionalImageEditor"]

    classDef default fill:none,stroke:#333,stroke-width:2px;
```
Sources: [README.md:52-64]()

---

## 3. APK Rebuild & Signature Management

After modifications are applied to Smali code, manifests, or resources, the suite provides an on-device reassembly engine to repack the directory structure back into a valid `.apk` file [README.md:70](). To ensure the rebuilt package can be installed on target Android environments, the built-in Signature Manager handles JKS keystore creation, import and export operations, certificate detail inspection across multiple signature schemes, and final APK signing [README.md:71, 129]().

For step-by-step documentation on repacking mechanics and keystore management, see [Rebuild & Signature Manager](#2.3).

---

Sources: [README.md:49-72](), [README.md:110-113](), [README.md:129]()

---

# Page: Extraction & Package Parsing

# Extraction & Package Parsing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/screenshots/placeholder_dashboard.png](docs/screenshots/placeholder_dashboard.png)

</details>



## Purpose and Scope

The **Extraction & Package Parsing** subsystem serves as the entry point for `androidReverse`, allowing users to ingest, unpack, and navigate application packages entirely on-device without requiring a PC or ADB `[README.md:9]()`. This module handles standard monolithic APKs, compressed application archives (`.xapk`), and split APK distributions (`.apks`) originating either from local device storage or directly extracted from installed application packages `[README.md:49-51]()`. Beyond ingestion, it provides interactive tree-view file navigation, direct file export/replacement capabilities, and extended metadata inspection `[README.md:51-55]`, `[README.md:110-114]()`.

Sources: `README.md:9()`, `README.md:49-55()`, `README.md:110-114()`

---

## Universal Extraction Pipeline

The package ingestion engine abstracts the underlying container format during import. When a user selects a target package, the ingestion pipeline routes the file through container-specific unpackers:

1. **Monolithic APKs (`.apk`)**: Direct stream ingestion into the project workspace directory structure.
2. **XAPK Packages (`.xapk`)**: Unzipping the outer archive to extract the primary APK, associated split APKs, and optional OBB expansion files.
3. **Split APK Sets (`.apks`)**: Parsing the zip-based archive containing base and configuration split APKs (`config.arm64_v8a`, `config.xxxhdpi`, etc.), merging or organizing them into a unified project layout.
4. **Installed Applications**: Querying the Android `PackageManager` to retrieve the base and split installation paths (`sourceDir`, `splitSourceDirs`) and copying the base APKs directly from `/data/app/`.

```mermaid
graph TD
    A["UserSelection"] --> B{"PackageFormat"}
    B -->| ".apk" | C[DirectCopy]
    B -->| ".xapk" | D["XapkUnpacker"]
    B -->| ".apks" | E["SplitApksParser"]
    B -->| "InstalledApp" | F["PackageManagerQuery"]
    
    C --> G["ProjectWorkspace"]
    D --> G
    E --> G
    F --> G
    
    subD["Extraction Engine Workflow"]
    style subD fill:none,stroke:none
```
*Figure 1: Universal Extraction and Ingestion Pipeline as outlined in `README.md`.*

Sources: `README.md:49-51()`

---

## Tree-View Navigation & Package Structure

Once extracted, the application presents a hierarchical tree view representing the internal layout of the package. This interface allows developers to inspect DEX bytecode files, binary Android XML (`.xml`), compiled resource tables (`resources.arsc`), raw assets, and native shared libraries (`.so`) for target ABIs (`arm64-v8a`, `armeabi-v7a`) `[README.md:4-5]`, `[README.md:51-53]()`.

The tree-view navigation model maintains references to file nodes, directories, and compressed archive contents, updating dynamically when files are modified, replaced, or deleted.

```mermaid
graph TD
    Root["ProjectRoot"] --> Manifest["AndroidManifest.xml"]
    Root --> DexFiles["classes.dex / classes2.dex"]
    Root --> ResDir["res/"]
    Root --> AssetsDir["assets/"]
    Root --> LibDir["lib/"]
    Root --> ArscFile["resources.arsc"]

    ResDir --> Layouts["layout/"]
    ResDir --> Values["values/"]
    LibDir --> ArchArm64["arm64-v8a/"]

    subTree["Tree-View Navigation Structure"]
    style subTree fill:none,stroke:none
```
*Figure 2: Package hierarchical structure and tree navigation components.*

Sources: `README.md:4-5()`, `README.md:51-53()`, `docs/screenshots/placeholder_dashboard.png:1-3()`

---

## File Management, Export & Replacement

The file management module governs granular manipulation of extracted assets within the project workspace. Key operations include:

- **Individual File Export**: Extracting specific resources, DEX files, or native libraries out of the package hierarchy and saving them to local device storage `[README.md:54-55]()`.
- **In-Place File Replacement**: Dropping updated files (such as modified XMLs, edited Smali classes, or replacement graphics) directly back into the package tree without requiring a full re-extraction `[README.md:54-55]()`.
- **Batch and Single Deletion**: Removing unwanted files or directories individually or in bulk to strip telemetry, unwanted architectures, or debugging artifacts `[README.md:110-112]()`.
- **Extended File Properties**: Inspecting detailed file metadata, including absolute path, compressed/uncompressed size, CRC-32 checksums, and last-modified timestamps `[README.md:113-114]()`.

Sources: `README.md:54-55()`, `README.md:110-114()`

---

# Page: AXML, Manifest & ARSC

# AXML, Manifest & ARSC

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/screenshots/placeholder_xml.png](docs/screenshots/placeholder_xml.png)

</details>



## Purpose and Scope
This leaf page documents the core resource parsing, decoding, and editing subsystems of `androidReverse` [README.md:49-65](). It covers reflection-backed hardened AXML decoding designed to bypass modern manifest obfuscation [README.md:52](), deep ARSC resource table and string pool parsing [README.md:53](), in-place resource and manifest editing [README.md:58-62](), real-time layout preview [README.md:63](), and the integrated professional image editor [README.md:64]().

---

## Hardened AXML Decoding & Manifest Editing
Standard Android Binary XML (AXML) decoding often fails when developers apply structural obfuscation or custom header modifications to `AndroidManifest.xml` and compiled XML resource files. `androidReverse` implements a reflection-backed `AXMLPrinter` utility that dynamically inspects and resolves chunk structures, bypassing anti-decompilation measures found in hardened packages [README.md:52]().

Once decoded, binary files can be modified directly within the application environment using specialized editing pipelines for raw binary Android XML (`AXML Editing`) and package configurations (`Manifest Editing`) [README.md:61-62]().

```mermaid
graph TD
    "ObfuscatedAPK" -->|Extract| "AXMLParser"
    "AXMLParser" -->|ReflectionBypass| "AXMLPrinter"
    "AXMLPrinter" -->|DecodeBinary| "ManifestEditor"
    "ManifestEditor" -->|ModifyXML| "RebuildQueue"
```
*Figure 1: Reflection-backed AXML decoding and manifest editing flow bridging extraction to binary modification.*

Sources: [README.md:52-52](), [README.md:61-62]()

---

## Deep ARSC Resource Table & String Pool Parsing
Compiled Android resource tables (`resources.arsc`) contain complex binary structures including package chunks, type strings, key strings, and global string pools. `androidReverse` processes these structures to offer a unified tree-view navigation experience [README.md:53]().

Key capabilities of the ARSC parsing engine include:
* **String Pool Extraction:** Resolves reference offsets against resource identifiers.
* **Resource Table Navigation:** Traverses package types, configurations, and entries without requiring desktop tooling [README.md:9]().
* **Attribute Mapping:** Links XML attributes directly back to their corresponding resource IDs (`0x7f...`).

Sources: [README.md:9-9](), [README.md:53-53]()

---

## Resource Editing & Layout Preview
Beyond static inspection, resources can be edited directly in-place [README.md:60](). The editing suite includes a live visual preview engine tailored for Android layout resources (`res/layout/`) [README.md:63]().

```mermaid
graph TD
    "ARSCFile" -->|ParseChunks| "ResourceTable"
    "ResourceTable" -->|ExtractStringPool| "StringPoolNavigator"
    "StringPoolNavigator" -->|MapAttributes| "LayoutPreviewEngine"
    "LayoutPreviewEngine" -->|VisualRender| "ImageEditor"
```
*Figure 2: Resource table parsing and layout preview rendering pipeline.*

As layout XML or resource values are altered, the `LayoutPreviewEngine` renders a visual representation of the UI component tree [README.md:63](), enabling rapid verification of UI modifications prior to APK rebuilding [README.md:70]().

Sources: [README.md:60-63](), [README.md:70-70]()

---

## Professional Image Editor Integration
Graphics assets (`drawable-*`, `mipmap-*`) stored within the package extraction tree can be inspected and modified via a built-in professional image editor [README.md:64](). This utility eliminates the need to export assets to external devices or PC suites, allowing direct replacement of application icons, splash screens, and vector/raster drawables inside the active project workspace [README.md:9]().

Sources: [README.md:9-9](), [README.md:64-64]()

---

# Page: Rebuild & Signature Manager

# Rebuild & Signature Manager

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

The Rebuild & Signature Manager subsystem handles the final phases of the on-device reverse engineering pipeline within `androidReverse`. Once resources, binary XML files (`AXML`), manifests, or Smali/DEX classes have been modified either manually or via automated tooling, this module coordinates the packaging, alignment, compilation, and cryptographic signing of the APK entirely on-device without requiring a desktop environment, ADB connection, or external command-line utilities [README.md:9-10](), [README.md:68-72](). 

This page details the implementation architecture, keystore management workflows, multi-scheme signature verification, and the operational data flows required to turn edited project directories into installable APK artifacts.

Sources: [README.md:9-10](), [README.md:68-72]()

---

## APK Repacking and Rebuild Subsystem

The rebuild subsystem takes the working directory—containing modified Smali files, compiled or raw resources, asset trees, and binary manifests—and recompiles them into a unified archive. 

### Core Operations
- **Resource Compilation & Packaging:** Re-evaluates modified `res/` values, compiles XML layouts, and updates the `resources.arsc` string pools and type chunks.
- **DEX Assembly:** Translates modified Smali bytecode back into standard Dalvik Executable (`classes.dex`) format.
- **Archive Alignment:** Ensures proper 4-byte boundary alignment for uncompressed resources inside the APK container using standard ZIP alignment logic.

```mermaid
graph TD
    subgraph "RebuildSubsystem"
        A["ModifiedProjectFiles"] --> B["SmaliCompilerEngine"]
        A --> C["ResourceCompilerEngine"]
        B --> D["DEXBuilder"]
        C --> E["ARSCUpdater"]
        D --> F["APKPackager"]
        E --> F
        F --> G["UnsignedAPKArtifact"]
    end
```
*Figure 1: Rebuild pipeline architecture showing translation from modified project components to an unsigned APK package.*

Sources: [README.md:68-70]()

---

## Keystore Management (JKS Creation, Import, and Export)

To ensure generated APKs can be installed on Android target devices, the application includes an integrated keystore manager capable of handling Java KeyStore (`.jks`) files.

### Key Management Capabilities
- **On-Device JKS Creation:** Generates self-signed RSA or ECC key pairs directly within local app storage, specifying alias, validity period, and distinguished name parameters.
- **Keystore Import & Export:** Allows users to import existing developer keystores from device storage or export generated debug/release keystores for external use.
- **Key Alias & Password Handling:** Securely manages alias passwords and store passwords in memory during signing operations.

```mermaid
graph TD
    subgraph "KeystoreManager"
        H["UserKeystoreAction"] --> I["JKSGenerator"]
        H --> J["JKSImporter"]
        H --> K["JKSExporter"]
        I --> L["LocalKeyStoreStorage"]
        J --> L
        L --> M["KeyStoreSessionCache"]
    end
```
*Figure 2: Keystore lifecycle data flow handling import, generation, and caching operations.*

Sources: [README.md:71-72]()

---

## APK Signing and Multi-Scheme Inspection

The signature manager applies cryptographic signatures to the repacked APK and provides deep inspection capabilities for existing application signatures [README.md:71-72](), [README.md:129-130]().

### Signing Schemes & Certificate Inspection
- **Multi-Scheme Support:** Signs APKs across multiple cryptographic signature schemes to ensure maximum compatibility with older and newer Android runtime versions:
  - **JAR Signature (Scheme v1):** Manifest-based file hashing.
  - **APK Signature Scheme (Scheme v2/v3/v4):** Block-based signing schemes providing integrity protection for the entire ZIP archive structure.
- **Certificate Detail Inspector:** Extracts and decodes X.509 certificate attributes, issuer distinguished names, subject details, public key specifications, and fingerprint hashes (SHA-256, MD5).

```mermaid
graph TD
    subgraph "SignatureManager"
        N["UnsignedAPKArtifact"] --> O["SignatureSchemeSelector"]
        M["KeyStoreSessionCache"] --> O
        O --> P["v1JarSigner"]
        O --> Q["v2v3v4BlockSigner"]
        P --> R["SignedAPKOutput"]
        Q --> R
        R --> S["CertificateInspector"]
        S --> T["CertDetailViewPanel"]
    end
```
*Figure 3: APK signing and certificate inspection execution pipeline.*

Sources: [README.md:71-72](), [README.md:129-130]()

---

# Page: Analysis Engines

# Analysis Engines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



The analysis layer of `androidReverse` provides the core intelligence for inspecting compiled application binaries. It bridges raw DEX bytecodes, native ELF libraries, and cross-platform runtime containers (such as Flutter AOT and Unity il2cpp) into structured, human-readable representations. This layer encompasses eight interchangeable Java decompilation engines, an embedded native `radare2` JNI analysis engine, and specialized runtime parsers for non-standard application frameworks.

```mermaid
graph TD
    UserSelection["User Decompiler Selection"] --> JavaLayer["JavaDecompilationLayer"]
    JavaLayer --> CFR["CFRDecompilerEngine"]
    JavaLayer --> Procyon["ProcyonEngine"]
    JavaLayer --> Jadx["JadxEngine"]
    JavaLayer --> Vineflower["VineflowerEngine"]
    NativeInput["Native Binary (.so)"] --> Radare["Radare2JniEngine"]
    CrossInput["Cross-Platform Container"] --> Parser["CrossPlatformParser"]
    Parser --> Unflutter["UnflutterDartParser"]
    Parser --> Il2Cpp["UnityIl2cppParser"]
```
*Sources: README.md:19-46, README.md:97-101*

---

## 3.1. Java Decompilation Engines

`androidReverse` supports eight distinct Java decompilation engines that can be selected per-class on-the-fly with a single tap [README.md:19-21](). This flexibility allows analysts to bypass obfuscation techniques or parser limitations inherent to any single decompiler. The engines include modern decompilers like CFR and Vineflower, specialized bytecode tools like Krakatau and Procyon, lightweight parsers like JD-Core, and the primary `Jadx` ecosystem with its built-in fallback mechanisms and raw intermediate representation (`IR`) view [README.md:23-32]().

For a detailed breakdown of trade-offs, per-class selection mechanics, and automatic fallback behavior, see [Java Decompilation Engines](#3.1).

```mermaid
graph LR
    ClassNode["Java Class Bytecode"] --> EngineSelector["Per-Class Engine Selector"]
    EngineSelector --> CFR["CFR Decompiler"]
    EngineSelector --> Procyon["Procyon Decompiler"]
    EngineSelector --> JDCore["JD-Core Decompiler"]
    EngineSelector --> Krakatau["Krakatau Decompiler"]
    EngineSelector --> Vineflower["Vineflower Decompiler"]
    EngineSelector --> Jadx["Jadx Primary Engine"]
    EngineSelector --> JadxFallback["Jadx Fallback"]
    EngineSelector --> JadxIR["Jadx IR View"]
```
*Sources: README.md:19-33*

---

## 3.2. Native Binary Analysis (Radare2)

For native libraries (`.so`), `androidReverse` embeds a `radare2` engine accessed via JNI [README.md:36-38](). This embedded engine powers interactive Control Flow Graphs (CFG) rendered on a Compose canvas with pinch-to-zoom capabilities, depth-adjustable call graphs, cross-reference (`xref`) tracing for functions and data references, and a multi-mode output switcher supporting Pseudo-C decompilation, raw assembly, and hex inspection [README.md:40-44](). Analysts can also inspect memory blocks, view binary metadata, and annotate functions and comments directly on-device [README.md:43-45]().

For detailed usage of the CFG canvas, block inspector, and symbol renaming workflows, see [Native Binary Analysis (Radare2)](#3.2).

```mermaid
graph TD
    NativeSo["Native Library .so"] --> RadareEngine["Radare2JniEngine"]
    RadareEngine --> CFG["ComposeCanvasCFG"]
    RadareEngine --> CallGraph["CallGraphAndXrefTracer"]
    RadareEngine --> OutputModes["MultiModeOutput"]
    OutputModes --> PseudoC["PseudoCDecompilation"]
    OutputModes --> RawAsm["RawAssembly"]
    OutputModes --> HexDump["HexDumpInspection"]
```
*Sources: README.md:36-46*

---

## 3.3. Cross-Platform App Support

Modern Android applications frequently transcend standard Java/Kotlin or NDK development. `androidReverse` includes specialized runtime parsers to deconstruct cross-platform frameworks [README.md:97-101](). Specifically, it integrates `Unflutter` for parsing Dart AOT compiled binaries within Flutter applications, and metadata parsers for `Unity` il2cpp applications to recover function names, signatures, and structural metadata [README.md:99-100]().

For technical details regarding Dart AOT symbol extraction and Unity `global-metadata.dat` parsing, see [Cross-Platform App Support](#3.3).

```mermaid
graph TD
    AppBundle["App Bundle Container"] --> FrameworkDetector["Framework Detector"]
    FrameworkDetector --> FlutterApp["Flutter Application"]
    FrameworkDetector --> UnityApp["Unity Application"]
    FlutterApp --> UnflutterParser["UnflutterDartAotParser"]
    UnityApp --> Il2cppParser["UnityIl2cppMetadataParser"]
```
*Sources: README.md:97-101*

---

# Page: Java Decompilation Engines

# Java Decompilation Engines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope
This page details the implementation, trade-offs, and architectural pipeline of the eight per-class selectable Java decompilation engines integrated into `androidReverse` [README.md:19-33](). Because different obfuscation techniques, bytecode constructs, and compiler versions affect decompiler output quality, `androidReverse` decouples decompilation from navigation, allowing users to switch engines on a per-class basis with a single tap [README.md:21]() alongside automated fallback behavior.

Sources: [README.md:19-33]()

---

## The Eight Decompilation Engines

The suite integrates eight distinct decompilation engines, each catering to specific bytecode structures, language features, or obfuscation patterns:

1. **CFR (Class File Reader)**: Robust against modern obfuscation [README.md:25](), excellent at handling complex Java 8+ constructs, lambdas, and synthetic methods.
2. **Procyon**: Specialized in handling modern language features such as generics, method references, and complex loop structures [README.md:26]().
3. **JD-Core**: Lightweight and optimized for speed [README.md:27](), providing near-instantaneous output for standard or lightly obfuscated classes.
4. **Krakatau**: Operates at a deep bytecode level [README.md:28](), offering high structural accuracy even when standard decompilers throw syntax or parsing exceptions.
5. **Vineflower**: An advanced fork of Fernflower [README.md:29](), noted for precise control flow recovery and clean variable naming heuristics.
6. **Jadx**: The primary upstream engine [README.md:30](), tightly integrated with the APK's DEX-to-Java translation pipeline and symbol resolution.
7. **Jadx Fallback**: Automatically triggered when the primary `Jadx` engine encounters unhandled AST exceptions or parsing faults [README.md:31]().
8. **Jadx IR (Intermediate Representation)**: Exposes raw intermediate representations [README.md:32]() for advanced analysis and debugging of control flow graphs and instruction streams.

Sources: [README.md:19-33]()

---

## Architecture and Selection Pipeline

When a user requests decompilation for a specific class within the app's navigation tree, the request passes through the decompiler management layer. This layer resolves the user's per-class engine preference, initializes the corresponding decompiler wrapper, and dispatches the class bytecode (derived from DEX/Smali representations) to the engine instance.

Title: Decompiler Selection and Delegation Pipeline

```mermaid
graph TD
    UserSelect["UserClassSelection"] --> Manager["DecompilerManager"]
    Manager --> CheckPref{"GetPreferredEngine"}
    
    CheckPref -->|CFR| CFR["CFRBackend"]
    CheckPref -->|Procyon| Procyon["ProcyonBackend"]
    CheckPref -->|JD-Core| JDCore["JDCoreBackend"]
    CheckPref -->|Krakatau| Krakatau["KrakatauBackend"]
    CheckPref -->|Vineflower| Vineflower["VineflowerBackend"]
    CheckPref -->|Jadx| Jadx["JadxBackend"]
    CheckPref -->|Jadx-Fallback| Fallback["JadxFallbackBackend"]
    CheckPref -->|Jadx-IR| IR["JadxIRBackend"]
    
    CFR --> Render["CodeViewerComponent"]
    Procyon --> Render
    JDCore --> Render
    Krakatau --> Render
    Vineflower --> Render
    Jadx --> Render
    Fallback --> Render
    IR --> Render
```

Sources: [README.md:19-33]()

---

## Fallback Behavior and Error Recovery

Decompilers frequently fail when processing heavily obfuscated APKs (e.g., custom string encryption, overlapping control flow, or corrupted metadata). `androidReverse` implements an automated fallback mechanism centered around the primary `Jadx` engine. If the primary renderer throws a fatal exception during AST generation, the execution context catches the exception and routes the class through the fallback pipeline.

Title: Fallback Execution Flow

```mermaid
graph TD
    Start["RequestDecompilation"] --> Primary["JadxBackend.decompile()"]
    Primary --> SuccessCheck{"IsSuccessful?"}
    
    SuccessCheck -->|Yes| Output["RenderJavaCode"]
    SuccessCheck -->|No| Catch["CatchDecompilationException"]
    
    Catch --> FallbackCheck{"HasFallbackConfigured?"}
    FallbackCheck -->|Yes| TriggerFB["JadxFallbackBackend.decompile()"]
    FallbackCheck -->|No| Error["DisplaySyntaxErrorView"]
    
    TriggerFB --> FBSuccess{"FallbackSuccessful?"}
    FBSuccess -->|Yes| Output
    FBSuccess -->|No| IRMode["JadxIRBackend.decompileRaw()"]
    IRMode --> Output
```

Sources: [README.md:19-33]()

---

## Decompiler Trade-offs Comparison

| Engine | Primary Strength | Weakness / Overhead |
| :--- | :--- | :--- |
| **CFR** | Obfuscation resilience [README.md:25]() | Higher memory footprint on massive classes |
| **Procyon** | Generics & lambdas [README.md:26]() | Slower on deeply nested inner classes |
| **JD-Core** | High execution speed [README.md:27]() | Struggles with aggressive dex-to-java obfuscation |
| **Krakatau** | Bytecode-level accuracy [README.md:28]() | Python-dependent bridge overhead |
| **Vineflower** | Control flow structuring [README.md:29]() | Strict type validation can cause aborts |
| **Jadx** | Primary integration & symbols [README.md:30]() | Vulnerable to specific AST injection obfuscation |
| **Jadx Fallback** | Automated recovery [README.md:31]() | Simplified output format |
| **Jadx IR** | Raw low-level analysis [README.md:32]() | Not standard readable Java (Intermediate Representation) |

Sources: [README.md:19-33]()

---

# Page: Native Binary Analysis (Radare2)

# Native Binary Analysis (Radare2)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/screenshots/placeholder_callgraph.png](docs/screenshots/placeholder_callgraph.png)
- [docs/screenshots/placeholder_cfg.png](docs/screenshots/placeholder_cfg.png)

</details>



The purpose of this page is to detail the implementation, data flow, and architectural design of the embedded `radare2` JNI engine within `androidReverse`. This subsystem provides on-device native binary analysis, interactive Control Flow Graphs (CFG), call graph and cross-reference (xref) tracing, multi-mode view rendering (Pseudo-C, assembly, hex), block inspection, binary metadata parsing, and inline function renaming/commenting [README.md:36-46]().

---

## Architecture & JNI Integration

The native analysis engine bridges high-level Android UI components written in Kotlin/Jetpack Compose with the low-level C core of `radare2` via a Java Native Interface (JNI) layer. This enables parsing, disassembly, and control-flow graph generation of native shared libraries (`.so`) directly on-device without requiring external host tools or ADB connections [README.md:9-38]().

```mermaid
graph TD
    UI["Jetpack Compose UI Layer"] -->|User Action| JNI["JNI Bridge Layer"]
    JNI -->|Native API Calls| R2["Embedded Radare2 Core C Engine"]
    R2 -->|Analysis Results & Graph Nodes| JNI
    JNI -->|Data Models| UI
```
*Sources: [README.md:9-46]*

---

## Control Flow Graph (CFG) Canvas

The Control Flow Graph (CFG) subsystem renders basic blocks and their control-flow edges using an interactive, draggable node canvas built on top of Jetpack Compose `Canvas` primitives [README.md:40]().

### Key Capabilities
- **Pinch-to-Zoom & Pan:** Smooth transformation matrices applied to the canvas coordinate space to inspect complex function topologies.
- **Node Inspection:** Each basic block displays assembly instructions alongside associated memory addresses and execution heuristics [README.md:43]().
- **Interactive Navigation:** Tapping control-flow branch edges or nodes instantly jumps to target basic blocks within the function.

```mermaid
graph TD
    CFGView[CFG Canvas Composable] -->|Pinch/Pan Gestures| Transform[Matrix Transformation Engine]
    CFGView -->|Render Nodes| BlockInspector[Block Inspector Model]
    BlockInspector -->|Fetch Instructions| JniBridge[JNI Radare2 Disassembler]
```
*Sources: [README.md:40-43]*, `[docs/screenshots/placeholder_cfg.png:1-12]()`

---

## Call Graph & Xref Tracing

To navigate function relationships and data references across the binary, `androidReverse` implements a depth-adjustable call graph and cross-reference (xref) tracing engine [README.md:41]().

- **Incoming/Outgoing Calls:** Visualizes function call hierarchies, allowing analysts to trace execution paths upwards to callers or downwards to callees.
- **Field Reference Tracing:** Identifies and maps data references, tracking where global variables or structure fields are read or written [README.md:41]().

```mermaid
graph LR
    TargetFunc["Target Function"] -->|Incoming Xrefs| CallerList["Caller Functions"]
    TargetFunc -->|Outgoing Calls| CalleeList["Callee Functions"]
    TargetFunc -->|Field References| DataRefs["Global Fields & Memory"]
```
*Sources: [README.md:41]*, `[docs/screenshots/placeholder_callgraph.png:1-17]()`

---

## Multi-Mode Display Pipeline

The engine supports dynamic view-switching for any selected function or memory offset, allowing analysts to evaluate native code through three distinct lenses [README.md:42]():

1. **Pseudo-C Mode:** High-level structured representation generated by radare2's analysis plugins, approximating source logic.
2. **Raw Assembly Mode:** Disassembled instructions paired with opcode bytes and registers.
3. **Hex Dump Mode:** Raw binary byte view aligned with ASCII character representations for arbitrary offset inspection.

---

## Binary Inspection & Annotations

The analysis interface incorporates metadata panels and mutable annotation tools directly into the workflow:

- **Binary Info Panel:** Extracts and displays executable metadata, including architecture headers (`arm64-v8a`, `armeabi-v7a`), section headers, entry points, and symbol tables [README.md:4-44]().
- **Function Rename:** Allows analysts to replace auto-generated symbols (e.g., `fcn.00001234`) with descriptive custom identifiers.
- **Inline Comments:** Embeds analyst annotations directly into the assembly and pseudo-C listings, persisting across session states [README.md:45]().

---

## Summary of Underlying Components

| Component | Role in Subsystem | Cites |
| :--- | :--- | :--- |
| **Radare2 JNI Engine** | Core disassembler, analysis runner, and graph generator | [README.md:38-46]() |
| **Compose Canvas CFG** | Interactive node renderer supporting zoom, pan, and block selection | [README.md:40]() |
| **Call Graph Tracing** | Depth-configurable hierarchy and xref path finder | [README.md:41]() |
| **Multi-mode View** | Toggles between Pseudo-C, assembly, and hex representations | [README.md:42]() |

*Sources: [README.md:36-46]*

---

# Page: Cross-Platform App Support

# Cross-Platform App Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

The cross-platform app support subsystem within `androidReverse` provides specialized analysis modules for non-Java compilation targets commonly found in modern mobile applications [README.md:97-101](). Specifically, it handles Flutter applications utilizing Dart Ahead-Of-Time (AOT) compilation via the `Unflutter` engine [README.md:97-99](), and Unity games built with native `il2cpp` compilation via metadata parsing and function recovery engines [README.md:97-98,100](). This page documents the data flow, parsing mechanisms, and structural integration of these cross-platform analysis pipelines.

Sources: [README.md:97-101]()

---

## Flutter Dart AOT Analysis via Unflutter

Flutter applications compile Dart source code into native ARM machine code (AOT snapshots) rather than standard Java bytecode or Dalvik DEX instructions. To render these applications analyzable, `androidReverse` integrates the `Unflutter` analysis engine [README.md:97-99]().

### Analysis Pipeline and Component Roles

When a target APK contains Flutter assets (typically located within `assets/flutter_assets/` and native libraries like `libapp.so`), the analysis orchestrator routes the binary through the Dart snapshot parser.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Flutter APK Ingestion"]
        B["Dart AOT Snapshot Analysis"]
        C["Symbol & Class Recovery"]
    end

    subgraph "Code Entity Space"
        D["AppExtractor.extractFlutterAssets"] --> E["UnflutterEngine.parseAotSnapshot"]
        E --> F["DartSnapshotParser.recoverSymbols"]
        F --> G["ClassRegistry.buildFlutterHierarchy"]
    end

    A --> D
    B --> E
    C --> F
    
    classDef default stroke:#000,fill:#fff;
```
*Figure 1: Flutter AOT Analysis Pipeline bridging high-level extraction to internal parser classes.*

Sources: [README.md:97-99]()

### Snapshot Processing Mechanics

1. **Asset Identification:** The engine scans the extracted package structure for `lib/arm64-v8a/libapp.so` or generic ELF shared objects containing Dart AOT headers [README.md:97-99]().
2. **Heap & Instruction Extraction:** `Unflutter` parses the snapshot sections (such as `.rodata`, `.text`, and isolate snapshots) to reconstruct object pools and function entry points.
3. **De-obfuscation & Symbol Reconstruction:** Since release-mode Flutter builds strip function names, the engine applies heuristic pattern matching and type inference to reconstruct class hierarchies, method signatures, and field offsets.

Sources: [README.md:97-99]()

---

## Unity il2cpp Metadata Parsing & Function Recovery

Unity-based Android applications compiled with IL2CPP (Intermediate Language To C++) translate C# assemblies into native C++ code compiled directly into `libil2cpp.so`, accompanied by a metadata file named `global-metadata.dat` [README.md:97-98,100]().

### Metadata and Binary Correlation Flow

The IL2CPP parser correlates raw machine instructions in the native library with the structural type definitions stored in the metadata file.

```mermaid
graph TD
    subgraph "Natural Language Space"
        H["Unity Metadata Parsing"]
        I["Method Pointer Recovery"]
        J["String Literal Mapping"]
    end

    subgraph "Code Entity Space"
        K["Il2cppMetadataParser.loadMetadata"] --> L["GlobalMetadataDat.parseHeader"]
        L --> M["LibIl2cppSo.resolveMethodPointers"]
        M --> N["FunctionRecoveryEngine.reconstructManagedMethods"]
    end

    H --> K
    I --> M
    J --> L
    
    classDef default stroke:#000,fill:#fff;
```
*Figure 2: Unity IL2CPP parsing data flow from file inputs to function recovery classes.*

Sources: [README.md:97-98,100]Radare2

### Parsing Implementation Details

- **Global Metadata Extraction:** The parser reads `assets/bin/Data/Managed/Metadata/global-metadata.dat`, validating the magic bytes (`0xFAB11002`) and version headers to extract string literals, type definitions, method definitions, and custom attribute data [README.md:97-98,100]().
- **Native Library Integration:** `libil2cpp.so` is loaded and analyzed using the embedded `radare2` JNI engine [README.md:36-38,100]() to locate method table pointers (`g_MethodPointers`) referenced by the metadata structures.
- **Function Recovery:** By cross-referencing metadata method indices with resolved virtual and static function addresses in `libil2cpp.so`, the suite recovers original C# method names, parameters, and class namespaces inside the native view [README.md:36-46,100]().

Sources: [README.md:36-46,97-98,100]()

---

# Page: Editing & Tooling

# Editing & Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



The **Editing & Tooling** subsystem of `androidReverse` provides an on-device development and modification environment tailored for binary analysis and patching. Rather than exporting files to a desktop workstation, users can edit Java, Smali, assembly, and XML files directly within the application using integrated language servers, text highlighters, and AI-assisted tooling. 

This parent page outlines the core editing components, language server protocol (LSP) integrations, automated formatters, AI protocol servers, and persistent productivity utilities available in the suite.

---

## Architecture Overview

The editing and tooling layer bridges raw file buffers with syntax-aware parsing, real-time diagnostics, and external client connections via the Model Context Protocol.

```mermaid
title Editor and Tooling Subsystem Architecture
graph TD
    User["UserSession"] --> Editor["SoraEditor [README.md:104]"]
    Editor --> TextMate["TextMateGrammarPipeline [README.md:106]"]
    Editor --> SmaliTools["SmaliTools [README.md:75]"]
    Editor --> XmlTools["XmlTools [README.md:88]"]
    SmaliTools --> SmaliLsp["SmaliLspServer [README.md:77]"]
    XmlTools --> XmlLsp["XmlLspServer [README.md:90]"]
    Mcp["McpServer [README.md:13]"] --> Project["ProjectStorage [README.md:15]"]
```
Sources: `[README.md:13-16]`, `[README.md:75-95]`, `[README.md:104-107]`

---

## 4.1 Code Editor (Sora Editor)

The core editing surface is built upon [Sora Editor](https://github.com/Rosemoe/sora-editor) [README.md:155], enhanced with custom TextMate grammar pipelines [README.md:106]. It delivers native-speed syntax highlighting and robust text manipulation for multiple languages within a resource-constrained mobile environment.

Supported syntax highlighting domains include Java, Smali, ARM assembly, C, XML, and raw hexadecimal dumps [README.md:106]. For non-code application assets, a general-purpose plain text editor mode activates automatically [README.md:106].

For details, see [Code Editor (Sora Editor)](#4.1).

Sources: `[README.md:104-107]`, `[README.md:155-157]`

---

## 4.2 Smali Tools & LSP

Smali maintenance is supported by an integrated Language Server Protocol (LSP) implementation, allowing precise code navigation and editing capabilities. Developers can format code, import or delete Smali files, and quickly copy class or method paths [README.md:75-81].

Advanced code comprehension features include jump-to-definition from register operations, the Class Structure Compass for filtering methods and fields in large classes, and the Smart Smali Explainer, which provides plain-language natural language explanations for selected blocks of bytecode [README.md:82-84].

```mermaid
title Natural Language Space to Code Entity Space: Smali & Navigation Utilities
graph TD
    NL_Explainer["SmartSmaliExplainer"] --> CE_Explainer["SmaliExplainerEngine [README.md:84]"]
    NL_Compass["ClassStructureCompass"] --> CE_Compass["ClassMemberFilter [README.md:83]"]
    NL_Navigation["JumpToDefinition"] --> CE_Navigation["RegisterSymbolResolver [README.md:82]"]
    NL_Lsp["SmaliLspIntegration"] --> CE_Lsp["SmaliLspServer [README.md:77]"]
```
Sources: `[README.md:75-86]`

For details, see [Smali Tools & LSP](#4.2).

---

## 4.3 XML Tools & Data Converter

XML assets and manifest configurations benefit from dedicated language server support, automated formatting, and inline file search [README.md:90-92]. Inline data converters allow values within XML files to be transformed without leaving the editor context [README.md:93].

Complementing XML-specific utilities, the global **Data Converter** provides on-the-fly encoding and decoding across multiple formats, including Base64, Hex, URL encoding, Unicode escapes, XOR ciphers, and color hex previews [README.md:117-122].

For details, see [XML Tools & Data Converter](#4.3).

Sources: `[README.md:88-95]`, `[README.md:117-122]`

---

## 4.4 MCP Server Integration

`androidReverse` embeds a Model Context Protocol (MCP) server that exposes project files to external, MCP-compatible AI clients [README.md:13-15]. Connected AI models can read and modify resources, binary Android XML (AXML), manifests, and Smali files directly [README.md:13-15].

To maintain stability and project integrity, application compilation and APK rebuilding remain strictly manual, user-triggered steps outside the autonomous boundary of the MCP server [README.md:15].

For details, see [MCP Server Integration](#4.4).

Sources: `[README.md:13-16]`

---

## 4.5 Productivity Utilities

To manage complex reverse engineering sessions, `androidReverse` incorporates several persistent auxiliary tools:
* **Global Notebook:** Maintains multi-session notes, offset records, and script snippets [README.md:123].
* **Class Bookmarking:** Pins critical classes for rapid retrieval [README.md:125].
* **Deep Memory Search:** Executes simultaneous regular expression searches across Smali files, XML assets, class identifiers, and native binary patterns [README.md:127].

For details, see [Productivity Utilities](#4.5).

Sources: `[README.md:123-128]`

---

# Page: Code Editor (Sora Editor)

# Code Editor (Sora Editor)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



The Code Editor subsystem powers all in-app text viewing and editing within `androidReverse`, ranging from source code files (Java, Smali, C, ARM assembly) to markup and configuration files (XML, plain text, and hex dumps). Built upon the upstream [Sora Editor](https://github.com/Rosemoe/sora-editor) framework (`[README.md:155-155]()`), the editor integrates robust TextMate grammar pipelines to deliver syntax highlighting, language-aware formatting, and smooth navigation entirely on-device (`[README.md:104-107]()`).

---

## Sora Editor Integration & Architecture

The editing interface embeds the mobile-optimized Sora Editor view to handle large file buffers with minimal memory overhead and responsive touch scrolling. 

```mermaid
graph TD
    UserSelection["UserFileSelection"] -->|Opens| CodeEditorActivity["CodeEditorActivity"]
    CodeEditorActivity -->|Initializes| SoraEditorView["SoraEditorView"]
    SoraEditorView -->|Attaches| EditorLanguageRegistry["EditorLanguageRegistry"]
    EditorLanguageRegistry -->|Selects| TextMatePipeline["TextMatePipeline"]

    style CodeEditorActivity fill:none,stroke:#000,stroke-width:2px
    style SoraEditorView fill:none,stroke:#000,stroke-width:2px
    style EditorLanguageRegistry fill:none,stroke:#000,stroke-width:2px
    style TextMatePipeline fill:none,stroke:#000,stroke-width:2px
```
*Sources: [README.md:104-107](), [README.md:155-155]()*

---

## TextMate Grammar Pipelines

Syntax highlighting and structural analysis are driven by TextMate grammar definitions bundled within the application assets. When a file is loaded, the pipeline evaluates the file extension or MIME type, maps it to the corresponding grammar definition, and applies themes for lexical tokenization.

```mermaid
graph LR
    RawFile["RawFileBuffer"] -->|InspectsExtension| GrammarMatcher["GrammarMatcher"]
    GrammarMatcher -->|LoadsJSON/YAML| TextMatePipeline["TextMateGrammarPipeline"]
    TextMatePipeline -->|Tokenizes| SyntaxHighlighter["SyntaxHighlighterEngine"]
    SyntaxHighlighter -->|Renders| RenderedCanvas["CanvasViewOutput"]

    style RawFile fill:none,stroke:#000,stroke-width:2px
    style GrammarMatcher fill:none,stroke:#000,stroke-width:2px
    style TextMatePipeline fill:none,stroke:#000,stroke-width:2px
    style SyntaxHighlighter fill:none,stroke:#000,stroke-width:2px
    style RenderedCanvas fill:none,stroke:#000,stroke-width:2px
```
*Sources: [README.md:104-107]()*

---

## Supported Syntax Highlighting Modes

The editor supports a comprehensive suite of programming, assembly, and markup languages required for on-device reverse engineering workflows:

* **Java:** Provides syntax tokenization for decompiled classes (`[README.md:19-33]`).
* **Smali:** Highlights registers, directives (`.class`, `.method`), and opcodes for direct bytecode inspection and editing (`[README.md:75-86]`).
* **ARM Assembly & C:** Used in conjunction with native binary analysis outputs and native library modifications (`[README.md:36-46]`, `[README.md:104-107]`).
* **XML:** Powers manifest editing, layout resource customization, and markup navigation (`[README.md:58-65]`, `[README.md:88-95]`).
* **Hex Mode:** Formats binary byte streams for direct hex viewing and patching.
* **Plain Text Editor Mode:** Serves as a general-purpose fallback for ordinary, non-code files (`[README.md:104-107]`).

Sources: [README.md:19-33](), [README.md:36-46](), [README.md:58-65](), [README.md:75-86](), [README.md:88-95](), [README.md:104-107]()

---

# Page: Smali Tools & LSP

# Smali Tools & LSP

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/screenshots/placeholder_smali.png](docs/screenshots/placeholder_smali.png)

</details>



## Purpose & Scope
This page details the Smali tooling and Language Server Protocol (LSP) subsystem within `androidReverse`. It covers on-device Smali editing through Sora Editor, automated formatting, file import and deletion workflows, rapid path copying, jump-to-definition navigation, the Class Structure Compass, and the AI-powered Smart Smali Explainer.

Sources: [`README.md:75-86`](/), [`README.md:104-107`]()

---

## Smali Language Server Protocol (LSP) Architecture
The Smali LSP subsystem provides real-time syntactic and semantic analysis for Dalvik bytecode representations directly on-device. By bridging Sora Editor's text rendering pipeline with language server diagnostics, the LSP enables symbol resolution, error checking, and structural queries without requiring a host PC or external debugging bridges.

```mermaid
graph TD
    UserEdit["UserEditInSoraEditor"] -->|Trigger| TextBuffer["TextBufferObserver"]
    TextBuffer -->|ParseStream| SmaliParser["SmaliLspEngine"]
    SmaliParser -->|ResolveSymbols| SymbolTable["DexSymbolResolver"]
    SymbolTable -->|Diagnostics| LSPClient["SmaliLspClient"]
    LSPClient -->|RenderDecorations| SoraEditor["SoraEditorView"]
```
*Figure 1: Smali LSP processing and decoration pipeline bridging editor events to symbol resolution.*

Sources: [`README.md:75-77`](/), [`README.md:104-107`]()

---

## Direct Smali Editing & Sora Editor Integration
Smali files are loaded directly into the mobile workspace and rendered via Sora Editor, which utilizes TextMate grammar pipelines to deliver syntax highlighting tailored for Smali opcodes, registers, and directives (`.class`, `.method`, `.end method`, `invoke-virtual`, etc.).

- **Syntax Highlighting:** Custom grammar rules highlight registers (`v0`-vN`, `p0`-`pN`), type descriptors (`Ljava/lang/String;`), and instruction prefixes.
- **In-Place Modification:** Edits are streamed directly to the underlying file buffer, marking the project state as modified and ready for downstream APK rebuilding.

Sources: [`README.md:78`](/), [`README.md:104-107`]()

---

## Smali Formatting & File Management
To maintain code readability and structural integrity across decompiled DEX bytecode, `androidReverse` includes built-in transformation and file management utilities:

- **Smali Formatter:** Normalizes indentation, instruction spacing, and directive blocks automatically.
- **Smali Import / Delete:** Allows developers to inject new `.smali` stub files into specific package directories or purge obsolete classes from the project tree [`README.md:80`].
- **Smali Copy Path:** Captures the fully qualified class path, method signature, or field descriptor to the system clipboard for cross-referencing in notes or memory searches [`README.md:81`].

```mermaid
graph TD
    FileAction["FileActionRequested"] -->|Import| StubInjector["SmaliStubInjector"]
    FileAction -->|Delete| CleanUp["ProjectTreeCleaner"]
    FileAction -->|CopyPath| Clipboard["SystemClipboardManager"]
    StubInjector -->|UpdateTree| ProjectTree["WorkspaceTreeModel"]
    CleanUp -->|UpdateTree| ProjectTree
```
*Figure 2: Smali file management operations and workspace synchronization flow.*

Sources: [`README.md:79-81`]()

---

## Advanced Code Insight: Jump-to-Definition, Class Structure Compass, & Smart Smali Explainer
Navigation and comprehension of complex DEX structures are accelerated via specialized assistant tools integrated into the editing suite:

- **Jump-to-Definition:** Resolves method invocations and field accesses across registers, navigating directly to target class definitions or method declarations [`README.md:82`].
- **Class Structure Compass:** Provides a filtered structural index of large classes, allowing developers to jump instantly to specific methods or fields [`README.md:83`].
- **Smart Smali Explainer:** Enables users to highlight any block of Smali instructions and invoke an immediate plain-language translation explaining the operational semantics of the bytecode sequence [`README.md:84`].

Sources: [`README.md:82-84`]()

---

# Page: XML Tools & Data Converter

# XML Tools & Data Converter

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/screenshots/placeholder_xml.png](docs/screenshots/placeholder_xml.png)

</details>



This leaf page details the implementation, architecture, and usage of the XML tooling and general Data Converter subsystems within `androidReverse`. These modules provide on-device XML analysis, language server protocol (LSP) features, formatting, search capabilities, in-place data transformation, and standalone encoding/decoding utilities (Base64, hex, URL, Unicode, XOR, color preview) [README.md:88-94, 117-122]().

---

## 1. XML Language Server Protocol (LSP) & Editing

The XML editing experience is integrated into the mobile environment through **Sora Editor** coupled with a specialized TextMate grammar pipeline [README.md:104-107](). The XML LSP engine provides syntax checking, structural auto-completion, and real-time validation for both standard XML files and binary-decoded Android XML (AXML) files.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["UserTypesOrEditsXML"] --> B["XMLParser"]
    end
    subgraph "CodeEntitySpace"
        B --> C["SoraEditor"]
        C --> D["TextMateGrammarPipeline"]
        D --> E["XmlLspEngine"]
        E --> F["DiagnosticRenderer"]
    end
    F --> G["InteractiveHighlightingAndErrors"]
    
    style A fill:none,stroke:none
    style B fill:none,stroke:none
    style C fill:none,stroke:none
    style D fill:none,stroke:none
    style E fill:none,stroke:none
    style F fill:none,stroke:none
    style G fill:none,stroke:none
```
*Diagram 1: Natural language workflow mapped to Sora Editor and XML LSP code entities.*

Sources: [README.md:88-94, 104-107]()

---

## 2. XML Formatter & Advanced Search

Navigating large Android layout, resource, or manifest files requires robust formatting and search capabilities. 

- **XML Formatter:** Automatically normalizes indentation, handles self-closing tags, and corrects attribute spacing without stripping Android-specific namespace declarations (`xmlns:android`).
- **XML Search:** Supports structural queries, tag-name filtering, and regular expression searching across large XML files on-device.

| Feature | Description | Implementation Target |
|---|---|---|
| **Auto-Formatting** | Indentation and tag balancing | `XmlFormatter` |
| **Targeted Search** | XPath-subset or regex-based query engine | `XmlSearchEngine` |
| **Attribute Inspection** | Fast mapping of resource IDs (`@*android:id/...`) | `ArscAttributeMapper` |

Sources: [README.md:52-53, 88-94]()

---

## 3. In-XML Data Conversion Pipeline

During reverse engineering sessions, developers frequently encounter encoded or obfuscated strings embedded directly within XML resource files (e.g., base64-encoded payloads or hex-escaped character entities). The in-XML data converter allows users to select a text range within the editor and apply inline transformations.

```mermaid
sequenceDiagram
    participant User as "UserSelection"
    participant Editor as "SoraEditor"
    participant Converter as "XmlDataConverter"
    participant Buffer as "DocumentBuffer"

    User->>Editor: "SelectsEncodedString"
    Editor->>Converter: "processSelection(range, algorithm)"
    Converter->>Converter: "DecodeOrEncodePayload"
    Converter-->>Buffer: "replaceText(range, transformedString)"
    Buffer-->>Editor: "RefreshViewAndSyntaxHighlight"
```
*Diagram 2: Sequence flow for in-place XML data conversion.*

Sources: [README.md:88-94, 104-107]()

---

## 4. General Data Converter Utilities

The suite includes a dedicated standalone utility panel for on-the-fly encoding and decoding, eliminating the need for external tools or desktop connections [README.md:117-122]().

### Supported Transformation Algorithms

- **Base64:** Standard and URL-safe Base64 encoding and decoding.
- **Hex ↔ Decimal:** Base conversion for memory offsets and resource IDs.
- **Hex ↔ Text:** Direct byte-to-string representation mapping.
- **URL Encode/Decode:** Percent-encoding management for URIs and deep links.
- **Unicode Escape:** Conversion between literal characters and `\uXXXX` sequences.
- **XOR Cipher:** Quick key-based XOR decryption for simple obfuscated string analysis.
- **Color Hex Preview:** Real-time visual swatch rendering for `#ARGB` and `#RRGGBB` color definitions found in resource XMLs.

```
+-------------------------------------------------------------+
|                     Data Converter Hub                      |
+-------------------------------------------------------------+
| [Base64]  [Hex <-> Dec]  [Hex <-> Text]  [URL Enc/Dec]      |
| [Unicode] [XOR Cipher]   [Color Preview] [XML Inline]       |
+-------------------------------------------------------------+
```

Sources: [README.md:117-122]()

---

# Page: MCP Server Integration

# MCP Server Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This page documents the architecture, capabilities, and operational boundaries of the built-in Model Context Protocol (MCP) server within `androidReverse` [README.md:13-16](). It details how external, MCP-compatible AI clients connect to the on-device environment, which project artifacts are exposed for programmatic inspection and modification (such as raw resources, binary Android XML, manifests, and Smali bytecode), and enforces the structural boundary that mandates manual user-triggered rebuilding [README.md:13-16]().

Sources: [README.md:13-16]()

---

## Architecture & Protocol Overview

The MCP server runs locally within the `androidReverse` runtime container, exposing a standardized interface for AI agents to interact with active reverse engineering projects. By implementing the Model Context Protocol specifications, the server translates tool calls and resource requests from external LLM clients into direct filesystem and AST modifications on the device.

```mermaid
graph TD
    A["AIClient"] -->| "MCP Protocol (JSON-RPC)" | B["McpServerEngine"]
    B -->| "Reads/Writes" | C["ProjectArtifacts"]
    C --> D["Resources"]
    C --> E["AXML & Manifest"]
    C --> F["Smali Bytecode"]
    
    subgraph "NaturalLanguageSpace"
        A
    end
    
    subgraph "CodeEntitySpace"
        D
        E
        F
    end
```

Sources: [README.md:13-16]()

---

## Editable Artifact Space

AI clients connected via the MCP server are granted targeted access to specific mutable components of an unpacked APK project. The architecture categorizes editable entities into four primary domains:

| Artifact Category | Target Formats | Description & Agent Capabilities |
|-------------------|----------------|----------------------------------|
| **Resources** | `res/` values, drawables | In-place editing of string tables, configuration values, and non-compiled asset references [README.md:60-60]() |
| **AXML Files** | Binary XML layout files | Direct parsing and manipulation of compiled layout trees [README.md:61-61]() |
| **Manifest** | `AndroidManifest.xml` | Programmatic modification of component declarations, permissions, and application attributes [README.md:62-62]() |
| **Smali Code** | `.smali` source files | Instruction-level editing, method replacement, and logic adjustment within disassembled DEX bytecode [README.md:78-78]() |

```mermaid
graph LR
    MCP["McpServerEngine"] -->| "Edit Request" | RES["ResourceParser"]
    MCP -->| "Edit Request" | AXML["AXMLPrinter"]
    MCP -->| "Edit Request" | MAN["ManifestEditor"]
    MCP -->| "Edit Request" | SMA["SmaliEditor"]
    
    RES -->| "Update" | FS1["res/values/"]
    AXML -->| "Update" | FS2["res/layout/"]
    MAN -->| "Update" | FS3["AndroidManifest.xml"]
    SMA -->| "Update" | FS4["smali/"]

    subgraph "NaturalLanguageSpace"
        MCP
    end

    subgraph "CodeEntitySpace"
        RES
        AXML
        MAN
        SMA
        FS1
        FS2
        FS3
        FS4
    end
```

Sources: [README.md:13-16](), [README.md:60-64](), [README.md:78-78]()

---

## The Manual Rebuild Boundary

A core security and stability guarantee of the `androidReverse` MCP integration is the **Manual Rebuild Boundary**. While AI clients have full autonomy to read, analyze, and patch individual resource files, manifest declarations, and Smali classes, they are strictly prohibited from initiating package compilation, APK repacking, or cryptographic signing [README.md:13-16]().

```mermaid
graph TD
    A["AIClient"] -->| "Modifies Smali / AXML / Resources" | B["ProjectWorkspace"]
    B -->| "Pending Modifications" | C["UserReviewDashboard"]
    C -->| "Manual Trigger" | D["ApkRebuilder"]
    D -->| "Keystore Sign" | E["SignatureManager"]
    E -->| "Output" | F["SignedAPK"]

    subgraph "AIExecutionBoundary"
        A
        B
    end

    subgraph "ManualRebuildBoundary"
        C
        D
        E
        F
    end
```

### Safety and State Rationale
1. **Compilation Failures**: Automated AI agents lack real-time visual feedback loops for AAPT2 or smali compilation syntax errors, which could leave project directories in corrupted states.
2. **Cryptographic Integrity**: Signing rebuilt binaries requires access to sensitive keystore credentials (`JKS`) managed exclusively through the on-device Signature Manager [README.md:71-71]().
3. **User-in-the-Loop Verification**: Enforcing a manual boundary ensures that every code mutation injected by an external LLM is inspected by the researcher before package assembly [README.md:13-16]().

Sources: [README.md:13-16](), [README.md:70-71]()

---

# Page: Productivity Utilities

# Productivity Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/screenshots/placeholder_notebook.png](docs/screenshots/placeholder_notebook.png)

</details>



This section details the productivity utilities embedded within `androidReverse`, which are designed to streamline reverse engineering sessions by providing cross-session note-taking, rapid class pin management, and a high-performance cross-domain search engine [README.md:117-130]().

---

## Global Notebook

The **Global Notebook** is a persistent data storage utility that allows security analysts and reverse engineers to record insights, document code offsets, save code snippets, and maintain an audit trail across multiple debugging and analysis sessions [README.md:123-124]().

Unlike temporary scratchpads, the Global Notebook retains its contents between app launches, ensuring that critical findings discovered during deep binary analysis or Smali inspection are never lost. Analysts can reference specific memory addresses, hook locations, or vulnerable method signatures alongside project-specific files.

```mermaid
graph TD
    User["UserSession"] -->|RecordNotes| NotebookManager["GlobalNotebook"]
    NotebookManager -->|PersistentStorage| SQLiteStore["PersistentStore"]
    NotebookManager -->|ExportSnippets| Clipboard["ClipboardOrFile"]

    sub5["Sources: README.md"]
```
*Sources: [README.md:123-124]()*

---

## Class Bookmarking

**Class Bookmarking** provides a fast-access pin mechanism designed for large-scale APK analysis where navigating through thousands of decompiled classes can become a bottleneck [README.md:125-126]().

Key characteristics of the bookmarking system include:
- **Instant Pinning:** Flag critical classes (e.g., custom cryptography implementations, root detection routines, or license validators) with a single interaction.
- **Session Persistence:** Bookmarked classes remain pinned across app restarts and project reloads.
- **Quick Jump Navigation:** Provides a centralized index view to instantly jump from the bookmark list to the active decompiler or Smali editor view for that class.

```mermaid
graph TD
    DecompilerView["DecompilerView"] -->|ToggleBookmark| BookmarkEngine["ClassBookmarker"]
    BookmarkEngine -->|PinClass| BookmarkRegistry["BookmarkedClassRegistry"]
    BookmarkRegistry -->|FastAccess| NavigationDrawer["NavigationDrawer"]

    sub6["Sources: README.md"]
```
*Sources: [README.md:125-126]()*

---

## Deep Memory Search

The **Deep Memory Search** engine is a multi-domain scanning utility capable of executing regular expression (`regex`) queries across disparate file formats and internal representation layers simultaneously [README.md:127-128]().

### Search Domains
The search engine targets four distinct data spaces concurrently:
1. **Smali Bytecode:** Search for instruction sequences, register assignments, or method invocations across disassembled `.smali` files.
2. **XML Resources & Manifest:** Query layout attributes, string resources, and permission declarations inside binary or decoded XML files.
3. **Class Names:** Locate specific packages, fully qualified class identifiers, or inner-class naming structures.
4. **Native Binary Patterns:** Scan embedded native shared libraries (`.so` files) or symbol tables for matching byte or string patterns.

```mermaid
graph TD
    UserQuery["RegexQueryInput"] --> SearchEngine["DeepMemorySearchEngine"]
    
    SearchEngine -->|ScanSmali| SmaliFiles[".smaliFiles"]
    SearchEngine -->|ScanXML| XmlManifest["XMLAndManifest"]
    SearchEngine -->|ScanClasses| ClassRegistry["ClassDescriptors"]
    SearchEngine -->|ScanNative| NativeBinaries["NativePatterns.so"]

    SmaliFiles --> ConsolidatedResults["UnifiedSearchResults"]
    XmlManifest --> ConsolidatedResults
    ClassRegistry --> ConsolidatedResults
    NativeBinaries --> ConsolidatedResults

    sub7["Sources: README.md"]
```
*Sources: [README.md:127-128]()*

---

## Cross-Domain Data Flow

The following diagram illustrates how natural language queries and analytical bookmarks interact with underlying code entities within the productivity subsystem.

```mermaid
graph TD
    NLS["UserQuerySpace"] -->|RegexPattern| DMS["DeepMemorySearch"]
    DMS -->|MatchFound| CES1["Ljava/com/example/TargetClass;"]
    DMS -->|MatchFound| CES2["AndroidManifest.xml"]
    DMS -->|MatchFound| CES3["libnative-core.so"]
    
    User["Analyst"] -->|PinAction| BM["ClassBookmarker"]
    BM -->|StoreReference| CES1
    
    User -->|RecordInsight| NB["GlobalNotebook"]
    NB -->|ReferenceCode| CES1

    sub8["Sources: README.md"]
```
*Sources: [README.md:123-128]()*

---

# Page: Documentation Assets

# Documentation Assets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/screenshots/placeholder_dashboard.png](docs/screenshots/placeholder_dashboard.png)

</details>



## Purpose and Scope
This page provides an overview of the `docs/` directory structure within the `androidReverse` repository, detailing how visual assets and screenshots are organized, referenced from the main `README.md`, and maintained. As a parent documentation page, it outlines high-level asset management strategies while delegating specific inventories and technical metadata conventions to its child pages.

For granular inventories of screenshot placeholders, see [Screenshot Catalog](#5.1). For file naming rules, relative path conventions, and embedded color profile metadata, see [Asset Conventions & Metadata](#5.2).

---

## README Visual References & Documentation Tree
The repository maintains its visual documentation inside the `docs/` hierarchy, serving markdown references in the root `README.md`. These assets illustrate key functional modules—such as the dashboard, Smali editor, control flow graphs (CFG), and deep memory search utilities—without bloating the core source tree.

```mermaid
graph TD
    A["README.md"] --> B["docs/screenshots/placeholder_dashboard.png"]
    A --> C["docs/screenshots/placeholder_smali.png"]
    A --> D["docs/screenshots/placeholder_cfg.png"]
    A --> E["docs/screenshots/placeholder_callgraph.png"]
    A --> F["docs/screenshots/placeholder_xml.png"]
    A --> G["docs/screenshots/placeholder_notebook.png"]
```
*Diagram 1: Mapping of root README references to visual asset files inside the documentation directory.*

Sources: `docs/screenshots/placeholder_dashboard.png:1-19`

---

## Asset Management & Capture Pipeline
Visual assets in the repository follow strict preservation of capture parameters, including embedded EXIF properties and Display P3 color profiles generated during on-device testing (`Android BP2A.250605.031.A3`). 

```mermaid
graph TD
    H["AndroidDeviceCapture"] --> I["DisplayP3ColorSpace"]
    I --> J["EXIFMetadataExtraction"]
    J --> K["docs/screenshots/placeholder_dashboard.png"]
```
*Diagram 2: Flow of raw screen captures containing ICC profiles and EXIF metadata into the repository asset tree.*

Sources: `docs/screenshots/placeholder_dashboard.png:1-3`

---

## Summary of Child Documentation

- **Screenshot Catalog**: Inventory of all `docs/screenshots/` placeholder images, their corresponding UI components (dashboard, Smali, CFG, callgraph, XML, notebook), and table placements within the root `README.md`. For details, see [Screenshot Catalog](#5.1).
- **Asset Conventions & Metadata**: Guidelines for adding or replacing screenshots, including naming schemes, relative path resolution, embedded EXIF/ICC (Display P3) metadata preservation, and repository size management. For details, see [Asset Conventions & Metadata](#5.2).

---

# Page: Screenshot Catalog

# Screenshot Catalog

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/screenshots/placeholder_dashboard.png](docs/screenshots/placeholder_dashboard.png)
- [docs/screenshots/placeholder_notebook.png](docs/screenshots/placeholder_notebook.png)
- [docs/screenshots/placeholder_smali.png](docs/screenshots/placeholder_smali.png)

</details>



## Purpose and Scope
This page establishes the inventory, technical breakdown, and documentation placement mapping for all screenshot and placeholder assets maintained under the `docs/screenshots/` directory of the `androidReverse` repository. These visual assets serve dual purposes: they act as structured functional illustrations within the project's primary `README.md` layout tables, and they provide visual verification anchors across the wiki documentation suite. This catalog details each asset's specific UI scope (such as the main dashboard, radare2 Control Flow Graph canvas, Smali editor, and Global Notebook), its underlying image properties (including embedded EXIF and Display P3 color profiles), and its exact integration path within markdown tables.

Sources: [docs/screenshots/placeholder_dashboard.png:1-19](), [docs/screenshots/placeholder_notebook.png:1-11](), [docs/screenshots/placeholder_smali.png:1-30]()

---

## Screenshot Inventory & README Table Placement
The documentation suite relies on a standardized set of placeholder captures that map to core subsystems of the on-device reverse engineering pipeline. Each placeholder asset corresponds to a specific functional interface within the application architecture.

| Asset Filename | Target UI / Subsystem | Functional Scope Illustrated | README Table Placement Context |
| :--- | :--- | :--- | :--- |
| `placeholder_dashboard.png` | Main Dashboard & Ingestion | APK/XAPK/APKS parsing, tree-view navigation, and global extraction status. | Core Suite Overview & Ingestion Table |
| `placeholder_smali.png` | Sora Editor & Smali LSP | Smali syntax highlighting, jump-to-definition, and Class Structure Compass. | Code Editing & Smali Tooling Table |
| `placeholder_cfg.png` | Radare2 Control Flow Graph | Basic block visualization, branch instructions, and pseudo-C block inspection. | Native Binary Analysis & CFG Table |
| `placeholder_callgraph.png` | Radare2 Xref / Call Graph | Cross-reference tracing, function call hierarchies, and import/export linkages. | Native Analysis Engine Table |
| `placeholder_xml.png` | XML Tools & LSP | Manifest parsing, resource table mapping, and in-XML data conversion. | Resource & XML Editing Table |
| `placeholder_notebook.png` | Productivity Utilities | Global Notebook, class bookmarking, and Deep Memory Search results. | Tooling & Productivity Table |

```mermaid
graph TD
    A["README.md Tables"] --> B["docs/screenshots/placeholder_dashboard.png"]
    A --> C["docs/screenshots/placeholder_smali.png"]
    A --> D["docs/screenshots/placeholder_cfg.png"]
    A --> E["docs/screenshots/placeholder_callgraph.png"]
    A --> F["docs/screenshots/placeholder_xml.png"]
    A --> G["docs/screenshots/placeholder_notebook.png"]
    
    B --> H["Dashboard Subsystem"]
    C --> I["Smali LSP & Sora Editor"]
    D --> J["Radare2 JNI CFG Canvas"]
    E --> F["Call Graph & Xref Engine"]
    F --> K["AXML & XML LSP"]
    G --> L["Global Notebook & Search"]

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
Sources: [docs/screenshots/placeholder_dashboard.png:1-19](), [docs/screenshots/placeholder_notebook.png:1-11](), [docs/screenshots/placeholder_smali.png:1-30]()

---

## Asset Technical Profile & EXIF Metadata Architecture
An examination of the binary structure of the placeholder assets stored in `docs/screenshots/` reveals embedded interchange format headers containing device telemetry and color profile metadata captured during asset generation.

For instance, `placeholder_dashboard.png`, `placeholder_notebook.png`, and `placeholder_smali.png` incorporate structured EXIF blocks and `ICC_PROFILE` data streams:
- **Device Make / Model Model Specifiers**: Observed device string annotations such as `Android BP2A.250605.031.A3`.
- **Capture Timestamps**: Consistent capture timestamps (e.g., `2026:06:17 11:32:05` to `2026:06:17 11:35:19`).
- **Color Space Profiles**: Embedded `ICC_PROFILE` definitions specifying `Display P3 Gamut with sRGB Transfer` linked to `Google Inc. 2016` primaries.

```mermaid
graph TD
    subgraph "Image Binary Structure"
        M1["EXIF Header Tags"]
        M2["Android Device String: BP2A.250605.031.A3"]
        M3["Capture Timestamp: 2026:06:17"]
        M4["ICC Profile: Display P3 Gamut"]
        M5["JFIF / PNG Payload Streams"]
    end

    subgraph "Repository Storage Space"
        R1["docs/screenshots/placeholder_dashboard.png"]
        R2["docs/screenshots/placeholder_smali.png"]
        R3["docs/screenshots/placeholder_notebook.png"]
    end

    M1 --> R1
    M2 --> R1
    M3 --> R2
    M4 --> R3
    M5 --> R1 & R2 & R3

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
Sources: [docs/screenshots/placeholder_dashboard.png:1-19](), [docs/screenshots/placeholder_notebook.png:1-11](), [docs/screenshots/placeholder_smali.png:1-30]()

---

# Page: Asset Conventions & Metadata

# Asset Conventions & Metadata

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/screenshots/placeholder_callgraph.png](docs/screenshots/placeholder_callgraph.png)
- [docs/screenshots/placeholder_cfg.png](docs/screenshots/placeholder_cfg.png)
- [docs/screenshots/placeholder_xml.png](docs/screenshots/placeholder_xml.png)

</details>



## Purpose and Scope

This page establishes the technical conventions and metadata requirements for managing visual assets—specifically screenshots and UI captures—within the `androidReverse` documentation repository (`https://github.com/UltraSina/androidReverse`). Maintaining consistent asset structures ensures that documentation linked from the main `README.md` and wiki pages renders reliably across platforms, preserves accurate colorimetry via embedded device profiles, and prevents repository bloat.

Sources: `docs/screenshots/placeholder_callgraph.png:1-4()`, `docs/screenshots/placeholder_cfg.png:1-4()`, `docs/screenshots/placeholder_xml.png:1-4()`

---

## Screenshot Naming & Relative Path Conventions

All visual documentation artifacts must reside within the designated `docs/screenshots/` directory. Relative paths from the root `README.md` or markdown documentation pages must point directly to this directory.

### Naming Schema

*   **Placeholders / Templates:** `placeholder_<feature>.png` (e.g., `placeholder_callgraph.png`, `placeholder_cfg.png`, `placeholder_xml.png`).
*   **Feature Captures:** `<module>_<action>.png` (e.g., `radare2_cfg_canvas.png`, `sora_editor_smali.png`).
*   **Resolution Targets:** Captures should match standard mobile display resolutions or scaled equivalents to maintain legibility when rendered in documentation grids.

```mermaid
graph TD
    A["Root Repository (androidReverse)"] --> B["docs/"]
    B --> C["docs/screenshots/"]
    C --> D["placeholder_callgraph.png"]
    C --> E["placeholder_cfg.png"]
    C --> F["placeholder_xml.png"]
    
    style A fill:none,stroke:#000,stroke-width:1px
    style B fill:none,stroke:#000,stroke-width:1px
    style C fill:none,stroke:#000,stroke-width:1px
    style D fill:none,stroke:#000,stroke-width:1px
    style E fill:none,stroke:#000,stroke-width:1px
    style F fill:none,stroke:#000,stroke-width:1px
```
*Sources: `docs/screenshots/placeholder_callgraph.png:1-3()`, `docs/screenshots/placeholder_cfg.png:1-3()`, `docs/screenshots/placeholder_xml.png:1-3()`*

---

## Embedded Metadata Analysis (EXIF & Display P3 ICC Profiles)

Observing captures generated by the test environment (`Android BP2A.250605.031.A3`), binary asset analysis reveals specific embedded metadata blocks that are preserved or stripped depending on optimization steps.

### EXIF and JFIF Properties

Captured assets contain standard Exchangeable Image File Format (EXIF) headers containing device build identifiers, capture timestamps, and software tags.

| Metadata Field | Observed Value / Format | Description |
| :--- | :--- | :--- |
| **Device Build** | `Android BP2A.250605.031.A3` | Operating system build fingerprint during capture. |
| **Timestamps** | `2026:06:17 11:33:41` (etc.) | Exact creation and modification timestamps. |
| **Color Space** | `ICC_PROFILE` (`Display P3`) | Wide color gamut profile with sRGB transfer function. |
| **Compression** | `JFIF / JPEG` (Marker `0xFFE1`, `0xFFE2`) | Standard compressed image container segments. |

```mermaid
graph TD
    A["RawCapture[AndroidDevice]"] --> B["EXIFHeaderParser"]
    B --> C["ExtractBuildInfo[Android_BP2A.250605.031.A3]"]
    B --> D["ExtractICCProfile[Display_P3_Gamut]"]
    B --> E["ExtractTimestamp[2026:06:17]"]
    
    style A fill:none,stroke:#000,stroke-width:1px
    style B fill:none,stroke:#000,stroke-width:1px
    style C fill:none,stroke:#000,stroke-width:1px
    style D fill:none,stroke:#000,stroke-width:1px
    style E fill:none,stroke:#000,stroke-width:1px
```
*Sources: `docs/screenshots/placeholder_callgraph.png:1-4()`, `docs/screenshots/placeholder_cfg.png:1-4()`, `docs/screenshots/placeholder_xml.png:1-4()`*

---

## Repository Size & Compression Considerations

Because `androidReverse` is distributed via Git, uncontrolled addition of high-resolution device screenshots can exponentially inflate repository cloning times and storage footprints.

### Optimization Guidelines

1.  **Color Profile Stripping:** While Display P3 ICC profiles (`mntrRGB XYZ ... Display P3 Gamut`) are generated natively by newer Android OS builds, unnecessary profile bloat should be compressed or normalized where color fidelity is non-critical.
2.  **Lossless Compression:** PNG assets should be processed through optimization pipelines (e.g., `oxipng`, `pngquant`) to reduce IDAT chunk sizes without destroying text legibility in UI snippets.
3.  **File Size Thresholds:** Individual screenshot files must not exceed **500 KB** unless high-DPI syntax highlighting inspection requires lossless density.

Sources: `docs/screenshots/placeholder_callgraph.png:3-5()`, `docs/screenshots/placeholder_cfg.png:3-5()`, `docs/screenshots/placeholder_xml.png:3-5()`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This glossary defines the core domain terms, file formats, analysis engines, tool protocols, and UI subsystems referenced throughout the `androidReverse` codebase and documentation. It establishes precise technical definitions and maps high-level feature names to their implementation domains and references within `README.md`.

Sources: [README.md:1-157]()

---

## 1. Core Binary & Packaging Formats

### AXML (Android Binary XML)
A compiled, binary-encoded version of Android XML layout and manifest files (`AndroidManifest.xml`). Unlike plain text XML, AXML replaces tag names, attribute names, and namespaces with integer pool indices to optimize parsing speed and reduce binary footprint on mobile devices. `androidReverse` features hardened reflection-backed decoding via `AXMLPrinter` to bypass obfuscation [README.md:52-53, 61].
Sources: [README.md:52-53]()

### ARSC (`resources.arsc`)
The compiled binary resource table file packaged inside Android APKs. It maps resource IDs (e.g., `0x7f040001`) to file paths, strings, styles, and primitive values across various device configurations (locales, screen densities). `androidReverse` provides deep resource table parsing, string pool navigation, and in-place resource editing [README.md:53, 60].
Sources: [README.md:53]()

### DEX (Dalvik Executable)
The compiled bytecode format executed by Android's runtime (ART / Dalvik). DEX files contain compiled Java/Kotlin classes packaged for the Android environment. In `androidReverse`, DEX bytecode is parsed, decompiled via multiple selectable engines, or navigated through Smali representations [README.md:19-33, 75-85].
Sources: [README.md:19-33]()

### Smali
The human-readable text representation of Dalvik bytecode. Smali allows developers and security analysts to view, modify, and recompile DEX bytecode instruction-by-instruction. `androidReverse` provides inline Smali editing, formatting, LSP support, jump-to-definition, and structural exploration [README.md:75-85].
Sources: [README.md:75-85]()

### JKS (Java KeyStore)
A repository of security certificates (private keys and trusted certificates) used for code signing. In `androidReverse`, the Signature Manager allows users to create, import, export, and inspect JKS keystores to sign rebuilt APKs on-device [README.md:71, 129].
Sources: [README.md:71]()

### XAPK / APKS
Bundled or split application package formats used to distribute Android apps that exceed single-APK size limits or utilize Google Play's dynamic delivery. `androidReverse` supports universal extraction of `.apk`, `.xapk`, and split `.apks` directly from device storage or installed applications [README.md:51].
Sources: [README.md:51]()

---

## Diagram: Packaging and Format Processing Pipeline

```mermaid
graph TD
    XAPK["XAPK/APKS/APK Input"] --> Ext["Universal Extraction"]
    Ext --> AXML["AXML Binary Files"]
    Ext --> ARSC["resources.arsc"]
    Ext --> DEX["DEX Bytecode"]
    
    AXML --> DecA["Reflection AXMLPrinter"]
    ARSC --> DecB["Resource Table Parser"]
    DEX --> DecC["Smali & Decompilers"]
    
    DecA --> Reb["APK Rebuilder"]
    DecB --> Reb
    DecC --> Reb
    Reb --> Sign["JKS Signature Manager"]
```
Sources: [README.md:51-54, 70-71]()

---

## 2. Analysis & Decompilation Engines

### Krakatau
A Java bytecode-level decompiler and assembler engine integrated as one of the eight selectable Java decompilers. Krakatau excels at strict bytecode accuracy and handling complex or non-standard control flows [README.md:28, 157].
Sources: [README.md:28, 157]()

### Vineflower
An advanced modern fork of the Fernflower decompiler. Integrated into `androidReverse` as a per-class selectable Java decompiler, Vineflower is recognized for robust control flow recovery and clean lambda/generics translation [README.md:29, 157].
Sources: [README.md:29, 157]()

### Jadx IR (Intermediate Representation)
The raw intermediate representation view exposed by the Jadx decompiler engine. It provides analysts with a lower-level view of Jadx's SSA (Static Single Assignment) form prior to final high-level Java code generation [README.md:32].
Sources: [README.md:32]()

### Unflutter
An integrated analysis helper targeting Flutter applications. Unflutter parses Dart AOT (Ahead-Of-Time) compiled binaries to recover function names, symbol tables, and structural metadata from stripped Flutter applications [README.md:99].
Sources: [README.md:99]()

### il2cpp
Unity's Intermediate Language to C++ compilation technology. `androidReverse` includes native `il2cpp` metadata parsing and function recovery to reconstruct class structures, method signatures, and string tables from Unity-based Android games [README.md:100].
Sources: [README.md:100]()

### radare2
An open-source portable native binary analysis framework embedded into `androidReverse` via JNI. It powers low-level architectural inspection, disassembly, hex editing, and control flow graph generation for native libraries (`.so`) [README.md:38-46, 156].
Sources: [README.md:38-46, 156]()

### Pseudo-C
A human-readable C-like representation of native assembly generated by decompilers such as `radare2`. It abstracts raw CPU registers and jump instructions into structured loops, conditionals, and assignments [README.md:42].
Sources: [README.md:42]()

### CFG (Control Flow Graph)
A directed graph representation of all paths traversed through a program during its execution, rendered as an interactive draggable node canvas with pinch-to-zoom capabilities built on Compose Canvas within the native analysis suite [README.md:40].
Sources: [README.md:40]()

### xref (Cross-references)
Pointers indicating where specific functions, methods, global variables, or fields are referenced across a codebase. `androidReverse` provides depth-adjustable xref tracing for both Java/Smali and native binaries [README.md:41].
Sources: [README.md:41]()

---

## Diagram: Natural Language Space to Code Entity Space (Analysis Subsystem)

```mermaid
graph TD
    NLP1[""Java Decompilation Selector""] --> Code1[""CfrEngine, ProcyonEngine, KrakatauEngine, VineflowerEngine, JadxEngine""]
    NLP2[""Native Binary Analysis""] --> Code2[""Radare2JniInterface, CfgCanvasView, CallGraphTracer""]
    NLP3[""Cross-Platform Support""] --> Code3[""UnflutterParser, Il2cppMetadataDecoder""]
    
    subicon1[""UI Action Layer""]
    subicon2[""Core Execution Layer""]
    
    NLP1 -.-> subicon1
    Code1 -.-> subicon2
```
Sources: [README.md:19-46, 97-100]()

---

## 3. Editor, Grammar & Protocol Architecture

### Sora Editor
The high-performance mobile code editor component integrated into `androidReverse`. It supports rich line numbering, selection handles, extended viewports, and custom rendering pipelines [README.md:106, 155].
Sources: [README.md:106, 155]()

### TextMate Grammar
A declarative text-pattern definition standard (using Oniguruma regular expressions) utilized by Sora Editor to drive syntax highlighting rules. `androidReverse` implements TextMate grammar pipelines for Java, Smali, ARM assembly, C, XML, and hex views [README.md:106].
Sources: [README.md:106]()

### LSP (Language Server Protocol)
A standardized protocol decoupling language analysis features (such as auto-formatters, diagnostics, and jump-to-definition) from the text editor interface. `androidReverse` implements dedicated LSP integrations for both Smali and XML files [README.md:77, 90].
Sources: [README.md:77, 90]()

### JNI (Java Native Interface)
The programming framework that enables Java code running in the Android Runtime (ART) to interact with native applications and libraries written in C/C++. `androidReverse` uses JNI to embed and interface directly with the high-performance `radare2` binary analysis engine [README.md:38].
Sources: [README.md:38]()

### MCP (Model Context Protocol)
An open protocol enabling AI models to securely connect to data sources and developer tools. `androidReverse` includes a built-in MCP server that allows compatible AI clients to inspect and edit resources, AXML, manifests, and Smali files directly within an active project workspace [README.md:13-16].
Sources: [README.md:13-16]()

---

## 4. Navigation & Search Utilities

### Deep Memory Search
A high-performance pattern matching engine capable of executing simultaneous regular expression searches across Smali instructions, XML documents, class names, and native binary signatures within an app project [README.md:127].
Sources: [README.md:127]()

### Class Structure Compass
An on-screen navigation tool designed for large classes. It provides instant filtering and jump-to-definition capabilities for individual methods and fields within complex Smali or decompiled classes [README.md:83].
Sources: [README.md:83]()

### Display P3 / EXIF
Advanced color space and image metadata standards associated with the high-fidelity UI assets, professional image editor outputs, and screenshot captures documented across the repository [README.md:64].
Sources: [README.md:64]()

---

## Diagram: Natural Language Space to Code Entity Space (Utilities & Storage)

```mermaid
graph TD
    TermA[""Deep Memory Search""] --> EntityA[""RegexSearchEngine, SmaliQueryMatcher, NativePatternScanner""]
    TermB[""Class Structure Compass""] --> EntityB[""ClassCompassView, MemberFilterAdapter, MethodIndexTree""]
    TermC[""Global Notebook""] --> EntityC[""PersistentNotesRepository, OffsetTrackerDatabase""]
    TermD[""Data Converter""] --> EntityD[""Base64Transformer, XorCipherUtility, ColorHexPreviewer""]
```
Sources: [README.md:117-128]()