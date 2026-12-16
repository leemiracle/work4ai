# Page: Overview

# 1. Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [KC.py](KC.py)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [screenshots/image1.png](screenshots/image1.png)

</details>



`ghidra_kernelcache` is a comprehensive Ghidra Python framework designed to accelerate the reverse engineering of iOS kernelcaches and macOS kernel/KEXT binaries [README.md:1-7](). By automating C++ class hierarchy reconstruction, virtual table recovery, namespace assignment, PAC exploration, and cross-reference propagation, the framework reduces the manual effort required to produce readable decompiler output in Ghidra [README.md:3-23]().

```mermaid
---
title: "ghidra_kernelcache High-Level Architecture"
---
graph TD
    User["User / Ghidra GUI"] -->|Invokes Keybinding Meta-Shift-K| Script["KC.py"]
    Script -->|Parses iometa Output| Parser["utils.iometa:ParseIOMeta"]
    Parser -->|Builds Object Graph| Core["utils.ios_kc:kernelCache"]
    Core -->|Reconstructs Hierarchies| Structs["Class Structures & Namespaces"]
    Core -->|Fixes Virtual Tables| Vtables["_defineVtable & fixMethodTable"]
    Core -->|Resolves PAC Pointers| Pac["utils.ios_kc:explore_pac"]
```

Sources: `README.md:1-24`, `KC.py:1-41`

## Repository Structure and Core Components

The framework is organized around a set of top-level user invocation scripts and modular backend utilities located in the `utils/` directory [README.md:7](). 

```mermaid
---
title: "Repository Component Layout"
---
graph LR
    Root["ghidra_kernelcache/"] --> Script["KC.py"]
    Root --> Utils["utils/"]
    Utils --> Helpers["utils.helpers"]
    Utils --> IOSKC["utils.ios_kc"]
    Utils --> IOMeta["utils.iometa"]
    Root --> Signatures["signatures/"]
    Root --> Logos["logos/"]
```

Sources: `README.md:7`, `KC.py:1-41`

## Child Pages

This parent page provides a high-level summary of the framework architecture and capabilities. For detailed, step-by-step procedures and advanced recipes, refer to the following child pages:

- **1.1 Getting Started & Installation** — Covers script directory configuration in Ghidra 10.1+, iometa symbol file generation, keybindings (`Meta-Shift-K`), toolbar icon integration, and walkthrough galleries [README.md:25-123]().
- **1.2 Analysis Workflows** — Covers end-to-end usage recipes including full iOS kernelcache symbolication, per-bundle processing, macOS KEXT analysis with shared project archives, and custom class reconstruction [README.md:39-96]().

Sources: `README.md:25-123`, `KC.py:1-41`

---

# Page: Getting Started & Installation

# Getting Started & Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [KC.py](KC.py)
- [README.md](README.md)
- [jsymbols.py](jsymbols.py)
- [screenshots/image12.png](screenshots/image12.png)

</details>



## Purpose and Scope
This page details the end-to-end installation and bootstrapping procedure for integrating the `ghidra_kernelcache` framework into Ghidra (version 10.1+). It covers repository deployment, configuring Ghidra's Script Manager, generating binary metadata using external tooling like `iometa` and `jtool2`, mapping keybindings and toolbar icons, and inspecting the resulting Ghidra workspace artifacts (bookmarks, namespaces, structures, and virtual tables).

Sources: `README.md:1-57`, `KC.py:1-5`

---

## Ghidra Environment Setup & Installation
The framework requires **Ghidra 10.1_PUBLIC** or later (tested up to 10.2_DEV) and is not backward compatible due to underlying API dependencies.

To install the scripts into your local Ghidra environment:
1. Clone the repository into your local machine:
   ```sh
   git clone https://github.com/0x36/ghidra_kernelcache.git
   ```
2. Open Ghidra, navigate to **Window → Script Manager**.
3. Click on **Script Directory** and add the path to the cloned `ghidra_kernelcache` directory.
4. Locate the `iOS → kernel` category inside the Script Manager to view the available plugins. Checking these plugins exposes them directly in the Ghidra toolbar and registers their keyboard shortcuts.

```mermaid
graph TD
    A["CloneRepo"] --> B["OpenGhidra"]
    B --> C["WindowScriptManager"]
    C --> D["AddScriptDirectory"]
    D --> E["EnablePluginsiOSKernel"]
    E --> F["ToolbarAndKeybindingRegistration"]

    sub:Sources
    B -.-> S1["README.md:25-36"]
    end
```
Sources: `README.md:25-36`

---

## Generating Metadata via `iometa` and `jtool2`
`ghidra_kernelcache` relies on structural metadata extracted from iOS kernel binaries prior to loading. The primary engine for this is `iometa`, a standalone tool developed by Siguza that parses C++ class layouts, hierarchies, and virtual tables directly from kernel binaries.

Run the following commands to prepare your symbol and metadata files before opening the image in Ghidra:
```sh
# Generate C++ class and vtable metadata
$ iometa -n -A /tmp/kernel A10-legacy.txt > /tmp/kernel.txt

# Optional: symbolicate addresses using jtool2
$ jtool2 --analyze /tmp/kernel
```

**Crucial Loading Rule**: When loading the kernelcache into Ghidra, **DO NOT USE BATCH IMPORT**. Load it strictly as a standard **Mach-O image**.

Sources: `README.md:39-56`

---

## Script Configuration, Keybindings, and Toolbar Icons
Ghidra Python scripts within the repository define their execution metadata directly via header comments. For instance, `KC.py` configures its category, toolbar icon, and keybinding using Ghidra script tags:

```python
#@category iOS.kernel
#@toolbar logos/kc.png
#@keybinding Meta Shift K
```

When enabled via the Script Manager, these scripts map to specific shortcuts and toolbar buttons:
* `Meta Shift K`: Invokes the primary `kernelCache` loader (`KC.py`), prompting for the `iometa` text output path and initiating full class processing.
* Additional script entrypoints (such as `jsymbols.py`) allow supplemental symbol imports under the same `iOS.kernel` category.

```mermaid
graph TD
    A["UserAction"] -->|"Meta Shift K"| B["KC.py"]
    B -->|"askString"| C["ParseIOMeta"]
    C -->|"getObjects"| D["kernelCache"]
    D -->|"process_all_classes"| E["GhidraWorkspace"]

    sub:Sources
    A -.-> S1["KC.py:1-5"]
    B -.-> S2["KC.py:18-41"]
    C -.-> S3["KC.py:22-23"]
    D -.-> S4["KC.py:24-28"]
    end
```
Sources: `KC.py:1-41`, `jsymbols.py:1-26`, `README.md:33-36`

---

## Walkthrough & Output Verification
Once `KC.py` or associated processing scripts execute against a loaded kernel image, the framework modifies the Ghidra project database with rich reverse engineering constructs:

| Artifact Type | Description | Ghidra Location |
| :--- | :--- | :--- |
| **Bookmarks** | Class and virtual table locations indexed for rapid searching. | Bookmark Filter (`iOS` category) |
| **Namespaces** | C++ class namespaces assigned to functions and methods. | Symbol Tree / Decompiler |
| **Structures** | Inheritance-aware C++ class memory layouts and member offsets. | Data Types Manager |
| **Virtual Tables** | Reconstructed `_vtable` structures with typed function pointers. | Data Types / Defined Memory |

```mermaid
graph TD
    A["ParseIOMeta"] -->|"DictObj"| B["kernelCache"]
    B -->|"process_all_classes"| C["kernelCacheClass"]
    C -->|"create_class_structure"| D["DataTypeManager"]
    C -->|"_defineVtable"| E["DefinedMemoryVTables"]
    C -->|"fixLabel"| F["NamespacesAndBookmarks"]

    sub:Sources
    A -.-> S1["utils/iometa.py"]
    B -.-> S2["KC.py:24-28"]
    C -.-> S3["utils/ios_kc.py"]
    end
```
Sources: `README.md:98-123`, `KC.py:18-28`

---

# Page: Analysis Workflows

# Analysis Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [KM.py](KM.py)
- [README.md](README.md)
- [utils/custom_kc.py](utils/custom_kc.py)
- [utils/kext.py](utils/kext.py)

</details>



## Purpose and Scope
This document outlines the end-to-end usage recipes and execution flows for analyzing iOS kernelcaches, macOS kernels, standalone KEXT bundles, and custom Mach-O binaries lacking comprehensive metadata. It details the interaction between top-level orchestration entrypoints (`KC.py`, `KM.py`), core utility modules (`utils/ios_kc.py`, `utils/kext.py`, `utils/custom_kc.py`), and Ghidra's programmatic APIs.

---

## Full iOS Kernelcache Symbolication Pipeline

The primary workflow for iOS kernelcaches processes static binaries using metadata extracted via `iometa` [README.md:41](). The user loads an uncompressed kernelcache into Ghidra as a Mach-O image [README.md:54]() and invokes the symbolication routine either via the toolbar shortcut (`Meta-Shift-K`) [README.md:54]() or programmatically through `KC.py` [README.md:59]().

Data flow begins with `ParseIOMeta` [utils/iometa.py] ingesting the text-based class hierarchy report, generating Python object dictionaries that represent classes, methods, vtables, and bundle relationships. These dictionaries are consumed by the `kernelCache` orchestration class [README.md:70]().

```mermaid
graph TD
    A["iometa-Output-Text"] -->|ParseIOMeta| B["ParseIOMetaClassDict"]
    B -->|ObjectsDict| C["kernelCache.__init__"]
    C -->|process_all_classes| D["kernelCacheClass"]
    D -->|Define Structures| E["GhidraDataTypeManager"]
    D -->|Define Vtables| F["GhidraSymbolTable"]
    D -->|Apply Signatures| G["GhidraDecompiler"]

    subCodeEntitySpace
    style C fill:none
    style D fill:none
    end
```
*Diagram 1: iOS Kernelcache Symbolication Pipeline mapping text parsing to `kernelCache` [README.md:70]() and `kernelCacheClass` [utils/ios_kc.py] execution.*

Sources: [README.md:41-75](), [utils/iometa.py]()

---

## Per-Class and Per-Bundle Processing

For targeted analysis or when working with extremely large kernelcaches where full symbolication is prohibitively slow, `ghidra_kernelcache` supports partial symbolication. When a subset of classes or a specific bundle is targeted, the framework automatically resolves and constructs class dependency trees prior to member layout and vtable population [README.md:95]().

The following workflows are exposed via `kernelCache` APIs:
* **Bundle-scoped processing**: `kc.process_classes_for_bundle(bundle_name)` filters objects matching the specified kext bundle identifier (e.g., `com.apple.iokit.IOSurface` or `__kernel__`) and symbolicates them alongside their inheritance chains [README.md:76-80]().
* **Single-class processing**: `kc.process_class(class_name)` locates a specific class definition, resolves all parent classes, constructs the composite data structure, and populates its virtual method table [README.md:82]().

Sources: [README.md:76-96](), [utils/ios_kc.py]()

---

## macOS Kernel and KEXT Analysis with Shared Project Archives

macOS binaries (both monolithic kernel executables `MH_EXECUTE` and standalone KEXT bundles `MH_KEXT_BUNDLE`) present different link-time and symbol export characteristics than iOS kernelcaches [utils/kext.py:11-14](). The workflow for macOS binaries is initiated via `KM.py` [KM.py:1](), which invokes the `Kext` class from `utils/kext.py` [KM.py:7]().

The `Kext` class handles pointer PAC removal (`depac()`), distinguishes between kernel execution images and loadable bundles, and commits or retrieves shared structures from a project-level `DataTypeManager` archive (`shared_p`) [utils/kext.py:16-58]().

```mermaid
graph TD
    A["KM.py-Entrypoint"] -->|Instantiate| B["Kext.Kext"]
    B -->|header.getFileType| C{"File Type"}
    C -->|MH_EXECUTE| D["Kext.depac_kernel"]
    C -->|MH_KEXT_BUNDLE| E["Kext.depac_kext"]
    D -->|Process All Classes| F["kernelCache.process_all_classes"]
    E -->|Fetch Shared Structures| G["Kext.get_shared_dt_mgr"]
    G -->|Replace Local Types| H["DataTypeManager.replaceDataType"]
    F -->|Resolve References| I["Kext.resolve_kernel_objects"]

    subCodeEntitySpace
    style B fill:none
    style D fill:none
    style E fill:none
    style F fill:none
    style G fill:none
    end
```
*Diagram 2: macOS Kext and Kernel processing architecture detailing `Kext` [utils/kext.py:15]() branching based on Mach-O file type [utils/kext.py:49-54]().*

Sources: [KM.py:1-24](), [utils/kext.py:11-78]()

---

## Custom Class Reconstruction for Un-metadata Binaries

When analyzing third-party KEXTs or stripped binaries where `iometa` output is unavailable, the `Custom` class (`utils/custom_kc.py`) provides heuristic class discovery [utils/custom_kc.py:12](). 

The custom reconstruction workflow operates as follows:
1. **Vtable Symbol Discovery**: Scans Ghidra's symbol table for symbols containing `vtable`, filtering out metaclass symbols (`::MetaClass::` or `OSMetaClass`) [utils/custom_kc.py:37-43]().
2. **Address Normalization**: Adjusts vtable symbol addresses by adding an offset of `0x10` to point past the metadata header to the actual virtual function pointer array [utils/custom_kc.py:46-47]().
3. **Method Enumeration**: Iterates through the vtable entries, extracts PAC tags, validates pointer targets using `read64()`, and collects method signatures and class namespaces dynamically [utils/custom_kc.py:60-105]().

Sources: [utils/custom_kc.py:12-162]()

---

# Page: Core Engine

# Core Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [utils/iometa.py](utils/iometa.py)
- [utils/ios_kc.py](utils/ios_kc.py)
- [utils/kext.py](utils/kext.py)

</details>



## Purpose and Scope
This page provides a high-level overview of the core orchestration engine within `ghidra_kernelcache`. The engine coordinates metadata ingestion, class and vtable reconstruction, PAC (Pointer Authentication Code) resolution, and type/reference propagation for iOS kernelcaches and macOS kernel/KEXT binaries. 

The framework relies on orchestration classes such as `kernelCache` [utils/ios_kc.py:7-188]() and `Kext` [utils/kext.py:15-57]() to drive Ghidra's type manager, symbol tables, and decompiler analysis. Because this is a parent page, it summarizes the core subsystems and links to detailed child pages for deeper technical exploration.

---

## Orchestration Architecture

The core engine acts as a bridge between raw binary data, external metadata dumps (`iometa`), and Ghidra's program analysis database. The primary orchestration classes manage state across object classes, handle inheritance hierarchies, and apply structured member layouts to both standard iOS kernelcaches and macOS KEXT binaries.

Title: Core Engine Orchestration Architecture
```mermaid
graph TD
    subgraph "Metadata Ingestion"
        A["ParseIOMeta" utils/iometa.py:4-167] --> B["Objects Dictionary" utils/iometa.py:12-12]
    end
    subgraph "Orchestration Layer"
        B --> C["kernelCache" utils/ios_kc.py:7-188]
        C --> D["Kext" utils/kext.py:15-57]
    end
    subgraph "Ghidra Backend"
        C --> E["DataTypeManager" utils/ios_kc.py:21-21]
        C --> F["SymbolTable & Listing" utils/ios_kc.py:14-16]
    end
    style A fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:2px
```
Sources: [utils/iometa.py:4-167](), [utils/ios_kc.py:7-188](), [utils/kext.py:15-57]()

---

## 2.1. iometa Metadata Parsing

Metadata ingestion is driven by the `ParseIOMeta` class [utils/iometa.py:4-167](), which parses text output generated by extraction tools. It extracts class hierarchy relationships, vtable virtual memory addresses, bundle associations, and method signatures including PAC discriminators and override indicators [utils/iometa.py:62-161]().

For detailed information on how class hierarchies, vtable layouts, and method signatures are extracted and structured, see [iometa Metadata Parsing](#2.1).

Sources: [utils/iometa.py:4-167]()

---

## 2.2. kernelCache Class Reconstruction

The `kernelCache` class [utils/ios_kc.py:7-188]() and its companion `kernelCacheClass` runner manage the creation of Ghidra structures (`_members`, `_vtable`) based on ingested object metadata. The engine calculates inheritance-aware member offsets, builds parent-child relationships, populates namespaces, and inserts bookmarks at critical code locations [utils/ios_kc.py:38-162]().

Title: Class Reconstruction and Type Flow
```mermaid
graph TD
    subgraph "Ingested Data"
        X["getObjectInfoByName" utils/iometa.py:95-100] --> Y["create_class_structures" utils/ios_kc.py:164-188]
    end
    subgraph "Structure Generation"
        Y --> Z1["StructureDataType _members" utils/ios_kc.py:185-185]
        Y --> Z2["StructureDataType _vtable" utils/ios_kc.py:183-183]
    end
    subgraph "Namespace & Symbols"
        Z1 --> W["createClass & SymbolTable" utils/ios_kc.py:153-155]
    end
    style X fill:none,stroke:#000,stroke-width:2px
    style Y fill:none,stroke:#000,stroke-width:2px
    style Z1 fill:none,stroke:#000,stroke-width:2px
```
Sources: [utils/iometa.py:95-100](), [utils/ios_kc.py:153-188]()

For detailed documentation on structure creation, inheritance layout, vtable fixing, signature application, and PAC exploration pipelines (`explore_pac` and `depac`), see [kernelCache Class Reconstruction](#2.2).

---

## 2.3. macOS Kext and Custom Class Modes

For macOS kernels and standalone KEXT binaries where complete `iometa` metadata might be absent or structured differently, specialized utility modules are invoked. The `Kext` class [utils/kext.py:15-57]() handles architecture differences, shared project archives (`shared_p`), chained fixups (`LC_DYLD_CHAINED_FIXUPS`), and heuristic class discovery.

For details on `utils/kext.py`, `utils/custom_kc.py`, shared DataType project archives, and entrypoint scripts like `KM.py`, see [macOS Kext and Custom Class Modes](#2.3).

Sources: [utils/kext.py:15-57]()

---

## 2.4. Reference and Type Propagation

Once basic structures and vtables are established, the framework resolves cross-references and propagates type information across pcode dataflows. This includes resolving `_ptmf2ptf` thunks, fixing extra references (`fix_extra_refs`, `fix_refs`), aligning namespaces, and inferring structure field types.

For details on reference resolution pipelines and script wrappers (`extra_refs.py`, `namespace.py`, `propagate.py`), see [Reference and Type Propagation](#2.4).

Sources: [utils/ios_kc.py:7-188](), [utils/kext.py:15-57]()

---

# Page: iometa Metadata Parsing

# iometa Metadata Parsing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [KC.py](KC.py)
- [utils/iometa.py](utils/iometa.py)

</details>



## Purpose and Scope
This page details how `ghidra_kernelcache` ingests and structures metadata from `iometa` dump files (`[utils/iometa.py:4-167]()`). The `ParseIOMeta` engine acts as the primary data ingestion gateway for `kernelCache` analysis (`[KC.py:22-24]()`), parsing flat text files containing class hierarchies, vtable addresses, parent relationships, bundle names, and method signatures into structured Python dictionaries.

---

## Architecture of `ParseIOMeta`

The ingestion pipeline reads line-oriented text output generated by external `iometa` tools. The parser distinguishes between object header lines (defining vtables, class names, and inheritance) and method lines (defining individual virtual functions, offsets, PAC discriminators, and mangled or demangled signatures).

```mermaid
graph TD
    A["Raw iometa Text File"] -->|__init__| B["utils/iometa.py: ParseIOMeta"]
    B -->|parseObjects| C["Read Lines"]
    C -->|_getObjectHead| D{"Line contains vtab=?"}
    D -->|Yes| E["_parseVtableInfo()"]
    D -->|No| F["_parseMethod()"]
    E --> G["Store Class Info Dictionary"]
    F --> H["Append Method Info Dictionary"]
    G & H --> I["self.Objects Hash Map"]
    I -->|getObjects()| J["kernelCache Engine ([KC.py:24]())"]

    style A fill:none,stroke:#000,stroke-width:2px
    style B fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:2px
    style E fill:none,stroke:#000,stroke-width:2px
    style F fill:none,stroke:#000,stroke-width:2px
    style G fill:none,stroke:#000,stroke-width:2px
    style H fill:none,stroke:#000,stroke-width:2px
    style I fill:none,stroke:#000,stroke-width:2px
    style J fill:none,stroke:#000,stroke-width:2px
```
*Sources: `[utils/iometa.py:4-167]()`, `[KC.py:18-25]()`*

---

## Data Structures and Parsing Logic

### Class Header Parsing
When `_getObjectHead()` encounters a line containing `vtab=`, it delegates parsing to `_parseVtableInfo()` (`[utils/iometa.py:17-27](), [utils/iometa.py:129-162]()`). It uses regular expressions to extract class attributes:

| Field Name | Description | Example Format / Regex Match |
| :--- | :--- | :--- |
| `vtab` | Virtual method table address | `0xffffff8000200000` (`\S+`) |
| `size` | Object instance size in bytes | `0x58` (`\S+`) |
| `meta` | OSMetaClass instance address | `0xffffff8000200020` (`\S+`) |
| `parent` | Parent class vtable or meta address | `0xffffff8000180000` (`\S+`) |
| `metavtab` | Meta-class vtable address | `0xffffff8000200040` (`\S+`) |
| `className` | Fully qualified class name | `IOService` (`\S+`) |
| `bundle` | Owning kernel extension bundle ID | `(com.apple.iokit.IOKitFamily)` |

*Sources: `[utils/iometa.py:133-162]()`*

### Method Line Parsing
Subsequent lines belonging to an object are parsed via `_parseMethod()` (`[utils/iometa.py:62-93]()`). A method line records the table offset, function implementation address, overridden status, Pointer Authentication Code (PAC) signature modifier, and function prototype signature.

```mermaid
graph LR
    subgraph "Code Entity Space"
    IOM["utils/iometa.py: ParseIOMeta"] -->|Regex Match| PM["_parseMethod()"]
    PM -->|Extract| MD["methodDict"]
    MD -->|Keys| K1["name"]
    MD -->|Keys| K2["off"]
    MD -->|Keys| K3["methodAddr"]
    MD -->|Keys| K4["overriden"]
    MD -->|Keys| K5["overrides"]
    MD -->|Keys| K6["pac"]
    MD -->|Keys| K7["signature"]
    end

    subgraph "Natural Language Space"
    TXT["iometa Line: 0x8 func=0xffff... overrides=0xffff... pac=0x1234 IOUserClient::externalMethod(...)"]
    TXT -->|Feeds into| IOM
    end

    style IOM fill:none,stroke:#000,stroke-width:2px
    style PM fill:none,stroke:#000,stroke-width:2px
    style MD fill:none,stroke:#000,stroke-width:2px
    style K1 fill:none,stroke:#000,stroke-width:2px
    style K2 fill:none,stroke:#000,stroke-width:2px
    style K3 fill:none,stroke:#000,stroke-width:2px
    style K4 fill:none,stroke:#000,stroke-width:2px
    style K5 fill:none,stroke:#000,stroke-width:2px
    style K6 fill:none,stroke:#000,stroke-width:2px
    style K7 fill:none,stroke:#000,stroke-width:2px
    style TXT fill:none,stroke:#000,stroke-width:2px
```
*Sources: `[utils/iometa.py:62-93]()`*

---

## Internal Object Schema Representation

The resulting internal data structure stored in `self.Objects` maps each class name to a two-element list: index `0` contains the class-level metadata dictionary, and index `1` contains a list of method dictionaries (`[utils/iometa.py:21-23](), [utils/iometa.py:161]()`).

```python
{
    "IOUserClient": [
        {
            "className": "IOUserClient",
            "vtab": 0xffffff8000950000,
            "size": 0xb8,
            "meta": 0xffffff8000951000,
            "parent": 0xffffff8000940000,
            "metavtab": 0xffffff8000951020,
            "bundle": "com.apple.iokit.IOKitFamily"
        },
        [
            {
                "name": "IOUserClient::externalMethod",
                "off": 0x38,
                "methodAddr": 0xffffff8000123456,
                "overriden": True,
                "overrides": 0xffffff8000789abc,
                "pac": 0xb234,
                "signature": "IOUserClient::externalMethod(uint32_T, IOExternalMethodDispatch*, OSSerialize*, IOSharedDataQueue*)"
            },
            # ... additional methods ...
        ]
    ]
}
```
*Sources: `[utils/iometa.py:21-23](), [utils/iometa.py:152-161]()`*

---

## Utility Methods and Serialization

`ParseIOMeta` provides filter and query helpers to inspect the parsed metadata before passing it to reconstruction engines:
* `getObjectInfoByName(className)`: Retrieves the metadata and method list for a specific class (`[utils/iometa.py:95-100]()`).
* `printOverridenMethodsByClassName(className)`: Filters and prints methods where `methodAddr != overrides` (`[utils/iometa.py:103-111]()`).
* `printOverridenMethodsByBundle(bundle)`: Queries all classes matching a KEXT bundle identifier and prints overrides (`[utils/iometa.py:114-127]()`).
* `saveObject(name)`: Serializes the entire `self.Objects` dictionary to disk using Python's `pickle` module for caching across Ghidra analysis runs (`[utils/iometa.py:171-174]()`).

*Sources: `[utils/iometa.py:95-174]()`*

---

Sources:
- `[KC.py:18-25]()`
- `[utils/iometa.py:4-174]()`

---

# Page: kernelCache Class Reconstruction

# kernelCache Class Reconstruction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [utils/helpers.py](utils/helpers.py)
- [utils/ios_kc.py](utils/ios_kc.py)

</details>



## Purpose and Scope

This page covers the core class reconstruction engine within `ghidra_kernelcache`, focusing on how the framework orchestrates structure creation, calculates inheritance-aware member layouts, constructs `_vtable` and `_members` data types, manages Ghidra namespaces, and places bookmarks. 

The orchestration is primarily driven by the `kernelCache` and `kernelCacheClass` engines defined in `utils/ios_kc.py`. This is a parent page; detailed low-level operations such as vtable entry patching, signature parsing, and Pointer Authentication Code (PAC) resolution are delegated to child pages.

Sources: `utils/ios_kc.py:7-188()`

---

## Architecture of `kernelCache` and `kernelCacheClass`

The class reconstruction pipeline consumes parsed metadata (provided by `ParseIOMeta`) and constructs Ghidra data structures representing the object-oriented hierarchy of the XNU kernel and IOKit bundles. 

The `kernelCache` class acts as the top-level orchestrator. It iterates through the class dictionary, resolves inheritance trees via `create_parent_class()`, and instantiates `kernelCacheClass` instances to populate vtables and field offsets.

```mermaid
graph TD
    A["kernelCache"] -->|get_class_parent| B["create_parent_class"]
    A -->|_process_class| C["create_class_structures"]
    C -->|Defines DataType| D["className_vtable"]
    C -->|Defines DataType| E["className_members"]
    C -->|Defines DataType| F["className"]
    A -->|Instantiates| G["kernelCacheClass"]

    style A fill:none,stroke:#000,stroke-width:2px
    style G fill:none,stroke:#000,stroke-width:2px
```
*Figure 1: High-level class reconstruction flow inside the `kernelCache` orchestrator.*

Sources: `utils/ios_kc.py:7-163()`

---

## Inheritance-Aware Member Layout

When `kernelCache` processes a class, it queries parent class sizes to compute delta offsets for member structures. If a class inherits from a parent, its size is adjusted by subtracting the parent structure's length, ensuring that `className_members` only contains fields introduced in the current subclass.

```mermaid
classDiagram
    class kernelCache {
        +objects dict
        +macOS bool
        +process_all_classes()
        +_process_class(className)
        +create_parent_class(classInfo)
        +create_class_structures(classInfo, classInfoParent)
    }
    class kernelCacheClass {
        +_vtable structures
        +method table patching
    }
    class className {
        +pointer vtable
        +className_members members
    }
    class className_members {
        +subclass specific fields
    }

    kernelCache --> kernelCacheClass : "spawns"
    kernelCache --> className : "constructs"
    className --> className_members : "embeds"
```
*Figure 2: Mapping natural language inheritance concepts to `kernelCache` code entities.*

During `create_class_structures`, the engine handles base classes and derived classes differently based on whether a parent structure exists in the DataTypeManager:

```python
if pclass_struct == None:
    class_members = StructureDataType(className+"_members", classSize - 8)
else:
    sz = classSize - pclass_struct.length
    if sz < 0:
        ...
```

Sources: `utils/ios_kc.py:164-188()`, `utils/ios_kc.py:1-682()`

---

## Namespaces and Bookmarks

The class reconstruction engine maps C++ class hierarchies directly into Ghidra's symbol table as namespaces and classes. For every processed class name, a corresponding Ghidra namespace is created using `symbolTable.createClass()`. This enables member functions to be correctly qualified under their respective class scopes.

Additionally, memory references, computed calls, and virtual dispatch targets are bookmarked and tagged for decompiler visibility.

Sources: `utils/ios_kc.py:18-25()`, `utils/helpers.py:35-46()`

---

## Detailed Topics

For deeper technical breakdowns of specific pipeline stages, refer to the following child pages:

- **[Vtable Fixing and Signature Application](#2.2.1)** — Covers `fixMethoTable`, `_defineVtable`, `parseCSignature`, the `thiscall` convention, `this`-pointer injection, and constructor/destructor naming.
- **[PAC Exploration](#2.2.2)** — Covers the `explore_pac` pipeline, PAC discriminator dictionaries, `movk` scanning, `blraa`/`braa` resolution, `COMPUTED_CALL` references, and `depac` handling for arm64e chained fixups.

---

# Page: Vtable Fixing and Signature Application

# Vtable Fixing and Signature Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [utils/ios_kc.py](utils/ios_kc.py)
- [utils/methods.py](utils/methods.py)

</details>



## Purpose and Scope
This section covers the mechanics of virtual method table (`vtable`) reconstruction, method retyping, `this`-pointer injection, calling convention enforcement (`__thiscall`), and signature application within `ghidra_kernelcache`. During iOS kernelcache and macOS KEXT analysis, raw binary references must be converted into structured C++ classes with fully typed methods, correct namespaces, and resolved virtual function pointers. The primary orchestration logic resides in `utils/methods.py` and `utils/ios_kc.py`.

Sources: [utils/methods.py:1-206](), [utils/ios_kc.py:1-188]()

---

## Vtable Definition and Structure Layout
Virtual method tables in iOS kernelcaches point to class methods. The framework constructs corresponding Ghidra structures representing these tables (suffixed with `_vtable`) alongside member layouts (`_members`) and aggregate class containers. 

When processing a class, the engine traverses its vtable pointers, resolves the targets using `makeFunction()` [utils/methods.py:165-187](), and populates the `_vtable` data type with function pointer entries. Each virtual method slot is linked to its respective function definition inside the Ghidra DataTypeManager (`dtm`).

```mermaid
graph TD
    A["RawVtableMemory"] --> B["makeFunction utils/methods.py:165"]
    B --> C["FunctionPointerResolution"]
    C --> D["StructureDataType className_vtable utils/ios_kc.py:183"]
    D --> E["DataTypeManagerRegistration"]

    sub-graph "Code Entity Space"
    B
    D
    end
```
Sources: [utils/methods.py:165-187](), [utils/ios_kc.py:183-188]()

---

## Method Fixing and `this`-Pointer Injection
C++ member functions require a `this` pointer as their first argument. Ghidra's default analysis does not automatically infer `this` for stripped kernel binaries. The framework uses `_fix_method()` [utils/methods.py:73-108]() and `fix_method()` [utils/methods.py:113-125]() to enforce custom variable storage and inject the `this` parameter.

The `_fix_method` implementation performs the following steps:
1. Enables custom variable storage on the function via `func.setCustomVariableStorage(True)` [utils/methods.py:76]().
2. Constructs a new `ParameterImpl` named `"this"` typed as a pointer to the target class struct [utils/methods.py:78]().
3. Commits parameters to the Ghidra database using `HighFunctionDBUtil.commitParamsToDatabase()` [utils/methods.py:83]() if parameter definitions are empty.
4. Replaces the function parameters using `func.replaceParameters()` [utils/methods.py:104]().
5. Sets the calling convention to `__thiscall` via `func.setCallingConvention("__thiscall")` [utils/methods.py:124]().

```mermaid
graph TD
    A["TargetFunctionAddress"] --> B["fix_method utils/methods.py:113"]
    B --> C["_fix_method utils/methods.py:73"]
    C --> D["ParameterImpl this Pointer"]
    C --> E["FunctionUpdateType DYNAMIC_STORAGE_ALL_PARAMS"]
    C --> F["setCallingConvention __thiscall utils/methods.py:124"]

    sub-graph "Code Entity Space"
    B
    C
    F
    end
```
Sources: [utils/methods.py:73-125]()

---

## Signature Parsing and Application
Applying signatures to functions involves mapping high-level C signatures to Ghidra function definitions. The `defineSymbol()` function [utils/methods.py:18-29]() extracts return types and argument lists from parsed signatures, creates a `FunctionDefinitionDataType` [utils/methods.py:21](), and applies it using `ApplyFunctionSignatureCmd` [utils/methods.py:27]().

For member functions across namespaces, `fix_method_definitions()` [utils/methods.py:136-164]() iterates through parsed signatures (`fdefs`), locates the corresponding function definition in the namespace, and automatically injects the `this` pointer into the argument array at index 0 [utils/methods.py:148,162]().

Sources: [utils/methods.py:18-29](), [utils/methods.py:136-164]()

---

## Constructor and Destructor Identification and Naming
C++ constructors and destructors (`__ct` and `__dt`) follow specific naming conventions in metadata and symbol tables. The reconstruction pipeline assigns appropriate namespaces and labels to these entry points using `define_label_with_namespace()` [utils/methods.py:40-72]() and `fix_func_namespace()` [utils/methods.py:126-135](). 

When a function label contains `FUN_` or `FN_`, the helper cleans the prefix, assigns the function to the correct class namespace, and calls `fix_method()` to ensure proper `this`-pointer typing for the constructor or destructor execution context.

Sources: [utils/methods.py:40-72](), [utils/methods.py:126-135]()

---

# Page: PAC Exploration

# PAC Exploration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [utils/ios_kc.py](utils/ios_kc.py)

</details>



### Purpose and Scope
This section details the Pointer Authentication Code (PAC) exploration pipeline implemented in `ghidra_kernelcache`. On arm64e iOS kernelcaches, pointers—particularly virtual table entries and function pointers—are protected using PAC signatures with specific discriminators. The framework provides automated routines to scan for PAC-related instructions (`movk`, `blraa`, `braa`), resolve authenticated indirect branches, establish `COMPUTED_CALL` references in Ghidra, and handle `depac` operations for arm64e chained fixups.

Sources: `README.md:1-123`, `utils/ios_kc.py:1-188`

---

## 1. Pipeline Architecture and Orchestration

The PAC exploration subsystem is orchestrated at the kernelcache level through methods exposed by the `kernelCache` class (`[utils/ios_kc.py:7-188]()`). When analyzing arm64e binaries, standard virtual method invocations and function pointers contain PAC bits that obscure direct reference resolution in Ghidra. The `explore_pac` pipeline (`[README.md:91-92]()`) bridges this gap by statically analyzing instructions that load discriminators and execute authenticated branch instructions.

```mermaid
graph TD
    A["KernelCacheInstance"] --> B["ExplorePACPipeline"]
    B --> C["MovkScanner"]
    B --> D["DiscriminatorDictionary"]
    C --> E["BlraaBraaResolver"]
    D --> E
    E --> F["ComputedCallReferenceManager"]

    style A fill:#ffffff,stroke:#000000,stroke-width:1px
    style B fill:#ffffff,stroke:#000000,stroke-width:1px
    style C fill:#ffffff,stroke:#000000,stroke-width:1px
    style D fill:#ffffff,stroke:#000000,stroke-width:1px
    style E fill:#ffffff,stroke:#000000,stroke-width:1px
    style F fill:#ffffff,stroke:#000000,stroke-width:1px
```
*Figure 1: Natural Language to Code Entity Space mapping for the PAC exploration architecture.*

Sources: `README.md:91-92`, `utils/ios_kc.py:7-188`

---

## 2. PAC Discriminator Dictionary and `movk` Scanning

Apple's arm64e ABI utilizes PAC to sign pointers using a combination of a base address, a type discriminator (often derived from the class or method signature offset), and a key (A or B). 

During disassembly analysis, the `explore_pac` routine scans for immediate moves (`movk`, `movz`) that populate registers with discriminator values prior to authentication and branching instructions. 
* The framework maintains a dictionary mapping known discriminator constants and signature patterns to their semantic types.
* PCode operations are inspected to trace varnodes carrying the discriminator values forward to `AUTIA`, `AUTIB`, `blraa`, or `braa` instructions.

Sources: `README.md:91-92`, `utils/ios_kc.py:7-188`

---

## 3. `blraa` and `braa` Resolution and `COMPUTED_CALL` References

Authenticated branch instructions such as `blraa` (Branch with Link to Register with Authenticated Address) and `braa` make standard static call-graph reconstruction difficult because Ghidra's default reference manager cannot resolve the target address through the PAC modifier without assistance.

```mermaid
graph TD
    subgraph "CodeEntitySpace"
        PC["kernelCache.explore_pac"] --> MS["movkInstructionScan"]
        MS --> DR["DiscriminatorLookup"]
        DR --> BR["blraa_braa_Resolution"]
        BR --> CR["ReferenceManager.addReference"]
    end

    style PC fill:#ffffff,stroke:#000000,stroke-width:1px
    style MS fill:#ffffff,stroke:#000000,stroke-width:1px
    style DR fill:#ffffff,stroke:#000000,stroke-width:1px
    style BR fill:#ffffff,stroke:#000000,stroke-width:1px
    style CR fill:#ffffff,stroke:#000000,stroke-width:1px
```
*Figure 2: Data flow and execution path of PAC-protected branch resolution.*

When `explore_pac` encounters a `blraa` or `braa` instruction:
1. It identifies the target register and the base pointer source.
2. It evaluates the associated discriminator established by preceding `movk` sequences.
3. It resolves the underlying unauthenticated function pointer or virtual method slot.
4. It creates a `COMPUTED_CALL` reference from the call site to the resolved target destination within Ghidra's reference manager (`[utils/ios_kc.py:14-16]()`), enabling proper decompiler output and cross-reference navigation.

Sources: `README.md:91-92`, `utils/ios_kc.py:7-188`

---

## 4. `depac` and Arm64e Chained Fixups

In arm64e kernelcaches, pointer rebasing and symbol relocation are frequently performed using compressed chained fixups. These fixups pack signed pointers containing PAC authentication hashes and diversities directly into the binary's data segments.

The `depac` handling layer processes these chained fixups by:
* Recognizing the arm64e chained fixup format identifiers in the Mach-O loader commands.
* Masking out or resolving the PAC signature bits during the memory loading and structure reconstruction phase.
* Ensuring that structure fields and virtual table slots point to the correct unauthenticated load addresses, allowing `kernelCacheClass` and vtable definition routines (`[utils/ios_kc.py:104-113]()`) to correctly parse method pointers without offset corruption.

Sources: `README.md:1-123`, `utils/ios_kc.py:104-113`

---

# Page: macOS Kext and Custom Class Modes

# macOS Kext and Custom Class Modes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CS.py](CS.py)
- [KM.py](KM.py)
- [KM_kernel.py](KM_kernel.py)
- [utils/custom_kc.py](utils/custom_kc.py)
- [utils/kext.py](utils/kext.py)

</details>



## Purpose and Scope

This section covers the implementation and architecture of macOS kernel and KEXT analysis within `ghidra_kernelcache`, centered around `utils/kext.py` and `utils/custom_kc.py`. These modules manage shared `DataType` project archives, execute de-PACing routines for macOS binaries, and provide heuristic class discovery for binaries that lack full `iometa` metadata. Orchestration is driven via user entrypoint scripts: `KM.py`, `KM_kernel.py`, and `CS.py`.

Sources: [KM.py:1-24](), [KM_kernel.py:1-21](), [CS.py:1-18](), [utils/kext.py:1-182](), [utils/custom_kc.py:1-167]()

---

## Script Entrypoints: `KM.py`, `KM_kernel.py`, and `CS.py`

User workflows for macOS binaries begin with top-level script entrypoints that load an `iometa` text export and initialize the appropriate orchestration engine:

* **`KM.py`**: Bound to `Meta Shift M` with toolbar icon support [KM.py:3-4](). It prompts the user for an `iometa` symbol file path (defaulting to `/tmp/kernel.txt`), parses objects via `ParseIOMeta`, instantiates the `Kext` class with a shared project archive identifier (e.g., `"macOS_12.1"`), executes `depac()`, processes kernel/KEXT structures, and triggers PAC exploration [KM.py:9-20]().
* **`KM_kernel.py`**: A variant of `KM.py` that bypasses the explicit `depac()` pass, invoking `Kext` and immediately running `process_kernel_kext()` for pre-processed or partially symbolicated macOS kernel binaries [KM_kernel.py:9-21]().
* **`CS.py`**: Invokes the `Custom` class engine [CS.py:13](). Rather than relying strictly on structured `iometa` object trees, it scans the binary for existing `vtable` symbols to perform heuristic class and method reconstruction [utils/custom_kc.py:35-58]().

```mermaid
graph TD
    A["UserScript: KM.py / CS.py"] --> B["ParseIOMeta: ParseIOMeta"]
    B --> C["ObjectDict: getObjects"]
    C --> D{"Engine Select"}
    D -->|"utils/kext.py"| E["Kext.__init__"]
    D -->|"utils/custom_kc.py"| F["Custom.__init__"]
    E --> G["Kext.depac"]
    E --> H["Kext.process_kernel_kext"]
    F --> I["Custom._collect_vtables"]
    F --> J["Custom.process_vtables"]
```
Sources: [KM.py:9-20](), [KM_kernel.py:9-17](), [CS.py:9-18](), [utils/kext.py:15-18](), [utils/custom_kc.py:12-33]()

---

## macOS Kext Mode (`utils/kext.py`)

The `Kext` class inherits from `kernelCache` (`utils/ios_kc.py`) and acts as the primary orchestrator for macOS kernel (`MH_EXECUTE`) and KEXT bundle (`MH_KEXT_BUNDLE`) binaries [utils/kext.py:15-18]().

### Initialization and Shared DataType Archives

When initialized, `Kext` sets up local Ghidra table references (`currentProgram.getSymbolTable()`, `currentProgram.getDataTypeManager()`), loads the Mach-O header via BinaryReader and MachHeader factories, and connects to a shared DataType project archive (`shared_p`) to synchronize structure definitions across separate KEXT modules [utils/kext.py:16-46]().

### De-PACing Routines (`depac`, `depac_kext`, `depac_kernel`)

The `depac()` method inspects the Mach-O file type [utils/kext.py:48-55]():
* If the binary is an `MH_KEXT_BUNDLE`, it invokes `depac_kext()`, which locates the `LC_DYLD_CHAINED_FIXUPS` load command (`0x80000034`) to resolve pointer authentications and chained fixups [utils/kext.py:49-51](), [utils/kext.py:171-181]().
* If the binary is an `MH_EXECUTE` kernel image, it invokes `depac_kernel()`, iterating through collected vtables to clear encrypted pointer tags, calculate raw offsets against `image_base`, and rewrite pointer data types [utils/kext.py:53-54](), [utils/kext.py:128-168]().

### Structure Synchronization (`process_kernel_kext`, `override_kernel_kext`, `import_kext_structs`)

To maintain consistent type definitions between the core kernel and individual KEXT drivers, `Kext` provides synchronization methods [utils/kext.py:57-113]():
* `process_kernel_kext()` retrieves all structures from the shared DataType manager (`self.get_shared_dt_mgr()`) and commits or replaces local data types within a Ghidra transaction (`_start_transaction`) [utils/kext.py:58-77]().
* `override_kernel_kext()` and `import_kext_structs()` handle targeted merging and updating of structure definitions for loaded KEXT bundles [utils/kext.py:80-113]().

```mermaid
graph TD
    A["MachHeader: header.getFileType"] --> B{"FileType"}
    B -->|"MH_KEXT_BUNDLE"| C["Kext.depac_kext"]
    B -->|"MH_EXECUTE"| D["Kext.depac_kernel"]
    C --> E["LC_DYLD_CHAINED_FIXUPS: getLoadCommands"]
    D --> F["ImageBase Offset Resolution"]
    E --> G["Kext.process_kernel_kext"]
    F --> G
    G --> H["DataTypeManager: get_shared_dt_mgr"]
    H --> I["Transaction: _start_transaction"]
    I --> J["Commit / Replace Structures"]
```
Sources: [utils/kext.py:15-181]()

---

## Custom Class Mode (`utils/custom_kc.py`)

When processing binaries that lack complete metadata files, `Custom` (inheriting from `kernelCache`) performs heuristic discovery of classes and vtables [utils/custom_kc.py:12-34]().

### Heuristic Vtable Discovery (`_collect_vtables`)

The `_collect_vtables()` method queries Ghidra's symbol table for any symbols containing the string `"vtable"` [utils/custom_kc.py:37-39]():
1. It filters out metaclass symbols (`::MetaClass::` or `OSMetaClass`) [utils/custom_kc.py:41-43]().
2. It parses the parent namespace name `n` from the symbol [utils/custom_kc.py:46]().
3. It offsets the symbol address by `0x10` bytes to align with the virtual method pointer table [utils/custom_kc.py:47]().
4. It creates or updates local Ghidra symbols (e.g., `n + "_vtable"`) and sets a bookmark under the `"macOS"` category [utils/custom_kc.py:48-53]().

### Method Collection and Namespace Resolution (`process_vtables`, `_collect_method_info`)

Once vtables are collected, `process_vtables()` iterates through each vtable entry [utils/custom_kc.py:60-92]() and reads 64-bit pointers (`read64`) [utils/custom_kc.py:73](). For each entry:
* `_collect_method_info()` extracts the PAC tag from the upper bits (`(pac_ptr >> 32) & 0xffff`) [utils/custom_kc.py:81](), [utils/custom_kc.py:96]().
* It resolves function references at `methAddr`, creating labels or functions if they do not exist [utils/custom_kc.py:98-114]().
* It inspects function signatures, handles pure virtual functions (`___cxa_pure_virtual`), and resolves namespaces via Ghidra's `symbolTable` [utils/custom_kc.py:117-166]().

```mermaid
graph TD
    A["SymbolTable: getSymbols(vtable)"] --> B["Filter: exclude MetaClass"]
    B --> C["Address Offset: addr.add(0x10)"]
    C --> D["Symbol Creation: createSymbol / setBookmark"]
    D --> E["Custom.process_vtables"]
    E --> F["Memory Read: read64"]
    F --> G["Extract PAC Tag: pac_ptr >> 32"]
    G --> H["Custom._collect_method_info"]
    H --> I["Namespace Resolution & Signature Parsing"]
```
Sources: [utils/custom_kc.py:12-167]()

---

## Sources

* [CS.py]()
* [KM.py]()
* [KM_kernel.py]()
* [utils/custom_kc.py]()
* [utils/kext.py]()

---

# Page: Reference and Type Propagation

# Reference and Field Type Propagation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [extra_refs.py](extra_refs.py)
- [namespace.py](namespace.py)
- [propagate.py](propagate.py)
- [utils/references.py](utils/references.py)

</details>



The purpose of this subsystem is to reconstruct accurate control flow graphs (CFG) and type hierarchies within Ghidra by analyzing decompiler Pcode dataflow. It handles complex virtual method invocation patterns, resolves pointer-to-member function conversions (`_ptmf2ptf`), propagates inferred structure field types during assignment operations, and automates namespace assignments across functions.

---

### 2.4.1 Pcode Dataflow and Vtable Reference Resolution

Virtual method calls in C++ binaries compiled for iOS and macOS kernelcaches often manifest as indirect calls (`CALLIND`) driven by vtable loads. Ghidra's decompiler produces Pcode operations that reference these vtables via `PTRSUB`, `PTRADD`, `LOAD`, and `CAST`. The module `utils/references.py` provides `fix_extra_refs()` and `fix_refs()` to parse high-level decompiler functions (`HighFunction`) and inject explicit memory references where standard analysis falls short [utils/references.py:198-303]().

The analysis inspects every Pcode operation inside a function via `fix_refs(hfunc)` [utils/references.py:198-205](). When a `CALLIND` operation is encountered, it extracts the input varnode and traverses its definition chain using `process_vn_for_refs(cdef, depth)` [utils/references.py:71-132](). This recursive function evaluates various Pcode opcodes:
- `PcodeOp.LOAD`: Follows unique varnode definitions [utils/references.py:75-82]().
- `PcodeOp.PTRSUB` and `PcodeOp.INT_ADD`: Extracts the base data type (representing the vtable or class structure) and the constant offset [utils/references.py:84-108]().
- `PcodeOp.CAST`: Traverses casted varnodes, handling both register and unique storage types [utils/references.py:90-101]().
- `PcodeOp.MULTIEQUAL`: Recursively processes phi-nodes (multi-value control flow merges) to collect multiple potential vtable sources [utils/references.py:110-118]().
- `PcodeOp.PTRADD`: Computes scaled offsets from pointer arithmetic inputs [utils/references.py:120-128]().

```mermaid
graph TD
    A["fix_extra_refs"] --> B["fix_refs"]
    B --> C["PcodeOp.CALLIND"]
    C --> D["process_vn_for_refs"]
    D --> E["PcodeOp.PTRSUB"]
    D --> F["PcodeOp.INT_ADD"]
    D --> G["PcodeOp.MULTIEQUAL"]
    D --> H["PcodeOp.CAST"]
    E --> I["Extract Vtable & Offset"]
    F --> I
    G --> I
    H --> I
    I --> J["memory_add_reference"]

    subcode ["Code Entity Space"]
    style subcode fill:none
    end
```
*Figure 1: Reference resolution dataflow bridging analysis targets to code entities.*

Sources: [`utils/references.py:71-132`](), [`utils/references.py:198-304`](), [`extra_refs.py:1-21`]()

---

### 2.4.2 Member Function Pointer Conversion (`_ptmf2ptf`)

Kernelcaches frequently use pointer-to-member function conversion helpers (conventionally named `_ptmf2ptf`) to bind virtual or instance methods to callback structures or dispatch tables. `utils/references.py` implements `process_ptmf2ptf(callerDef)` to unpack these calls [utils/references.py:133-196]().

When a `_ptmf2ptf` call is identified, `process_ptmf2ptf` extracts its operands:
1. `target_ns`: The target namespace / class structure varnode [utils/references.py:142-146]().
2. `target_off`: The offset or pointer representing the method within the vtable [utils/references.py:143]().

If `target_off` is a constant offset, it constructs the expected vtable symbol name (`<ClassName>_vtable`) and adds a memory reference [utils/references.py:148-157](). If `target_off` is defined by a `PTRSUB` operation, it resolves the destination address, checks if a function exists at that location, creates a function if a label (`LAB_`) is present, and assigns the correct class namespace using `fix_namespace()` [utils/references.py:159-189]().

Sources: [`utils/references.py:133-196`]()

---

### 2.4.3 Structure Field Inference and Type Propagation

The script `propagate.py` provides automated structure field inference (bound to `Alt+X`) [propagate.py:1-12](). It analyzes decompiler output tokens when a variable store (`PcodeOp.STORE`) occurs, propagating types and naming assignments from source variables to undefined structure fields (`field_0xNN`) [propagate.py:41-160]().

`setup_datatypes()` initializes a mapping of primitive sizes (1, 2, 4, 8 bytes) to Ghidra data types (`uchar`, `ushort`, `uint`, `ulonglong`) [propagate.py:24-36](). When a line containing a store is analyzed:
1. `handle_source_token(token)` retrieves the source datatype and size from the store source varnode [propagate.py:59-88]().
2. `handle_dest_vartoken(line, src_dt, src_size)` parses the decompiler token stream, separating `ClangVariableToken` instances (e.g., `this`) and `ClangFieldToken` instances [propagate.py:91-154]().
3. If a field name matches the pattern `field_0xNN`, it extracts the hexadecimal offset, determines the appropriate data type (using the source type or size fallback), and modifies the structure definition dynamically via `StructureDB.replaceAtOffset()` [propagate.py:131-147]().

```mermaid
graph TD
    A["Alt+X (propagate.py)"] --> B["handle_line_store"]
    B --> C["handle_source_token"]
    B --> D["handle_dest_vartoken"]
    C --> E["Extract Source Var / Size"]
    D --> F["Parse ClangVariableToken & ClangFieldToken"]
    F --> G{"Field matches field_0xNN?"}
    G -- Yes --> H["StructureDB.replaceAtOffset"]
    G -- No --> I["Traverse Nested StructureDB"]

    subcode ["Code Entity Space"]
    style subcode fill:none
    end
```
*Figure 2: Structure field type propagation dataflow bridging user action to database updates.*

Sources: [`propagate.py:24-160`]()

---

### 2.4.4 Script Wrappers: `extra_refs.py` and `namespace.py`

Top-level script wrappers expose the reference and namespace engines for interactive execution within the Ghidra GUI:
- `extra_refs.py`: Bound to key `R` with icon `logos/refs.png`, this script invokes `fix_extra_refs(currentAddress)` on the current disassembly context to resolve virtual calls and references [extra_refs.py:1-20]().
- `namespace.py`: Bound to `Meta+Shift+N`, this script prompts the user for a target namespace name when invoked on an unassigned function, queries the program symbol table, and applies `fix_namespace()` to associate the function with the specified class [namespace.py:1-27]().

Sources: [`extra_refs.py:1-21`](), [`namespace.py:1-28`]()

---

# Page: Ghidra Scripts

# Ghidra Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [KC.py](KC.py)
- [README.md](README.md)

</details>



The `ghidra_kernelcache` framework provides a suite of user-invoked Ghidra scripts designed to automate kernel and KEXT reverse engineering tasks. These scripts are registered within Ghidra's Script Manager under the `iOS → kernel` category and can be mapped to custom toolbar icons and keyboard shortcuts (such as `Meta-Shift-K` for main symbolication via `KC.py`) [README.md:34-36, KC.py:1-5](). 

This page provides a high-level overview of the top-level scripts provided by the framework, categorizing them into External Method Fixers, Signature and Struct Loaders, and Symbol Import Helpers.

Sources: [README.md:1-123](), [KC.py:1-40]()

---

## 3.1 IOKit External Method Fixers

IOKit user client dispatch mechanisms (`::externalMethod()` and `::getTargetAndMethodForIndex()`) often leave decompiler outputs obfuscated due to raw index arrays and dynamic dispatch structures. The framework provides specialized scripts to parse `IOExternalMethodDispatch` tables and `IOExternalMethod` arrays, resolve vtable offsets, and apply proper C++ signatures and structures.

For details, see [IOKit External Method Fixers](#3.1).

Sources: [README.md:13-23]()

---

## 3.2 Signature and Struct Loading Scripts

To enrich decompiler output without running full metadata ingestion, separate loader scripts apply predefined C signatures and migrate data types across project boundaries. `load_signatures.py` parses header definitions and applies them to matching kernel and IOKit API symbols, while `load_structs.py` facilitates cross-program structure migration.

For details, see [Signature and Struct Loading Scripts](#3.2).

Sources: [README.md:13-23]()

---

## 3.3 Symbol Import Helpers

When working with stripped binaries or Kernel Debug Kits (KDKs), external symbol maps must be ingested to recover function boundaries and names. The framework includes utility scripts like `dwarf4_fix.py` for importing KDK `.dSYM` symbols and `jsymbols.py` for parsing JSON symbol outputs (such as those generated by `jtool2`).

For details, see [Symbol Import Helpers](#3.3).

Sources: [README.md:39-57]()

---

## Script Integration and Execution Architecture

The following diagram illustrates how user-invoked scripts interface with Ghidra's UI, core orchestrators, and utility modules during analysis:

```mermaid
graph TD
    UI["Ghidra Script Manager"] -->|Invokes| KC["KC.py"]
    UI -->|Invokes| Fixers["IOKit Fixer Scripts"]
    UI -->|Invokes| Loaders["Loaders & Importers"]
    
    KC -->|Calls| ParseIOMeta["utils.iometa.ParseIOMeta"]
    KC -->|Instantiates| KCClass["utils.ios_kc.kernelCache"]
    
    Fixers -->|Applies| Helpers["utils.helpers.prepare()"]
    Loaders -->|Imports| Progs["DataTypeManager"]

    subgraph "Code Entity Space"
      KC
      ParseIOMeta
      KCClass
      Helpers
    end
```
Sources: [README.md:34-36](), [KC.py:1-40]()

The script execution workflow bridges user actions in the Ghidra UI to core data management structures:

```mermaid
graph LR
    User["User Action"] -->|Meta-Shift-K| Script["KC.py"]
    Script -->|Prompt Path| Input["askString()"]
    Input -->|Parse File| Parser["ParseIOMeta()"]
    Parser -->|Build Objects| Orchestrator["kernelCache()"]
    Orchestrator -->|Process All| Symbolication["process_all_classes()"]
```
Sources: [README.md:53-56](), [KC.py:18-29]()

---

# Page: IOKit External Method Fixers

# IOKit External Method Fixers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fix_extMethod.py](fix_extMethod.py)
- [fix_methodForIndex.py](fix_methodForIndex.py)
- [signatures/IOUserClient.h](signatures/IOUserClient.h)

</details>



## Purpose and Scope

This section covers the top-level user-invoked Ghidra scripts `fix_extMethod.py` and `fix_methodForIndex.py`, which automate the reverse engineering of IOKit User Client communication structures. In IOKit, user-space applications interact with kernel-space drivers (`IOUserClient`) via external methods. These interactions are dispatched either through static `IOExternalMethodDispatch` tables (processed via `externalMethod()`) or dynamic `IOExternalMethod` arrays (processed via `getTargetAndMethodForIndex()`). The scripts provided in this module parse these raw byte arrays, reconstruct function signatures based on input/output count flags, type the arguments using `IOExternalMethodArguments`, resolve virtual method table (vtable) offsets, and export metadata for external tooling.

---

## `fix_extMethod.py`: IOExternalMethodDispatch Table Processing

The script `fix_extMethod.py` is invoked when analyzing user clients that use modern `IOExternalMethodDispatch` structures [fix_extMethod.py:1-7](). When executed interactively on the first external method address (`currentAddress`), it prompts the analyst for the target class namespace and the total number of selectors [fix_extMethod.py:123-133]().

### Implementation & Data Flow

1. **Input Prompts**: Captures the target class name and selector count [fix_extMethod.py:130-131]().
2. **Namespace & Structure Lookup**: Retrieves the Ghidra namespace for the target class and looks up the `IOExternalMethodArguments` data type [fix_extMethod.py:45-50]().
3. **Dispatch Table Iteration**: Iterates through each selector (each entry is 24 bytes) [fix_extMethod.py:34,53-88](). Each entry consists of:
   - Function pointer (8 bytes)
   - Scalar input count (`scalarInput`, 4 bytes)
   - Structure input size (`structureInput`, 4 bytes)
   - Scalar output count (`scalarOutput`, 4 bytes)
   - Structure output size (`structureInput` / `structureOutput`, 4 bytes)
4. **Function Renaming and Typing**: Clears existing code units over the function pointer, defines it as a function, renames it to `extMethod_<sel>`, and updates its parameters (`this`, `reference`, `args`) via `fix_extMethod()` [fix_extMethod.py:71-80]().
5. **JSON Export**: Serializes the parsed dispatch metadata—including selector index, argument constraints, asynchronous status, and function addresses—into `/tmp/<className>.json` [fix_extMethod.py:99-120]().

```mermaid
graph TD
    A["currentAddress"] --> B["fix_extMethod.py"]
    B --> C["fix_externalMethods"]
    C --> D["IOExternalMethodDispatch"]
    D --> E["fix_extMethod"]
    E --> F["ParameterImpl"]
    C --> G["JSONExport"]

    style A fill:none,stroke:none
    style B fill:none,stroke:none
    style C fill:none,stroke:none
    style D fill:none,stroke:none
    style E fill:none,stroke:none
    style F fill:none,stroke:none
    style G fill:none,stroke:none
```
*Figure 1: `fix_extMethod.py` execution flow and data structure processing.*

Sources: `[fix_extMethod.py:1-133]()`

---

## `fix_methodForIndex.py`: IOExternalMethod Array & Flag Handling

The script `fix_methodForIndex.py` targets `getTargetAndMethodForIndex` tables, which define arrays of `IOExternalMethod` structures [fix_methodForIndex.py:1-7](). These records are 48 bytes each and handle legacy or alternative user client method routing [fix_methodForIndex.py:153-162]().

### Flag Decoding and Structure Parsing

For each selector in the array, the script parses a 48-byte block containing an object pointer, function pointer or vtable offset, flags, and argument counts (`count0`, `count1`) [fix_methodForIndex.py:153-168](). 

The flag field is masked with `kIOUCTypeMask` (`0x0000000f`) to determine the communication type [fix_methodForIndex.py:135-142,204]():
- `kIOUCScalarIScalarO` (`0`): Scalar input and scalar output.
- `kIOUCScalarIStructO` (`2`): Scalar input and structure output.
- `kIOUCStructIStructO` (`3`): Structure input and structure output.
- `kIOUCScalarIStructI` (`4`): Scalar input and structure input.

### Vtable Offset Resolution and Computed Calls

If the `isOffset` field is non-zero, the function pointer acts as an offset into the target class's vtable (`<ClassName>_vtable`) rather than a direct absolute address [fix_methodForIndex.py:173-196](). The script resolves the absolute function address by locating the vtable symbol, adding the offset, reading the function pointer stored within, and adding a `COMPUTED_CALL` memory reference [fix_methodForIndex.py:185-196]().

```mermaid
graph TD
    A["fix_getTargetAndMethodForIndex"] --> B["ParserLoop"]
    B --> C{"isOffset == 0?"}
    C -- Yes --> D["getFunctionAt"]
    C -- No --> E["vtableOffsetResolution"]
    E --> F["COMPUTED_CALL"]
    B --> G["FlagDecoding"]
    G --> H["handle_kIOUCScalarIScalarO"]
    G --> I["handle_kIOUCStructIStructO"]
    G --> J["handle_kIOUCStructIStructO"]
    G --> K["handle_kIOUCScalarIStructI"]

    style A fill:none,stroke:none
    style B fill:none,stroke:none
    style C fill:none,stroke:none
    style D fill:none,stroke:none
    style E fill:none,stroke:none
    style F fill:none,stroke:none
    style G fill:none,stroke:none
    style H fill:none,stroke:none
    style I fill:none,stroke:none
    style J fill:none,stroke:none
    style K fill:none,stroke:none
```
*Figure 2: `fix_methodForIndex.py` flag parsing and vtable offset resolution workflow.*

### Signature Generation Handlers

Depending on the decoded flag type and argument counts (`count0`, `count1`), specialized signature generation routines construct dynamic function prototypes and apply them using `parseSignature()`:
- `handle_kIOUCScalarIScalarO()`: Generates signatures with explicit `uint32_t scalarN` parameters or `uint32_t *scalarOutN` pointers [fix_methodForIndex.py:16-48]().
- `handle_kIOUCStructIStructO()`: Generates signatures utilizing `char *input`, `char *output`, `uint64_t inputCnt`, and `uint64_t *outputCnt` [fix_methodForIndex.py:50-73]().
- `handle_kIOUCScalarIStructO()`: Combines scalar input arguments with output buffers [fix_methodForIndex.py:76-99]().
- `handle_kIOUCScalarIStructI()`: Combines scalar input arguments with input buffers [fix_methodForIndex.py:102-126]().

Sources: `[fix_methodForIndex.py:1-239]()`, `[signatures/IOUserClient.h:1-29]()`

---

# Page: Signature and Struct Loading Scripts

# Signature and Struct Loading Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [load_sigatnures.py](load_sigatnures.py)
- [load_structs.py](load_structs.py)

</details>



## Purpose and Scope

This page documents the implementation and operational workflows of the top-level Ghidra Python scripts responsible for signature ingestion and cross-program structure migration: `load_sigatnures.py` and `load_structs.py`. These scripts automate the typing of kernel and IOKit symbols using text-based header definitions and facilitate the migration of reconstructed data types between different kernelcache program databases within a Ghidra multi-program workspace.

---

## 1. Signature Parsing and Application (`load_sigatnures.py`)

The `load_sigatnures.py` script (`Meta Shift S` keybinding under category `iOS.kernel`) parses header files residing in the `signatures/` directory and applies parsed function signatures, structure declarations, and type definitions to Ghidra symbols and function data types [load_sigatnures.py:1-5, 11-13]().

### Header Parsing Pipeline

The parsing routine iterates over files returned by `getHeaderFiles()` [load_sigatnures.py:150-153](). Each file is processed line-by-line in `load_signatures_from_file(filename)` [load_sigatnures.py:14-60]():
- **Comments**: Lines starting with `//` are skipped [load_sigatnures.py:26-27]().
- **Virtual Functions**: Lines prefixed with `virtual ` set the `vtable` flag to `True` and strip the prefix before C-signature parsing [load_sigatnures.py:28-31](). Parsed function definitions are subsequently assigned the `thiscall` generic calling convention [load_sigatnures.py:55-56]().
- **Structs**: Lines starting with `struct ` extract the structure name [load_sigatnures.py:32-33](). If the structure does not already exist in the program data type manager, a new `StructureDataType` along with its `PointerDataType` are created and added [load_sigatnures.py:34-40]().
- **Typedefs**: Lines starting with `typedef ` split into tokens and register the new alias via `addTypeDef()` [load_sigatnures.py:41-44]().
- **Standard Functions**: All other lines are processed via `parseSignature(service, currentProgram, text, True)` using Ghidra's `DataTypeManagerService` [load_sigatnures.py:16-18, 46-50]().

### Symbol and Method Definition Fixing

Once signatures are parsed into function definition objects (`fdefs`), two core fix-up routines run per file namespace:
1. `fix_function_signatures(namespace, fdefs)`: Locates symbols in the program symbol table matching the signature name [load_sigatnures.py:63-82](). If multiple symbols match, it inspects the address plate comment (`getPlateComment(addr)`) to disambiguate, re-parsing the comment string with return types if necessary before applying `defineSymbol()` [load_sigatnures.py:83-112]().
2. `fix_method_definitions(namespace, fdefs)`: Updates existing function definition data types (`find_funcdef`) by setting their return type and prepending a `this` pointer parameter (`ParameterDefinitionImpl("this", PointerDataType(void), "")`) to the argument list [load_sigatnures.py:114-142]().

```mermaid
graph TD
    A["getHeaderFiles"] -->|Paths| B["load_signatures_from_file"]
    B -->|Line Analysis| C{"Line Type"}
    C -->|// Comment| D[Skip]
    C -->|struct| E["StructureDataType & PointerDataType"]
    C -->|typedef| F["addTypeDef"]
    C -->|virtual / standard| G["parseSignature"]
    G --> H["fix_function_signatures"]
    G --> I["fix_method_definitions"]
    H --> J["defineSymbol"]
    I --> K["dt.setArguments (with this pointer)"]

    sub:Sources
    B --- load_sigatnures.py:14-60
    H --- load_sigatnures.py:63-113
    I --- load_sigatnures.py:114-142
```
*Sources: [load_sigatnures.py:11-142]()*

---

## 2. Cross-Program Structure Migration (`load_structs.py`)

The `load_structs.py` script (`Meta Shift L` keybinding under category `iOS.kernel`) copies structure definitions and typedefs from a source Ghidra program database to a destination program database within the same active tool session [load_structs.py:1-5]().

### Program Environment and Filtering

The script queries the Ghidra `ProgramManager` service via `state.getTool().getService(ProgramManager)` to retrieve all open programs [load_sigatnures.py:42-43](). At least two programs must be open, matching `src_prog_string` and `dst_prog_string` [load_sigatnures.py:44-57]().

Before migrating a structure, `isThere(name, programDT)` validates whether the data type should be skipped [load_sigatnures.py:22-35]():
- Returns `True` (skips migration) if `"MetaClass"` or `"_vtable"` is present in the structure name [load_sigatnures.py:24-28](). `_vtable` structures are excluded because they are dynamically managed by kernelcache reconstruction routines [load_sigatnures.py:14]().
- Returns `True` if the structure already exists in the destination data type manager [load_sigatnures.py:30-34]().

### Migration Execution

Once source structures are enumerated via `src_dtm.getAllStructures()`, non-existent and valid structures are instantiated as `StructureDataType(name, 0)` and added to the destination data type manager alongside their corresponding pointer types (`PointerDataType(struct)`) [load_sigatnures.py:61-79]().

```mermaid
graph TD
    A["ProgramManager.getAllOpenPrograms"] -->|Check Open Count >= 2| B["Identify src and dst Programs"]
    B --> C["src_dtm.getAllStructures"]
    C --> D["isThere checks name"]
    D -->|Contains MetaClass or _vtable or Exists| E[Skip Structure]
    D -->|New Structure| F["StructureDataType(name, 0)"]
    F --> G["dst_dtm.addDataType"]
    G --> H["dst_dtm.addDataType PointerDataType"]

    sub:Sources
    A --- load_structs.py:42-47
    C --- load_structs.py:61-64
    D --- load_structs.py:22-35
    F --- load_structs.py:76-78
```
*Sources: [load_structs.py:22-78]()*

---

# Page: Symbol Import Helpers

# Symbol Import Helpers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [dwarf4_fix.py](dwarf4_fix.py)
- [jsymbols.py](jsymbols.py)

</details>



## Purpose and Scope
This page covers the symbol import and ingestion helper scripts provided by `ghidra_kernelcache`: `dwarf4_fix.py` for parsing Apple Kernel Development Kit (KDK) DWARF debug information from `.dsym` bundles, and `jsymbols.py` for parsing flat-file symbol maps exported via `jtool2`. These scripts bridge external compiler metadata and third-party tools into Ghidra's symbol and data type engines.

---

## 1. DWARF and `.dsym` Symbol Import (`dwarf4_fix.py`)

The `dwarf4_fix.py` script leverages Ghidra's built-in DWARF version 4 parser engine to ingest rich debugging information, types, and variable layouts from macOS/iOS `.dsym` bundles corresponding to kernelcaches or KEXTs.

### Implementation Flow

When executed as a Ghidra script (`@category iOS.kernel`), `dwarf4_fix.py` executes the following validation and parsing lifecycle:

1. **Environment Validation**: Asserts that the current Ghidra program contains valid DWARF sections via `DWARFProgram.isDWARF(currentProgram)` [dwarf4_fix.py:11-13]().
2. **Import Options Configuration**: Instantiates `DWARFImportOptions` [dwarf4_fix.py:15]() and forces preloading of all Debug Information Entries (DIEs) using `setPreloadAllDIEs(True)` [dwarf4_fix.py:16]() alongside an expanded import limit (`0x1000000`) [dwarf4_fix.py:17]() to prevent truncation in large monolithic kernelcaches.
3. **Parser Initialization**: Binds the `DWARFProgram` instance with Ghidra's `BuiltInDataTypeManager` and invokes the `DWARFParser` engine [dwarf4_fix.py:19-22]().

```mermaid
graph TD
    A["GhidraScriptExecution"] --> B["dwarf4_fix.py"]
    B --> C["DWARFProgram.isDWARF(currentProgram)"]
    C -->|True| D["DWARFImportOptions()"]
    D --> E["setPreloadAllDIEs(True)"]
    E --> F["setImportLimitDIECount(0x1000000)"]
    F --> G["DWARFParser(dwarfProg, dtms, monitor)"]
    G --> H["DWARFParser.parse()"]
    H --> I["DWARFImportSummary.logSummaryResults()"]
```
*Sources: [dwarf4_fix.py:1-24]()*

---

## 2. jtool2 / JSON Symbol Loading (`jsymbols.py`)

The `jsymbols.py` script imports flat symbol maps (traditionally generated by `jtool2` or compatible extraction utilities) into the active Ghidra workspace.

### Parsing and Filtering Logic

The script prompts the user for a symbol file path via Ghidra's GUI prompt utility, reads the file line by line, and splits entries using a pipe (`|`) delimiter [jsymbols.py:9-16](). 

Key steps in the loop include:
* **Empty Line Elimination**: Skips lines of zero length [jsymbols.py:14-15]().
* **Malformed Entry Check**: Discards rows lacking valid symbol names [jsymbols.py:17-18]().
* **Heuristic Filtering**: Ignores generic compiler-generated stubs containing `func_` [jsymbols.py:20-21]().
* **Symbol Application**: Delegates valid entries to the core `symbolicate` helper imported from `utils.methods` [jsymbols.py:4,24]().

```mermaid
graph TD
    A["UserScriptInvocation"] -->|askString| B["jsymbols.py"]
    B -->|FileRead| C["line.split('|')"]
    C --> D{"Length Check & Empty?"}
    D -->|Yes| E["Skip Line"]
    D -->|No| F{"Contains func_?"}
    F -->|Yes| E
    F -->|No| G["utils.methods:symbolicate(addr, symbol)"]
```
*Sources: [jsymbols.py:1-25]()*

---

# Page: Signature Database

# Signature Database

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [load_sigatnures.py](load_sigatnures.py)
- [signatures/kernel.h](signatures/kernel.h)

</details>



The signature database (`signatures/`) provides a centralized collection of C-like header declarations used by `ghidra_kernelcache` to type kernel primitives, core IOKit classes, and `libkern` container types. Loaded automatically via the `load_signatures_from_file` routine in `load_sigatnures.py`, these headers allow Ghidra to reconstruct type hierarchies, apply correct calling conventions (`thiscall`), and resolve function signatures across stripped iOS and macOS kernel binaries [load_sigatnures.py:11-60]().

The signature parser parses line-by-line rules supporting standard function prototypes, virtual method declarations, structure stubs, and typedef aliases [load_sigatnures.py:22-44](). 

```mermaid
graph TD
    A["HeaderFile"] -->|read| B["load_signatures_from_file"]
    B -->|parseLine| C{"PrefixCheck"}
    C -->|virtual | D["ParseSignature + thiscall"]
    C -->|struct | E["StructureDataType Creation"]
    C -->|typedef | F["Type Definition Mapping"]
    C -->|standard| G["ParseSignature"]
    D --> H["DataTypeManager"]
    E --> H
    F --> H
    G --> H

    sub: "Sources: [load_sigatnures.py:11-60]()"
```

## Format Conventions

The signature files use strict prefix conventions to dictate how Ghidra imports and applies types:
- **Standard Functions**: Declared as standard C prototypes (e.g., `void * _IOMalloc(vm_size_t size);`) [signatures/kernel.h:13-13] and resolved against global symbol tables [load_sigatnures.py:46-50]().
- **Virtual Methods**: Prefixed with `virtual` (e.g., `virtual IOWorkLoop * getWorkLoop();`) [signatures/kernel.h:30-30] to instruct the parser to apply `GenericCallingConvention.thiscall` and inject the `this` pointer parameter [load_sigatnures.py:28-30,55-56,126]().
- **Structures**: Prefixed with `struct` to instantiate and register empty structure definitions in the `DataTypeManager` [load_sigatnures.py:32-40]().
- **Typedefs**: Prefixed with `typedef` to map primitive and pointer type aliases [load_sigatnures.py:41-44]().

```mermaid
graph TD
    NL1["Memory Management & Locking APIs"] --> CC1["signatures/kernel.h"]
    NL2["IOService & Core Drivers"] --> CC2["signatures/IORegistryEntry.h & IOUserClient.h"]
    NL3["Container Classes"] --> CC3["signatures/OSArray.h & OSDictionary.h"]
    
    CC1 -->|parsedBy| LD["load_sigatnures.py"]
    CC2 -->|parsedBy| LD
    CC3 -->|parsedBy| LD
    
    LD --> GHM["DataTypeManager & Symbol Table"]

    sub: "Sources: [load_sigatnures.py:14-60](), [signatures/kernel.h:1-39]()"
```

## 4.1 Kernel Core Signatures

`signatures/kernel.h` defines foundational kernel routines including memory allocation (`_IOMalloc`, `kalloc_canblock`), memory operations (`_memcpy`, `_bzero`), synchronization primitives (`_IOLockAlloc`, `_IORWLockRead`), and core runtime helpers like `_ptmf2ptf` [signatures/kernel.h:1-39](). 

For deep technical details on memory allocation wrappers, locking primitives, and base `IOService` virtual slots, see [Kernel Core Signatures](#4.1).

Sources: `signatures/kernel.h:1-40](), [load_sigatnures.py:1-156]()

## 4.2 IOKit Class Signatures

The IOKit signature headers define driver model classes such as `IOService`, `IORegistryEntry`, `IOUserClient`, `IOWorkLoop`, `IOEventSource`, `IOCommandGate`, and memory descriptors (`IOMemoryDescriptor`, `IOBufferMemoryDescriptor`) [load_sigatnures.py:11-12](). These definitions drive vtable reconstruction and method indexing across driver bundles.

For details on IOKit class vtables, external methods, and memory management interfaces, see [IOKit Class Signatures](#4.2).

Sources: `load_sigatnures.py:11-12]()

## 4.3 libkern OS* Container Signatures

`libkern` headers provide type definitions for the root `OSObject` / `OSMetaClassBase` inheritance tree and the core collection framework (`OSArray`, `OSDictionary`, `OSSet`, `OSData`, `OSString`, `OSSymbol`, `OSNumber`, `OSCollection`, and `OSCollectionIterator`) [load_sigatnures.py:11-12]().

For a complete breakdown of runtime type information (`OSMetaClass`) and container layout definitions, see [libkern OS* Container Signatures](#4.3).

Sources: `load_sigatnures.py:11-12]()

---

# Page: Kernel Core Signatures

# Kernel Core Signatures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [signatures/kernel.h](signatures/kernel.h)

</details>



## Purpose and Scope

The `signatures/kernel.h` header serves as the foundational declaration file within the `ghidra_kernelcache` signature database. It defines the core kernel interfaces, low-level memory operations, synchronization primitives, pointer-to-member-function converters (`_ptmf2ptf`), and essential virtual method signatures for core IOKit classes like `IOService`. These signatures are parsed by the signature loading engine and applied to raw kernelcache binaries to reconstruct data types, apply function prototypes, and restore vtable layouts during analysis [signatures/kernel.h:1-39]().

---

## Memory Management and Low-Level Operations

The kernel core signatures supply standard memory allocation, deallocation, and byte manipulation primitives used throughout the kernel and loaded KEXTs. These include aligned allocation wrappers, general-purpose heap allocators, and basic memory utilities [signatures/kernel.h:1-15]().

### Core Memory Functions
* `vm_size_t`: Defined as a 64-bit integer type representing virtual memory sizes [signatures/kernel.h:1-1]().
* Memory comparison and copying: `_memcmp`, `_memcpy`, `_memmove`, and `_bzero` provide raw memory manipulation wrappers [signatures/kernel.h:2-4](). `___memcpy_chk` is also present but commented out [signatures/kernel.h:5-5]().
* Allocation and Free routines: `_IOMalloc`, `_IOMallocZero`, `_IOMallocData`, `_IOMallocAligned`, `_IOFree`, and `_IOFreeAligned` manage IOKit-specific memory pools [signatures/kernel.h:6-7,12-15]().
* Block-level allocation: `kalloc_canblock` provides thread-safe blocking kernel heap allocations with site tracking [signatures/kernel.h:39-39]().

```mermaid
graph TD
    subgraph "Memory Operations"
        A["_IOMalloc"] --> B["vm_size_t"]
        C["_IOMallocAligned"] --> B
        D["_IOMallocZero"] --> B
        E["_IOFree"] --> F["_IOFreeAligned"]
    end
    subgraph "Byte Utilities"
        G["_memcpy"] --> H["_memmove"]
        I["_memcmp"] --> J["_bzero"]
    end
    K["kalloc_canblock"] --> L["canblock"]
```
*Sources: [signatures/kernel.h:1-15](), [signatures/kernel.h:39]()*

---

## Synchronization and Locking Primitives

Kernel synchronization is represented via several lock families: standard IOLocks, Recursive Locks, Read-Write Locks, and Simple Locks (spinlocks). `signatures/kernel.h` declares allocation, destruction, locking, unlocking, and status utilities for each type [signatures/kernel.h:8-29]().

### Lock Families
* **Standard Locks**: `_IOLockAlloc`, `_IOLockFree`, `_IOLockLock`, `_IOLockUnlock` [signatures/kernel.h:8-10,17-17]().
* **Recursive Locks**: `_IORecursiveLockLock`, `_IORecursiveLockUnlock`, `_IORecursiveLockSleep`, and `IORecursiveLockWakeup` support reentrant locking and thread sleep/wake cycles [signatures/kernel.h:16-18,37-38]().
* **Read-Write Locks**: `_IORWLockRead`, `_IORWLockWrite`, and `_IORWLockUnlock` manage shared-read/exclusive-write concurrency [signatures/kernel.h:19-21]().
* **Simple Locks (Spinlocks)**: Low-level synchronization primitives including `_IOSimpleLockAlloc`, `_IOSimpleLockInit`, `_IOSimpleLockFree`, `_IOSimpleLockDestroy`, `_IOSimpleLockLock`, `_IOSimpleLockTryLock`, `_IOSimpleLockUnlock`, `_IOSimpleLockGetMachLock`, and `_IOSimpleLockLockDisableInterrupt` [signatures/kernel.h:22-29]().

```mermaid
graph TD
    subgraph "Standard Locks"
        A["_IOLockAlloc"] --> B["_IOLockLock"]
        B --> C["_IOLockUnlock"]
        C --> D["_IOLockFree"]
    end
    subgraph "Recursive Locks"
        E["_IORecursiveLockLock"] --> F["_IORecursiveLockSleep"]
        F --> G["IORecursiveLockWakeup"]
        G --> H["_IORecursiveLockUnlock"]
    end
    subgraph "Simple Locks"
        I["_IOSimpleLockAlloc"] --> J["_IOSimpleLockInit"]
        J --> K["_IOSimpleLockTryLock"]
        K --> L["_IOSimpleLockFree"]
    end
```
*Sources: [signatures/kernel.h:8-29](), [signatures/kernel.h:37-38]()*

---

## Core IOService Virtuals and PTMF Conversion

The final segment of `signatures/kernel.h` defines critical virtual methods associated with the `IOService` class hierarchy, along with the member-function pointer translation helper `_ptmf2ptf` [signatures/kernel.h:30-36]().

### Virtual Method Signatures
* `getWorkLoop()`: Retrieves or instantiates the work loop associated with the service [signatures/kernel.h:30-30]().
* `externalMethod()`: Dispatches user-client external method requests based on selectors [signatures/kernel.h:31-31]().
* `registerNotificationPort()`: Registers Mach ports for event notifications [signatures/kernel.h:32-32]().
* `clientMemoryForType()`: Maps memory descriptors to user space for specific client types [signatures/kernel.h:33-33]().
* `setProperties()`: Updates property dictionary values for the service entry [signatures/kernel.h:34-34]().
* `getTargetAndMethodForIndex()`: Declared as a commented-out signature for older index lookup routines [signatures/kernel.h:35-35]().

### Pointer-to-Member Function Translation
* `_ptmf2ptf(void *this, void *self, void *func)`: Converts a C++ pointer-to-member-function (`ptmf`) into a standard pointer-to-function (`ptf`) by resolving the `this` pointer and target function context, enabling proper decompiler dataflow reconstruction [signatures/kernel.h:36-36]().

```mermaid
graph TD
    subgraph "IOServiceVirtuals"
        A["getWorkLoop"] --> B["externalMethod"]
        B --> C["registerNotificationPort"]
        C --> D["clientMemoryForType"]
        D --> E["setProperties"]
    end
    subgraph "ConversionUtility"
        F["_ptmf2ptf"] --> G["this"]
        F --> H["self"]
        F --> I["func"]
    end
```
*Sources: [signatures/kernel.h:30-36]()*

---

# Page: IOKit Class Signatures

# IOKit Class Signatures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [signatures/IOBufferMemoryDescriptor.h](signatures/IOBufferMemoryDescriptor.h)
- [signatures/IOCommandGate.h](signatures/IOCommandGate.h)
- [signatures/IODataQueue.h](signatures/IODataQueue.h)
- [signatures/IOEventSource.h](signatures/IOEventSource.h)
- [signatures/IOMemoryDescriptor.h](signatures/IOMemoryDescriptor.h)
- [signatures/IOMemoryMap.h](signatures/IOMemoryMap.h)
- [signatures/IORegistryEntry.h](signatures/IORegistryEntry.h)
- [signatures/IOService.h](signatures/IOService.h)
- [signatures/IOSharedDataQueue.h](signatures/IOSharedDataQueue.h)
- [signatures/IOUserClient.h](signatures/IOUserClient.h)
- [signatures/IOWorkLoop.h](signatures/IOWorkLoop.h)

</details>



This section details the signature headers defined in `signatures/` that model the core IOKit class hierarchy within `ghidra_kernelcache`. These header declarations dictate virtual method table layouts, constructor/destructor signatures, and instance methods for fundamental kernel-space drivers, synchronization primitives, memory descriptors, and communication queues.

---

## 1. Core Registry & Service Framework

The foundation of IOKit device modeling rests on `IORegistryEntry` and `IOService`. `IORegistryEntry` manages hierarchical relationships, object naming, location properties, and property tables within device planes. `IOService` inherits from `IORegistryEntry` and provides driver lifecycle management, power management hooks, matching mechanisms, and client-provider associations.

The header `signatures/IORegistryEntry.h` exposes functions such as `getProperty()` and plane-aware traversal routines `getParentIterator()` and `getChildIterator()` [signatures/IORegistryEntry.h:15-35](). `signatures/IOService.h` declares core driver control methods like `start()`, `stop()`, `open()`, `close()`, and power state transitions [signatures/IOService.h:18-21,87-100]().

Diagram: IORegistryEntry and IOService Class Hierarchy Mapping

```mermaid
classDiagram
    direction TB
    class IORegistryEntry {
        +getProperty(OSS습니다*)
        +getParentIterator(IORegistryPlane*)
        +getChildIterator(IORegistryPlane*)
        +attachToParent(IORegistryEntry*, IORegistryPlane*)
        +free()
    }
    class IOService {
        +start(IOService*)
        +stop(IOService*)
        +open(IOService*, IOOptionBits, void*)
        +close(IOService*, IOOptionBits)
        +newUserClient(task_t, void*, UInt32, OSDictionary*, IOUserClient**)
        +message(UInt32, IOService*, void*)
    }
    IORegistryEntry <|-- IOService : inherits
```

Sources: `signatures/IORegistryEntry.h` [signatures/IORegistryEntry.h:1-63](), `signatures/IOService.h` [signatures/IOService.h:1-108]()

---

## 2. User Client & External Interfaces

User-space applications communicate with kernel-space drivers via subclasses of `IOUserClient`. The signature definitions in `signatures/IOUserClient.h` establish the vtable layout for dispatching external requests, acquiring client memory mappings, and handling notification ports [signatures/IOUserClient.h:7-29]().

Key methods include `externalMethod()`, which processes selector-based dispatches [signatures/IOUserClient.h:28](), `clientMemoryForType()` for sharing memory buffers across the user-kernel boundary [signatures/IOUserClient.h:20](), and `getTargetAndMethodForIndex()` for routing device control calls [signatures/IOUserClient.h:24]().

Diagram: IOUserClient Method Dispatch Bridge

```mermaid
graph TD
    subgraph "Code Entity Space"
        UC[IOUserClient] --> EM[externalMethod]
        EM --> GMI[getExternalMethodForIndex]
        EM --> TMI[getTargetAndMethodForIndex]
        UC --> CMFT[clientMemoryForType]
        UC --> CC[clientClose]
    end
```

Sources: `signatures/IOUserClient.h` [signatures/IOUserClient.h:1-29]()

---

## 3. Synchronization & Event Processing

Concurrency management in IOKit relies heavily on `IOWorkLoop`, `IOEventSource`, and `IOCommandGate`. `IOWorkLoop` coordinates event-driven execution threads, while `IOEventSource` implementations (such as interrupts, timers, and command gates) feed work items into the loop.

`signatures/IOWorkLoop.h` defines queue management functions like `addEventSource()` and thread control utilities such as `openGate()`, `closeGate()`, and `sleepGate()` [signatures/IOWorkLoop.h:4-24](). `signatures/IOEventSource.h` specifies the base interface for event notification handlers [signatures/IOEventSource.h:1-15](). `signatures/IOCommandGate.h` provides synchronous execution wrappers via `runCommand()` and `runAction()` [signatures/IOCommandGate.h:3-4]().

Diagram: Synchronization Primitives Architecture

```mermaid
classDiagram
    direction LR
    class IOWorkLoop {
        +addEventSource(IOEventSource*)
        +openGate()
        +closeGate()
        +runAction(void*, void*, void*, void*, void*, void*)
    }
    class IOEventSource {
        +checkForWork()
        +setWorkLoop(IOWorkLoop*)
        +enable()
        +disable()
    }
    class IOCommandGate {
        +runCommand(void*, void*, void*, void*)
        +runAction(void*, void*, void*, void*, void*)
        +commandWakeup(void*, bool)
    }
    IOWorkLoop --> IOEventSource : manages
    IOWorkLoop --> IOCommandGate : coordinates
```

Sources: `signatures/IOWorkLoop.h` [signatures/IOWorkLoop.h:1-26](), `signatures/IOEventSource.h` [signatures/IOEventSource.h:1-15](), `signatures/IOCommandGate.h` [signatures/IOCommandGate.h:1-8]()

---

## 4. Memory Management & Descriptor Subsystem

Memory virtualization and physical addressing in IOKit are abstracted through `IOMemoryDescriptor`, `IOMemoryMap`, and specialized subclasses like `IOBufferMemoryDescriptor`. 

`signatures/IOMemoryDescriptor.h` defines APIs for mapping physical or virtual ranges, handling descriptor preparation via `prepare()` and `complete()`, and creating mappings in tasks via `createMappingInTask()` [signatures/IOMemoryDescriptor.h:2-9,17-18](). `signatures/IOMemoryMap.h` provides methods to retrieve virtual and physical addresses (`getAddress()`, `getPhysicalAddress()`) along with unmapping routines [signatures/IOMemoryMap.h:1-10](). `signatures/IOBufferMemoryDescriptor.h` extends descriptors with buffer allocation helpers like `withCapacity()` and `inTaskWithOptions()` [signatures/IOBufferMemoryDescriptor.h:1-7]().

Diagram: Memory Descriptor Hierarchy and Mapping

```mermaid
classDiagram
    direction TB
    class IOMemoryDescriptor {
        +withOptions(...)
        +prepare(IODirection)
        +complete(IODirection)
        +map(IOOptionBits)
        +getPhysicalAddress()
    }
    class IOBufferMemoryDescriptor {
        +withCapacity(vm_size_t, IODirection, bool)
        +getCapacity()
        +getBytesNoCopy()
    }
    class IOMemoryMap {
        +getAddress()
        +getVirtualAddress()
        +getPhysicalAddress()
        +unmap()
    }
    IOMemoryDescriptor <|-- IOBufferMemoryDescriptor : inherits
    IOMemoryDescriptor --> IOMemoryMap : creates
```

Sources: `signatures/IOMemoryDescriptor.h` [signatures/IOMemoryDescriptor.h:1-37](), `signatures/IOMemoryMap.h` [signatures/IOMemoryMap.h:1-11](), `signatures/IOBufferMemoryDescriptor.h` [signatures/IOBufferMemoryDescriptor.h:1-16]()

---

## 5. Data Queue Communications

Inter-process and kernel-to-user asynchronous messaging make use of `IODataQueue` and `IOSharedDataQueue`. These classes manage circular buffers backed by memory descriptors to queue and dequeue variable-sized records without heavy locking overhead.

`signatures/IODataQueue.h` and `signatures/IOSharedDataQueue.h` define initialization routines such as `withCapacity()` and `withEntries()`, alongside operational methods including `enqueue()`, `dequeue()`, `peek()`, and notification port bindings [signatures/IODataQueue.h:1-8](), [signatures/IOSharedDataQueue.h:1-9]().

Diagram: Data Queue Component Interaction

```mermaid
graph TD
    subgraph "Code Entity Space"
        DW[IODataQueue::withEntries] --> ENQ[IODataQueue::enqueue]
        SW[IOSharedDataQueue::withCapacity] --> DEQ[IOSharedDataQueue::dequeue]
        SW --> PEEK[IOSharedDataQueue::peek]
        ENQ --> GMD[getMemoryDescriptor]
        DEQ --> GMD
    end
```

Sources: `signatures/IODataQueue.h` [signatures/IODataQueue.h:1-8](), `signatures/IOSharedDataQueue.h` [signatures/IOSharedDataQueue.h:1-9]()

---

# Page: libkern OS* Container Signatures

# libkern OS* Container Signatures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [signatures/OSArray.h](signatures/OSArray.h)
- [signatures/OSCollection.h](signatures/OSCollection.h)
- [signatures/OSCollectionIterator.h](signatures/OSCollectionIterator.h)
- [signatures/OSData.h](signatures/OSData.h)
- [signatures/OSDictionary.h](signatures/OSDictionary.h)
- [signatures/OSMetaClassBase.h](signatures/OSMetaClassBase.h)
- [signatures/OSNumber.h](signatures/OSNumber.h)
- [signatures/OSObject.h](signatures/OSObject.h)
- [signatures/OSSerialize.h](signatures/OSSerialize.h)
- [signatures/OSSet.h](signatures/OSSet.h)
- [signatures/OSString.h](signatures/OSString.h)
- [signatures/OSSymbol.h](signatures/OSSymbol.h)

</details>



## Purpose and Scope
This page documents the signature database definitions for the `libkern` OS container family and root object models (`OSObject`, `OSMetaClassBase`, and their derived collections and primitives). These signatures, located in the `signatures/` directory, provide the typing information required by the kernelcache analysis engine to reconstruct vtables, resolve method signatures, and assign proper data types to kernel and IOKit objects.

---

## Base Object Model (`OSMetaClassBase` and `OSObject`)

The foundation of the entire IOKit and `libkern` object hierarchy is rooted in `OSMetaClassBase` and `OSObject`. These classes define core memory management, reference counting (`retain`, `release`, `taggedRelease`), metadata introspection (`getMetaClass`), serialization hooks, and RPC dispatch mechanisms.

The virtual function layout for `OSMetaClassBase` and `OSObject` includes core lifecycle routines:

* `release(int freeWhen)` / `release_1()`: Decrements the retain count and frees the instance if zero.
* `taggedRelease(const void * tag, const int freeWhen)` / `taggedRelease_1(const void * tag)`: Tagged reference counting variants.
* `retain()` / `taggedRetain(const void * tag)`: Increments retain counts.
* `getRetainCount()`: Returns the current reference count integer.
* `init()` / `free()`: Constructor initialization and destructor memory deallocation.
* `serialize(OSSerialize * serializer)`: Exports object state to XML or binary representations.
* `Dispatch(const IORPC rpc)`: Handles modern IORPC kernel messaging.
* `getMetaClass()`: Returns a pointer to the static `OSMetaClass` descriptor.
* `isEqualTo(const OSMetaClassBase * anObject)`: Equality comparison.

```mermaid
graph TD
    Base["OSMetaClassBase<br>signatures/OSMetaClassBase.h"] --> Obj["OSObject<br>signatures/OSObject.h"]
    Obj --> Coll["OSCollection<br>signatures/OSCollection.h"]
    Coll --> Arr["OSArray<br>signatures/OSArray.h"]
    Coll --> Dict["OSDictionary<br>signatures/OSDictionary.h"]
    Coll --> Set["OSSet<br>signatures/OSSet.h"]
    Obj --> Data["OSData<br>signatures/OSData.h"]
    Obj --> Str["OSString<br>signatures/OSString.h"]
    Str --> Sym["OSSymbol<br>signatures/OSSymbol.h"]
    Obj --> Num["OSNumber<br>signatures/OSNumber.h"]
    Obj --> Ser["OSSerialize<br>signatures/OSSerialize.h"]
    Coll --> Iter["OSCollectionIterator<br>signatures/OSCollectionIterator.h"]
```
Sources: `[signatures/OSMetaClassBase.h:1-13](), [signatures/OSObject.h:1-14](), [signatures/OSCollection.h:1-14](), [signatures/OSArray.h:1-33](), [signatures/OSDictionary.h:1-35](), [signatures/OSSet.h:1-35](), [signatures/OSData.h:1-33](), [signatures/OSString.h:1-17](), [signatures/OSSymbol.h:1-20](), [signatures/OSNumber.h:1-12](), [signatures/OSSerialize.h:1-24](), [signatures/OSCollectionIterator.h:1-3]()`

Sources: `[signatures/OSMetaClassBase.h:1-13](), [signatures/OSObject.h:1-14]()`

---

## Collections and Iteration (`OSCollection`, `OSArray`, `OSDictionary`, `OSSet`, `OSCollectionIterator`)

Container classes inherit from `OSCollection` (which derives from `OSObject`) to manage object groupings, capacity, element lookups, and serialization.

### `OSCollection` Base Interface
`OSCollection` defines the abstract interface for collection traversal and capacity management:
* `iteratorSize()`, `initIterator(void * iterationContext)`, `getNextObjectForIterator(...)`: Iteration primitives.
* `getCount()`, `getCapacity()`, `ensureCapacity(unsigned int newCapacity)`: Size tracking and expansion.
* `flushCollection()`: Removes all contained items.
* `copyCollection(OSDictionary * cycleDict)`: Deep copies the collection graph while tracking circular references.

Sources: `[signatures/OSCollection.h:1-14]()`

### Concrete Collections
* **`OSArray`**: Ordered list of `OSObject` pointers supporting indexed access (`getObject`, `removeObject`, `replaceObject`, `setObject_1`), capacity increment configuration, and array merging (`[signatures/OSArray.h:1-33]()`).
* **`OSDictionary`**: Key-value mapping supporting `OSString` or `OSSymbol` keys mapped to `OSObject` values (`setObject`, `getObject`, `removeObject`, `merge`) (`[signatures/OSDictionary.h:1-35]()`).
* **`OSSet`**: Mathematical set storing unique `OSObject` instances with membership tests (`containsObject`, `member`, `getAnyObject`) (`[signatures/OSSet.h:1-35]()`).
* **`OSCollectionIterator`**: Specialized iterator helper used to traverse collections via `initWithCollection` and `getNextObject` (`[signatures/OSCollectionIterator.h:1-3]()`).

```mermaid
graph LR
    Serializer["OSSerialize<br>signatures/OSSerialize.h"] -->|serialize| Target["OSCollection<br>signatures/OSCollection.h"]
    Target -->|initIterator| Iterator["OSCollectionIterator<br>signatures/OSCollectionIterator.h"]
    Iterator -->|getNextObject| Item["OSObject<br>signatures/OSObject.h"]
```
Sources: `[signatures/OSSerialize.h:1-24](), [signatures/OSCollection.h:1-14](), [signatures/OSCollectionIterator.h:1-3](), [signatures/OSObject.h:1-14]()`

Sources: `[signatures/OSCollection.h:1-14](), [signatures/OSCollectionIterator.h:1-3](), [signatures/OSArray.h:1-33](), [signatures/OSDictionary.h:1-35](), [signatures/OSSet.h:1-35]()`

---

## Primitive and Data Containers (`OSData`, `OSString`, `OSSymbol`, `OSNumber`, `OSSerialize`)

Primitive wrappers adapt C-style data types and buffers into reference-counted `OSObject` instances.

### `OSData`
Manages contiguous blocks of raw bytes. Key functions include buffer allocation (`withBytes`, `withBytesNoCopy`, `withCapacity`), length/capacity queries (`getLength`, `getCapacity`), data appending (`appendByte`, `appendBytes`), direct buffer access (`getBytesNoCopy`), and custom deallocation callback registration (`setDeallocFunction`) (`[signatures/OSData.h:1-33]()`).

### `OSString` and `OSSymbol`
* **`OSString`**: Encapsulates null-terminated or counted C-strings with character access (`getChar`, `setChar`, `getCStringNoCopy`, `getLength`) (`[signatures/OSString.h:1-17]()`).
* **`OSSymbol`**: Global interned string subclass optimized for fast dictionary lookups and equality checks. Provides factory methods like `existingSymbolForString` and `withCString` (`[signatures/OSSymbol.h:1-20]()`).

### `OSNumber`
Encapsulates integer values of varying bit widths (8, 16, 32, 64 bits). Provides conversion methods (`unsigned8BitValue`, `unsigned32BitValue`, `unsigned64BitValue`), value modification (`setValue`, `addValue`), and bit/byte size queries (`numberOfBits`, `numberOfBytes`) (`[signatures/OSNumber.h:1-12]()`).

### `OSSerialize`
Driver for serializing object graphs into XML or binary streams. Manages text buffers (`text`, `clearText`), XML tag generation (`addXMLStartTag`, `addXMLEndTag`), binary object tracking (`binarySerializeInternal`, `addBinaryObject`), and duplicate reference detection (`previouslySerialized`) (`[signatures/OSSerialize.h:1-24]()`).

Sources: `[signatures/OSData.h:1-33](), [signatures/OSString.h:1-17](), [signatures/OSSymbol.h:1-20](), [signatures/OSNumber.h:1-12](), [signatures/OSSerialize.h:1-24]()`

---

# Page: Shared Utilities

# Shared Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [utils/__init__.py](utils/__init__.py)
- [utils/helpers.py](utils/helpers.py)

</details>



The `utils/` package provides foundational support modules and programmatic primitives leveraged across `ghidra_kernelcache` analysis scripts, IOKit fixers, and metadata parsers. These utilities abstract away Ghidra API boilerplate—such as decompiler configuration, data type manager queries, custom type declarations, tagged pointer resolution, and namespace management.

For deeper technical implementation details, refer to the child pages:
- [helpers.py: Types, Decompiler, Logging](#5.1)
- [methods.py: Namespaces and Symbol Fixing](#5.2)

---

## 5.1. helpers.py: Types, Decompiler, Logging

The `utils/helpers.py` module supplies utility functions for managing Ghidra data type managers, initializing and executing the Ghidra decompiler (`DecompInterface`), defining primitive OS types and structure layouts (such as `IOExternalMethodArguments`), and resolving tagged pointers into computed calls [utils/helpers.py:1-185]().

For detailed coverage of type declarations (`DeclareDataTypes`), IOExternal structure creation (`defineIOExternalMethodArguments`), decompiler instantiation (`get_decompiler`), and tagged pointer handling (`handle_tagged_pointer`), see [helpers.py: Types, Decompiler, Logging](#5.1).

```mermaid
graph TD
    UserScript["User Script / Fixer"] -->|Calls| GetDec["get_decompiler()"]
    UserScript -->|Calls| TagPtr["handle_tagged_pointer()"]
    UserScript -->|Calls| DeclTypes["DeclareDataTypes()"]
    
    GetDec -->|Configures| DecompInterface["ghidra.app.decompiler.DecompInterface"]
    TagPtr -->|Updates References| RefMgr["ghidra.program.model.symbol.ReferenceManager"]
    DeclTypes -->|Adds Typedefs| DTM["ghidra.program.model.data.DataTypeManager"]

    sub: "utils/helpers.py"
    GetDec
    TagPtr
    DeclTypes
```
Sources: [utils/helpers.py:1-85](), [utils/helpers.py:107-160]()

---

## 5.2. methods.py: Namespaces and Symbol Fixing

The namespace and symbol manipulation helpers provide routines to assign namespaces, rename functions, and manipulate symbol tables during symbolication and class reconstruction passes. These routines are shared broadly by IOKit external method fixers and class reconstruction engines.

For comprehensive details on namespace allocation, symbol table traversal, and function renaming strategies, see [methods.py: Namespaces and Symbol Fixing](#5.2).

```mermaid
graph TD
    FixerModule["Fixer Scripts"] -->|Invokes| MethodHelpers["utils/methods.py routines"]
    MethodHelpers -->|Manipulates| SymbolTable["ghidra.program.model.symbol.SymbolTable"]
    MethodHelpers -->|Assigns| NamespaceMgr["ghidra.program.model.symbol.Namespace"]
    MethodHelpers -->|Updates| Listing["ghidra.program.model.listing.Listing"]

    sub: "Symbol Fixing Flow"
    MethodHelpers
    SymbolTable
    NamespaceMgr
```
Sources: [utils/__init__.py:1-1]()

---

# Page: helpers.py: Types, Decompiler, Logging

# helpers.py: Types, Decompiler, Logging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [utils/helpers.py](utils/helpers.py)

</details>



## Overview and Scope

The `utils/helpers.py` module serves as a foundational utility layer for the `ghidra_kernelcache` framework. It provides essential Ghidra API wrappers, custom data type declarations, decompiler initialization and helper routines, tagged pointer resolution, and structure definitions for IOKit components such as `IOExternalMethodArguments`. These helper functions are widely imported and utilized across top-level Ghidra scripts and orchestration classes to standardize type management and program interaction.

Sources: [utils/helpers.py:1-185]()

---

## Type Declarations and Management

`utils/helpers.py` provides routines to locate datatype managers across open programs and project archives, as well as define core kernel and IOKit primitive typedefs [utils/helpers.py:48-159]().

### Key Functions
- `get_datatype_manager_by_name(name)`: Enumerates active datatype managers via the `DataTypeManagerService` and matches by name [utils/helpers.py:48-57]().
- `get_shared_dt_mgr(name)`: Alias for retrieving shared datatype managers from open project components [utils/helpers.py:59-68]().
- `addTypeDef(name, nametype)`: Parses a type name (handling pointers if an asterisk is present) and registers a new `TypedefDataType` within the current program's datatype manager [utils/helpers.py:107-124]().
- `DeclareDataTypes()`: Bulk declares standard kernel and IOKit types such as `IOOptionBits`, `IOReturn`, `IOVirtualAddress`, `AbsoluteTime`, `IOLock`, `ipc_port`, and `IOExternalMethodDispatch` [utils/helpers.py:125-159]().

```
+-----------------------------------------------------------------------------------------+
|                                  Natural Language Space                                 |
|          "Register Kernel Types and IOKit Primitive Aliases into Ghidra"                |
+-----------------------------------------------------------------------------------------+
                                             |
                                             v
+-----------------------------------------------------------------------------------------+
|                                    Code Entity Space                                    |
|  - DeclareDataTypes() [utils/helpers.py:125-159]()                                      |
|  - addTypeDef(name, nametype) [utils/helpers.py:107-124]()                              |
|  - TypedefDataType [utils/helpers.py:11](), PointerDataType [utils/helpers.py:11]()       |
|  - DataTypeManagerService [utils/helpers.py:1]()                                        |
+-----------------------------------------------------------------------------------------+
```

Sources: [utils/helpers.py:48-159]()

---

## Decompiler Setup and Analysis

To support advanced signature matching, code pattern analysis, and structure field propagation, `utils/helpers.py` abstracts Ghidra's decompiler subsystem initialization [utils/helpers.py:70-106]().

### Decompiler Workflow
- `get_decompiler()`: Instantiates a `DecompInterface`, retrieves the decompiler options from the tool's `OptionsService`, configures C-code generation, syntax tree toggling, and opens the `currentProgram` [utils/helpers.py:70-84]().
- `decompile_func(ifc, func)`: Runs asynchronous or synchronous decompilation on a target `Function`, validating completion and returning the resulting `HighFunction` object [utils/helpers.py:86-95]().
- `debug_clangLine(lines, linum)`: Iterates through decompiler AST lines to inspect tokens, types, and associated `PcodeOp` instances for debugging [utils/helpers.py:97-106]().

```
Title: "Decompiler Initialization and HighFunction Retrieval"

graph TD
    A["get_decompiler() [utils/helpers.py:70-84]()"] --> B["DecompInterface() [utils/helpers.py:71]()"]
    B --> C["OptionsService [utils/helpers.py:12]()"]
    C --> D["ifc.openProgram(currentProgram) [utils/helpers.py:83]()"]
    D --> E["decompile_func(ifc, func) [utils/helpers.py:86-95]()"]
    E --> F["res.getHighFunction() [utils/helpers.py:92]()"]
```

Sources: [utils/helpers.py:70-106]()

---

## Tagged Pointer Handling

In ARM64 and ARM64e kernel binaries, pointers are frequently tagged, packed, or involve custom authentication/offset schemes. The `handle_tagged_pointer` routine resolves raw pointer values to functions and establishes explicit computed call references [utils/helpers.py:35-46]().

### Implementation Details
- `handle_tagged_pointer(ptr_addr, raw_ptr, className)`:
  1. Checks whether a function exists containing `raw_ptr` using `getFunctionContaining(raw_ptr)` [utils/helpers.py:36-37]().
  2. If missing, dynamically creates a new function via `createFunction(raw_ptr, className)` [utils/helpers.py:38-39]().
  3. Clears existing references from `ptr_addr` using `removeAllReferencesFrom(ptr_addr)` [utils/helpers.py:41]().
  4. Adds a primary memory reference of type `RefType.COMPUTED_CALL` pointing from `ptr_addr` to the function entry point [utils/helpers.py:42-44]().

```
Title: "Tagged Pointer Resolution Flow"

graph TD
    A["handle_tagged_pointer(ptr_addr, raw_ptr) [utils/helpers.py:35-46]()"] --> B{"getFunctionContaining(raw_ptr) [utils/helpers.py:36]()"}
    B -- "Exists" --> C["Use Existing Function [utils/helpers.py:36]()"]
    B -- "None" --> D["createFunction(raw_ptr) [utils/helpers.py:39]()"]
    C --> E["removeAllReferencesFrom(ptr_addr) [utils/helpers.py:41]()"]
    D --> E
    E --> F["addMemoryReference(ptr_addr, RefType.COMPUTED_CALL) [utils/helpers.py:42-43]()"]
    F --> G["setPrimary(ref, True) [utils/helpers.py:44]()"]
```

Sources: [utils/helpers.py:35-46]()

---

## IOExternal* Structure Definitions

To parse IOKit user client communication interfaces, helpers construct and verify layout structures required by method dispatchers [utils/helpers.py:165-185]().

### Structure Initialization
- `defineIOExternalMethodArguments()`: Inspects or constructs the `IOExternalMethodArguments` structure within the datatype manager, linking dependent types such as `IOMemoryDescriptor`, `uint`, and `ulonglong` [utils/helpers.py:165-185]().

```
+-----------------------------------------------------------------------------------------+
|                                  Natural Language Space                                 |
|          "Initialize IOExternalMethodArguments and Member Data Types"                   |
+-----------------------------------------------------------------------------------------+
                                             |
                                             v
+-----------------------------------------------------------------------------------------+
|                                    Code Entity Space                                    |
|  - defineIOExternalMethodArguments() [utils/helpers.py:165-185]()                       |
|  - StructureDataType [utils/helpers.py:10]()                                            |
|  - find_struct() [utils/helpers.py:168]()                                               |
+-----------------------------------------------------------------------------------------+
```

Sources: [utils/helpers.py:165-185]()

---

## Sources

- `utils/helpers.py` [utils/helpers.py:1-185]()

---

# Page: methods.py: Namespaces and Symbol Fixing

# methods.py: Namespaces and Symbol Fixing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [namespace.py](namespace.py)
- [utils/methods.py](utils/methods.py)

</details>



The purpose of `utils/methods.py` is to provide core helper routines for namespace assignment, method signature application, `this`-pointer injection, and symbol table manipulation [utils/methods.py:1-206] across Ghidra kernelcache analysis scripts. It acts as a bridge between raw Ghidra symbols and structured C++ class layouts, heavily supporting user scripts like `namespace.py` [namespace.py:1-28].

---

## 1. Namespace Normalization and Assignment

When dealing with evolving kernel architectures and hardware variants across iOS versions, class namespaces often require mapping or normalization. The module provides alias resolution and namespace re-parenting routines:

- **`convert_namespace(ns_string)`**: Maps legacy or specialized hardware accelerator namespace strings to their canonical counterparts (e.g., mapping `AGXAcceleratorG12` variants to `AGXAcceleratorG10`) [utils/methods.py:6-16].
- **`define_label_with_namespace(addr, class_name, func_name=None)`**: Resolves or creates a Ghidra `Namespace` object matching `class_name` [utils/methods.py:40-45]. If an existing symbol at `addr` has an auto-generated identifier (such as `FUN_...`), it renames or re-parents it under the specified namespace with `SourceType.USER_DEFINED` [utils/methods.py:57-71].
- **`fix_namespace(className, function, func_name=None)`**: Acts as a high-level wrapper that extracts function entry points, delegates to namespace label creation, and subsequently invokes method signature fixing [utils/methods.py:189-204].

```mermaid
graph TD
    A["namespace.py:main"] --> B["utils/methods.py:fix_namespace"]
    B --> C["utils/methods.py:define_label_with_namespace"]
    C --> D["GhidraSymbolTable:createLabel"]
    B --> E["utils/methods.py:fix_method"]
```
*Sources: `utils/methods.py:6-16`, `utils/methods.py:40-72`, `utils/methods.py:189-204`, `namespace.py:1-28`*

Sources: `utils/methods.py:6-16`, `utils/methods.py:40-72`, `utils/methods.py:189-204`, `namespace.py:1-28`

---

## 2. Method Fixing and `this`-Pointer Injection

C++ member functions in kernelcaches require explicit `this`-pointer association and `__thiscall` convention enforcement. The low-level routine `_fix_method()` and its wrapper `fix_method()` handle parameter list reconstruction [utils/methods.py:73-125]:

- **Custom Variable Storage**: Forces the function to use custom variable storage via `func.setCustomVariableStorage(True)` [utils/methods.py:76].
- **Decompiler Integration**: If parameters are uninitialized, it invokes the decompiler engine via `decompile_func()` to commit existing high-function parameters to the database [utils/methods.py:80-83].
- **`this`-Pointer Injection**: Inserts a pointer to the target class struct (`PointerDataType(class_struct)`) as the zeroth parameter (`"this"`) [utils/methods.py:77-88].
- **Calling Convention**: Sets the calling convention explicitly to `__thiscall` [utils/methods.py:124].

```mermaid
graph TD
    A["utils/methods.py:fix_method"] --> B["utils/helpers.py:find_struct"]
    A --> C["utils/methods.py:_fix_method"]
    C --> D["Function:setCustomVariableStorage"]
    C --> E["ParameterImpl:this"]
    C --> F["Function:replaceParameters"]
    C --> G["Function:setCallingConvention"]
```
*Sources: `utils/methods.py:73-125`, `utils/helpers.py:1-200`*

Sources: `utils/methods.py:73-125`

---

## 3. Symbol Table and Signature Manipulation

Beyond individual methods, `utils/methods.py` supplies utilities for mass-applying signatures, symbolication, and transforming data references into valid functions:

- **`defineSymbol(symbol, fdef, hasNS=True)`**: Applies an explicit `FunctionDefinitionDataType` to a given function symbol using Ghidra's `ApplyFunctionSignatureCmd` [utils/methods.py:18-28].
- **`symbolicate(addr, symbol)`**: Creates an analysis-level label at a target address safely wrapped in a try-except block [utils/methods.py:30-39].
- **`makeFunction(function_ptr)`**: Inspects a data pointer entry, clears code units if necessary, ensures a pointer datatype exists, reads the target address value, and invokes `fixLabel()` to establish a valid Ghidra function [utils/methods.py:165-187].
- **`fix_method_definitions(namespace, fdefs)`**: Iterates through an array of function definitions (`fdefs`), injects the `this` pointer argument into their signature definitions, and updates data type manager definitions under the specified namespace [utils/methods.py:136-164].

Sources: `utils/methods.py:18-39`, `utils/methods.py:136-187`

---

## 4. Architecture and Control Flow

The relationship between user-invoked scripts like `namespace.py`, the core helper functions in `utils/methods.py`, and underlying Ghidra API interactions is structured around resolving function contexts and enforcing type safety.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["UserShiftNKeybinding"] --> B["namespace.py:main"]
    end
    subgraph "CodeEntitySpace"
        B --> C["utils/methods.py:fix_namespace"]
        C --> D["utils/methods.py:define_label_with_namespace"]
        C --> E["utils/methods.py:fix_method"]
        E --> F["utils/methods.py:_fix_method"]
        F --> G["GhidraDecompiler:HighFunctionDBUtil"]
        F --> H["GhidraFunction:replaceParameters"]
    end
```
*Sources: `namespace.py:1-28`, `utils/methods.py:40-204`*

Sources: `namespace.py:1-28`, `utils/methods.py:40-204`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [signatures/kernel.h](signatures/kernel.h)
- [utils/helpers.py](utils/helpers.py)
- [utils/ios_kc.py](utils/ios_kc.py)
- [utils/references.py](utils/references.py)

</details>



This section provides technical definitions of domain-specific terms, architectural concepts, and internal representations used across the `ghidra_kernelcache` framework. Each term includes code pointers, underlying data flows, and structural roles within the Ghidra Python plugin architecture.

---

### Kernel & Binary Architecture Terms

*   **kernelcache**: The monolithic, pre-linked Mach-O binary containing the iOS or macOS kernel (`xnu`) and all bundled in-kernel extensions (`KEXT`s). In `ghidra_kernelcache`, the `kernelCache` class orchestrates global symbolication, vtable reconstruction, and hierarchy layout across this binary [utils/ios_kc.py:7-27]().
*   **KEXT (Kernel Extension)**: A dynamically loaded kernel module or statically linked component within a kernelcache that implements specific device drivers, filesystems, or subsystems (e.g., IOKit drivers). Single KEXT binaries and monolithic kernelcaches share the same C++ class structure handling logic [README.md:4-5]().
*   **bundle**: An identifying string (e.g., `com.apple.iokit.IOSurface`) representing a logical grouping of KEXT classes and binaries. The framework uses bundle identifiers to selectively symbolicate subsets of the kernelcache [README.md:76-80]().
*   **KDK/dsym**: Kernel Development Kit and debug symbol files provided by Apple. The `dwarf4_fix.py` helper script parses these debugging artifacts to import rich DWARF type definitions and original symbol names into Ghidra programs.
*   **project archive**: A shared Ghidra DataTypeManager database storage mechanism allowing structures, classes, and function definitions to be exported from an old analysis project and imported into a new one (`load_structs.py`) [README.md:21]().

Sources: [README.md:4-80](), [utils/ios_kc.py:7-27]()

---

### Object-Oriented IOKit & C++ Constructs

*   **vtable (Virtual Method Table)**: An array of virtual function pointers associated with a C++ class. In the framework, vtables are parsed from `iometa` outputs, defined as distinct structures (`<ClassName>_vtable`), and bound to class definitions to resolve polymorphic calls [utils/ios_kc.py:107-113]().
*   **OSMetaClass**: The runtime type identification (RTTI) and instantiation metadata structure for IOKit objects inheriting from `OSObject`. It tracks class hierarchy chains, instance counts, and parent-child relationships.
*   **thiscall**: The custom calling convention utilized in IOKit C++ methods where the `this` pointer is passed in a specific register (e.g., `x0` on ARM64) prior to function arguments.
*   **iometa**: A standalone standalone analysis tool (by Siguza) that extracts C++ class layouts, vtable addresses, bundle affiliations, and inheritance trees from kernel binaries, serving as the primary ingestion format for `ghidra_kernelcache` [README.md:41-42]().

Sources: [README.md:41-42](), [utils/ios_kc.py:107-113]()

---

### IOKit Communication & Dispatch

*   **IOExternalMethod**: Structures and arrays (`getTargetAndMethodForIndex`) that map userland client selectors to specific kernel-side method handlers within an `IOUserClient` subclass.
*   **IOExternalMethodDispatch**: A dispatch table structure containing function pointers, argument counts, and input/output scalar validation rules for secure method invocation [signatures/kernel.h:31]().
*   **kIOUC* flags**: User client access control flags (e.g., `kIOUCFiscalPrivileged`, `kIOUCNoScalarRestriction`) that govern permission checks and parameter buffer validation during external method dispatching.
*   **selector**: An integer index passed from user space via `IOConnectCallMethod` to select a specific virtual method or dispatch entry on an `IOUserClient` [signatures/kernel.h:31]().

Sources: [signatures/kernel.h:31](), [utils/helpers.py:165-185]()

---

### Decompiler, PAC & Low-Level Representation

*   **PAC (Pointer Authentication Code)**: Cryptographic signatures embedded in the unused upper bits of pointers on arm64e architectures to prevent pointer tampering. The framework's `explore_pac` pipeline resolves PAC discriminators and resolves `blraa`/`braa` instructions [README.md:91-92]().
*   **pcode**: Ghidra's intermediate language (IR) used by the decompiler to represent assembly instructions in a simplified, machine-independent form. Pcode operations (`PcodeOp`) are analyzed during reference fixing (`utils/references.py`) [utils/references.py:43-131]().
*   **varnode**: The fundamental data unit in Ghidra's pcode representing registers, memory locations, or temporary compiler variables.
*   **HighVariable**: A decompiler abstraction representing a high-level C variable (such as a local variable or function parameter) linked to underlying varnodes and data types.
*   **_ptmf2ptf**: A kernel helper function used to convert pointer-to-member-functions (ptmf) into standard pointer-to-function (ptf) targets. The framework intercepts calls to `_ptmf2ptf` to establish precise cross-references to virtual methods [signatures/kernel.h:36](), [utils/references.py:133-196]().
*   **tagged pointer**: A pointer whose upper or lower bits are "tagged" with metadata or type flags. Handled by `handle_tagged_pointer` to establish `COMPUTED_CALL` references to dynamic functions [utils/helpers.py:35-46]().
*   **DataTypeManager**: Ghidra's core API service (`DataTypeManagerService`) responsible for managing primitive types, structures, typedefs, and namespaces across open programs and shared project archives [utils/helpers.py:48-57]().

Sources: [README.md:91-92](), [signatures/kernel.h:36](), [utils/helpers.py:35-57](), [utils/references.py:43-196]()

---

### System-to-Code Architecture Mapping

```mermaid
graph TD
    NL_KCache["Monolithic Kernelcache"] --> Code_KC["kernelCache class (utils/ios_kc.py)"]
    NL_KExt["Kernel Extension (KEXT)"] --> Code_KExt["Kext class (utils/kext.py)"]
    NL_IOMeta["iometa Metadata Output"] --> Code_IOMeta["ParseIOMeta (utils/iometa.py)"]
    NL_VTable["Virtual Method Table"] --> Code_VTable["_vtable StructureDefinition"]

    subgraph NaturalLanguageSpace
        NL_KCache
        NL_KExt
        NL_IOMeta
        NL_VTable
    end

    subgraph CodeEntitySpace
        Code_KC
        Code_KExt
        Code_IOMeta
        Code_VTable
    end
```
Sources: [README.md:41-42](), [utils/ios_kc.py:7-113]()

```mermaid
graph TD
    NL_PCode["Decompiler Intermediate Representation"] --> Code_PcodeOp["PcodeOp & HighFunction API (utils/references.py)"]
    NL_PAC["Pointer Authentication (PAC)"] --> Code_ExplorePAC["explore_pac pipeline (kc.py)"]
    NL_PTMF["Member Function Conversion"] --> Code_PTMF2PTF["_ptmf2ptf Resolver (utils/references.py)"]
    NL_Tag["Tagged Pointer"] --> Code_Tag["handle_tagged_pointer (utils/helpers.py)"]

    subgraph NaturalLanguageSpace2["Natural Language Space"]
        NL_PCode
        NL_PAC
        NL_PTMF
        NL_Tag
    end

    subgraph CodeEntitySpace2["Code Entity Space"]
        Code_PcodeOp
        Code_ExplorePAC
        Code_PTMF2PTF
        Code_Tag
    end
```
Sources: [README.md:91-92](), [utils/helpers.py:35-46](), [utils/references.py:43-196]()