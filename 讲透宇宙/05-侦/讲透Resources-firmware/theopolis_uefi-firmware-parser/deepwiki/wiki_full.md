# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AUTHORS](AUTHORS)
- [LICENSE](LICENSE)
- [README.rst](README.rst)
- [uefi_firmware/__init__.py](uefi_firmware/__init__.py)
- [uefi_firmware/guids/efiguids_qualcomm.py](uefi_firmware/guids/efiguids_qualcomm.py)

</details>



`uefi-firmware-parser` is a Python module and command-line utility suite designed for parsing, extracting, modifying, and rebuilding UEFI and vendor-specific firmware images (`[README.rst:8-10]()`). It provides comprehensive abstractions to navigate complex firmware hierarchies, ranging from standard UEFI Firmware Volumes (FV) and Firmware File Systems (FFS) to proprietary vendor formats.

## Supported Formats

The codebase includes dedicated parsing modules and structure definitions for a wide variety of firmware formats:

- **UEFI Firmware Volumes and Filesystem**: Standard UEFI FVs, `FirmwareFileSystem`, FFS files, and recursive sections (compressed, GUID-defined, PE/TE executables) (`[README.rst:111]()`).
- **Firmware Capsules**: Signed and unsigned update capsules, including AMI Aptio formats (`[README.rst:9]()`, `[README.rst:111]()`).
- **Intel Flash Descriptors (IFD)**: PCH flash descriptors, region maps (BIOS, ME, GbE, PDR), and master access permissions (`[README.rst:112]()`).
- **Intel Management Engine (ME)**: ME modules, Partition Table (FPT) layouts, Manifest headers, and Huffman tables (`[README.rst:113]()`).
- **Dell PFS Updates**: Dell Platform Firmware Storage (PFS/HDR) update containers (`[README.rst:114]()`).
- **OptionROMs**: Legacy and UEFI OptionROM extension ROM images (`[README.rst:10]()`).

```mermaid
graph TD
    Input["FirmwareBlob"] --> AutoParser["AutoParser(uefi_firmware/__init__.py:11)"]
    AutoParser --> Checkers["checker.TESTERS(uefi_firmware/misc/checker.py)"]
    Checkers -->|UEFI FV| FirmwareVolume["FirmwareVolume(uefi_firmware/uefi.py)"]
    Checkers -->|Capsule| EFICapsule["EFICapsule(uefi_firmware/uefi.py)"]
    Checkers -->|Intel ME| IntelME["IntelME(uefi_firmware/me.py)"]
    Checkers -->|Dell PFS| DellPFS["DellPFS(uefi_firmware/pfs.py)"]
    Checkers -->|Flash Descriptor| FlashDescriptor["FlashDescriptor(uefi_firmware/flash.py)"]
```
Sources: `[README.rst:8-114]()`, `[uefi_firmware/__init__.py:11-60]()`

## High-Level Architecture

The core architecture centers around the `AutoParser` class (`[uefi_firmware/__init__.py:11]()`), which inspects binary headers to determine the input file type (`[uefi_firmware/__init__.py:47-50]()`). Upon successful identification, it instantiates the appropriate format-specific parser, building a unified object tree derived from base classes defined in `base.py` (`[README.rst:48-54]`, `[uefi_firmware/__init__.py:75-76]()`).

When multiple top-level objects, raw padding, or concatenated firmware volumes are encountered, `AutoParser` wraps them into a `MultiObject` container (`[uefi_firmware/__init__.py:107-110]`). All parsed nodes implement a standard interface for inspection (`showinfo()`), extraction (`dump()`), dictionary export (`to_dict()`), and binary reconstruction (`build()`) (`[README.rst:48-54]`, `[uefi_firmware/__init__.py:112-150]()`).

```mermaid
graph TD
    BinaryInput["Binary Data"] --> AP["AutoParser.parse()(uefi_firmware/__init__.py:62)"]
    AP --> MO["MultiObject(uefi_firmware/__init__.py:112)"]
    MO --> Objs["FirmwareObject Elements"]
    Objs --> SI["showinfo()(uefi_firmware/__init__.py:124)"]
    Objs --> DP["dump()(uefi_firmware/__init__.py:147)"]
    Objs --> TD["to_dict()(uefi_firmware/__init__.py:128)"]
```
Sources: `[README.rst:36-54]`, `[uefi_firmware/__init__.py:11-150]()`

## Child Pages

For deeper technical details on specific subsystems, refer to the following child pages:

- **[Getting Started & Installation](#1.1)** — Instructions on installing from PyPI or source, compiling the C compression extension, packaging configurations, and dependencies.
- **[Parsing Pipeline at a Glance](#1.2)** — End-to-end trace of format detection, object instantiation, traversal, extraction, and brute-force discovery modes (`--brute`, `--superbrute`).

---

# Page: Getting Started & Installation

# Getting Started & Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [MANIFEST.in](MANIFEST.in)
- [pyproject.toml](pyproject.toml)
- [setup.cfg](setup.cfg)
- [setup.py](setup.py)

</details>



## Purpose and Scope
This document covers the technical setup, requirements, packaging specifications, and installation workflows for `uefi-firmware-parser`. It details the build process for the native C compression extension (`efi_compressor`), Python version prerequisites, packaging configurations across `setup.py`, `pyproject.toml`, `setup.cfg`, and `MANIFEST.in`, and the custom development linting workflow.

Sources: `setup.py:1-125`, `pyproject.toml:1-4`

---

## Python Version Requirements & Environment Setup
The package enforces a strict minimum Python version requirement of Python 3.10 or greater via `python_requires=">=3.10"` [setup.py:108-108](). 

Build system orchestration relies on PEP 517 compliance defined in `pyproject.toml`, specifying `setuptools>=61.0.0` alongside `setuptools-scm>=8.0` as the build backend [pyproject.toml:1-3](). Version strings are dynamically managed through `setuptools_scm`, which automatically generates `uefi_firmware/_version.py` during builds [setup.py:84-87](), [setup.py:86-86]().

Sources: `setup.py:108-108`, `pyproject.toml:1-3`

---

## Building and Installing from Source
The package includes a performance-critical C extension (`uefi_firmware.efi_compressor`) responsible for decompression routines [setup.py:99-107](). The build process dynamically traverses `uefi_firmware/compression` to gather C source and header files [setup.py:57-63]().

```mermaid
datamodel
Title: "C Extension Build and Packaging Flow"
    subgraph NaturalLanguageSpace
        SourceDiscovery["Compression Source Discovery"]
        ABIConfiguration["Limited API & GIL Detection"]
        ExtensionCompilation["Extension Compilation"]
    end
    subgraph CodeEntitySpace
        oswalk["os.walk('uefi_firmware/compression')"] --> GatherSources["COMPRESSION_SOURCES & COMPRESSION_HEADERS"]
        CheckGIL["sysconfig.get_config_var('Py_GIL_DISABLED')"] --> SetLimited["USE_LIMITED_API"]
        SetLimited --> ExtOptions["Extension('uefi_firmware.efi_compressor')"]
        GatherSources --> ExtOptions
        ExtOptions --> SetupFunc["setup(ext_modules=...)"]
    end
```

### Limited API and Free-Threading Detection
The `setup.py` script inspects the Python interpreter configuration to determine free-threading support (`Py_GIL_DISABLED`) [setup.py:64-64](). If free-threading is disabled, it configures the C extension to use the Python Limited API (`Py_LIMITED_API` set to `0x030A0000`) and marks `py_limited_api` as `cp310` for wheel tagging [setup.py:65-76](). Otherwise, standard compilation flags are used [setup.py:77-79]().

Sources: `setup.py:55-80`, `setup.py:99-107`

---

## Packaging Configuration Files
The packaging layout relies on four configuration files at the repository root:

*   **`setup.py`**: The core setuptools configuration script defining metadata, dependency extras (`tests` requiring `dictdiffer`), entry scripts (`bin/uefi-firmware-parser`), dynamic versioning (`use_scm_version`), and extension compilation [setup.py:82-125]().
*   **`pyproject.toml`**: Declares PEP 517 build system requirements and backend (`setuptools.build_meta`) [pyproject.toml:1-3]().
*   **`setup.cfg`**: Maps metadata settings such as `description_file = README.rst` [setup.cfg:1-2]().
*   **`MANIFEST.in`**: Ensures recursive inclusion of all compression header files under `uefi_firmware/compression/` [MANIFEST.in:1-3]().

```mermaid
graph TD
    PyProject["pyproject.toml"] -->|Specifies Build Backend| BuildMeta["setuptools.build_meta"]
    BuildMeta --> SetupPy["setup.py"]
    SetupPy -->|Writes Version| VersionModule["uefi_firmware/_version.py"]
    SetupPy -->|Reads Metadata| SetupCfg["setup.cfg"]
    SetupPy -->|Includes Headers| Manifest["MANIFEST.in"]
    SetupPy -->|Registers CLI Script| ParserBin["bin/uefi-firmware-parser"]
```

Sources: `setup.py:1-125`, `setup.cfg:1-3`, `pyproject.toml:1-6`, `MANIFEST.in:1-4`

---

## Development Utilities and Lint Command
`setup.py` implements a custom `LintCommand` subclass of `setuptools.Command` [setup.py:10-43](). This command executes `pylint` across all implementation files, tests, scripts, and contribution scripts with strict line-length and import-checking parameters [setup.py:16-24]().

To invoke the linter during development:
```bash
python setup.py lint
```

Sources: `setup.py:10-43`

---

# Page: Parsing Pipeline at a Glance

# Parsing Pipeline at a Glance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/test_capsule.py](tests/test_capsule.py)
- [uefi_firmware/__init__.py](uefi_firmware/__init__.py)
- [uefi_firmware/misc/checker.py](uefi_firmware/misc/checker.py)

</details>



## Purpose and Scope
This section details the end-to-end processing pipeline of `uefi-firmware-parser`. It covers how binary images enter the parser via `AutoParser`, undergo automatic format detection using the `checker` registry, get parsed by format-specific handlers, and are assembled into a hierarchical object tree. It also introduces containers such as `MultiObject`, `AutoRawObject`, and `MultiVolumeContainer`, alongside the core lifecycle methods (`showinfo`, `dump`, `build`, and `to_dict`).

Sources: `[uefi_firmware/__init__.py:11-150](), [uefi_firmware/misc/checker.py:15-122]()`

---

## AutoParser and Type Detection Pipeline

The entry point for processing an unknown binary blob is the `AutoParser` class [uefi_firmware/__init__.py:11-51](). When initialized with raw binary data, `AutoParser` optionally strips leading `0xFF` padding blocks (commonly found in unwritten flash memory regions) in chunks of 1024 bytes [uefi_firmware/__init__.py:38-44]().

Once the padding is normalized, `AutoParser` inspects the first 200 bytes of the payload (`header = data[:200]`) [uefi_firmware/__init__.py:46]() and iterates through the `TESTERS` registry defined in `uefi_firmware/misc/checker.py` [uefi_firmware/__init__.py:47](). Each registered subclass of `TypeTester` [uefi_firmware/misc/checker.py:15-31]() evaluates whether the header matches its specific signature or structural validation rule via its `match()` method [uefi_firmware/__init__.py:48]().

```mermaid
graph TD
    A["RawInputData"] --> B["AutoParser.__init__"]
    B --> C["PaddingStripping"]
    C --> D["HeaderExtraction"]
    D --> E["CheckerRegistryIteration"]
    E --> F["TypeTester.match"]
    F -->|Match Found| G["SetDataTypeAndConstructor"]
    F -->|No Match| H["UnknownType"]

    subgraph "Code Entity Space"
        B["uefi_firmware.AutoParser.__init__"]
        C["uefi_firmware.AutoParser (padding logic)"]
        E["uefi_firmware.misc.checker.TESTERS"]
        F["uefi_firmware.misc.checker.TypeTester.match"]
    end
```
Sources: `[uefi_firmware/__init__.py:26-51](), [uefi_firmware/misc/checker.py:15-122]()`

The `TESTERS` list evaluates formats in a specific order of precedence, ranging from complex structured containers down to flat firmware volumes [uefi_firmware/misc/checker.py:110-122]():
* `FlashDescriptorTester` [uefi_firmware/misc/checker.py:41]()
* `UEFICapsuleTester` / `EFICapsuleTester` [uefi_firmware/misc/checker.py:49-59]()
* `AptioSignedCapsuleTester` / `AptioUnsignedCapsuleTester` [uefi_firmware/misc/checker.py:61-70]()
* `IntelMEPartitionManifestTester` / `IntelMETester` [uefi_firmware/misc/checker.py:73-83]()
* `DellPFSTester` / `DellUpdateBinaryTester` [uefi_firmware/misc/checker.py:94-102]()
* `PFHeaderTester` [uefi_firmware/misc/checker.py:86]()
* `UEFIFirmwareVolumeTester` [uefi_firmware/misc/checker.py:33]()

Sources: `[uefi_firmware/misc/checker.py:110-122]()`

---

## Format-Specific Parser Instantiation and Execution

Once `AutoParser` identifies the format and maps it to a constructor (e.g., `FirmwareVolume`, `FirmwareCapsule`, `FlashDescriptor`, or `MeContainer`), calling `AutoParser.parse()` triggers the primary processing phase [uefi_firmware/__init__.py:62-81]().

```mermaid
sequenceDiagram
    participant User
    participant AutoParser as AutoParser
    participant Tester as TypeTester
    participant FirmwareObj as FirmwareObject

    User->>AutoParser: parse()
    AutoParser->>Tester: match(header)
    Tester-->>AutoParser: True / Match
    AutoParser->>FirmwareObj: constructor(data)
    AutoParser->>FirmwareObj: process()
    FirmwareObj-->>AutoParser: True (Success) / False (Failure)
    
    Note over AutoParser,FirmwareObj: If process() fails, firmware reference is discarded and returns None.
```
Sources: `[uefi_firmware/__init__.py:62-81]()`

During `firmware.process()`, the specific parser parses its internal structures, populating child elements (such as `FirmwareFileSystem` items, sections, partitions, or regions) into a hierarchical object tree. If `process()` returns `False`, parsing is aborted and `None` is returned [uefi_firmware/__init__.py:77-80]().

Sources: `[uefi_firmware/__init__.py:62-81]()`

---

## Post-Processing: Multi-Volume Containers and Raw Objects

After the primary firmware object successfully processes, `AutoParser.parse()` evaluates whether trailing data remains unconsumed [uefi_firmware/__init__.py:82-110](). Firmware images frequently pack multiple volumes, padding, or concatenated binaries. The trailing stream is processed through several secondary collection layers:

1. **`AutoRawObject` Scan:** Iteratively consumes unrecognized trailing blocks while updating the size pointer [uefi_firmware/__init__.py:85-91]().
2. **`MultiVolumeContainer` Discovery:** Scans for additional firmware volume headers (`_FVH`) in the remaining byte stream [uefi_firmware/__init__.py:93-100]().
3. **`RawObject` Fallback:** Any remaining unparsed bytes at the very end of the buffer are encapsulated inside a `RawObject` [uefi_firmware/__init__.py:101-102]().
4. **Leading Padding Preservation:** If leading `0xFF` bytes were stripped at startup, a `RawObject` representing the padding is prepended to the object list [uefi_firmware/__init__.py:104-105]().

If multiple objects or volumes are discovered, `AutoParser` wraps them inside a `MultiObject` container [uefi_firmware/__init__.py:107-109]().

Sources: `[uefi_firmware/__init__.py:82-110]()`

---

## The `MultiObject` Container and Object Tree Contract

The `MultiObject` class inherits from `FirmwareObject` and acts as an aggregate container for multiple parsed top-level entities (e.g., mixed capsules, firmware volumes, and raw padding sections) [uefi_firmware/__init__.py:112-150](). It implements the standard object contract required across all nodes in the codebase:

| Method / Property | Return Type | Implementation Role |
| :--- | :--- | :--- |
| `size` [uefi_firmware/__init__.py:117]() | `int` | Sums the size of all constituent objects (`self.objs`) [uefi_firmware/__init__.py:118]() |
| `objects` [uefi_firmware/__init__.py:120]() | `list` | Exposes the underlying list of objects (`self.objs`) [uefi_firmware/__init__.py:122]() |
| `showinfo(ts, index)` [uefi_firmware/__init__.py:124]() | `None` | Recursively invokes `showinfo()` on all child objects with hierarchical indentation [uefi_firmware/__init__.py:125-126]() |
| `dump(parent, index)` [uefi_firmware/__init__.py:147]() | `None` | Recursively triggers disk extraction/dumping for all child elements [uefi_firmware/__init__.py:148-149]() |
| `to_dict()` [uefi_firmware/__init__.py:128]() | `dict` | Serializes the object tree into a JSON-compatible dictionary structure (extracting embedded firmware volumes under BIOS regions) [uefi_firmware/__init__.py:129-145]() |

Sources: `[uefi_firmware/__init__.py:112-150]()`

---

# Page: Core Object Model

# Core Object Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [uefi_firmware/__init__.py](uefi_firmware/__init__.py)
- [uefi_firmware/base.py](uefi_firmware/base.py)

</details>



## Purpose and Scope

The Core Object Model establishes the shared architectural abstractions, base classes, type detection mechanisms, and binary structure overlays that all format-specific parsers in `uefi-firmware-parser` rely upon. Every firmware object—whether representing a Firmware Volume, an Intel Management Engine partition, or a raw binary block—derives from a common set of foundational classes defined in `uefi_firmware/base.py` and is instantiated through the dynamic type detection machinery coordinated by `uefi_firmware/__init__.py` and `uefi_firmware/misc/checker.py`.

This page provides a high-level overview of these core abstractions. For granular technical implementations, refer to the child pages:
- [Base Classes (base.py)](#2.1)
- [AutoParser and Type Detection](#2.2)
- [Utilities (utils.py)](#2.3)
- [Binary Structure Definitions](#2.4)

Sources: [uefi_firmware/__init__.py:1-111](), [uefi_firmware/base.py:1-207]()

---

## 2.1. Base Classes (`base.py`)

The base classes module (`uefi_firmware/base.py`) defines the structural and behavioral contract for all parsed firmware entities. It provides standard interfaces for introspection, tree traversal, serialization, and disk dumping.

### Key Abstractions
- `BaseObject`: A minimal abstraction used to access raw, unstructured content [uefi_firmware/base.py:11-12]().
- `FirmwareObject`: A pseudo-abstract class implementing standard firmware facilities such as `name`, `content`, `guid`, `attrs`, and recursive tree flattening via `iterate_objects()` [uefi_firmware/base.py:15-120]().
- `StructuredObject`: A helper class that overlays `ctypes` binary structures onto byte streams using `parse_structure()` and prints fields via `show_structure()` [uefi_firmware/base.py:122-143]().
- `RawObject`: Represents unparsed binary blocks, implementing basic size tracking, raw dumping via `dump()`, and identity building [uefi_firmware/base.py:145-168]().
- `AutoRawObject`: Subclasses `RawObject` to dynamically invoke `AutoParser` on embedded binary payloads, enabling recursive discovery [uefi_firmware/base.py:169-207]().

### Common Contract Methods
Every standard firmware object implements a core set of methods:
- `process()`: Parses the binary blob and populates child objects.
- `showinfo(ts, index)`: Prints a formatted hierarchical summary to stdout.
- `to_dict()`: Serializes the object and its children into a JSON-compatible dictionary tree.
- `dump(parent, index)`: Recursively extracts payloads and objects to disk.
- `build(generate_checksum, debug)`: Reconstructs the binary representation from the object tree.

```mermaid
classDiagram
    direction TB
    class BaseObject {
        +object data
    }
    class FirmwareObject {
        +string _name
        +dict attrs
        +bytes guid
        +info()
        +iterate_objects()
    }
    class StructuredObject {
        +list fields
        +parse_structure()
        +show_structure()
    }
    class RawObject {
        +int size
        +build()
        +dump()
        +showinfo()
        +to_dict()
    }
    class AutoRawObject {
        +object object
        +process()
    }

    BaseObject <|-- FirmwareObject
    FirmwareObject <|-- RawObject
    RawObject <|-- AutoRawObject
    StructuredObject <|-- FirmwareObject
```
*Figure 2.1: Class hierarchy of core base objects in `uefi_firmware/base.py`.*

Sources: [uefi_firmware/base.py:1-207]()

For detailed specifications on method contracts, structure overlays, and tree iteration, see [Base Classes (base.py)](#2.1).

---

## 2.2. AutoParser and Type Detection

When presented with an unknown binary blob, `uefi-firmware-parser` utilizes `AutoParser` (`uefi_firmware/__init__.py`) to inspect headers, strip leading padding (`\xFF` bytes), and identify the correct parser constructor via a registry of type testers (`uefi_firmware/misc/checker.py`) [uefi_firmware/__init__.py:11-51]().

Once the primary format parser succeeds, `AutoParser` scans remaining trailing bytes using `AutoRawObject` and `MultiVolumeContainer` to assemble contiguous or multi-volume structures into a cohesive `MultiObject` container [uefi_firmware/__init__.py:85-110]().

```mermaid
graph TD
    InputData["Input Binary Data"] --> StripPadding["Strip 0xFF Padding"]
    StripPadding --> HeaderCheck["AutoParser inspects header (first 200 bytes)"]
    HeaderCheck --> MatchTester["Query checker.TESTERS registry"]
    MatchTester -->|Match Found| Instantiate["Instantiate Format Parser"]
    MatchTester -->|No Match| Fallback["Treat as Raw / Unknown"]
    Instantiate --> RunProcess["Call firmware.process()"]
    RunProcess --> CheckTrailing["Scan trailing bytes (AutoRawObject / MultiVolumeContainer)"]
    CheckTrailing --> WrapMulti["Wrap multiple objects in MultiObject"]
```
*Figure 2.2: Automated type detection and parsing dispatch flow in `AutoParser`.*

Sources: [uefi_firmware/__init__.py:11-110](), [uefi_firmware/misc/checker.py:1-50]()

For details on the `TypeTester` hierarchy, regex/header matching rules, and multi-volume discovery, see [AutoParser and Type Detection](#2.2).

---

## 2.3. Utilities (`utils.py`)

The utilities module (`uefi_firmware/utils.py`) provides helper routines shared across all parsers and serialization scripts. These include:
- **GUID Formatting**: Converting binary GUID byte strings into standard hyphenated string representations via `sguid()` [uefi_firmware/base.py:8]().
- **Data Safe-Guards**: Safe path sanitization and disk writing via `dump_data()`.
- **Text & Logging**: Colored terminal output helpers (`blue()`) and safe UTF-8 decoding (`utf8_decode_safe()`) [uefi_firmware/base.py:8]().
- **Volume Scanning**: Searching raw memory dumps for firmware volume headers (`_FVH`) via `search_firmware_volumes()`.

Sources: [uefi_firmware/base.py:8](), [uefi_firmware/utils.py:1-150]()

For complete utility function signatures and implementation details, see [Utilities (utils.py)](#2.3).

---

## 2.4. Binary Structure Definitions

To parse packed UEFI headers, Intel Flash Descriptors, and Intel Management Engine layouts without relying on external compiled dependencies, `uefi-firmware-parser` defines explicit binary layouts using Python's built-in `ctypes` module. These structure modules reside under `uefi_firmware/structs/`:
- `uefi_structs`: Firmware volume headers (`EFI_FIRMWARE_VOLUME_HEADER`), block maps, file headers (`EFI_FFS_FILE_HEADER`), and section headers.
- `flash_structs`: Intel Flash Descriptor (IFD) maps, master regions, and component headers.
- `intel_me_structs`: Partition tables (FPT), Manifest headers, and CPD module structures.

Sources: [uefi_firmware/base.py:6](), [uefi_firmware/structs/uefi_structs.py:1-50]()

For comprehensive layout definitions, field offsets, and GUID/file/section type lookup tables, see [Binary Structure Definitions](#2.4).

---

# Page: Base Classes (base.py)

# Base Classes (base.py)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [uefi_firmware/base.py](uefi_firmware/base.py)

</details>



## Purpose and Scope

The `uefi_firmware/base.py` module defines the foundational object model and class hierarchy used across all parsers in `uefi-firmware-parser`. It establishes a unified interface for firmware structures, providing standard abstractions for binary data encapsulation, ctypes-based memory overlays, raw fallback objects, and recursive tree iteration.

Sources: [`uefi_firmware/base.py:1-208`]().

---

## Core Class Hierarchy & Abstraction Model

The core architecture centers around five primary classes: `BaseObject`, `FirmwareObject`, `StructuredObject`, `RawObject`, and `AutoRawObject`. `FirmwareObject` acts as the primary pseudo-abstract base for parsed components, while `StructuredObject` provides low-level binary parsing via Python's `ctypes` module.

```mermaid
classDiagram
    class BaseObject {
        <<class>>
    }
    class FirmwareObject {
        +object data
        +string _name
        +dict attrs
        +bytes guid
        +name()
        +content()
        +objects()
        +label()
        +guid_label()
        +type_label()
        +attrs_label()
        +info(include_content)
        +iterate_objects(include_content)
    }
    class StructuredObject {
        +list fields
        +parse_structure(data, structure)
        +show_structure()
    }
    class RawObject {
        +bytes data
        +int size
        +build(generate_checksum, debug)
        +showinfo(ts, index)
        +to_dict()
        +dump(parent, index)
    }
    class AutoRawObject {
        +object object
        +objects()
        +process()
        +showinfo(ts, index)
        +to_dict()
        +dump(parent, index)
    }

    BaseObject <|-- RawObject : inherits
    FirmwareObject <|-- RawObject : inherits
    RawObject <|-- AutoRawObject : inherits
```

Sources: [`uefi_firmware/base.py:11-208`]().

---

## FirmwareObject and Tree Iteration

`FirmwareObject` [uefi_firmware/base.py:15-120]() defines standard metadata properties and formatting helpers common to firmware components:

- **Properties**: `name` (with automatic safe UTF-8 decoding via `utf8_decode_safe`), `content`, `objects`, `label`, `guid_label`, `type_label`, and `attrs_label`.
- **`info(include_content=False)`**: Returns a dictionary mapping `_self` (the object reference), `label`, `guid`, `type`, `content`, and `attrs` [uefi_firmware/base.py:73-94]().
- **`iterate_objects(include_content=False)`**: Recursively flattens child objects retrieved via the `objects` property [uefi_firmware/base.py:41-43,96-119](). Each child dictionary is populated with an `objects` sub-list and a `parent` pointer linking back to its container [uefi_firmware/base.py:114-118]().

```mermaid
sequenceDiagram
    participant Caller as "Caller"
    participant FO as "FirmwareObject"
    participant Child as "FirmwareObject.objects"

    Caller->>FO: iterate_objects(include_content)
    loop For each _object in self.objects
        FO->>Child: info(include_content)
        FO->>Child: iterate_objects(include_content)
        Child--_info: Return child dict and nested objects
        FO->>FO: Set _object["parent"] = _info
    end
    FO-->>Caller: Return flattened list of object dicts
```

Sources: [`uefi_firmware/base.py:15-120`]().

---

## StructuredObject (ctypes Overlay)

`StructuredObject` [uefi_firmware/base.py:122-143]() provides binary structure mapping capabilities using Python `ctypes`:

- **`parse_structure(data, structure)`**: Instantiates a `ctypes.Structure` subclass (`structure`), determines its size via `ctypes.sizeof()`, copies raw bytes from `data` using `ctypes.memmove()`, and stores references to `self.structure`, `self.structure_data`, `self.structure_fields`, and `self.structure_size` [uefi_firmware/base.py:126-138]().
- **`show_structure()`**: Iterates through `self.fields` and prints each field name along with its resolved value from `self.structure` [uefi_firmware/base.py:140-142]().

Sources: [`uefi_firmware/base.py:122-143`]().

---

## RawObject and AutoRawObject

When binary regions cannot be parsed into specialized firmware formats, the parser falls back to raw data containers:

- **`RawObject`**: Inherits from both `FirmwareObject` and `BaseObject` [uefi_firmware/base.py:145](). It stores raw `data` and provides basic implementations for `build()` (returning raw bytes), `showinfo()` (printing size), `to_dict()` (returning size), and `dump()` (writing files to disk via `dump_data()`) [uefi_firmware/base.py:147-167]().
- **`AutoRawObject`**: Subclasses `RawObject` [uefi_firmware/base.py:169]() to incorporate dynamic discovery via `AutoParser` [uefi_firmware/base.py:183-188](). Its `process()` method instantiates `AutoParser(self.data)` to inspect and parse embedded formats, exposing discovered children through the `objects` property and delegating `showinfo()`, `dump()`, and `to_dict()` calls to the underlying parsed object if successful [uefi_firmware/base.py:177-207]().

```mermaid
graph TD
    ARO["AutoRawObject.__init__(data)"] --> Proc["process()"]
    Proc --> AP["AutoParser(self.data)"]
    AP --> Parse["parser.parse()"]
    Parse --> Check{"Object Found?"}
    Check -- Yes --> SetObj["self.object = parsed_object"]
    Check -- No --> KeepRaw["self.object = None"]
    SetObj --> Deleg["Delegate showinfo/dump/objects to self.object"]
    KeepRaw --> Fallback["Fallback to RawObject behavior"]
```

Sources: [`uefi_firmware/base.py:145-208`]().

---

## Object Contract Methods Summary

| Method / Property | `FirmwareObject` | `RawObject` | `AutoRawObject` | Description |
| :--- | :--- | :--- | :--- | :--- |
| `content` | Property (`data` stream) | Inherited | Inherited | Returns raw byte content or empty string [uefi_firmware/base.py:34-38]() |
| `objects` | Returns `[]` | Inherited | Property (returns `[self.object]` if present) | Child object collection [uefi_firmware/base.py:41-43,178-181]() |
| `info()` | Returns metadata dict | N/A | N/A | Common dictionary representation [uefi_firmware/base.py:73-94]() |
| `iterate_objects()` | Flattens children | N/A | N/A | Recursive tree flattening [uefi_firmware/base.py:96-119]() |
| `build()` | Not implemented | Returns raw bytes | Inherited | Rebuilds binary stream [uefi_firmware/base.py:151-152]() |
| `showinfo()` | Not implemented | Prints size and label | Delegates to inner object | Human-readable terminal output [uefi_firmware/base.py:154-158,189-196]() |
| `to_dict()` | Not implemented | Returns size dict | Inherited | Serialization dictionary [uefi_firmware/base.py:159-162,197-200]() |
| `dump()` | Not implemented | Writes `.raw` file | Delegates dump or writes `.raw` | File system extraction [uefi_firmware/base.py:164-167,202-207]() |

Sources: [`uefi_firmware/base.py:15-208`]().

---

# Page: AutoParser and Type Detection

# AutoParser and Type Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/test_capsule.py](tests/test_capsule.py)
- [uefi_firmware/__init__.py](uefi_firmware/__init__.py)
- [uefi_firmware/misc/__init__.py](uefi_firmware/misc/__init__.py)
- [uefi_firmware/misc/checker.py](uefi_firmware/misc/checker.py)

</details>



This page details the automatic file format identification and dispatch mechanism within `uefi-firmware-parser`. It covers the `AutoParser` orchestration logic, the `MultiObject` container for handling concatenated binary regions, the `TypeTester` inheritance hierarchy defined in `uefi_firmware/misc/checker.py`, and the handling of leading padding and multi-volume discovery.

---

## 1. AutoParser Dispatch and Lifecycle

The `AutoParser` class, defined in `uefi_firmware/__init__.py`, serves as the primary entry point for inspecting arbitrary binary blobs when the underlying format is unknown [uefi_firmware/__init__.py:11-24](). 

### Initialization and Padding Stripping
Upon instantiation, `AutoParser.__init__` optionally strips leading padding consisting of 1024-byte blocks of `0xFF` [uefi_firmware/__init__.py:38-44](). It tracks any stripped offset in `self.offset` [uefi_firmware/__init__.py:36]() to ensure accurate reconstruction or reporting later. It then reads the first 200 bytes of the payload (`header = data[:200]`) [uefi_firmware/__init__.py:46]() and iterates through the registered `checker.TESTERS` list [uefi_firmware/__init__.py:47](). The first tester whose `match(header)` method returns `True` determines the `data_type` and assigns the corresponding parser class to `self.constructor` [uefi_firmware/__init__.py:47-51]().

### Parsing and Object Assembly
The `parse()` method executes the discovered constructor, validates parsing success via `.process()` [uefi_firmware/__init__.py:76-77](), and proceeds to scan for adjacent or trailing structures:
1. **Primary Object:** Instantiates `self.constructor(self.data)` [uefi_firmware/__init__.py:76]().
2. **AutoRawObject Traversal:** Iterates through remaining bytes using `AutoRawObject` to absorb contiguous unrecognized blocks [uefi_firmware/__init__.py:85-91]().
3. **MultiVolumeContainer Discovery:** Checks for subsequent firmware volume headers using `MultiVolumeContainer` [uefi_firmware/__init__.py:93-100]().
4. **Trailing Data:** Encapsulates any leftover bytes into a `RawObject` [uefi_firmware/__init__.py:101-102]().
5. **MultiObject Wrapping:** If multiple objects or padding chunks are discovered, they are wrapped inside a `MultiObject` container; otherwise, the single object is returned directly [uefi_firmware/__init__.py:107-109]().

```mermaid
graph TD
    subgraph "Natural Language Space: AutoParser Flow"
      A["Input Binary Data"] --> B["Padding Stripping (0xFF * 1024)"]
      B --> C["Header Inspection (First 200 Bytes)"]
      C --> D["Iterate checker.TESTERS Registry"]
      D --> E{"Match Found?"}
      E -- "Yes" --> F["Instantiate Constructor Parser"]
      E -- "No" --> G["Default to Unknown / Raw"]
      F --> H["Process Primary Firmware Object"]
      H --> I["Scan Tail with AutoRawObject & MultiVolumeContainer"]
      I --> J{"Multiple Objects?"}
      J -- "Yes" --> K["Return MultiObject Container"]
      J -- "No" --> L["Return Single Object"]
    end
```
Sources: [uefi_firmware/__init__.py:11-110]()

---

## 2. TypeTester Hierarchy and Registry

File format identification relies on the `TypeTester` base class and its subclasses located in `uefi_firmware/misc/checker.py` [uefi_firmware/misc/checker.py:15-122]().

### Base TypeTester Contract
The base `TypeTester` defines interface defaults for static magic byte checks, size calculations, and dynamic naming derived from class names [uefi_firmware/misc/checker.py:15-31]():
- `match(data)`: Inspects header bytes against `self.static` or executes custom validation routines [uefi_firmware/misc/checker.py:19-22]().
- `size`: Property returning `len(self.static)` [uefi_firmware/misc/checker.py:24-26]().
- `name`: Property converting class names like `UEFIFirmwareVolumeTester` into type identifiers like `UEFIFirmwareVolume` [uefi_firmware/misc/checker.py:28-31]().

### Specialized Testers
Subclasses override `match()` or provide static byte sequences (`static`) for complex structures:
- `UEFIFirmwareVolumeTester`: Instantiates `FirmwareVolume` and evaluates `fv.valid_header` [uefi_firmware/misc/checker.py:33-39]().
- `FlashDescriptorTester`: Instantiates `FlashDescriptor` and evaluates `fd.valid_header` [uefi_firmware/misc/checker.py:41-47]().
- Capsule Testers (`EFICapsuleTester`, `UEFICapsuleTester`, `AptioSignedCapsuleTester`, `AptioUnsignedCapsuleTester`): Match against distinct GUID byte sequences [uefi_firmware/misc/checker.py:49-71]().
- Intel ME and Partition Testers: Evaluate ME manifests and container validity [uefi_firmware/misc/checker.py:73-84]().
- Dell Testers: Check for PFS headers (`PFS.HDR`) and proprietary Dell update binary patterns [uefi_firmware/misc/checker.py:86-108]().

The `TESTERS` registry list defines the evaluation order, placing more specific structures (such as flash descriptors and signed capsules) ahead of generic volume scans [uefi_firmware/misc/checker.py:110-122]().

```mermaid
graph TD
    subgraph "Code Entity Space: TypeTester Hierarchy"
      TT["TypeTester (misc/checker.py)"] --> FV[UEFIFirmwareVolumeTester]
      TT --> FD[FlashDescriptorTester]
      TT --> EC[EFICapsuleTester]
      TT --> UC[UEFICapsuleTester]
      TT --> AS[AptioSignedCapsuleTester]
      TT --> AU[AptioUnsignedCapsuleTester]
      TT --> IM[IntelMETester]
      TT --> DP[DellPFSTester]
      
      FV -->|Calls| FVO["FirmwareVolume(data).valid_header"]
      FD -->|Calls| FDO["FlashDescriptor(data).valid_header"]
      EC -->|Compares| EC_GUID["EFI GUID Bytes"]
      AS -->|Compares| AS_GUID["Aptio Signed GUID Bytes"]
    end
```
Sources: [uefi_firmware/misc/checker.py:15-122]()

---

## 3. MultiObject Container

When a binary blob contains multiple distinct sections, padding blocks, or concatenated volumes, `AutoParser` aggregates them inside a `MultiObject` instance [uefi_firmware/__init__.py:109]().

### Class Implementation and Methods
`MultiObject` inherits from `FirmwareObject` and maintains a list of child objects (`self.objs`) [uefi_firmware/__init__.py:112-114](). 
- `size`: Aggregates the byte size of all constituent objects via `sum([obj.size for obj in self.objs])` [uefi_firmware/__init__.py:116-118]().
- `objects`: Exposes the internal object list [uefi_firmware/__init__.py:120-122]().
- `showinfo()`: Recursively invokes `showinfo` on all child objects with appropriate index formatting [uefi_firmware/__init__.py:124-126]().
- `dump()`: Iterates through child objects to trigger individual file/volume dumping routines [uefi_firmware/__init__.py:147-150]().
- `to_dict()`: Traverses nested objects, filters for `FirmwareVolume` instances, and constructs a hierarchical dictionary representation for JSON serialization [uefi_firmware/__init__.py:128-145]().

Sources: [uefi_firmware/__init__.py:112-151]()

---

# Page: Utilities (utils.py)

# Utilities (utils.py)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [uefi_firmware/utils.py](uefi_firmware/utils.py)

</details>



The `uefi_firmware/utils.py` module provides fundamental helper routines utilized across the entire parsing and extraction pipeline. These utilities handle console coloring, RFC4122 GUID format conversions (binary, string, and integer arrays), binary data hex dumps, safe file path sanitization, traversal protection, firmware volume header (`_FVH`) magic scanning, and hierarchical object flattening.

---

## 1. Console Formatting and Output Helpers

To provide readable, color-coded CLI output, `utils.py` implements wrapper functions that append ANSI escape codes to strings. These settings respect a global `nocolor` switch.

*   `blue(msg)`: Formats strings with cyan/blue console escapes [uefi_firmware/utils.py:9-15]().
*   `red(msg)`: Formats strings with red console escapes [uefi_firmware/utils.py:17-23]().
*   `green(msg)`: Formats strings with green console escapes [uefi_firmware/utils.py:25-31]().
*   `purple(msg)`: Formats strings with purple console escapes [uefi_firmware/utils.py:33-39]().
*   `print_error(msg)`: Directs error messages straight to `sys.stderr` [uefi_firmware/utils.py:41-44]().

Sources: `uefi_firmware/utils.py:7-44`

---

## 2. GUID Conversion Helpers

UEFI specifications rely heavily on 16-byte RFC4122 Globally Unique Identifiers (GUIDs). Depending on the context (raw structures, string representations, or integer arrays used in dictionaries), data flows through specific conversion routines.

```mermaid
graph TD
    BinaryBlob["Binary 16-byte Buffer"] -->|sguid| Str["RFC4122 String GUID"]
    BinaryBlob -->|aguid| IntArr["Integer Array [Data1, Data2, Data3, ...bytes]"]
    Str -->|s2aguid| IntArr
    IntArr -->|a2sguid| Str
```
*Diagram 1: GUID Transformation Pipeline mapping binary blobs, string representations, and integer arrays via `sguid`, `aguid`, `s2aguid`, and `a2sguid`.*

Sources: `uefi_firmware/utils.py:77-110`

Key functions implemented:
*   `sguid(b, big=False)`: Unpacks a 16-byte binary GUID into standard dash-separated string layout (`XXXXXXXX-XXXX-XXXX-XXXX-XXXXXXXXXXXX`). Supports both little-endian (UEFI standard) and big-endian formatting (`big=True`) [uefi_firmware/utils.py:77-84]().
*   `aguid(b, big=False)`: Converts a 16-byte binary GUID into a Python list containing the parsed integer components (`[Data1, Data2, Data3, byte4, byte5, ...]`) [uefi_firmware/utils.py:103-110]().
*   `s2aguid(s)`: Parses an RFC4122 string GUID directly into an integer array by slicing and converting parts [uefi_firmware/utils.py:86-91]().
*   `a2sguid(a)`: Converts an integer array GUID back into its string representation [uefi_firmware/utils.py:93-100]().

Sources: `uefi_firmware/utils.py:77-110`

---

## 3. Binary Inspection and Bitwise Operations

For low-level inspection of firmware components, debugging utilities analyze raw byte sequences and verify bit flags.

*   `ascii_char(c)`: Checks if a character byte is printable (ASCII values 32 through 126); otherwise, it returns a dot (`.`) [uefi_firmware/utils.py:46-53]().
*   `hex_dump(data, size=16)`: Iterates over binary blobs in chunks of `size`, outputting a dual hex-and-ASCII debug representation comparable to traditional hex editors [uefi_firmware/utils.py:55-75]().
*   `bit_set(field, bit)`: Evaluates a bitwise AND operation (`field & bit == bit`) to verify flag bits inside structure bitfields [uefi_firmware/utils.py:112-114]().

Sources: `uefi_firmware/utils.py:46-75`, `uefi_firmware/utils.py:112-114`

---

## 4. Path Sanitization and Data Dumping

When extracting firmware contents to disk, untrusted volume, file, or section names could introduce path traversal vulnerabilities or filesystem errors. `utils.py` provides safeguards to clean components and safely write files.

```mermaid
graph TD
    RawComponent["Raw Path Component (bytes or str)"] -->|utf8_decode_safe| Decoded["Decoded String / Hex Fallback"]
    Decoded -->|safe_path_component| Sanitized["Sanitized String (No /, \, :, nulls, . or ..)"]
    Sanitized -->|safe_path| JoinedPath["os.path.join(parent, component)"]
    JoinedPath -->|dump_data| DiskWrite["Safe Disk I/O (os.makedirs & fh.write)"]
```
*Diagram 2: Data Flow for Path Sanitization and Extraction via `safe_path_component`, `safe_path`, `utf8_decode_safe`, and `dump_data`.*

Sources: `uefi_firmware/utils.py:117-156`, `uefi_firmware/utils.py:195-209`

*   `utf8_decode_safe(byte_array)`: Attempts to decode a byte array into UTF-8. If a `UnicodeDecodeError` is raised, it returns a safe hexadecimal fallback string formatted as `0x[...]` [uefi_firmware/utils.py:195-208]().
*   `safe_path_component(component)`: Strips null bytes (`\x00`), replaces directory separators (`/`, `\`, and `:`) with underscores (`_`), and neutralizes relative path tokens (`.`, `..`) [uefi_firmware/utils.py:117-131]().
*   `safe_path(parent, *components)`: Joins a parent directory with multiple sanitized path components using `os.path.join()` [uefi_firmware/utils.py:134-138]().
*   `dump_data(name, data)`: Ensures parent directories exist using `os.makedirs()`, writes binary payload `data` to disk, and logs the write action [uefi_firmware/utils.py:140-156]().

Sources: `uefi_firmware/utils.py:117-156`, `uefi_firmware/utils.py:195-209`

---

## 5. Firmware Volume Discovery & Object Flattening

To locate firmware volumes inside unparsed binary blobs or simplify nested object trees, specialized search and flattening functions are provided.

*   `search_firmware_volumes(data, byte_align=16, limit=None)`: Scans through a binary blob searching for the Firmware Volume Header magic string `_FVH` (`b'_FVH'`). It checks both direct alignment boundaries and half-block offsets (`byte_align // 2`), returning a list of offsets where volumes potentially begin [uefi_firmware/utils.py:158-171]().
*   `flatten_firmware_objects(base_objects)`: Recursively flattens nested lists of firmware object dictionaries or structures (where parent objects contain child objects under the `"objects"` key) into a single non-nested list [uefi_firmware/utils.py:174-193]().

Sources: `uefi_firmware/utils.py:158-193`

---

# Page: Binary Structure Definitions

# Binary Structure Definitions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [uefi_firmware/structs/__init__.py](uefi_firmware/structs/__init__.py)
- [uefi_firmware/structs/intel_me_structs.py](uefi_firmware/structs/intel_me_structs.py)
- [uefi_firmware/structs/uefi_structs.py](uefi_firmware/structs/uefi_structs.py)

</details>



## Purpose and Scope

The `uefi_firmware/structs` package provides low-level binary layout definitions implemented as Python `ctypes` structures, alongside standard GUID dictionaries and type mapping tables. These layouts enable `uefi-firmware-parser` to interpret fixed-size headers, variable stores, capsule descriptors, and Intel Management Engine (ME) partitions directly from raw binary streams.

---

## UEFI Structures and Lookup Tables (`uefi_structs.py`)

The `uefi_firmware/structs/uefi_structs.py` module defines basic integer types, UEFI GUID dictionaries, file/section type mappings, and binary structures for NVRAM variable stores and firmware volumes.

### Variable Store and NVRAM Structures

Several `ctypes.LittleEndianStructure` subclasses map variable headers and storage blocks:
* `UEFIVariableHeaderType`: Defines standard UEFI variable headers containing `StartId`, `State`, `Attributes`, `NameSize`, `DataSize`, and `VendorGuid` [uefi_firmware/structs/uefi_structs.py:113-122]().
* `NVARVariableHeaderType`: Maps variable headers specific to older or alternative NVRAM layouts with a 4-byte `StartId` (`NVAR`) and `TotalSize` [uefi_firmware/structs/uefi_structs.py:125-131]().
* `EFIVariableStoreType`: Represents the global header for UEFI variable stores, tracking `Signature`, `Size`, `Format`, and `State` [uefi_firmware/structs/uefi_structs.py:134-142]().
* `VSSHeaderType` and `VSSNewHeaderType`: Define Variable Storage Service headers used in AMI Aptio firmware [uefi_firmware/structs/uefi_structs.py:145-167]().
* `TLVHeaderType` and `EVSARecordType`: Tag-length-value and EVSA record structures for parsing proprietary variable lists [uefi_firmware/structs/uefi_structs.py:170-185]().

### Metadata and Type Tables

Firmware type mappings and known GUIDs are exposed as dictionaries:
* `EFI_FILE_TYPES`: Maps hex identifiers (e.g., `0x03` for security core, `0x06` for PEIM, `0x07` for driver) to tuples containing descriptive names, short extensions, and constant symbols [uefi_firmware/structs/uefi_structs.py:51-70]().
* `EFI_SECTION_TYPES`: Maps section type IDs (e.g., `0x01` for Compression, `0x10` for PE32 image, `0x13` for DXE dependency expression) to descriptions, extensions, and code identifiers [uefi_firmware/structs/uefi_structs.py:72-91]().
* `FIRMWARE_VOLUME_GUIDS`, `FIRMWARE_CAPSULE_GUIDS`, and `FIRMWARE_GUIDED_GUIDS`: Contain standard GUID strings for FFS volumes, Aptio signed/unsigned capsules, and LZMA/Tiano compression GUIDs [uefi_firmware/structs/uefi_structs.py:11-45]().

```mermaid
graph TD
    sub "UEFI Structure Mappings"
    A["EFI_FILE_TYPES"] --> B["uefi_firmware/structs/uefi_structs.py:51-70"]
    C["EFI_SECTION_TYPES"] --> D["uefi_firmware/structs/uefi_structs.py:72-91"]
    E["UEFIVariableHeaderType"] --> F["uefi_firmware/structs/uefi_structs.py:113-122"]
    G["NVARVariableHeaderType"] --> H["uefi_firmware/structs/uefi_structs.py:125-131"]
    I["EFIVariableStoreType"] --> J["uefi_firmware/structs/uefi_structs.py:134-142"]
```
Sources: `uefi_firmware/structs/uefi_structs.py:11-194`

---

## Intel ME and Flash Structures (`intel_me_structs.py`)

The `uefi_firmware/structs/intel_me_structs.py` module defines layouts for Intel Management Engine partition headers, manifests, and modules, alongside helper utilities for reading structures from binary streams.

### Helper Functions

* `read_struct(li, struct)`: Reads bytes matching `ctypes.sizeof(s)` from a binary stream `li` and copies them into the target `ctypes` structure instance [uefi_firmware/structs/intel_me_structs.py:19-25]().
* `get_struct(str_, off, struct)`: Extracts a structure from a byte string `str_` at a given byte offset `off` [uefi_firmware/structs/intel_me_structs.py:28-34]().
* `DwordAt(f, off)`: Unpacks a 32-bit little-endian unsigned integer from bytes at offset `off` [uefi_firmware/structs/intel_me_structs.py:37-38]().

### Manifest and Partition Structures

* `MePartitionTable`: Defines the `$FPT` partition table header including entry count, version, type, size, and checksum [uefi_firmware/structs/intel_me_structs.py:158-172]().
* `MeFptEntryType`: Maps individual FPT partition entries storing partition name, owner, offset, size, and flags [uefi_firmware/structs/intel_me_structs.py:175-185]().
* `MeManifestHeaderType`: Parses `$MAN` or `$MN2` firmware manifests containing module counts, version data, RSA public keys, and signatures [uefi_firmware/structs/intel_me_structs.py:131-155]().
* `MeModuleHeader1Type` and `MeModuleHeader2Type`: Map ME module metadata blocks including names, hashes, offsets, sizes, and load base addresses [uefi_firmware/structs/intel_me_structs.py:62-100]().
* `HuffmanLUTHeader`: Defines lookup table headers for compressed firmware sections using Huffman decoding [uefi_firmware/structs/intel_me_structs.py:102-114]().

```mermaid
graph TD
    sub "Intel ME Structure Mappings"
    K["MeModuleHeader1Type"] --> L["uefi_firmware/structs/intel_me_structs.py:62-76"]
    M["MeManifestHeaderType"] --> N["uefi_firmware/structs/intel_me_structs.py:131-155"]
    O["MePartitionTable"] --> P["uefi_firmware/structs/intel_me_structs.py:158-172"]
    Q["read_struct"] --> R["uefi_firmware/structs/intel_me_structs.py:19-25"]
```
Sources: `uefi_firmware/structs/intel_me_structs.py:1-203`

---

# Page: UEFI Firmware Parsing

# UEFI Firmware Parsing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [uefi_firmware/uefi.py](uefi_firmware/uefi.py)

</details>



## Purpose and Scope

This section provides an architectural overview of `uefi_firmware/uefi.py` `[uefi_firmware/uefi.py:1-4]`, the largest core module in `uefi-firmware-parser`. This module defines the primary hierarchy of UEFI firmware abstractions—spanning firmware volumes, file systems, files, sections, NVRAM variable stores, and update capsules. 

For deep technical specifications, implementation details, and edge cases, please refer to the child pages linked in each subsection below.

---

## 3.1. Firmware Volumes and the Firmware File System

UEFI firmware images are structured hierarchically, starting with physical or logical Flash devices that contain one or more Firmware Volumes (FVs). A firmware volume is identified by its `_FVH` signature and parsed via the `FirmwareVolume` class, which processes block maps, volume headers, and volume attributes.

Within each volume, the Firmware File System (FFS) manages individual files (`FirmwareFile`). FFS files contain attributes, states, file types, and size headers. Containers holding multiple volumes are managed via `MultiVolumeContainer`.

```mermaid
graph TD
    A["FirmwareVolume"] -->|processes| B["_FVH Header & Block Maps"]
    A -->|contains| C["FirmwareFileSystem"]
    C -->|extracts| D["FirmwareFile Headers & States"]
    D -->|managed by| E["MultiVolumeContainer"]
```
Sources: `[uefi_firmware/uefi.py:133-169]()`

For detailed technical specifications, see [Firmware Volumes and the Firmware File System](#3.1).

---

## 3.2. Sections, Compression and DEPEX

Individual `FirmwareFile` instances contain one or more sections (`FirmwareFileSystemSection`). Sections encapsulate executable PE32 images, raw data, user interfaces, or specialized payload data. 

The parsing pipeline handles complex encapsulation layers, including:
- **Compressed Sections**: Processed via `decompress()` `[uefi_firmware/uefi.py:111-131]()` using pluggable compression algorithms.
- **GUID-Defined Sections**: Encapsulated data streams defined by custom GUIDs.
- **Dependency Expressions (DEPEX)**: Evaluated using bytecode decoding implemented in `parse_depex()` `[uefi_firmware/uefi.py:19-69]`.

```mermaid
graph TD
    A["FirmwareFile"] -->|contains| B["FirmwareFileSystemSection"]
    B -->|type CompressedSection| C["decompress()"]
    B -->|type GuidDefinedSection| D["GuidDefinedSection"]
    B -->|type DEPEX| E["parse_depex()"]
```
Sources: `[uefi_firmware/uefi.py:19-85]`, `[uefi_firmware/uefi.py:111-131]()`

For detailed technical specifications, see [Sections, Compression and DEPEX](#3.2).

---

## 3.3. Capsules and NVRAM Variable Stores

In addition to boot firmware volumes, `uefi.py` models non-volatile storage and update mechanisms:
- **Capsules**: `FirmwareCapsule` handles signed and unsigned update containers (including standard EFI and Aptio formats).
- **Variable Stores**: `FirmwareVariableStore` `[uefi_firmware/uefi.py:188-196]` and `FirmwareVariable` `[uefi_firmware/uefi.py:198-207]` manage NVRAM variables.
- **NVAR / VSS / EVSA**: Specialized variable formats such as `NVARVariable` `[uefi_firmware/uefi.py:208-228]` parse variable names, GUIDs, and NVRAM data structures.

```mermaid
graph TD
    A["FirmwareCapsule"] -->|contains| B["FirmwareVariableStore"]
    B -->|hosts| C["NVARVariable"]
    B -->|hosts| D["VSS / EVSA Variables"]
```
Sources: `[uefi_firmware/uefi.py:188-228]()`

For detailed technical specifications, see [Capsules and NVRAM Variable Stores](#3.3).

---

## 3.4. Rebuilding and Checksums

To support firmware modification, injection, and generation workflows, core objects implement a `build()` interface. Reconstructing binary structures requires strict adherence to alignment rules, padding calculations, and header integrity checks.

Integrity verification relies on checksum routines implemented in `uefi.py`:
- `calculate_checksum8()` `[uefi_firmware/uefi.py:170-175]`: Computes 8-bit header checksums.
- `calculate_checksum16()` `[uefi_firmware/uefi.py:177-185]`: Computes 16-bit word checksums for FVs and headers.

```mermaid
graph TD
    A["FirmwareObject.build()"] -->|applies| B["calculate_checksum8()"]
    A -->|applies| C["calculate_checksum16()"]
    A -->|enforces| D["Alignment & Padding Rules"]
```
Sources: `[uefi_firmware/uefi.py:170-186]()`

For detailed technical specifications, see [Rebuilding and Checksums](#3.4).

---

# Page: Firmware Volumes and the Firmware File System

# Firmware Volumes and the Firmware File System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [uefi_firmware/structs/uefi_structs.py](uefi_firmware/structs/uefi_structs.py)
- [uefi_firmware/uefi.py](uefi_firmware/uefi.py)

</details>



### Purpose and Scope
This section details the implementation of UEFI Firmware Volumes (FV) and the Firmware File System (FFS) within `uefi-firmware-parser`. It covers how binary firmware images are scanned for volume signatures (`_FVH`), parsed using ctypes structures, structured into file hierarchies (`FirmwareFile`), and managed via multi-volume containers and volume discovery routines.

Sources: `uefi_firmware/uefi.py`, `uefi_firmware/structs/uefi_structs.py`

---

## Firmware Volumes and the `_FVH` Header

UEFI firmware images are structured around Firmware Volumes, which act as containers for FFS files. A firmware volume begins with an optional reset vector and header structure identified by the ASCII signature `_FVH` (`_Firmware Volume Header_`).

In `uefi_firmware/uefi.py`, the `find_volumes()` function scans binary streams for the `_FVH` signature, calculating the correct offset back to the start of the volume header `[uefi_firmware/uefi.py:151-156]()`. Each discovered volume is instantiated as a `FirmwareVolume` object, which validates its header integrity and parses block maps defining the physical layout of the volume blocks `[uefi_firmware/uefi.py:156-165]()`.

The volume header layout is defined by `FirmwareVolumeType` in `uefi_firmware/structs/uefi_structs.py`, capturing fields such as volume GUIDs, total size, block maps, and attributes.

```mermaid
graph TD
    A["Raw Binary Stream"] --> B["find_volumes()"]
    B --> C["Signature Scan: b'_FVH'"]
    C --> D["FirmwareVolume Class"]
    D --> E["FirmwareVolumeType Structure"]
    D --> F["Block Map Parsing"]
    D --> G["FFS File Iteration"]

    classDef default stroke:#000,fill:#fff;
```
*Figure 3.1.1: Firmware volume discovery and parsing flow bridging binary data to `FirmwareVolume` and `FirmwareVolumeType`.*

Sources: `uefi_firmware/uefi.py`, `uefi_firmware/structs/uefi_structs.py`

---

## Firmware File System (`FirmwareFileSystem`) and Files (`FirmwareFile`)

The Firmware File System (FFS) organizes files within a `FirmwareVolume`. Each FFS file is prefixed by an FFS file header containing a file GUID, header checksum, file state, file type, and size.

File types are mapped using `EFI_FILE_TYPES`, identifying payloads such as raw data, freeform files, PEI cores, DXE drivers, applications, SMM modules, padding, and nested firmware volume images `[uefi_firmware/structs/uefi_structs.py:51-70]`.

`FirmwareFileSystem` manages the collection of files extracted from a volume. Individual files are represented by `FirmwareFile` instances, which expose attributes, state flags, and underlying sections for recursive parsing. Filenames embedded within UTF-16LE user interface sections are decoded via `uefi_name()` `[uefi_firmware/uefi.py:87-98]()`.

```mermaid
graph TD
    FV["FirmwareVolume"] --> FFS["FirmwareFileSystem"]
    FFS --> FF["FirmwareFile"]
    FF --> FT["EFI_FILE_TYPES Lookup"]
    FF --> SEC["Sections Extraction"]

    classDef default stroke:#000,fill:#fff;
```
*Figure 3.1.2: Class relationship model from `FirmwareVolume` through `FirmwareFileSystem` to `FirmwareFile` and `EFI_FILE_TYPES`.*

Sources: `uefi_firmware/uefi.py`, `uefi_firmware/structs/uefi_structs.py`

---

## Multi-Volume Containers and Volume Discovery

When firmware images contain concatenated volumes or nested volume structures (such as a volume image file stored inside an FFS file), `uefi-firmware-parser` handles them using volume container abstractions and recursive search functions.

The `find_volumes()` function supports processing nested volumes on the fly, appending `RawObject` nodes for non-volume padding or headers, and yielding valid `FirmwareVolume` instances `[uefi_firmware/uefi.py:151-168]()`. Multi-volume containers aggregate these parsed hierarchies into a unified object tree that can be traversed, queried, or rebuilt.

Sources: `uefi_firmware/uefi.py`

---

## Checksums and Validation

Integrity verification is a critical part of parsing firmware volumes and files. The codebase implements dedicated checksum utility functions to validate header and block integrity:

- `calculate_checksum8(data)`: Computes an 8-bit checksum over header or file structures where the sum of all bytes modulo 256 equals zero `[uefi_firmware/uefi.py:170-175]()`.
- `calculate_checksum16(data)`: Computes a 16-bit word checksum over even-length buffers for volume and file header validation `[uefi_firmware/uefi.py:177-185]()`.

Sources: `uefi_firmware/uefi.py`

---

# Page: Sections, Compression and DEPEX

# Sections, Compression and DEPEX

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [uefi_firmware/structs/uefi_structs.py](uefi_firmware/structs/uefi_structs.py)
- [uefi_firmware/uefi.py](uefi_firmware/uefi.py)

</details>



## Purpose and Scope
This page details the implementation of Firmware File System (FFS) sections within `uefi-firmware-parser`. It covers section type classification (`EFI_SECTION_TYPES`), handling of compressed and GUID-defined container sections (`CompressedSection` and `GuidDefinedSection`), recursive parsing of inner subsections, and the decoding of Dependency Expression (DEPEX) bytecodes via `parse_depex()`.

---

## 3.2.1 Firmware File System Section Types and Classification

Firmware Files (`FirmwareFile`) within a Firmware Volume can contain one or more sections. The parser identifies and classifies these sections using type identifiers defined in `uefi_firmware/structs/uefi_structs.py`. 

The function `_get_section_type()` maps raw numeric section type bytes to descriptive names, file extensions, and format tokens:

```python
def _get_section_type(section_type):
    if section_type in EFI_SECTION_TYPES:
        return EFI_SECTION_TYPES[section_type]
    else:
        return ("unknown", "unknown.bin")
```
*(Cited from [uefi_firmware/uefi.py:80-85]())*

Key section types defined in `EFI_SECTION_TYPES` include:
*   **Compression (`0x01`)**: Encapsulates a compressed data stream requiring decompression before subsection parsing [uefi_firmware/structs/uefi_structs.py:73]().
*   **Guid Defined (`0x02`)**: Encapsulates a payload governed by a specific GUID (such as LZMA or Tiano compression, or custom firmware volumes) [uefi_firmware/structs/uefi_structs.py:74]().
*   **PE32 image (`0x10`) / TE image (`0x12`)**: Executable code sections [uefi_firmware/structs/uefi_structs.py:76-78]().
*   **DXE/PEI/SMM Dependency Expression (`0x13`, `0x1b`, `0x1c`)**: Bytecode evaluating driver load prerequisites [uefi_firmware/structs/uefi_structs.py:79,89-90]().
*   **User Interface Name (`0x15`)**: Contains UTF-16LE encoded descriptive strings for the file [uefi_firmware/structs/uefi_structs.py:82]().

```mermaid
graph TD
    A["FirmwareFile"] --> B["_get_section_type"]
    B --> C["EFI_SECTION_TYPES"]
    C --> D["Compression (0x01)]
    C --> E["Guid Defined (0x02)]
    C --> F["PE32 Image (0x10)]
    C --> G["DXE DEPEX (0x13)]
    C --> H["User Interface Name (0x15)]
```
*Sources: [uefi_firmware/uefi.py:80-85](), [uefi_firmware/structs/uefi_structs.py:72-91]()*

---

## 3.2.2 Compressed and GUID-Defined Sections

When a section is marked as a Compression section (`0x01`) or a Guid Defined section (`0x02`), the parser delegates the stream extraction and payload handling to specialized handlers utilizing the `efi_compressor` extension and known GUID registries.

### Compression Handling
The `decompress()` function iterates through a provided list of compression algorithms, applying them to the compressed byte stream until a valid decompressed buffer is returned:

```python
def decompress(algorithms, compressed_data):
    for i, algorithm in enumerate(algorithms):
        try:
            data = algorithm(compressed_data, len(compressed_data))
            if data:
                return (i, data)
            else:
                raise Exception
        except Exception:
            continue
    return None
```
*(Cited from [uefi_firmware/uefi.py:111-130]())*

### GUID-Defined Sections
Guid-defined sections look up their governing GUIDs in `FIRMWARE_GUIDED_GUIDS` (`uefi_firmware/structs/uefi_structs.py`). Recognized GUIDs dictate how the payload is unpacked:
*   `LZMA_COMPRESSED` (`ee4e5898-3914-4259-9d6e-dc7bd79403cf`) [uefi_firmware/structs/uefi_structs.py:37]()
*   `TIANO_COMPRESSED` (`a31280ad-481e-41b6-95e8-127f4c984779`) [uefi_firmware/structs/uefi_structs.py:39]()
*   `FIRMWARE_VOLUME` (`24400798-3807-4a42-b413-a1ecee205dd8`) [uefi_firmware/structs/uefi_structs.py:40]()
*   `GZIP_COMPRESSED_QC` / `ZLIB_COMPRESSED_AMD` [uefi_firmware/structs/uefi_structs.py:43-44]()

```mermaid
graph TD
    A["GuidDefinedSection"] --> B["FIRMWARE_GUIDED_GUIDS"]
    B --> C["LZMA_COMPRESSED"]
    B --> D["TIANO_COMPRESSED"]
    B --> E["FIRMWARE_VOLUME"]
    C --> F["efi_compressor"]
    D --> F
    E --> G["FirmwareVolume"]
```
*Sources: [uefi_firmware/uefi.py:111-130](), [uefi_firmware/structs/uefi_structs.py:36-45]() *

---

## 3.2.3 Recursive Subsection Processing

Container sections (such as compressed streams, GUID-defined firmware volumes, or nested sections) undergo recursive processing. Once data is decompressed or extracted from a container section, the resulting byte array is recursively passed back through the object creation and parsing pipeline to uncover inner subsections, PE executables, or embedded firmware volumes.

```mermaid
graph TD
    A["SectionParser"] --> B{"Is Container?"}
    B -- Yes --> C["decompress / Guid Extraction"]
    C --> D["Extract Payload Stream"]
    D --> E["Recursive process() / Subsections"]
    B -- No --> F["Store Raw/Parsed Section Object"]
```
*Sources: [uefi_firmware/uefi.py:111-130]()*

---

## 3.2.4 DEPEX Bytecode Decoding (`parse_depex`)

Dependency Expression (DEPEX) sections contain bytecode evaluated by the DXE, PEI, or SMM dispatchers to determine driver initialization order. The `parse_depex()` function decodes these raw byte streams into a list of structured opcode dictionaries:

```python
def parse_depex(input_data):
    depex = []
    offset = 0
    while offset < len(input_data):
        opcode = ord(input_data[offset:offset+1])
        offset = offset + 1
        if opcode == 0x00:
            guid = input_data[offset:offset+16]
            guid_name = get_guid_name(guid)
            offset = offset + 16
            depex.append({
                'op': "BEFORE",
                'name': guid_name,
                'guid': sguid(guid),
            })
        elif opcode == 0x01:
            ...
        elif opcode == 0x03:
            depex.append({ 'op': "AND" })
        ...
```
*(Cited from [uefi_firmware/uefi.py:19-69]())*

### Supported DEPEX Opcodes
| Opcode Byte | Operation | Description |
| :--- | :--- | :--- |
| `0x00` | `BEFORE` | Evaluates true if specified GUID driver is before current |
| `0x01` | `AFTER` | Evaluates true if specified GUID driver is after current |
| `0x02` | `PUSH` | Pushes evaluation result of specified GUID onto stack |
| `0x03` | `AND` | Logical AND operation |
| `0x04` | `OR` | Logical OR operation |
| `0x05` | `NOT` | Logical NOT operation |
| `0x06` | `TRUE` | Pushes constant TRUE |
| `0x07` | `FALSE` | Pushes constant FALSE |
| `0x08` | `END` | Terminates evaluation |
| `0x09` | `SOR` | Start Of Requirement dependency evaluation |

```mermaid
graph TD
    A["parse_depex"] --> B["Byte Stream Input"]
    B --> C{"Opcode Match"}
    C -- "0x00-0x02" --> D["Guid Operation (BEFORE/AFTER/PUSH)"]
    C -- "0x03-0x07" --> E["Boolean Logic (AND/OR/NOT/TRUE/FALSE)"]
    C -- "0x08-0x09" --> F["Flow Control (END/SOR)"]
    D --> G["get_guid_name & sguid Lookup"]
    E --> H["Append Opcode Dict"]
    F --> H
    G --> H
```
*Sources: [uefi_firmware/uefi.py:19-69](), [uefi_firmware/utils.py:1-50]()*

---

# Page: Capsules and NVRAM Variable Stores

# Capsules and NVRAM Variable Stores

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/test_capsule.py](tests/test_capsule.py)
- [uefi_firmware/misc/checker.py](uefi_firmware/misc/checker.py)
- [uefi_firmware/uefi.py](uefi_firmware/uefi.py)

</details>



This page details the implementation of firmware capsules, variable store containers, NVRAM variable parsing (`NVAR`, VSS, EVSA), and the associated test infrastructure within `uefi-firmware-parser`.

---

## 1. Firmware Capsules and Type Detection

Firmware capsules package system firmware updates for UEFI deployment. The codebase supports standard EFI/UEFI capsules as well as vendor-specific Aptio signed and unsigned variants [uefi_firmware/misc/checker.py:49-70](). 

Type checkers inherit from `TypeTester` in `uefi_firmware/misc/checker.py` and register specific GUID byte sequences to identify capsule formats [uefi_firmware/misc/checker.py:15-70](). When a capsule is matched via `AutoParser`, `FirmwareCapsule` instantiates and processes the payload, which often embeds a ROM image or a `MultiVolumeContainer` [tests/test_capsule.py:47-58]().

```mermaid
graph TD
    Data["Binary Data Stream"] --> AutoParser["AutoParser"]
    AutoParser --> Testers["TypeTesters Registry"]
    Testers --> EFICapsule["EFICapsuleTester"]
    Testers --> UEFICapsule["UEFICapsuleTester"]
    Testers --> AptioSigned["AptioSignedCapsuleTester"]
    Testers --> AptioUnsigned["AptioUnsignedCapsuleTester"]
    EFICapsule --> Match["Match Found"]
    UEFICapsule --> Match
    AptioSigned --> Match
    AptioUnsigned --> Match
    Match --> CapsuleClass["FirmwareCapsule"]
    CapsuleClass --> Body["capsule_body / MultiVolumeContainer"]
```
*Figure 1: Capsule Type Detection and Parsing Flow bridging `AutoParser`, `TypeTester` subclasses, and `FirmwareCapsule`.*

Sources: `uefi_firmware/misc/checker.py:15-70()`, `tests/test_capsule.py:47-58()`

---

## 2. NVRAM Variable Stores and Variables

NVRAM variable storage regions store UEFI environment variables. The architecture defines a hierarchical set of base classes in `uefi_firmware/uefi.py` to represent these variable blocks and individual entries [uefi_firmware/uefi.py:188-207]().

- `FirmwareVariableStore`: Inherits from `FirmwareObject` and `StructuredObject`, exposing a list of contained variables via its `.objects` property [uefi_firmware/uefi.py:188-196]().
- `FirmwareVariable`: Represents a single variable entry within a store, exposing subsections [uefi_firmware/uefi.py:198-206]().
- `NVARVariable`: Specialized subclass for AMI `NVAR` variable structures [uefi_firmware/uefi.py:208-214](). It validates the `NVAR` magic header, parses ASCII or UTF-16 variable names via `_get_name`, and extracts associated metadata and GUID attributes [uefi_firmware/uefi.py:208-228]().

```mermaid
graph TD
    Store["FirmwareVariableStore"] --> Var["FirmwareVariable"]
    Var --> NVAR["NVARVariable"]
    NVAR --> Magic["valid_nvar check 'NVAR'"]
    NVAR --> NameParser["_get_name utf-16le/ascii"]
    NVAR --> Subsections["subsections list"]
```
*Figure 2: Variable Store Object Model mapping `FirmwareVariableStore`, `FirmwareVariable`, and `NVARVariable` implementation structures.*

Sources: `uefi_firmware/uefi.py:188-228()`

---

## 3. Checksums and Supplementary Parsing

Data integrity validation and auxiliary format helpers support capsule and variable parsing:

- **Checksums**: `calculate_checksum8` and `calculate_checksum16` compute checksum values for firmware headers and regions using running byte/word subtractions [uefi_firmware/uefi.py:170-186]().
- **Dependency Expressions**: `parse_depex` processes UEFI dependency bytecodes (`BEFORE`, `AFTER`, `PUSH`, `AND`, `OR`, `NOT`, `TRUE`, `FALSE`, `END`, `SOR`) into structured dictionaries containing opcodes, GUIDs, and resolved names [uefi_firmware/uefi.py:19-69]().

Sources: `uefi_firmware/uefi.py:19-69()`, `uefi_firmware/uefi.py:170-186()`

---

## 4. Capsule Regression Tests

Regression testing for capsules is implemented in `tests/test_capsule.py`, ensuring correct parsing, deduplication, and round-trip building [tests/test_capsule.py:45-94]().

- `test_capsule_spans_the_whole_rom_image`: Validates signed and unsigned Aptio capsule parsing into `FirmwareCapsule` objects containing `MultiVolumeContainer` instances [tests/test_capsule.py:47-61]().
- `test_volumes_are_not_listed_twice`: Verifies multi-object container separation when trailing padding follows a capsule [tests/test_capsule.py:62-74]().
- `test_build_returns_the_capsule_bytes`: Ensures round-trip fidelity where `FirmwareCapsule.build()` reconstructs the original binary representation [tests/test_capsule.py:75-81]().
- `test_rom_without_volumes_is_rejected`: Confirms invalid capsule bodies without firmware volumes fail processing cleanly [tests/test_capsule.py:82-86]().

Sources: `tests/test_capsule.py:45-94()`

---

# Page: Rebuilding and Checksums

# Rebuilding and Checksums

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [uefi_firmware/uefi.py](uefi_firmware/uefi.py)

</details>



## Purpose and Scope

The rebuilding and checksum subsystem within `uefi-firmware-parser` handles the inverse of the parsing pipeline: serializing hierarchical firmware object trees back into valid binary representations (`build()`) and computing standard UEFI verification checksums (`calculate_checksum8` and `calculate_checksum16`). This page details the implementation of checksum algorithms, block/file alignment constraints, and the recursive reconstruction flow across firmware volumes, files, and sections.

Sources: `uefi_firmware/uefi.py:1-186`()

---

## Checksum Implementation

UEFI firmware structures rely heavily on checksum validation to ensure header and data integrity. The parser provides two primary checksum utility functions in `uefi_firmware/uefi.py`:

### 8-bit Checksum (`calculate_checksum8`)
The 8-bit checksum algorithm (`calculate_checksum8`) initializes a running sum at `0x100` and subtracts each incoming byte, wrapping modulo `0xFF`. This is commonly used in firmware volume headers (`_FVH`) and specific FFS structures.

```python
def calculate_checksum8(data):
      sum_val = 0x100
      for byte in data:
          sum_val = (sum_val - byte) & 0xFF
      return sum_val
```
*(Cited from `uefi_firmware/uefi.py:170-175`())*

### 16-bit Checksum (`calculate_checksum16`)
The 16-bit checksum algorithm (`calculate_checksum16`) operates on 16-bit little-endian words (`<H`). It requires the buffer length to be even, initializes `sum_val` at `0x10000`, and subtracts each word, wrapping modulo `0xFFFF`.

```python
def calculate_checksum16(data):
      if len(data) % 2 != 0:
          raise ValueError("Buffer length must be even for 16-bit checksum")
      sum_val = 0x10000
      for word, in struct.iter_unpack('<H', data):
          sum_val = (sum_val - word) & 0xFFFF
      return sum_val
```
*(Cited from `uefi_firmware/uefi.py:177-185`())*

Sources: `uefi_firmware/uefi.py:170-185`()

---

## Alignment and Padding Rules

During the reconstruction (`build()`) process, objects must respect specific alignment constraints defined by the UEFI Platform Initialization (PI) specifications:
- **Firmware Files (FFS):** Files must align on 8-byte boundaries within a Firmware Volume (`FirmwareVolume`). Padding files or raw alignment bytes are inserted when necessary to maintain alignment.
- **Firmware Volumes:** Volumes typically align to 4KB or sector boundaries within flash images or container files.
- **Sections:** Sections within Firmware Files adhere to 4-byte or 8-byte alignments depending on their header type (e.g., standard section header vs. extended section header).

Sources: `uefi_firmware/uefi.py:1-186`()

---

## The `build()` Reconstitution Pipeline

The object model relies on a recursive serialization contract where container objects invoke `build()` on their constituent child objects (`FirmwareObject`, `StructuredObject`, `RawObject`). 

### Data Flow for Rebuilding
1. **Container Initialization:** The root container or volume object initiates `build()`.
2. **Child Serialization:** Each child object serializes its internal `ctypes` overlay structures and underlying payload data.
3. **Checksum & Header Update:** Checksums (such as header checksums) are recalculated using `calculate_checksum8` or `calculate_checksum16` and written back into the respective header structures.
4. **Assembly:** Serialized components are concatenated with appropriate padding and alignment bytes.

```mermaid
graph TD
    A["FirmwareVolume.build()"] --> B["CalculateChecksum8"]
    A --> C["FirmwareFile.build()"]
    C --> D["FirmwareFileSystemSection.build()"]
    D --> E["RawObject.build()"]
    
    subgraph "Code Entity Space"
    B
    end
```
*Figure 1: Rebuilding data flow bridging object methods to checksum routines.*

Sources: `uefi_firmware/uefi.py:1-186`()

---

## Architectural Mapping: Natural Language to Code Entities

The following diagram maps the conceptual rebuilding and checksum operations to their exact code symbols within the codebase.

```mermaid
graph LR
    subgraph "Natural Language Space"
    NS1["8-bit Header Checksum"]
    NS2["16-bit Word Checksum"]
    NS3["Volume Reconstruction"]
    NS4["File/Section Serialization"]
    end

    subgraph "Code Entity Space"
    CS1["calculate_checksum8"]
    CS2["calculate_checksum16"]
    CS3["FirmwareVolume"]
    CS4["StructuredObject"]
    end

    NS1 --> CS1
    NS2 --> CS2
    NS3 --> CS3
    NS4 --> CS4
```
*Figure 2: Architectural mapping between conceptual rebuilding tasks and module symbols in `uefi.py` and `base.py`.*

Sources: `uefi_firmware/uefi.py:1-186`()

---

# Page: Vendor and Platform Formats

# Vendor and Platform Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [uefi_firmware/flash.py](uefi_firmware/flash.py)
- [uefi_firmware/me.py](uefi_firmware/me.py)
- [uefi_firmware/pfs.py](uefi_firmware/pfs.py)
- [uefi_firmware/structs/flash_structs.py](uefi_firmware/structs/flash_structs.py)

</details>



The purpose of this section is to provide a high-level overview of non-UEFI-core binary formats supported by `uefi-firmware-parser`. While standard UEFI firmware volumes and file systems constitute the primary target of the framework, modern firmware images often encapsulate these volumes inside vendor-specific container formats, flash layouts, or platform update packages. 

The parser handles these complex layouts by mapping them through specialized submodules before handing extracted regions down to the core UEFI parsing pipeline.

```mermaid
graph TD
title "Vendor and Platform Formats Parsing Architecture"
subgraph "Natural Language"
    A["IntelFlashImage"] --> B["FlashDescriptor"]
    B --> C["BIOSRegion"]
    B --> D["IntelMEPartition"]
end
subgraph "Code Entity Space"
    E["uefi_firmware/flash.py:FlashDescriptor"] --> F["uefi_firmware/flash.py:FlashRegion"]
    F --> G["uefi_firmware/uefi.py:FirmwareVolume"]
    F --> H["uefi_firmware/me.py:MeContainer"]
end
A --> E
C --> G
D --> H
```
Sources: `uefi_firmware/flash.py:89-184`, `uefi_firmware/me.py:52-168`

---

## 4.1 Intel Flash Descriptor and Regions

Intel platform firmware images typically start with a Flash Descriptor that defines the layout of the SPI flash chip, including region boundaries, master access permissions, and component straps. The parser implements this via `FlashDescriptor` in `uefi_firmware/flash.py` [uefi_firmware/flash.py:89-184], which validates the signature `FLASH_HEADER` (`\x5A\xA5\xF0\x0F`) defined in `uefi_firmware/structs/flash_structs.py` [uefi_firmware/structs/flash_structs.py:3-3].

The descriptor parses component maps (`DescriptorMap`), region permissions (`MasterSection`), and offsets (`RegionSection`) to slice out distinct flash regions: BIOS, Management Engine (ME), Gigabit Ethernet (GbE), and Power Down Reset (PDR). Each extracted region is wrapped in a `FlashRegion` object [uefi_firmware/flash.py:33-86] that recursively initiates UEFI volume scanning or ME container parsing depending on the region type.

For details, see [Intel Flash Descriptor and Regions](#4.1).

Sources: `uefi_firmware/flash.py:12-184`, `uefi_firmware/structs/flash_structs.py:1-59`

---

## 4.2 Intel Management Engine (me.py)

The Intel Management Engine (ME) region inside a flash image is structured as a separate modular firmware store containing Firmware Partition Table (FPT) partitions, Huffman- or LZMA-compressed modules, manifests, and variable stores. The codebase handles this through `MeContainer` and related classes defined in `uefi_firmware/me.py` [uefi_firmware/me.py:52-168].

Individual modules are parsed via `MeModule` [uefi_firmware/me.py:82-168], extracting version attributes, flags, power types, and handling optional LZMA decompression via `efi_compressor.LzmaDecompress` [uefi_firmware/me.py:73-77].

For details, see [Intel Management Engine (me.py)](#4.2).

Sources: `uefi_firmware/me.py:1-182`

---

## 4.3 Dell PFS and HDR Updates

Dell firmware update payloads often use the PFS (Platform Firmware Storage) container format or HDR update headers. The file `uefi_firmware/pfs.py` [uefi_firmware/pfs.py:1-200] implements `PFHeader` and `PFRegion` to parse the `$PFH` signature header structure, image tables, and embedded firmware volumes [uefi_firmware/pfs.py:63-140]. Additionally, `PFSPartitionedSection` [uefi_firmware/pfs.py:141-200] handles chunked and partitioned section layouts characteristic of complex Dell system BIOS recovery images.

```mermaid
graph TD
title "Dell PFS and Firmware Package Parsing"
subgraph "Natural Language"
    J["DellPFSUpdateFile"] --> K["PFHeader_PFH"]
    K --> L["PFRegionEntries"]
end
subgraph "Code Entity Space"
    M["uefi_firmware/pfs.py:PFHeader"] --> N["uefi_firmware/pfs.py:PFRegion"]
    N --> O["uefi_firmware/pfs.py:PFSPartitionedSection"]
end
J --> M
L --> N
```
Sources: `uefi_firmware/pfs.py:63-200`

For details, see [Dell PFS and HDR Updates](#4.3).

Sources: `uefi_firmware/pfs.py:1-200`

---

## 4.4 GUID Databases

To provide readable output for vendor-specific protocols, file types, and capsule identifiers, `uefi-firmware-parser` bundles a comprehensive GUID dictionary package under `uefi_firmware/guids`. This module maps raw 16-byte GUID byte sequences to human-readable string names across American Megatrends (AMI), Dell, Lenovo, ASRock, Qualcomm, and generic UEFI specifications.

Functions within this package support reverse lookup operations (e.g., `get_guid_name`), ensuring that `showinfo()` and JSON exports display descriptive identifiers rather than raw hex strings.

For details, see [GUID Databases](#4.4).

Sources: `uefi_firmware/guids/`

---

# Page: Intel Flash Descriptor and Regions

# Intel Flash Descriptor and Regions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [uefi_firmware/flash.py](uefi_firmware/flash.py)
- [uefi_firmware/structs/flash_structs.py](uefi_firmware/structs/flash_structs.py)

</details>



## Purpose and Scope
This page details the implementation of Intel Flash Descriptor (IFD) parsing, region validation, and extraction within `uefi_firmware/flash.py` and `uefi_firmware/structs/flash_structs.py`. The parser handles validation of the flash master signature, decoding of descriptor maps, region sections, and master access control sections, and sub-delegates region contents (such as BIOS firmware volumes and Intel Management Engine containers) for deeper inspection.

---

## Validation and Binary Layout
The Intel Flash Descriptor resides at the very beginning of an Intel SPI flash image (typically offset 0x00000000). A valid flash descriptor is identified by a 4-byte signature located after a 16-byte padding block: `b"\x5A\xA5\xF0\x0F"` (`FLASH_HEADER`) [uefi_firmware/structs/flash_structs.py:3-3].

The `FlashDescriptor` class validates this header before attempting any structure decoding [uefi_firmware/flash.py:89-104]. If the image size is smaller than 20 bytes or the header signature mismatch occurs, `valid_header` is set to `False`.

```mermaid
graph TD
    InputData["Raw Flash Image Data"] --> CheckSize{"Size >= 20?"}
    CheckSize -- "No" --> Invalid["valid_header = False"]
    CheckSize -- "Yes" --> Unpack["Unpack 16s padding + 4s header"]
    Unpack --> CheckHeader{"Header == FLASH_HEADER"}
    CheckHeader -- "No" --> Invalid
    CheckHeader -- "Yes" --> Valid["valid_header = True"]
    Valid --> ParseMaps["Parse DescriptorMap, RegionSection, MasterSection"]

    style InputData fill:none,stroke:#000,stroke-width:1px
    style CheckSize fill:none,stroke:#000,stroke-width:1px
    style Invalid fill:none,stroke:#000,stroke-width:1px
    style Unpack fill:none,stroke:#000,stroke-width:1px
    style CheckHeader fill:none,stroke:#000,stroke-width:1px
    style Valid fill:none,stroke:#000,stroke-width:1px
    style ParseMaps fill:none,stroke:#000,stroke-width:1px
```
*Sources: [uefi_firmware/flash.py:89-104](), [uefi_firmware/structs/flash_structs.py:3-3]()*

---

## Key Classes and Data Structures
The layout relies heavily on `ctypes.LittleEndianStructure` definitions found in `flash_structs.py`, which are wrapped by `StructuredObject` subclasses in `flash.py`.

### Structure Definitions
* **`FlashDescriptorMapType`**: Defines pointers and counts for components, regions, master regions, PCH/processor straps, and ICC tables [uefi_firmware/structs/flash_structs.py:12-29].
* **`FlashMasterSectionType`**: Defines master IDs, read permissions, and write permissions for BIOS, ME, and GbE [uefi_firmware/structs/flash_structs.py:32-43].
* **`FlashRegionSectionType`**: Specifies the base and limit register values for BIOS, ME, GbE, and PDR regions [uefi_firmware/structs/flash_structs.py:46-58].

### Python Object Wrappers
* **`DescriptorMap`**: Wraps `FlashDescriptorMapType` (`size = 16`) [uefi_firmware/flash.py:26-31].
* **`MasterSection`**: Wraps `FlashMasterSectionType` (`size = 12`) [uefi_firmware/flash.py:19-24].
* **`RegionSection`**: Wraps `FlashRegionSectionType` (`size = 20`) [uefi_firmware/flash.py:12-17].
* **`FlashRegion`**: Represents an extracted flash sub-region (BIOS, ME, GbE, PDR) [uefi_firmware/flash.py:33-40].
* **`FlashDescriptor`**: Top-level container coordinating map extraction and region instantiation [uefi_firmware/flash.py:89-104].

```mermaid
graph TD
    BaseObject["BaseObject"] --> StructuredObject["StructuredObject"]
    FirmwareObject["FirmwareObject"] --> FlashDescriptor["FlashDescriptor"]
    FirmwareObject --> FlashRegion["FlashRegion"]
    StructuredObject --> DescriptorMap["DescriptorMap"]
    StructuredObject --> MasterSection["MasterSection"]
    StructuredObject --> RegionSection["RegionSection"]
    FlashDescriptorMapType["FlashDescriptorMapType (ctypes)"] -.-> DescriptorMap
    FlashMasterSectionType["FlashMasterSectionType (ctypes)"] -.-> MasterSection
    FlashRegionSectionType["FlashRegionSectionType (ctypes)"] -.-> RegionSection

    style BaseObject fill:none,stroke:#000,stroke-width:1px
    style StructuredObject fill:none,stroke:#000,stroke-width:1px
    style FirmwareObject fill:none,stroke:#000,stroke-width:1px
    style FlashDescriptor fill:none,stroke:#000,stroke-width:1px
    style FlashRegion fill:none,stroke:#000,stroke-width:1px
    style DescriptorMap fill:none,stroke:#000,stroke-width:1px
    style MasterSection fill:none,stroke:#000,stroke-width:1px
    style RegionSection fill:none,stroke:#000,stroke-width:1px
    style FlashDescriptorMapType fill:none,stroke:#000,stroke-width:1px
    style FlashMasterSectionType fill:none,stroke:#000,stroke-width:1px
    style FlashRegionSectionType fill:none,stroke:#000,stroke-width:1px
```
*Sources: [uefi_firmware/flash.py:6-31](), [uefi_firmware/structs/flash_structs.py:12-58]*

---

## Region Extraction Data Flow
During the `process()` call of `FlashDescriptor`, base and limit registers from `RegionSection` are evaluated to slice the binary blob into specific sub-regions [uefi_firmware/flash.py:109-183].

Region offsets and sizes are calculated using 4KB granularity (`0x1000` multiplier):
* `_region_offset(base) = base * 0x1000` [uefi_firmware/flash.py:115-116]
* `_region_size(base, limit) = (limit + 1 - base) * 0x1000` if limit is set, else `0` [uefi_firmware/flash.py:110-113]

### Region Types and Sub-Processing
1. **BIOS Region (`bios`)**: Sliced from the image and scanned for firmware volumes (`FirmwareVolume`) using `search_firmware_volumes()` [uefi_firmware/flash.py:48-59, 126-140].
2. **Management Engine Region (`me`)**: Sliced and parsed using `MeContainer` [uefi_firmware/flash.py:60-64, 142-155].
3. **Gigabit Ethernet Region (`gbe`)**: Extracted with base, limit, ID, read, and write attributes [uefi_firmware/flash.py:157-170].
4. **Platform Data Region (`pdr`)**: Extracted with base and limit attributes [uefi_firmware/flash.py:172-182].

```mermaid
graph TD
    FlashDescriptorProc["FlashDescriptor.process()"] --> ReadMap["Read DescriptorMap at offset 20"]
    ReadMap --> ReadSec["Read RegionSection & MasterSection"]
    ReadSec --> ExtractBios["Extract BIOS Region Slice"]
    ReadSec --> ExtractMe["Extract ME Region Slice"]
    ReadSec --> ExtractGbe["Extract GbE Region Slice"]
    ReadSec --> ExtractPdr["Extract PDR Region Slice"]

    ExtractBios --> ProcessBios["FlashRegion(bios).process() -> FirmwareVolume search"]
    ExtractMe --> ProcessMe["FlashRegion(me).process() -> MeContainer"]
    ExtractGbe --> ProcessGbe["FlashRegion(gbe).process()"]
    ExtractPdr --> ProcessPdr["FlashRegion(pdr).process()"]

    style FlashDescriptorProc fill:none,stroke:#000,stroke-width:1px
    style ReadMap fill:none,stroke:#000,stroke-width:1px
    style ReadSec fill:none,stroke:#000,stroke-width:1px
    style ExtractBios fill:none,stroke:#000,stroke-width:1px
    style ExtractMe fill:none,stroke:#000,stroke-width:1px
    style ExtractGbe fill:none,stroke:#000,stroke-width:1px
    style ExtractPdr fill:none,stroke:#000,stroke-width:1px
    style ProcessBios fill:none,stroke:#000,stroke-width:1px
    style ProcessMe fill:none,stroke:#000,stroke-width:1px
    style ProcessGbe fill:none,stroke:#000,stroke-width:1px
    style ProcessPdr fill:none,stroke:#000,stroke-width:1px
```
*Sources: [uefi_firmware/flash.py:45-67, 109-183]*

---

# Page: Intel Management Engine (me.py)

# Intel Management Engine (me.py)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [uefi_firmware/me.py](uefi_firmware/me.py)
- [uefi_firmware/structs/intel_me_structs.py](uefi_firmware/structs/intel_me_structs.py)

</details>



## Purpose and Scope

The `uefi_firmware/me.py` module, backed by structure definitions in `uefi_firmware/structs/intel_me_structs.py`, provides complete parsing, container management, and extraction capabilities for Intel Management Engine (ME), Trusted Execution Technology (TXT), and related PCH firmware images. It handles Flash Partition Tables (`$FPT`), manifests (`$MAN` / `$MN2`), compressed/uncompressed code modules (`MeModule`), variable modules (`MeVariableModule`), Huffman lookup tables (`LLUT`), and top-level container orchestration (`MeContainer`).

Sources: `uefi_firmware/me.py:1-182()`, `uefi_firmware/structs/intel_me_structs.py:1-203()`

---

## Core Architecture and Data Flow

Intel ME firmware images are organized around a Flash Partition Table (`$FPT`) marker (`[uefi_firmware/structs/intel_me_structs.py:11]()). The top-level entity `MeContainer` iterates through partition entries (`MeFptEntryType` [uefi_firmware/structs/intel_me_structs.py:175-185]()), parsing individual manifests (`MeManifestHeaderType` [uefi_firmware/structs/intel_me_structs.py:131-155]()) and code/data modules (`MeModule` [uefi_firmware/me.py:82-169]()).

```mermaid
graph TD
    Blob["RawMEFirmwareBlob"] --> Container["MeContainer"]
    Container --> FPT["MePartitionTable ($FPT)"]
    FPT --> Entries["MeFptEntryType"]
    Entries --> Manifest["MeManifestHeaderType ($MAN/$MN2)"]
    Entries --> Module["MeModule ($MME)"]
    Module --> Decompress{"Compression Type"}
    Decompress -->|LZMA| Lzma["efi_compressor.LzmaDecompress"]
    Decompress -->|Huffman| Huffman["LLUT HuffmanLUTHeader"]
    Decompress -->|None| Raw["Raw Data Extraction"]

    classDef default stroke:#000,fill:#fff;
```
*Diagram 1: ME Firmware Parsing Pipeline mapping physical structures to code entities.*

Sources: `uefi_firmware/me.py:82-169()`, `uefi_firmware/structs/intel_me_structs.py:11-12(),131-185()`

---

## Key Classes and Structures

### Base Abstractions
* `MeObject`: Combines `StructuredObject` and `FirmwareObject` contracts, providing shared utilities for compression visualization (`show_compression`) and module dumping (`dump_module`) [uefi_firmware/me.py:52-81]().
* `MeModule`: Represents individual ME firmware modules prefixed with headers such as `$MOD`, `$MME`, supporting version extraction, flag bitmask decoding (power types, compression types, API types), and data slicing [uefi_firmware/me.py:82-169]().
* `MeVariableModule`: Handles variable store records within ME partitions [uefi_firmware/me.py:170-182]().

### Ctypes Binary Definitions
* `MePartitionTable`: Defines the layout of the `$FPT` partition table header (magic `$FPT`, entry count, version, flags) [uefi_firmware/structs/intel_me_structs.py:158-172]().
* `MeFptEntryType`: Describes individual partition entries within the FPT (partition name, owner, offset, size, flags) [uefi_firmware/structs/intel_me_structs.py:175-185]().
* `MeManifestHeaderType`: Maps the module manifest structure including cryptographic keys, version fields, partition name, and `$MAN` or `$MN2` tags [uefi_firmware/structs/intel_me_structs.py:131-155]().
* `MeModuleHeader1Type` & `MeModuleHeader2Type`: Ctypes structures for type-1 and type-2 ME module headers, capturing hashes, sizes, load bases, and flag bitfields [uefi_firmware/structs/intel_me_structs.py:62-100]().

Sources: `uefi_firmware/me.py:52-182()`, `uefi_firmware/structs/intel_me_structs.py:62-185()`

---

## Compression and Extraction Pipeline

ME modules support multiple compression schemes tracked via `MeCompressionTypes` (`COMP_TYPE_NOT_COMPRESSED`, `COMP_TYPE_HUFFMAN`, `COMP_TYPE_LZMA`) [uefi_firmware/me.py:41-45](). 

```mermaid
graph TD
    Start["MeModule.process()"] --> CheckComp{"self.compression"}
    CheckComp -->|COMP_TYPE_HUFFMAN| HuffmanRet["Return True (Chunk Group)"]
    CheckComp -->|COMP_TYPE_LZMA| CheckType1["MeModuleHeader1Type Check"]
    CheckType1 --> FixHeader["Reconstruct LZMA Header with UncompressedSize"]
    FixHeader --> Extract["MeModule.dump_module()"]
    CheckComp -->|COMP_TYPE_NOT_COMPRESSED| Extract

    classDef default stroke:#000,fill:#fff;
```
*Diagram 2: Module processing and decompression workflow.*

During `dump_module`, LZMA-compressed streams are processed through the `efi_compressor` C extension (`efi_compressor.LzmaDecompress`), falling back gracefully if decompression fails [uefi_firmware/me.py:68-80]().

Sources: `uefi_firmware/me.py:41-80(),130-144()`

---

## Huffman Tables and LLUT Extraction

Huffman-compressed partitions utilize the `HuffmanLUTHeader` (`LLUT` tag) structure to define chunk counts, decompression base addresses, and chunk sizes [uefi_firmware/structs/intel_me_structs.py:102-114](). Offset mapping arrays (`HuffmanOffsets` and `HuffmanOffsetBytes`) extract 24-bit offsets and length bytes used to unpack individual stream chunks [uefi_firmware/structs/intel_me_structs.py:117-128]().

Sources: `uefi_firmware/structs/intel_me_structs.py:102-128()`

---

# Page: Dell PFS and HDR Updates

# Dell PFS and HDR Updates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/contrib/dell_extract_hdr.py](scripts/contrib/dell_extract_hdr.py)
- [tests/test_compression.py](tests/test_compression.py)
- [uefi_firmware/compression/EfiCompressor.c](uefi_firmware/compression/EfiCompressor.c)
- [uefi_firmware/pfs.py](uefi_firmware/pfs.py)

</details>



## Purpose and Scope
This page documents the implementation of Dell Platform Firmware Store (PFS) parsing within `uefi_firmware/pfs.py` and the Dell HDR payload extractor script located at `scripts/contrib/dell_extract_hdr.py`. It details the binary structures (`PFHeader`, `PFRegion`, `PFSPartitionedSection`), volume discovery algorithms, and the regular-expression based zlib extraction pipeline used to unpack Dell UEFI BIOS update packages [uefi_firmware/pfs.py:1-430](), [scripts/contrib/dell_extract_hdr.py:1-62]().

---

## 1. Dell PFS Container & Header Structures (`pfs.py`)

Dell PFS files are container packages encapsulating flash regions, firmware volumes, and Intel Management Engine updates. The module defines standard GUID mappings for known component types in `PFS_GUIDS` [uefi_firmware/pfs.py:9-14]():

* `FIRMWARE_VOLUMES`: `7ec6c2b0-3fe3-42a0-a316-22dd0517c1e8` [uefi_firmware/pfs.py:10-10]()
* `INTEL_ME`: `7439ed9e-70d3-4b65-9e33-1963a7ad3c37` [uefi_firmware/pfs.py:11-11]()
* `BIOS_ROMS_1`: `08e56a30-62ed-41c6-9240-b7455ee653d7` [uefi_firmware/pfs.py:12-12]()
* `BIOS_ROMS_2`: `492261e4-0659-424c-82b6-73274389e7a7` [uefi_firmware/pfs.py:13-13]()

### `PFHeader` and `PFRegion` Classes

The container header begins with the `$PFH` magic signature [uefi_firmware/pfs.py:77-77](). The `PFHeader` class validates this signature and unpacks header fields such as version, header size, checksums, image size, and image count [uefi_firmware/pfs.py:90-104](). Starting at offset `0xDC`, it parses an array of `PFRegionEntry` structures (`PFRegion`) [uefi_firmware/pfs.py:86-86](), [uefi_firmware/pfs.py:115-121]().

Each `PFRegion` unpacks a 20-byte descriptor containing file offset, size, flash address, and name offset via little-endian format `<IIQI` [uefi_firmware/pfs.py:32-35](). The region payload is processed using `AutoRawObject` or falls back to `RawObject` [uefi_firmware/pfs.py:43-49]().

```mermaid
graph TD
  A["PFHeader.__init__"] --> B{"Data[:4] == b'$PFH'?"}
  B -->|Yes| C["Unpack Header fields <IIHIHII"]
  B -->|No| D["Invalid Header"]
  C --> E["PFHeader.process"]
  E --> F["Iterate image_count at 0xDC + i * 20"]
  F --> G["Instantiate PFRegion"]
  G --> H["PFRegion.process -> AutoRawObject"]
  H --> I{"Valid AutoRawObject?"}
  I -->|Yes| J["Assign obj = AutoRawObject.object"]
  I -->|No| K["Assign obj = RawObject"]
```
*Sources: [uefi_firmware/pfs.py:32-140]()*

Sources: [uefi_firmware/pfs.py:1-140]()

---

## 2. Partitioned Sections and Volume Discovery

When firmware data is split across multiple chunks, `PFSPartitionedSection` processes the embedded sections [uefi_firmware/pfs.py:141-150](). It steps through chunks of size defined by header offsets, extracts section bodies, strips PFS trailers, and reconstructs the data buffer [uefi_firmware/pfs.py:155-186]().

The utility function `_discover_volumes` iterates through the reconstructed binary stream to locate valid firmware volumes (`FirmwareVolume`) [uefi_firmware/pfs.py:17-29](), [uefi_firmware/pfs.py:187-192]().

```mermaid
graph TD
  A["PFSPartitionedSection.process"] --> B["Extract UUID and body_end"]
  B --> C["Loop body_step < body_end"]
  C --> D["Unpack header size at 0x28"]
  D --> E["Extract chunk data past DATA_OFFSET 0x248"]
  E --> F["Accumulate into section_data"]
  F --> G["_discover_volumes(section_data)"]
  G --> H["Parse FirmwareVolume headers"]
  H --> I["Append to section_objects"]
```
*Sources: [uefi_firmware/pfs.py:17-29](), [uefi_firmware/pfs.py:141-193]()*

Sources: [uefi_firmware/pfs.py:17-29](), [uefi_firmware/pfs.py:141-200]()

---

## 3. Dell HDR Payload Extraction (`dell_extract_hdr.py`)

The contrib utility `scripts/contrib/dell_extract_hdr.py` extracts compressed Dell BIOS update payloads embedded within PE executables [scripts/contrib/dell_extract_hdr.py:4-8](). 

### Extraction Pipeline

1. **Pattern Matching**: Searches the binary file using a compiled regular expression `HDR_PATTERN` looking for a specific magic byte sequence ending with the zlib header `\x78\x9C` [scripts/contrib/dell_extract_hdr.py:21-22](), [scripts/contrib/dell_extract_hdr.py:43-43]().
2. **Size Unpacking**: Reads the 4 bytes immediately preceding the match pattern, interprets them as a little-endian integer representing the compressed data length [scripts/contrib/dell_extract_hdr.py:40-54]().
3. **Decompression**: Slices the compressed block starting 16 bytes after the match start up to the calculated length, then passes the buffer to `zlib.decompress()` [scripts/contrib/dell_extract_hdr.py:56-57]().
4. **Output**: Writes the resulting `.hdr` firmware image to disk [scripts/contrib/dell_extract_hdr.py:59-62]().

```mermaid
graph TD
  A["Read input file bytes"] --> B["HDR_PATTERN.search(data)"]
  B --> C{"Match found?"}
  C -->|No| D["Exit: No Zlib header/footer found"]
  C -->|Yes| E["Extract 4 bytes before match"]
  E --> F["Convert to little-endian integer length"]
  F --> G["Slice hdr_data from match offset"]
  G --> H["zlib.decompress(hdr_data)"]
  H --> I["Write output .hdr file"]
```
*Sources: [scripts/contrib/dell_extract_hdr.py:21-62]()*

Sources: [scripts/contrib/dell_extract_hdr.py:1-62]()

---

# Page: GUID Databases

# GUID Databases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [uefi_firmware/generator/uefi.py](uefi_firmware/generator/uefi.py)
- [uefi_firmware/guids/__init__.py](uefi_firmware/guids/__init__.py)
- [uefi_firmware/guids/efiguids.py](uefi_firmware/guids/efiguids.py)
- [uefi_firmware/guids/efiguids_ami.py](uefi_firmware/guids/efiguids_ami.py)
- [uefi_firmware/guids/efiguids_asrock.py](uefi_firmware/guids/efiguids_asrock.py)
- [uefi_firmware/guids/efiguids_dell.py](uefi_firmware/guids/efiguids_dell.py)
- [uefi_firmware/guids/efiguids_lenovo.py](uefi_firmware/guids/efiguids_lenovo.py)

</details>



## Purpose and Scope
The `uefi_firmware/guids` package supplies a centralized registry of UEFI Globally Unique Identifiers (GUIDs) mapped to human-readable names and protocol descriptions. This database enables firmware parsers to resolve ambiguous binary GUIDs found in Firmware File System (FFS) headers, guided sections, and vendor-specific storage regions into meaningful component names.

Sources: [uefi_firmware/guids/__init__.py:1-36]()

---

## Package Structure and Vendor Tables

The package aggregates a generic TianoCore base set along with vendor-specific dictionaries. All tables are consolidated into a single iterable list, `GUID_TABLES`, inside the package initialization module [uefi_firmware/guids/__init__.py:10-17]().

```mermaid
graph TD
  Init["uefi_firmware/guids/__init__.py"] --> GT["GUID_TABLES"]
  GT --> Gen["efiguids.GUIDs"]
  GT --> Ami["efiguids_ami.GUIDs"]
  GT --> Dell["efiguids_dell.GUIDs"]
  GT --> Lenovo["efiguids_lenovo.GUIDs"]
  GT --> Asrock["efiguids_asrock.GUIDs"]
  GT --> Qualcomm["efiguids_qualcomm.GUIDS"]
```
Sources: [uefi_firmware/guids/__init__.py:1-17]()

Each module exposes a dictionary where keys are string identifiers (e.g., protocol, PPI, or file GUID names) and values are list-based representations of the raw GUID byte structure:
* `efiguids.py`: Contains standard core UEFI, PI, and TianoCore protocol GUIDs derived from public headers [uefi_firmware/guids/efiguids.py:1-12]().
* `efiguids_ami.py`: Contains American Megatrends Inc. (AMI) Aptio-specific GUIDs [uefi_firmware/guids/efiguids_ami.py:1-11]().
* `efiguids_dell.py`: Contains Dell proprietary BIOS and SMM driver GUIDs [uefi_firmware/guids/efiguids_dell.py:1-3]().
* `efiguids_lenovo.py`: Contains Lenovo system and SMM service GUIDs [uefi_firmware/guids/efiguids_lenovo.py:1-3]().
* `efiguids_asrock.py`: Contains ASRock motherboard and ACPI/SMI GUIDs [uefi_firmware/guids/efiguids_asrock.py:1-3]().
* `efiguids_qualcomm.py`: Contains Qualcomm platform-specific UEFI GUIDs [uefi_firmware/guids/__init__.py:6]().

Sources: [uefi_firmware/guids/__init__.py:1-17](), [uefi_firmware/guids/efiguids.py:1-12](), [uefi_firmware/guids/efiguids_ami.py:1-11](), [uefi_firmware/guids/efiguids_dell.py:1-3](), [uefi_firmware/guids/efiguids_lenovo.py:1-3](), [uefi_firmware/guids/efiguids_asrock.py:1-3]()

---

## Lookup Mechanism and Resolution Flow

The core lookup entry point is `get_guid_name(guid)`, which accepts a raw or string-formatted GUID, normalizes it via `aguid(guid)`, and searches through each registered dictionary in `GUID_TABLES`.

```mermaid
sequenceDiagram
  participant Caller as "Caller"
  participant Lookup as "get_guid_name"
  participant Util as "aguid"
  participant Tables as "GUID_TABLES"
  
  Caller->>Lookup: "get_guid_name(guid)"
  Lookup->>Util: "aguid(guid)"
  Util-->>Lookup: "raw_guid"
  loop "For each guid_table in GUID_TABLES"
    Lookup->>Tables: "Iterate items()"
    alt Match Found
      Tables-->>Lookup: "Return name"
    end
  end
  Lookup-->>Caller: "String Name or None"
```
Sources: [uefi_firmware/guids/__init__.py:20-32](), [uefi_firmware/guids/__init__.py:8]()

### Key Functions
* `get_guid_name(guid)`: Normalizes the input using `aguid`, checks every entry across all tables in `GUID_TABLES`, and returns the matching string name or `None` if unrecognized [uefi_firmware/guids/__init__.py:20-32]().
* `get_tables()`: Returns the list reference containing all loaded `GUID_TABLES` dictionaries [uefi_firmware/guids/__init__.py:35-36]().

Sources: [uefi_firmware/guids/__init__.py:20-36]()

---

# Page: Compression Subsystem

# Compression Subsystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/contrib/dell_extract_hdr.py](scripts/contrib/dell_extract_hdr.py)
- [tests/test_compression.py](tests/test_compression.py)
- [uefi_firmware/compression/EfiCompressor.c](uefi_firmware/compression/EfiCompressor.c)
- [uefi_firmware/compression/Include/CompressionTypes.h](uefi_firmware/compression/Include/CompressionTypes.h)

</details>



## Purpose and Scope

The compression subsystem provides high-performance C implementations and Python C-extension bindings for the compression and decompression algorithms mandated by UEFI firmware standards. Firmware volumes frequently contain compressed sections (using UEFI/Tiano Tiano-compressed formats or LZMA) to optimize flash storage utilization. 

This parent page introduces the architecture of the `efi_compressor` extension, the underlying EDKII Tiano/EFI compression sources, and the vendored 7-Zip LZMA SDK wrappers. For detailed implementation mechanics, refer to the child pages:
- [efi_compressor Python Bindings](#5.1)
- [Tiano/EFI Compression Sources](#5.2)
- [LZMA Wrapper and 7-Zip SDK](#5.3)

---

## Subsystem Architecture Overview

The subsystem centers around the C extension module defined in `uefi_firmware/compression/EfiCompressor.c` [uefi_firmware/compression/EfiCompressor.c:1-337](). It exposes Python functions (`UefiCompress`, `UefiDecompress`, `EfiCompress`, `EfiDecompress`, `TianoCompress`, `TianoDecompress`, `LzmaCompress`, `LzmaDecompress`) that wrap low-level EDKII and LZMA routines defined via standard function typedefs in `CompressionTypes.h` [uefi_firmware/compression/Include/CompressionTypes.h:30-58]().

```mermaid
graph TD
    PyCaller["Python Caller (uefi.py)"] --> Ext["efi_compressor C Extension"]
    Ext --> Extract["Extract() (EfiCompressor.c:35)"]
    Extract --> AlgoSwitch{Algorithm Selection}
    AlgoSwitch -->|"Algorithm == 1"| EfiAlgo["EfiGetInfo / EfiDecompress"]
    AlgoSwitch -->|"Algorithm == 2"| TianoAlgo["TianoGetInfo / TianoDecompress"]
    AlgoSwitch -->|"Algorithm == 3"| LzmaAlgo["LzmaGetInfo / LzmaDecompress"]
    EfiAlgo --> TianoDir["Tiano/ Directory C Sources"]
    TianoAlgo --> TianoDir
    LzmaAlgo --> LzmaDir["LZMA/ Directory 7-Zip SDK"]

    subgraph Sources
        TianoDir
        LzmaDir
    end

    classDef default stroke:#000,fill:#fff;
```

**Sources:** `uefi_firmware/compression/EfiCompressor.c:35-100`, `uefi_firmware/compression/Include/CompressionTypes.h:30-58`

---

## 5.1 efi_compressor Python Bindings

The Python bindings expose core decompression and compression routines through `EfiCompressor.c` [uefi_firmware/compression/EfiCompressor.c:1-337](). It implements the central dispatcher function `Extract()` [uefi_firmware/compression/EfiCompressor.c:35-100]() which inspects the `Algorithm` parameter, queries required scratch sizes using `GETINFO_FUNCTION` pointers, allocates memory safely subject to a `MAX_DSTSZ` limit (100MB) [uefi_firmware/compression/EfiCompressor.c:32](), and executes the decompression routine.

The module is built with stable ABI support (`Py_LIMITED_API`/`abi3`) to simplify cross-platform wheel distribution and testing, as validated in `tests/test_compression.py` [tests/test_compression.py:12-28]().

For detailed function signatures, argument parsing rules (`PyArg_ParseTuple`), error handling (`errorHandling`), and ABI configuration, see [efi_compressor Python Bindings](#5.1).

```mermaid
graph TD
    PythonArgs["PyObject *Args"] --> Parse["PyArg_ParseTuple (EfiCompressor.c:132)"]
    Parse --> ExtractCall["Extract(SrcBuf, SrcDataSize, DstBuf, DstDataSize, type)"]
    ExtractCall --> MemCheck{DstSize <= MAX_DSTSZ}
    MemCheck -->|Yes| AllocDst["malloc(*DstSize)"]
    MemCheck -->|No| ErrOut["EFI_OUT_OF_RESOURCES"]
    AllocDst --> Decomp["DecompressFunction(...)"]
    Decomp --> ReturnBytes["PyBytes_FromStringAndSize(...)"]

    classDef default stroke:#000,fill:#fff;
```

**Sources:** `uefi_firmware/compression/EfiCompressor.c:35-150`, `tests/test_compression.py:10-86`

---

## 5.2 Tiano/EFI Compression Sources

The `Tiano/` directory houses the EDKII reference implementation for UEFI and Tiano compression formats. These algorithms rely on custom sliding window LZ77 compression coupled with adaptive Huffman coding. 

Key architectural differences between UEFI and Tiano implementations reside in their symbol table bit-widths (e.g., 4-bit versus 5-bit symbol tables) and header structures. 

For complete documentation on `Decompress.c`, `TianoCompress.c`, `EfiCompress.c`, and bit-stream parsing details, see [Tiano/EFI Compression Sources](#5.2).

**Sources:** `uefi_firmware/compression/Tiano/Decompress.h`

---

## 5.3 LZMA Wrapper and 7-Zip SDK

Modern UEFI firmware images frequently utilize LZMA compression for larger DXE drivers and application sections to achieve higher compression ratios. The subsystem bundles the 7-Zip SDK C sources under the `LZMA/` directory, wrapped via `LzmaCompress` and `LzmaDecompress` entry points (`UefiLzma.h`).

The wrapper handles dictionary size negotiation (`DEFAULT_LZMA_DICTIONARY_SIZE`), stream property encoding/decoding, and buffer reallocation when `EFI_BUFFER_TOO_SMALL` is returned [uefi_firmware/compression/EfiCompressor.c:187-200]().

For specifics regarding `LzmaDec.c`, `LzmaEnc.c`, `LzFind.c`, and buffer management wrappers, see [LZMA Wrapper and 7-Zip SDK](#5.3).

**Sources:** `uefi_firmware/compression/EfiCompressor.c:187-214`

---

# Page: efi_compressor Python Bindings

# efi_compressor Python Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/contrib/dell_extract_hdr.py](scripts/contrib/dell_extract_hdr.py)
- [tests/test_compression.py](tests/test_compression.py)
- [uefi_firmware/compression/EfiCompressor.c](uefi_firmware/compression/EfiCompressor.c)
- [uefi_firmware/compression/Include/CompressionTypes.h](uefi_firmware/compression/Include/CompressionTypes.h)
- [uefi_firmware/compression/Include/EfiFile.h](uefi_firmware/compression/Include/EfiFile.h)

</details>



The purpose of this page is to document the `efi_compressor` C extension (`uefi_firmware/compression/EfiCompressor.c`), which exposes UEFI compression and decompression algorithms (`Efi`, `Tiano`, and `LZMA`) to the `uefi_firmware` Python package. This includes the implementation of the `Extract` dispatcher, scratch buffer management, size limits (`MAX_DSTSZ`), and Python-C API details like `Py_LIMITED_API/abi3`.

---

## 1. Overview and Architecture

The `efi_compressor` extension bridges high-performance C implementations of UEFI compression routines with Python. It allows the firmware parser to transparently handle compressed sections (such as `CompressedSection` and `GuidDefinedSection` payloads) without relying on pure Python decompression loops.

The core dispatcher (`Extract`) coordinates between different compression types based on a numeric algorithm identifier.

```mermaid
graph TD
    A["Python Caller (efi_compressor)"] -->| "UefiDecompress / UefiCompress" | B["Extract() (EfiCompressor.c)"]
    B -->|"Algorithm == 0 (Raw)"| C["memcpy()"]
    B -->|"Algorithm == 1 (EFI_COMPRESSION)"| D["EfiGetInfo / EfiDecompress"]
    B -->|"Algorithm == 2 (TIANO_COMPRESSION)"| E["TianoGetInfo / TianoDecompress"]
    B -->|"Algorithm == 3 (LZMA_COMPRESSION)"| F["LzmaGetInfo / LzmaDecompress"]
    
    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
```
*Sources: [uefi_firmware/compression/EfiCompressor.c:35-100](), [tests/test_compression.py:53-86]()*

---

## 2. The `Extract` Dispatcher and Algorithm Constants

Defined in `uefi_firmware/compression/EfiCompressor.c`, the `Extract` function manages memory allocation, scratch buffer provisioning, and function pointer dispatching [uefi_firmware/compression/EfiCompressor.c:35-100]().

### Compression Algorithm Constants
- `0`: Raw copy (no compression) [uefi_firmware/compression/EfiCompressor.c:58-65]
- `EFI_COMPRESSION` (`1`): PI Standard (Section type `0x01`, uses `EfiGetInfo` and `EfiDecompress`) [uefi_firmware/compression/EfiCompressor.c:28-66]
- `TIANO_COMPRESSION` (`2`): Tiano custom format (Section type `0x01`, uses `TianoGetInfo` and `TianoDecompress`) [uefi_firmware/compression/EfiCompressor.c:29-70]
- `LZMA_COMPRESSION` (`3`): LZMA compression (Section type `0x02`, uses `LzmaGetInfo` and `LzmaDecompress`) [uefi_firmware/compression/EfiCompressor.c:30-74]

---

## 3. Buffer Management and `MAX_DSTSZ`

To prevent memory exhaustion attacks or invalid allocations from malformed firmware headers, the extension enforces a maximum destination buffer size limit:

```c
#define MAX_DSTSZ 100000000 // 100MB -- Max destination buffer size allowed.
```
*Sources: [uefi_firmware/compression/EfiCompressor.c:32-34]()*

### Execution Flow for Decompression (`UefiDecompress`)
1. **Argument Parsing**: Extracts the source `PyBytes` object and size using `PyArg_ParseTuple` with format `"OK"` [uefi_firmware/compression/EfiCompressor.c:132]().
2. **GetInfo Phase**: Calls the algorithm-specific `GetInfoFunction` to determine required uncompressed size (`*DstSize`) and `ScratchSize` [uefi_firmware/compression/EfiCompressor.c:82]().
3. **Validation**: Asserts that `*DstSize <= MAX_DSTSZ` [uefi_firmware/compression/EfiCompressor.c:87]().
4. **Allocation**: Allocates memory for `Scratch` (if `ScratchSize > 0`) and `Destination` [uefi_firmware/compression/EfiCompressor.c:85-88]().
5. **Decompression**: Invokes `DecompressFunction` [uefi_firmware/compression/EfiCompressor.c:91]().
6. **Cleanup**: On failure, releases allocated buffers via `errorHandling` and sets a Python exception [uefi_firmware/compression/EfiCompressor.c:143-146]().

```mermaid
sequenceDiagram
    participant Py as Python Runtime
    participant C as UefiDecompress (EfiCompressor.c)
    participant Ext as Extract()
    participant Alg as DecompressFunction

    Py->>C: UefiDecompress(data_buffer, size, type)
    C->>Ext: Extract(SrcBuf, SrcDataSize, &DstBuf, &DstDataSize, type)
    Ext->>Alg: GetInfoFunction(Source, SrcSize, &DstSize, &ScratchSize)
    Alg-->>Ext: Returns ScratchSize & DstSize
    Note over Ext: Validate DstSize <= MAX_DSTSZ (100MB)
    Ext->>Ext: malloc(ScratchSize) & malloc(DstSize)
    Ext->>Alg: DecompressFunction(Source, SrcSize, Destination, DstSize, Scratch, ScratchSize)
    Alg-->>Ext: EFI_SUCCESS
    Ext-->>C: Returns DstBuf
    C-->>Py: PyBytes_FromStringAndSize(DstBuf, DstDataSize)
```
*Sources: [uefi_firmware/compression/EfiCompressor.c:81-150]()*

---

## 4. Exported Python Functions

The extension exposes the following callable entry points to Python:
- `EfiCompress(data, size)` [uefi_firmware/compression/EfiCompressor.c:157]
- `EfiDecompress(data, size)` [uefi_firmware/compression/EfiCompressor.c:116]
- `TianoCompress(data, size)` [uefi_firmware/compression/EfiCompressor.c:157]
- `TianoDecompress(data, size)` [uefi_firmware/compression/EfiCompressor.c:116]
- `LzmaCompress(data, size)` [uefi_firmware/compression/EfiCompressor.c:157]
- `LzmaDecompress(data, size)` [uefi_firmware/compression/EfiCompressor.c:116]

LZMA compression handles custom dictionary sizing via `DEFAULT_LZMA_DICTIONARY_SIZE` and handles `EFI_BUFFER_TOO_SMALL` return codes by dynamically resizing destination buffers [uefi_firmware/compression/EfiCompressor.c:187-200]().

---

## 5. `Py_LIMITED_API` and Stable ABI (`abi3`)

The extension is compiled to support Python's Limited API (`abi3`), enabling a single binary wheel to run across multiple minor versions of CPython without recompilation. 

Test coverage in `tests/test_compression.py` validates that the built extension filename incorporates the correct `.abi3` (or `.pyd` on Windows) suffix on supported interpreters [tests/test_compression.py:12-28]().

```mermaid
graph LR
    A["test_extension_uses_abi3_suffix()"] --> B["importlib.machinery.EXTENSION_SUFFIXES"]
    B --> C{"Contains .abi3 or .pyd?"}
    C -->|Yes| D["Validate efi_compressor filename suffix"]
    C -->|No / Free-threaded| E["Skip or Assert Standard ABI"]

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
```
*Sources: [tests/test_compression.py:10-28]()*

---

Sources:
- [uefi_firmware/compression/EfiCompressor.c:1-234]()
- [tests/test_compression.py:1-88]()
- [uefi_firmware/compression/Include/CompressionTypes.h:1-59]()

---

# Page: Tiano/EFI Compression Sources

# Tiano/EFI Compression Sources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [uefi_firmware/compression/Include/BaseTypes.h](uefi_firmware/compression/Include/BaseTypes.h)
- [uefi_firmware/compression/Include/ProcessorBind.h](uefi_firmware/compression/Include/ProcessorBind.h)
- [uefi_firmware/compression/Tiano/Compress.h](uefi_firmware/compression/Tiano/Compress.h)
- [uefi_firmware/compression/Tiano/Decompress.c](uefi_firmware/compression/Tiano/Decompress.c)
- [uefi_firmware/compression/Tiano/Decompress.h](uefi_firmware/compression/Tiano/Decompress.h)
- [uefi_firmware/compression/Tiano/EfiCompress.c](uefi_firmware/compression/Tiano/EfiCompress.c)
- [uefi_firmware/compression/Tiano/TianoCompress.c](uefi_firmware/compression/Tiano/TianoCompress.c)

</details>



## Purpose and Scope

This page documents the C source implementation of the UEFI/Tiano compression and decompression algorithms located in the `uefi_firmware/compression/Tiano/` directory. These sources are ported directly from the upstream EDKII (`BaseTools/Source/C/Common/Decompress.c` and associated compression utilities) with security hardening patches for CVE-2017-5731 through CVE-2017-5735 applied. 

Sources: `uefi_firmware/compression/Tiano/Decompress.c:1-18`, `uefi_firmware/compression/Tiano/Decompress.h:1-20`

---

## 1. Source Files and Component Layout

The compression subsystem divides logic into core header definitions, decompression routines, and compression routines for both the EFI and Tiano specifications:
- `Decompress.c`: Implements memory-safe decompression and info-retrieval functions for both EFI and Tiano formats.
- `TianoCompress.c`: Implements the high-capacity Tiano compression algorithm (LZ77 combined with Huffman coding).
- `EfiCompress.c`: Implements the legacy EFI compression algorithm with a smaller sliding window.
- `Decompress.h` & `Compress.h`: Public C interfaces defining function signatures such as `EfiDecompress`, `TianoDecompress`, `EfiCompress`, and `TianoCompress`.

```mermaid
graph TD
    subgraph "Code Entity Space"
        DecompH["Decompress.h"] --> EfiGetInfo["EfiGetInfo"]
        DecompH --> EfiDecompress["EfiDecompress"]
        DecompH --> TianoGetInfo["TianoGetInfo"]
        DecompH --> TianoDecompress["TianoDecompress"]
        
        CompH["Compress.h"] --> TianoComp["TianoCompress"]
        CompH --> EfiComp["EfiCompress"]
        
        DecompC["Decompress.c"] --> EfiDecompress
        DecompC --> TianoDecompress
        TianoCompC["TianoCompress.c"] --> TianoComp
        EfiCompC["EfiCompress.c"] --> EfiComp
    end
```
*Diagram 1: Compression Subsystem Public APIs and Source Modules.*

Sources: `uefi_firmware/compression/Tiano/Decompress.h:27-143`, `uefi_firmware/compression/Tiano/Compress.h:39-62`

---

## 2. Internal Decompression State (`SCRATCH_DATA`)

Decompression operations rely on an internal memory structure called `SCRATCH_DATA` defined in `Decompress.c`. To ensure deterministic bit-buffer arithmetic and platform independence across 32-bit and 64-bit systems, all fields use explicit fixed-width types (`UINT32`, `UINT16`, `UINT8`).

```c
typedef struct {
  UINT8   *mSrcBase;  // Starting address of compressed data
  UINT8   *mDstBase;  // Starting address of decompressed data
  UINT32  mOutBuf;
  UINT32  mInBuf;

  UINT16  mBitCount;
  UINT32  mBitBuf;
  UINT32  mSubBitBuf;
  UINT16  mBlockSize;
  UINT32  mCompSize;
  UINT32  mOrigSize;

  UINT16  mBadTableFlag;

  UINT16  mLeft[2 * NC - 1];
  UINT16  mRight[2 * NC - 1];
  UINT8   mCLen[NC];
  UINT8   mPTLen[NPT];
  UINT16  mCTable[4096];
  UINT16  mPTTable[256];
} SCRATCH_DATA;
```

Sources: `uefi_firmware/compression/Tiano/Decompress.c:59-81`

---

## 3. 4-bit vs 5-bit Symbol Tables (EFI vs Tiano)

The primary difference between the legacy EFI compression format and the Tiano compression format lies in the size of the sliding window (`WNDBIT`) and the width of the position symbol table (`PBIT` / `MAXPBIT` / `EFIPBIT`).

| Parameter | EFI Compression (`EfiCompress.c`) | Tiano Compression (`TianoCompress.c`) |
| :--- | :--- | :--- |
| **Sliding Window Bits (`WNDBIT`)** | 13 ($2^{13} = 8\text{ KB}$) | 19 ($2^{19} = 512\text{ KB}$) |
| **Position Bits (`PBIT`)** | 4 (`EFIPBIT`) | 5 (`MAXPBIT`) |
| **Node Type** | `INT16` | `ptrdiff_t` (`NODE`) |
| **Max Hash Value** | Smaller hash range | `3 * WNDSIZ + ...` |

```mermaid
graph TD
    subgraph "Algorithm Configuration"
        EfiSrc["EfiCompress.c"] --> EfiWindow["WNDBIT = 13 (8KBWindow)"]
        EfiSrc --> EfiPBit["EFIPBIT = 4 (4-bit Position Table)"]
        
        TianoSrc["TianoCompress.c"] --> TianoWindow["WNDBIT = 19 (512KBWindow)"]
        TianoSrc --> TianoPBit["MAXPBIT = 5 (5-bit Position Table)"]
    end
```
*Diagram 2: Parameter Configuration Differences between EFI and Tiano Algorithms.*

Sources: `uefi_firmware/compression/Tiano/Decompress.c:31-52`, `uefi_firmware/compression/Tiano/TianoCompress.c:34-64`, `uefi_firmware/compression/Tiano/EfiCompress.c:36-66`

---

## 4. Key Algorithms: Bit Manipulation and Huffman Tables

Decompression execution is driven by low-level bit-stream consumption and Huffman table reconstruction routines:
- `FillBuf`: Shifts `mBitBuf` by `NumOfBits` and reads subsequent bytes from `mSrcBase` into `mSubBitBuf`. Casts operands to `UINT64` prior to shifting to prevent undefined behavior when `NumOfBits == 32`.
- `GetBits`: Pops `NumOfBits` out of `mBitBuf` and calls `FillBuf` to replenish the bit buffer.
- `MakeTable`: Builds the Huffman code mapping table (`mCTable` / `mPTTable`) from the symbol code length arrays (`BitLen`), validating table entries against corruption (`BAD_TABLE`).

Sources: `uefi_firmware/compression/Tiano/Decompress.c:91-266`

---

# Page: LZMA Wrapper and 7-Zip SDK

# LZMA Wrapper and 7-Zip SDK

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [uefi_firmware/compression/LZMA/LzmaCompress.c](uefi_firmware/compression/LZMA/LzmaCompress.c)
- [uefi_firmware/compression/LZMA/LzmaCompress.h](uefi_firmware/compression/LZMA/LzmaCompress.h)
- [uefi_firmware/compression/LZMA/LzmaDecompress.c](uefi_firmware/compression/LZMA/LzmaDecompress.c)
- [uefi_firmware/compression/LZMA/LzmaDecompress.h](uefi_firmware/compression/LZMA/LzmaDecompress.h)
- [uefi_firmware/compression/LZMA/SDK/C/7zTypes.h](uefi_firmware/compression/LZMA/SDK/C/7zTypes.h)
- [uefi_firmware/compression/LZMA/SDK/C/Bra.c](uefi_firmware/compression/LZMA/SDK/C/Bra.c)
- [uefi_firmware/compression/LZMA/SDK/C/Compiler.h](uefi_firmware/compression/LZMA/SDK/C/Compiler.h)
- [uefi_firmware/compression/LZMA/SDK/C/CpuArch.c](uefi_firmware/compression/LZMA/SDK/C/CpuArch.c)
- [uefi_firmware/compression/LZMA/SDK/C/LzFind.c](uefi_firmware/compression/LZMA/SDK/C/LzFind.c)
- [uefi_firmware/compression/LZMA/SDK/C/LzmaDec.c](uefi_firmware/compression/LZMA/SDK/C/LzmaDec.c)
- [uefi_firmware/compression/LZMA/SDK/C/LzmaEnc.c](uefi_firmware/compression/LZMA/SDK/C/LzmaEnc.c)
- [uefi_firmware/compression/LZMA/UefiLzma.h](uefi_firmware/compression/LZMA/UefiLzma.h)

</details>



## Purpose and Scope

This section covers the LZMA compression and decompression wrappers (`LzmaCompress.c`, `LzmaDecompress.c`) [uefi_firmware/compression/LZMA/LzmaCompress.c:1-110](), [uefi_firmware/compression/LZMA/LzmaDecompress.c:1-168](), the UEFI compatibility and tuning header `UefiLzma.h` [uefi_firmware/compression/LZMA/UefiLzma.h:1-30](), and the underlying vendored 7-Zip SDK C sources (`LzmaDec`, `LzmaEnc`, `LzFind`, `Bra`, `CpuArch`) [uefi_firmware/compression/LZMA/SDK/C/LzmaDec.c:1-205](), [uefi_firmware/compression/LZMA/SDK/C/LzmaEnc.c:1-108](), [uefi_firmware/compression/LZMA/SDK/C/LzFind.c:1-223](), [uefi_firmware/compression/LZMA/SDK/C/Bra.c:1-230](), [uefi_firmware/compression/LZMA/SDK/C/CpuArch.c:1-270]() utilized by the `efi_compressor` extension.

---

## 1. LZMA Compression and Decompression Wrappers

The UEFI firmware parser embeds C wrappers to interface EDKII-style firmware containers with Igor Pavlov's 7-Zip SDK LZMA algorithms. 

### Decompression Architecture (`LzmaDecompress.c`)

The decompression implementation exposes `LzmaGetInfo` and `LzmaDecompress` [uefi_firmware/compression/LZMA/LzmaDecompress.c:88-168](). 
* `GetDecodedSizeOfBuf` parses the 8-byte original size field located immediately after the `LZMA_PROPS_SIZE` properties block in the compressed header [uefi_firmware/compression/LZMA/LzmaDecompress.c:41-55]().
* `LzmaGetInfo` extracts the uncompressed buffer size [uefi_firmware/compression/LZMA/LzmaDecompress.c:88-110]().
* `LzmaDecompress` initializes a standard allocator (`SzAllocForLzma`) [uefi_firmware/compression/LZMA/LzmaDecompress.c:30-32]() and invokes `LzmaDecode` from the SDK [uefi_firmware/compression/LZMA/LzmaDecompress.c:150-160]().

### Compression Architecture (`LzmaCompress.c`)

The compression module implements `LzmaCompress` [uefi_firmware/compression/LZMA/LzmaCompress.c:61-110]() and `SetEncodedSizeOfBuf` [uefi_firmware/compression/LZMA/LzmaCompress.c:46-59]().
* `LzmaEncProps_Init` sets default encoder properties, configuring dictionary size, compression level (`level = 9`), and match finder parameters (`fb = 273`) [uefi_firmware/compression/LZMA/LzmaCompress.c:82-85]().
* `LzmaEncode` processes the raw input buffer into the destination container prefixed by `LZMA_HEADER_SIZE` [uefi_firmware/compression/LZMA/LzmaCompress.c:87-98]().
* `SetEncodedSizeOfBuf` encodes the source length into the header stream [uefi_firmware/compression/LZMA/LzmaCompress.c:46-59]().

```mermaid
graph TD
    SourceBuf["SourceBuffer"] --> CheckInfo["LzmaGetInfo"]
    CheckInfo --> ParseHeader["GetDecodedSizeOfBuf"]
    ParseHeader --> AllocMem["SzAllocForLzma (malloc/free)"]
    AllocMem --> DecEngine["LzmaDecode (LzmaDec.c)"]
    DecEngine --> DestBuf["DecompressedDestination"]

    Sources: uefi_firmware/compression/LZMA/LzmaDecompress.c:30-168
```

Sources: `uefi_firmware/compression/LZMA/LzmaDecompress.c:30-168`, `uefi_firmware/compression/LZMA/LzmaCompress.c:46-110`

---

## 2. UEFI Integration and Configuration Headers

To compile cleanly across different platforms while preserving EDKII compatibility, configuration headers define size optimizations and threading constraints.

### `UefiLzma.h`
`UefiLzma.h` configures the build flags for the 7-Zip SDK within a UEFI environment [uefi_firmware/compression/LZMA/UefiLzma.h:1-30]():
* Undefines host-specific `_WIN32` and `_WIN64` macros if present [uefi_firmware/compression/LZMA/UefiLzma.h:19-25]().
* Enables `#define _LZMA_SIZE_OPT` to optimize binary footprint over pure speed [uefi_firmware/compression/LZMA/UefiLzma.h:27]().
* Defines `#define _7ZIP_ST` to enforce single-threaded execution inside the compression engine [uefi_firmware/compression/LZMA/UefiLzma.h:28]().

### `Compiler.h`
The SDK compiler helper header suppresses harmless compiler warnings across MSVC and Clang, and defines utility macros like `UNUSED_VAR` [uefi_firmware/compression/LZMA/SDK/C/Compiler.h:1-43]().

```mermaid
graph TD
    UefiHeader["UefiLzma.h"] -->|Defines| Opts["_LZMA_SIZE_OPT & _7ZIP_ST"]
    UefiHeader -->|Cleans| WinMacros["Undefine _WIN32/_WIN64"]
    CompilerHeader["Compiler.h"] -->|Suppresses| Warns["MSVC/Clang Warnings"]
    CompilerHeader -->|Provides| Macros["UNUSED_VAR Macro"]

    Sources: uefi_firmware/compression/LZMA/UefiLzma.h:1-30, uefi_firmware/compression/LZMA/SDK/C/Compiler.h:1-43
```

Sources: `uefi_firmware/compression/LZMA/UefiLzma.h:1-30`, `uefi_firmware/compression/LZMA/SDK/C/Compiler.h:1-43`

---

## 3. Vendored 7-Zip SDK C Sources

The codebase vendors key parts of the 7-Zip SDK C library under `uefi_firmware/compression/LZMA/SDK/C/` to perform low-level compression and stream manipulation without external dependencies.

### Core Modules
* **`LzmaDec.c` / `LzmaDec.h`**: Implements range decoding, property validation, and the core LZMA state machine via `LzmaDecode` and `LzmaDec_DecodeReal_3` [uefi_firmware/compression/LZMA/SDK/C/LzmaDec.c:1-205]().
* **`LzmaEnc.c` / `LzmaEnc.h`**: Implements property normalization (`LzmaEncProps_Normalize`), fast position initialization, and symbol encoding routines [uefi_firmware/compression/LZMA/SDK/C/LzmaEnc.c:57-107]().
* **`LzFind.c` / `LzFind.h`**: Match finder routines (`MatchFinder_ReadBlock`, `MatchFinder_MoveBlock`, `MatchFinder_Construct`) used by the encoder to find repeating byte sequences [uefi_firmware/compression/LZMA/SDK/C/LzFind.c:116-223]().
* **`Bra.c` / `Bra.h`**: Branch/Call/Jump (BCJ) filters for transforming machine code targets (ARM, ARMT, PowerPC, SPARC) to improve compression ratios [uefi_firmware/compression/LZMA/SDK/C/Bra.c:9-230]().
* **`CpuArch.c` / `CpuArch.h`**: Runtime CPU feature detection (`MyCPUID`, `CPU_Is_InOrder`, `CPU_IsSupported_AES`, `CPU_IsSupported_SSE41`) for x86 and ARM architectures [uefi_firmware/compression/LZMA/SDK/C/CpuArch.c:99-270]().
* **`7zTypes.h`**: Fundamental type definitions (`Byte`, `UInt32`, `SizeT`, `SRes`) and status codes (`SZ_OK`, `SZ_ERROR_MEM`, `SZ_ERROR_PARAM`) [uefi_firmware/compression/LZMA/SDK/C/7zTypes.h:27-241]().

```mermaid
graph TD
    Subsystem["efi_compressor C Extension"] --> WrapperLZMA["LzmaCompress.c & LzmaDecompress.c"]
    WrapperLZMA --> SDKDec["LzmaDec.c (LzmaDecode)"]
    WrapperLZMA --> SDKEnc["LzmaEnc.c (LzmaEncode)"]
    SDKEnc --> SDKFind["LzFind.c (Match Finder)"]
    WrapperLZMA --> SDKBra["Bra.c (RISC Converters)"]
    SDKDec --> SDKTypes["7zTypes.h (SRes/UInt32)"]
    SDKEnc --> SDKCpu["CpuArch.c (MyCPUID)"]

    Sources: uefi_firmware/compression/LZMA/LzmaCompress.c:61-110, uefi_firmware/compression/LZMA/LzmaDecompress.c:88-168, uefi_firmware/compression/LZMA/SDK/C/LzmaDec.c:1-205, uefi_firmware/compression/LZMA/SDK/C/LzmaEnc.c:57-107, uefi_firmware/compression/LZMA/SDK/C/LzFind.c:116-223, uefi_firmware/compression/LZMA/SDK/C/Bra.c:9-231, uefi_firmware/compression/LZMA/SDK/C/CpuArch.c:99-270, uefi_firmware/compression/LZMA/SDK/C/7zTypes.h:27-241
```

Sources: `uefi_firmware/compression/LZMA/LzmaCompress.c:61-110`, `uefi_firmware/compression/LZMA/LzmaDecompress.c:88-168`, `uefi_firmware/compression/LZMA/SDK/C/LzmaDec.c:1-205`, `uefi_firmware/compression/LZMA/SDK/C/LzmaEnc.c:57-107`, `uefi_firmware/compression/LZMA/SDK/C/LzFind.c:116-223`, `uefi_firmware/compression/LZMA/SDK/C/Bra.c:9-231`, `uefi_firmware/compression/LZMA/SDK/C/CpuArch.c:99-270`, `uefi_firmware/compression/LZMA/SDK/C/7zTypes.h:27-241`

---

# Page: Tools and Scripts

# Tools and Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bin/uefi-firmware-parser](bin/uefi-firmware-parser)
- [scripts/fv_parser.py](scripts/fv_parser.py)

</details>



## Purpose and Scope
The `uefi-firmware-parser` package provides a command-line interface and specialized helper scripts designed to ingest, parse, inspect, modify, and generate UEFI-related firmware images. These tools act as the primary operational layer above the core object model and parsing pipeline. 

This is a parent page providing a high-level overview of the tooling ecosystem. For detailed technical information, refer to the child pages:
- [uefi-firmware-parser CLI](#6.1)
- [Injection and GUID Tooling](#6.2)
- [FDF Generation](#6.3)

---

## 6.1 uefi-firmware-parser CLI
The core user-facing command-line utility is implemented via `bin/uefi-firmware-parser` and `scripts/fv_parser.py` [bin/uefi-firmware-parser:1-202](). It accepts multiple input files [bin/uefi-firmware-parser:130-131]() and exposes configuration flags for verbose logging [bin/uefi-firmware-parser:127-128](), colorized output control [bin/uefi-firmware-parser:101-105](), and JSON serialization [bin/uefi-firmware-parser:122-123]().

Execution branches based on command-line switches to support standard detection via `AutoParser` [bin/uefi-firmware-parser:182](), dependency expression bytecode parsing via `parse_depex` [bin/uefi-firmware-parser:161-171](), heuristic volume discovery via `brute_search_volumes` [bin/uefi-firmware-parser:178-180](), and exhaustive object scanning via `superbrute_search` [bin/uefi-firmware-parser:173-176]().

For detailed information on command-line flags (`--brute`, `--superbrute`, `--depex`, `-e`, `-O`, `-g`, `--test`, `-o JSON`) and output formatting rules, see [uefi-firmware-parser CLI](#6.1).

Sources: `bin/uefi-firmware-parser:1-203`, `scripts/fv_parser.py:1-193`

---

## 6.2 Injection and GUID Tooling
In addition to analysis, the repository contains helper scripts aimed at binary modification and reverse-engineering integration. `scripts/fv_injector.py` provides workflows for injecting and replacing GUID-identified files within existing firmware volumes. Concurrently, `scripts/uefi_guids.py` parses vendor and generic GUID repositories to generate dictionary structures consumable by IDA Pro and other reverse-engineering environments via IDAPython.

For the complete implementation details on GUID replacement routines and IDA dictionary generation, see [Injection and GUID Tooling](#6.2).

---

## 6.3 FDF Generation
The generation subsystem, located in `uefi_firmware/generator`, bridges parsed Python object models back into plaintext definitions. During firmware volume inspection, users can specify the generation flag to output EDK2 `GenFds`-compatible Flash Description Files (`.fdf`) [bin/uefi-firmware-parser:76-82](). 

The module relies on structured generators (`FirmwareVolumeGenerator`, `FirmwareFileGenerator`, and `SectionGenerator`) to translate hierarchical object trees into valid build targets.

For detailed information on the generator classes and output formatting rules, see [FDF Generation](#6.3).

Sources: `bin/uefi-firmware-parser:76-82`, `scripts/fv_parser.py:76-82`

---

## Tooling and Script Architecture

```mermaid
graph TD
    CLI["bin/uefi-firmware-parser"] -->|Invokes| Parser["scripts/fv_parser.py"]
    Parser -->|AutoParser| Core["uefi_firmware.uefi"]
    Parser -->|Generate FDF| Gen["uefi_firmware.generator.uefi"]
    Gen -->|Uses| FVG["FirmwareVolumeGenerator"]
    Gen -->|Uses| FFG["FirmwareFileGenerator"]
    Gen -->|Uses| SG["SectionGenerator"]
    Injector["scripts/fv_injector.py"] -->|Modifies| Core
    Guids["scripts/uefi_guids.py"] -->|Generates IDA Dictionaries| Output["IDAPython Output"]

    subgraph "CLI Entrypoint"
        CLI
        Parser
    end

    subgraph "Generator Subsystem"
        Gen
        FVG
        FFG
        SG
    end
```
*Figure 1: High-level architectural relationships between CLI entrypoints, parsing backends, and generators.*

Sources: `bin/uefi-firmware-parser:1-203`, `scripts/fv_parser.py:1-193`

---

# Page: uefi-firmware-parser CLI

# uefi-firmware-parser CLI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bin/uefi-firmware-parser](bin/uefi-firmware-parser)
- [scripts/fv_parser.py](scripts/fv_parser.py)

</details>



## Purpose and Scope

The `bin/uefi-firmware-parser` script and its counterpart `scripts/fv_parser.py` serve as the primary command-line interface (CLI) for the `uefi-firmware-parser` package [bin/uefi-firmware-parser:1-202](). They handle user argument parsing, file IO, error management, logging configuration, and dispatch firmware blobs to appropriate parsing pipelines, including standard auto-detection, brute-force volume searches, dependency expression (`DEPEX`) analysis, and firmware definition file (`FDF`) generation [bin/uefi-firmware-parser:84-193]().

Sources: [bin/uefi-firmware-parser:1-202](), [scripts/fv_parser.py:1-202]()

---

## Command-Line Arguments and Options

The CLI utilizes Python's standard `argparse` module to configure execution flags and target files [bin/uefi-firmware-parser:85-132](). Below is an overview of the supported command-line arguments:

| Argument / Flag | Description | Code Reference |
| :--- | :--- | :--- |
| `-b`, `--brute` | Scans input blob for firmware volume headers using `search_firmware_volumes` | [bin/uefi-firmware-parser:88-89]() |
| `--superbrute` | Scans input blob byte-by-byte using `AutoParser` to find any valid firmware object | [bin/uefi-firmware-parser:90-92]() |
| `--depex` | Parses the input blob as a DEPEX bytecode block via `parse_depex` | [bin/uefi-firmware-parser:94-95]() |
| `-q`, `--quiet` | Suppresses structural info printing (`showinfo()`) | [bin/uefi-firmware-parser:98-99]() |
| `--color` | Controls ANSI color usage (`always`, `never`, `auto`) | [bin/uefi-firmware-parser:101-102]() |
| `-p`, `--nocolor` | Plain text output alias for `--color=never`, setting `uefi_firmware.utils.nocolor` | [bin/uefi-firmware-parser:104-105]() |
| `-o`, `--output` | Specifies the destination folder for dumping firmware objects (defaults to `.`) | [bin/uefi-firmware-parser:107-108]() |
| `-O`, `--outputfolder` | Dumps firmware objects to an automatic `${FILENAME}_output/` directory | [bin/uefi-firmware-parser:110-111]() |
| `-c`, `--echo` | Echoes the filename to stdout before processing | [bin/uefi-firmware-parser:113-114]() |
| `-e`, `--extract` | Extracts all files, sections, and volumes by invoking `.dump()` | [bin/uefi-firmware-parser:116-117]() |
| `-g`, `--generate` | Generates an EDK2-compatible `.fdf` text file for parsed firmware volumes | [bin/uefi-firmware-parser:119-120]() |
| `-j`, `--json` | Outputs structural representation in JSON format | [bin/uefi-firmware-parser:122-123]() |
| `--test` | Tests file parsing and prints the detected type identifier | [bin/uefi-firmware-parser:125-126]() |
| `--verbose` | Enables verbose logging by configuring `logging.basicConfig` to `INFO` | [bin/uefi-firmware-parser:127-128]() |
| `file` | One or more input file paths to process | [bin/uefi-firmware-parser:130-131]() |

Sources: [bin/uefi-firmware-parser:85-132]()

---

## CLI Execution and Dispatch Flow

When executed, the script initializes logging, configures terminal color preferences based on `sys.stdout.isatty()`, and iterates over each provided input file [bin/uefi-firmware-parser:134-147](). Depending on the selected flags, the input byte stream is routed to specific parsing functions or handlers [bin/uefi-firmware-parser:161-192]().

```mermaid
graph TD
  A["MainEntryPoint bin/uefi-firmware-parser"] --> B["argparse.ArgumentParser"]
  B --> C{"Check Flags"}
  C -- "--depex" --> D["parse_depex(input_data)"]
  C -- "--superbrute" --> E["superbrute_search(input_data)"]
  C -- "--brute" --> F["brute_search_volumes(input_data)"]
  C -- "--test" --> G["AutoParser(input_data, search=True)"]
  C -- "Default" --> H["AutoParser(input_data, search=True)"]
  H --> I["parser.parse()"]
  I --> J["_process_show_extract(parsed_object)"]

  style A fill:#f9f,stroke:#333,stroke-width:2px
  style H fill:#f9f,stroke:#333,stroke-width:2px
  style I fill:#f9f,stroke:#333,stroke-width:2px
  style D fill:#f9f,stroke:#333,stroke-width:2px
  style E fill:#f9f,stroke:#333,stroke-width:2px
  style F fill:#f9f,stroke:#333,stroke-width:2px
```

*Figure 6.1.1: CLI Execution Dispatch Flow linking user input flags to underlying parser code entities.*

Sources: [bin/uefi-firmware-parser:85-192]()

---

## Specialized Search Modes

### DEPEX Parsing (`--depex`)
When `--depex` is specified, `parse_depex(input_data)` is called directly on the raw bytes [bin/uefi-firmware-parser:161-162](). The resulting bytecode operations are iterated, printing each opcode along with resolved GUIDs and symbolic names when available [bin/uefi-firmware-parser:163-170]().

### Superbrute Search (`--superbrute`)
The `superbrute_search(data)` function iterates through every byte offset of the input buffer, instantiating `AutoParser(bdata, search=False)` at each position [bin/uefi-firmware-parser:39-43](). When a recognized object type is discovered (`parser.type() != 'unknown'`), it parses the object, processes info/extraction, and halts the byte scan [bin/uefi-firmware-parser:44-46]().

### Brute Volume Search (`--brute`)
The `brute_search_volumes(data, to_json=False)` function invokes `search_firmware_volumes(data)` to locate firmware volume headers across an unaligned blob [bin/uefi-firmware-parser:49-50](). For each discovered offset, `parse_firmware_volume` instantiates a `FirmwareVolume` object 40 bytes prior to the magic signature [bin/uefi-firmware-parser:52-53, 67-68](). If `--json` is enabled, the structural dictionary is collected into a BIOS region JSON payload [bin/uefi-firmware-parser:56-63]().

Sources: [bin/uefi-firmware-parser:39-75](), [bin/uefi-firmware-parser:161-180]()

---

## Output Behavior and Extraction Pipeline

The helper function `_process_show_extract(parsed_object)` manages the display and extraction logic for successfully parsed objects [bin/uefi-firmware-parser:16-37]().

```mermaid
graph TD
  A["_process_show_extract(parsed_object)"] --> B{"args.quiet enabled?"}
  B -- "False" --> C["parsed_object.showinfo('')"]
  B -- "True" --> D["Check args.outputfolder"]
  C --> D
  D -- "True" --> E["Create ${FILENAME}_output directory"]
  E --> F["Set args.output = autodir"]
  D -- "False" --> G{"args.extract enabled?"}
  F --> G
  G -- "True" --> H["parsed_object.dump(args.output)"]
  G -- "False" --> I["End Processing"]
  H --> I

  style A fill:#f9f,stroke:#333,stroke-width:2px
  style C fill:#f9f,stroke:#333,stroke-width:2px
  style H fill:#f9f,stroke:#333,stroke-width:2px
```

*Figure 6.1.2: Output and Extraction Data Flow mapping CLI rendering and disk dumping operations.*

### Output Formatting and Generation Flags
* **showinfo**: Unless `--quiet` is passed, `parsed_object.showinfo('')` prints a formatted, indented tree representation of the firmware hierarchy to standard output [bin/uefi-firmware-parser:21-23]().
* **Output Directories**: If `-O / --outputfolder` is specified, an automatic directory named `${FILENAME}_output` is created [bin/uefi-firmware-parser:24-32](). If it already exists, extraction skips unless `--brute` is active [bin/uefi-firmware-parser:26-29]().
* **Extraction (`-e`)**: Triggers `parsed_object.dump(args.output)`, recursively writing all underlying files, sections, and volumes to disk [bin/uefi-firmware-parser:34-37]().
* **FDF Generation (`-g`)**: When parsing firmware volumes, supplying `--generate <dir>` invokes `uefi_generator.FirmwareVolumeGenerator(firmware_volume)` to construct an EDK2-compatible Flash Definition (`.fdf`) file written alongside extracted volume assets [bin/uefi-firmware-parser:76-82]().
* **Testing (`--test`)**: Evaluates `AutoParser(input_data, search=True).type()` and prints the filename alongside the color-highlighted type string, returning without full parsing [bin/uefi-firmware-parser:182-185]().

Sources: [bin/uefi-firmware-parser:16-82](), [bin/uefi-firmware-parser:182-185]()

---

# Page: Injection and GUID Tooling

# Injection and GUID Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/fv_injector.py](scripts/fv_injector.py)
- [scripts/uefi_guids.py](scripts/uefi_guids.py)
- [uefi_firmware/generator/uefi.py](uefi_firmware/generator/uefi.py)
- [uefi_firmware/guids/__init__.py](uefi_firmware/guids/__init__.py)

</details>



## Purpose and Scope
This page details the implementation, data flow, and operational workflows of the injection and GUID tooling utilities provided with `uefi-firmware-parser`. Specifically, it covers `scripts/fv_injector.py`, which provides a command-line utility for searching, selecting, and replacing firmware volumes, files, or section payloads within UEFI firmware images or Dell PFS files, and `scripts/uefi_guids.py`, which extracts firmware GUID hierarchies and generates dictionary definitions compatible with reverse engineering frameworks like IDA Pro.

---

## 1. Firmware Injection Workflow (`scripts/fv_injector.py`)

The `scripts/fv_injector.py` script provides capabilities to parse firmware images, locate specific components via GUID or interactive prompt, replace/inject binary payloads, and rebuild compliant firmware images.

### Implementation and Command-Line Interface

The script uses `argparse` to configure input modes, payload specifications, and output paths [scripts/fv_injector.py:78-102](). Supported configuration flags include:
- `-c` / `--capsule`: Indicates the input file is a firmware capsule [scripts/fv_injector.py:80-82]().
- `-p` / `--pfs`: Specifies that the input file is a Dell PFS package [scripts/fv_injector.py:83-85]().
- `-f` / `--ff`: Enables direct injection into an individual firmware file (`FirmwareFile`) rather than a full volume [scripts/fv_injector.py:86-88]().
- `--guid`: Targets a specific file GUID for automatic replacement [scripts/fv_injector.py:91-93]().
- `--injection`: Path to the pre-generated binary payload file [scripts/fv_injector.py:94-96]().
- `-o` / `--output`: Destination path for the modified firmware object [scripts/fv_injector.py:97-99]().

### Core Functions and Data Flow

Input files and injection payloads are read as binary streams [scripts/fv_injector.py:104-116](). Depending on the specified flags, the script executes distinct parsing and manipulation workflows:

1. **Firmware File Injection (`--ff`)**: When `-f` is passed, `parse_file(input_data)` initializes a `FirmwareFile` object [scripts/fv_injector.py:41-54](), prints its internal section hierarchy recursively [scripts/fv_injector.py:44-50](), prompts the user interactively to select a section index [scripts/fv_injector.py:61-73](), and calls `.regen(injection_data)` on the selected section object [scripts/fv_injector.py:126]().
2. **Volume and PFS Injection**: Otherwise, the file is parsed either as a Dell PFS (`parse_pfs`) [scripts/fv_injector.py:19-26]() or a Firmware Volume (`parse_firmware_volume`) [scripts/fv_injector.py:29-38](). Firmware objects are flattened using `flatten_firmware_objects()` [scripts/fv_injector.py:146](). When an object matching `args.guid` is encountered and identified as a `FirmwareFile`, its payload is updated via `.regen(injection_data)` followed by `.process()` to re-parse child structures [scripts/fv_injector.py:149-155]().
3. **Rebuilding**: The root container executes `.build()` to regenerate binary structures, which are then written to disk via `dump_data()` [scripts/fv_injector.py:130-132, 157-159]().

```mermaid
graph TD
    A["argparse"] -->|Reads Input & Payload| B["BinaryData"]
    B -->|"--ff Flag"| C["parse_file"]
    B -->|"--pfs / Default"| D["parse_firmware_volume / parse_pfs"]
    C -->|Interactive Prompt| E["FirmwareFileSystemSection"]
    D -->|Flatten Objects| F["flatten_firmware_objects"]
    E -->|Call .regen()| G["Regenerate Section Payload"]
    F -->|Match args.guid| H["FirmwareFile .regen()"]
    G --> I["FirmwareFile .build()"]
    H --> J["FirmwareVolume .build()"]
    I --> K["dump_data"]
    J --> K
    K --> L["Output File"]
```
*Sources: [scripts/fv_injector.py:11-16](), [scripts/fv_injector.py:19-26](), [scripts/fv_injector.py:29-38](), [scripts/fv_injector.py:41-74](), [scripts/fv_injector.py:119-160]()*

---

## 2. GUID Dictionary Generation and Lookup (`scripts/uefi_guids.py`)

The `scripts/uefi_guids.py` script scans firmware images, volumes, capsules, or flash descriptors to catalog all encountered GUIDs, associating them with internal object types, labels, and known database names [scripts/uefi_guids.py:46-95]().

### Implementation Details

- **`debug()`**: Conditionally prints debug or generation output based on CLI flags [scripts/uefi_guids.py:11-20]().
- **`label_as_guid_name()`**: Sanitizes and transforms object labels into normalized identifier strings suitable for header files or IDA Python scripts [scripts/uefi_guids.py:22-44]().
- **`list_uefi_guids()`**: Iterates through parsed firmware object hierarchies, normalizes guided sections back to their parent file GUIDs, aggregates unique labels and types per GUID, and matches raw GUIDs against known vendor databases [scripts/uefi_guids.py:46-95]().

### Vendor GUID Databases (`uefi_firmware/guids/__init__.py`)

The underlying resolution engine `get_guid_name(guid)` converts input GUIDs into raw byte arrays via `aguid()` and iterates across vendor-specific dictionaries [uefi_firmware/guids/__init__.py:20-32]():
- `efiguids.GUIDs` (Generic UEFI) [uefi_firmware/guids/__init__.py:11]()
- `efiguids_ami.GUIDs` (American Megatrends Inc.) [uefi_firmware/guids/__init__.py:12]()
- `efiguids_dell.GUIDs` (Dell) [uefi_firmware/guids/__init__.py:13]()
- `efiguids_lenovo.GUIDs` (Lenovo) [uefi_firmware/guids/__init__.py:14]()
- `efiguids_asrock.GUIDs` (ASRock) [uefi_firmware/guids/__init__.py:15]()
- `efiguids_qualcomm.GUIDs` (Qualcomm) [uefi_firmware/guids/__init__.py:16]()

```mermaid
graph TD
    A["Raw Firmware Blob"] -->|"--brute / -c / -d"| B["Parser Selection"]
    B -->|"--brute"| C["brute_search_volumes / brute_search_flash"]
    B -->|"-c Capsule"| D["parse_firmware_capsule"]
    B -->|"-d Flash"| E["parse_flash_descriptor"]
    B -->|Default| F["parse_firmware_volume"]
    C --> G["list_uefi_guid"]
    D --> G
    E --> G
    F --> G
    G --> H["get_guid_name"]
    H -->|Query GUID_TABLES| I["uefi_firmware/guids/__init__.py"]
    I -->|Match Found| J["Print Known GUID Name"]
    I -->|No Match| K["label_as_guid_name"]
    K -->|"--generate"| L["Output IDA Python / Behemoth Dict"]
```
*Sources: [scripts/uefi_guids.py:46-175](), [uefi_firmware/guids/__init__.py:10-32]*

### Sources
- [scripts/fv_injector.py:1-160]()
- [scripts/uefi_guids.py:1-175]()
- [uefi_firmware/guids/__init__.py:1-36]()

---

# Page: FDF Generation

# FDF Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [uefi_firmware/generator/__init__.py](uefi_firmware/generator/__init__.py)
- [uefi_firmware/generator/uefi.py](uefi_firmware/generator/uefi.py)
- [uefi_firmware/guids/__init__.py](uefi_firmware/guids/__init__.py)

</details>



## Purpose and Scope
The `uefi_firmware/generator` package provides a mechanism to translate parsed internal Python firmware objects back into EDK2 `GenFds`-compatible Flash Description (`.fdf`) text syntax. This allows developers to take an existing parsed firmware image, modify or inspect its hierarchy, and reconstruct a structured description file suitable for use with EDK2 build tools like `GenFds`.

Sources: `[uefi_firmware/generator/uefi.py:1-9]()`, `[uefi_firmware/generator/__init__.py:1-2]()`

---

## 1. FDF String Buffers and Formatting Templates

The generation module defines a series of raw string templates representing various constructs within an EDK2 `.fdf` file, including firmware volumes (`FV_BUFFER`), files (`FILE_BUFFER`), guided sections (`SECTION_GUIDED_BUFFER`), compressed sections (`SECTION_COMPRESSED_BUFFER`), string sections (`SECTION_STRING_BUFFER`), and leaf sections (`SECTION_LEAF_BUFFER`).

```python
FV_BUFFER = '''
[FV.FV_{name}]
BlockSize          = 0x10000
FvAlignment        = 16
...
'''
```

To format binary GUIDs into string identifiers acceptable by EDK2 parser syntax, the module relies on an `oguid()` helper function which wraps `sguid()` from the utility module.

Sources: `[uefi_firmware/generator/uefi.py:15-66]()`

---

## 2. Generator Class Architecture

The generation pipeline relies on a set of specialized generator classes designed to mirror the structural hierarchy of parsed firmware components (`FirmwareVolume`, `FirmwareFile`, and `FirmwareFileSystemSection`).

```mermaid
graph TD
    A["FirmwareVolumeGenerator"] --> B["FirmwareFileGenerator"]
    B --> C["SectionGenerator"]
    C --> D["RawSectionGenerator"]
    C --> E["SectionGenerator_Compressed"]
    C --> F["SectionGenerator_Guided"]
    
    style A fill:#none,stroke:#000,stroke-width:2px
    style B fill:#none,stroke:#000,stroke-width:2px
    style C fill:#none,stroke:#000,stroke-width:2px
    style D fill:#none,stroke:#000,stroke-width:2px
    style E fill:#none,stroke:#000,stroke-width:2px
    style F fill:#none,stroke:#000,stroke-width:2px
```
*Figure 1: Generator class composition hierarchy mapping input objects to FDF structural elements.*

Sources: `[uefi_firmware/generator/uefi.py:69-226]()`

### Core Classes and Exception Handling

- **`GeneratorException`**: Raised when attempting to generate FDF syntax from an unsupported or unexpected object type `[uefi_firmware/generator/uefi.py:69-74]()`.
- **`RawSectionGenerator`**: Generates a leaf section entry utilizing the `SECTION_LEAF_BUFFER` template with type `RAW` `[uefi_firmware/generator/uefi.py:76-87]()`.
- **`SectionGenerator`**: Inspects a `FirmwareFileSystemSection` object, dispatching to specific generation routines depending on whether the section is compressed (`0x01`), guided (`0x02`), or a standard leaf type `[uefi_firmware/generator/uefi.py:90-170]()`.
- **`FirmwareFileGenerator`**: Manages the generation of `FirmwareFile` blocks. It filters out padding files (`0xf0`), handles raw file types (`0x01`), and aggregates member sections `[uefi_firmware/generator/uefi.py:173-222]()`.

Sources: `[uefi_firmware/generator/uefi.py:69-226]()`

---

## 3. Recursive Section Processing and Subsections

When encountering complex sections such as compressed streams or guided authentication sections, `SectionGenerator` recursively processes internal subsections. It tracks indentation via a spacing parameter (`ts`) and collects any embedded firmware volumes for higher-level volume block emission.

```mermaid
graph TD
    Start["SectionGenerator.__init__"] --> CheckType{"firmware_section.type"}
    CheckType -- "0x01 (Compressed)" --> GenComp["generate_compressed"]
    CheckType -- "0x02 (Guided)" --> GenGuid["generate_guided"]
    CheckType -- "Other" --> GenLeaf["generate_leaf"]
    
    GenComp --> SubLoop1["Iterate parsed_object.subsections"]
    SubLoop1 --> Recurse1["SectionGenerator(subsection)"]
    
    GenGuid --> SubLoop2["Iterate parsed_object.subsections"]
    SubLoop2 --> Recurse2["SectionGenerator(subsection)"]
    
    GenLeaf --> CheckFV{"type == 0x17 (FV)"}
    CheckFV -- "Yes" --> EmbedFV["FirmwareVolumeGenerator"]
    CheckFV -- "No" --> StdLeaf["Emit Leaf Template"]

    style Start fill:#none,stroke:#000,stroke-width:1px
    style CheckType fill:#none,stroke:#000,stroke-width:1px
    style GenComp fill:#none,stroke:#000,stroke-width:1px
    style GenGuid fill:#none,stroke:#000,stroke-width:1px
    style GenLeaf fill:#none,stroke:#000,stroke-width:1px
```
*Figure 2: Control flow diagram showing recursive dispatch inside `SectionGenerator._generate()`.*

Sources: `[uefi_firmware/generator/uefi.py:90-170]()`

### Special Handling in Leaf Generation

Within `SectionGenerator.generate_leaf()`, special rules apply:
- If a section type is `0x17` (indicating an embedded firmware volume), the generator decodes its GUID, initializes a nested `FirmwareVolumeGenerator`, and assigns a reference `FV_<name>` to the output value `[uefi_firmware/generator/uefi.py:107-112]()`.
- If section types are `0x14` or `0x15`, string buffers are utilized instead of standard leaf value assignments `[uefi_firmware/generator/uefi.py:114-117]()`.

Sources: `[uefi_firmware/generator/uefi.py:103-123]()`

---

# Page: Testing, CI and Release

# Testing, CI and Release

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [tests/__init__.py](tests/__init__.py)
- [tests/test_dump_paths.py](tests/test_dump_paths.py)

</details>



This page provides an overview of the quality infrastructure, test suite design, continuous integration (CI) workflows, and automated release pipeline for `uefi-firmware-parser`. The project uses automated testing and cross-platform CI pipelines to ensure correctness across diverse firmware binary structures, C extension modules, and safety controls.

For deep technical details on specific components, refer to the following child pages:
- **[Test Suite](#7.1)** — Covers the unit and regression test suite under `tests/`, including compression tests (`test_compression.py`), Aptio capsule fixtures (`test_capsule.py`), path traversal security checks (`test_dump_paths.py`), and public sample integration tests.
- **[CI/CD and Packaging Pipeline](#7.2)** — Covers GitHub Actions automation (`ci.yml`, `release.yml`), `cibuildwheel` matrix builds across multiple operating systems and architectures, `setuptools_scm` versioning, and PyPI trusted publishing.

---

## Quality Infrastructure Overview

The quality and release infrastructure spans automated test execution on pull requests, multi-architecture wheel compilation, and secure publishing. The relationship between code entities, test suites, and CI workflows is illustrated below.

### Diagram: CI/CD Pipeline and Workflow Structure

```mermaid
graph TD
    PR[PullRequestOrPush] --> CIWorkflow["ci.yml (.github/workflows/ci.yml)"]
    Tag[GitTagPush] --> ReleaseWorkflow["release.yml (.github/workflows/release.yml)"]

    subgraph CI["Continuous Integration"]
        CIWorkflow --> SetupPy["SetupPython (python-version: 3.12)"]
        SetupPy --> InstallDeps["InstallDependencies (pip install .[tests])"]
        InstallDeps --> CloneSamples["CloneSamples (uefi-firmware-samples)"]
        CloneSamples --> RunUnit["RunUnitTests (unittest discover)"]
        CloneSamples --> RunSamples["RunSampleTests (test_samples.py)"]
    end

    subgraph Release["Release Pipeline"]
        ReleaseWorkflow --> BuildSdist["build_sdist (python -m build -s)"]
        ReleaseWorkflow --> BuildWheels["build_wheels (cibuildwheel matrix)"]
        BuildSdist --> PublishPyPI["publish_pypi (gh-action-pypi-publish)"]
        BuildWheels --> PublishPyPI
    end
```
*Sources: [.github/workflows/ci.yml:1-46](), [.github/workflows/release.yml:1-86]()*

---

## Test Suite Architecture

The test suite validates both pure Python parsing logic and the `efi_compressor` C extension. Tests are organized as standard Python `unittest` modules located in the `tests/` directory.

### Diagram: Test Suite Entity Map

```mermaid
graph TD
    TestRunner["unittest Discover"] --> TestComp["test_compression.py"]
    TestRunner --> TestCapsule["test_capsule.py"]
    TestRunner --> TestPaths["test_dump_paths.py"]
    TestRunner --> InitTests["tests/__init__.py"]

    subgraph SecurityChecks["Path Safety & Utilities"]
        TestPaths --> DumpPathTest["DumpPathTest"]
        DumpPathTest --> SafePath["safe_path() / safe_path_component()"]
        DumpPathTest --> DumpData["dump_data()"]
    end

    subgraph CompressionValidation["Compression & Round-trips"]
        TestComp --> Abi3Check["ABI3 / Limited API Checks"]
        TestComp --> RoundTrip["Compression / Decompression Round-trips"]
    end
```
*Sources: [tests/__init__.py:1-2](), [tests/test_dump_paths.py:1-28]()*

For further details on test implementation specifics, fixture management, and path traversal validation, see [Test Suite](#7.1).

---

## CI/CD and Packaging Pipeline

Packaging and distribution are fully automated via GitHub Actions. The release process builds source distributions (`sdist`) and binary wheels for Linux, macOS, and Windows across multiple architectures (`x86_64`, `i686`, `aarch64`, `ARM64`) using `cibuildwheel`. Versioning is dynamically managed via `setuptools_scm`, and final distribution artifacts are pushed to PyPI using secure OIDC trusted publishing.

For configuration details and matrix definitions, see [CI/CD and Packaging Pipeline](#7.2).

---

# Page: Test Suite

# Test Suite

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [scripts/contrib/dell_extract_hdr.py](scripts/contrib/dell_extract_hdr.py)
- [tests/__init__.py](tests/__init__.py)
- [tests/test_capsule.py](tests/test_capsule.py)
- [tests/test_compression.py](tests/test_compression.py)
- [tests/test_dump_paths.py](tests/test_dump_paths.py)
- [uefi_firmware/compression/EfiCompressor.c](uefi_firmware/compression/EfiCompressor.c)
- [uefi_firmware/misc/checker.py](uefi_firmware/misc/checker.py)

</details>



The test suite for `uefi-firmware-parser` validates the correctness of its parsing logic, structural rebuilding contracts, binary compression C extension (`efi_compressor`), and defense-in-depth features such as path traversal prevention. The test infrastructure runs under Python's built-in `unittest` framework, backed by automated continuous integration (CI) workflows [/.github/workflows/ci.yml:1-46]() and release pipelines [/.github/workflows/release.yml:1-86]().

---

## 1. Compression Testing and ABI3 Validation (`tests/test_compression.py`)

The compression subsystem tests verify both the stability of the Python C extension bindings (`efi_compressor`) and the mathematical round-trip integrity of the three supported compression schemes: EFI (PI standard), Tiano, and LZMA [tests/test_compression.py:1-88]().

### ABI3 and Extension Suffix Verification
`CompressionTest.test_extension_uses_abi3_suffix` checks that the compiled binary extension adheres to Python's stable ABI (`abi3`) specification [tests/test_compression.py:12-28](). On platforms where the free-threaded CPython build is active, this check is skipped; otherwise, it inspects `importlib.machinery.EXTENSION_SUFFIXES` to confirm that the loaded `efi_compressor` module filename contains `.abi3` or matches platform expectations (`.pyd` on Windows) [tests/test_compression.py:13-28]().

### Round-Trip Compression Tests
The test suite implements helper assertions (`_test_compress` and `_test_decompress`) that push deterministic patterns (e.g., `b"AAAAAAAA" * 90`) through the extension boundaries [tests/test_compression.py:30-52]():
* **EFI Compression (`test_efi_compress`, `test_efi_decompress`)**: Exercises `efi_compressor.EfiCompress` and `efi_compressor.EfiDecompress` [tests/test_compression.py:53-58]().
* **Tiano Compression (`test_tiano_compress`, `test_tiano_decompress`)**: Exercises `efi_compressor.TianoCompress` and `efi_compressor.TianoDecompress` [tests/test_compression.py:60-65]().
* **LZMA Compression (`test_lzma_compress`, `test_lzma_decompress`)**: Exercises `efi_compressor.LzmaCompress` and `efi_compressor.LzmaDecompress` [tests/test_compression.py:67-85]().

```mermaid
graph TD
    subgraph "Python Space"
        A["CompressionTest"] -->|Calls| B["efi_compressor.EfiCompress"]
        A -->|Calls| C["efi_compressor.TianoCompress"]
        A -->|Calls| D["efi_compressor.LzmaCompress"]
    end
    subgraph "C Extension Space"
        B --> E["UefiCompress (EFI)"]
        C --> F["UefiCompress (Tiano)"]
        D --> G["LzmaCompress (LZMA)"]
        E --> H["Extract / Compress Dispatcher"]
        F --> H
        G --> H
    end
    
    Sources: [tests/test_compression.py:30-86](), [uefi_firmware/compression/EfiCompressor.c:35-223]()
```

Sources: `tests/test_compression.py`, `uefi_firmware/compression/EfiCompressor.c`

---

## 2. Aptio Capsule and Fixture Testing (`tests/test_capsule.py`)

Aptio-specific capsule parsing rules and volume enumeration mechanics are verified using synthetic binary fixtures generated directly inside `tests/test_capsule.py` [tests/test_capsule.py:1-97]().

### Synthetic Fixture Generators
To test capsule headers without depending on external proprietary binaries, the module provides helper functions:
* `make_volume(size)`: Constructs an empty FFS2 firmware volume with a valid block map and `_FVH` header signature [tests/test_capsule.py:21-29]().
* `make_rom()`: Builds a flash image containing padding, gaps, and two valid firmware volumes [tests/test_capsule.py:32-35]().
* `make_aptio_capsule(guid, rom)`: Packages the ROM image inside an `EFI_CAPSULE_HEADER` using either `APTIO_SIGNED_CAPSULE_GUID` or `APTIO_UNSIGNED_CAPSULE_GUID` [tests/test_capsule.py:38-42]().

### Capsule Test Assertions
* **Span Validation (`test_capsule_spans_the_whole_rom_image`)**: Confirms that `AutoParser` correctly identifies signed and unsigned Aptio capsules, instantiates `FirmwareCapsule`, wraps the body in a `MultiVolumeContainer`, and detects the expected two volumes [tests/test_capsule.py:47-61]().
* **Trailing Data Isolation (`test_volumes_are_not_listed_twice` )**: Ensures that trailing garbage or auxiliary data appended after an Aptio capsule is parsed separately as a `RawObject` rather than contaminating the volume collection [tests/test_capsule.py:62-74]().
* **Round-Trip Build (`test_build_returns_the_capsule_bytes`)**: Verifies that calling `.process()` followed by `.build()` on a `FirmwareCapsule` reconstructs the original binary stream bit-for-bit [tests/test_capsule.py:75-81]().
* **Rejection Criteria**: Asserts that ROM images lacking valid firmware volumes (`test_rom_without_volumes_is_rejected`) or standard non-Aptio capsules (`test_other_capsules_do_not_search_for_volumes`) fail processing gracefully [tests/test_capsule.py:82-94]().

```mermaid
graph TD
    subgraph "Fixture Generation"
        A["make_volume"] --> B["make_rom"]
        B --> C["make_aptio_capsule"]
    end
    subgraph "Parser Pipeline"
        C --> D["AutoParser.parse"]
        D --> E["FirmwareCapsule"]
        E --> F["MultiVolumeContainer"]
        F --> G["FirmwareVolume 1"]
        F --> H["FirmwareVolume 2"]
    end
    
    Sources: [tests/test_capsule.py:21-61]()
```

Sources: `tests/test_capsule.py`

---

## 3. Path Traversal Safety and Security Testing (`tests/test_dump_paths.py`)

`tests/test_dump_paths.py` tests protection mechanisms against path traversal vulnerabilities (such as `CWE-22`) when extracting objects with malicious or malformed filenames [tests/test_dump_paths.py:1-28]().

### Safe Path Sanitization
The tests validate functions defined in `uefi_firmware.utils`:
* `safe_path_component`: Strips or replaces dangerous path traversal sequences (`../`) and absolute path separators (`/`, `\`) from untrusted names [tests/test_dump_paths.py:10-15](). For example, `../testing.partition` becomes `.._testing.partition`, and `/tmp/testing.fv` becomes `_tmp_testing.fv` [tests/test_dump_paths.py:11-13]().
* `safe_path`: Combines output destination directories with untrusted components, guaranteeing that the resulting target path resolves strictly within the intended base directory [tests/test_dump_paths.py:16-25]().
* `dump_data`: Writes binary payloads to sanitized paths, verified in unit tests using temporary directories (`tempfile.TemporaryDirectory`) [tests/test_dump_paths.py:17-24]().

Sources: `tests/test_dump_paths.py`, `uefi_firmware/utils.py`

---

## 4. Sample-Based Regression Testing and CI Pipeline (`ci.yml`)

In addition to unit tests, the project relies on integration and sample-based regression testing executed within GitHub Actions [/.github/workflows/ci.yml:1-46]().

### CI Pipeline Execution Flow
The CI configuration (`.github/workflows/ci.yml`) provisions an Ubuntu runner with Python 3.12 and development headers (`python3-dev`) [/.github/workflows/ci.yml:10-34](). It performs the following validation stages:
1. **Dependency Installation**: Installs the package in editable/test mode with `pip install '.[tests]'` [/.github/workflows/ci.yml:33]().
2. **Sample Repository Cloning**: Clones the public firmware sample corpus from `https://github.com/theopolis/uefi-firmware-samples` into a local `samples/` directory [/.github/workflows/ci.yml:35-37]().
3. **Unit Test Discovery**: Executes all tests under `tests/` using Python's `-bb` strict bytes-warning flag:
   ```bash
   cd tests
   python -bb -m unittest discover
   ```
   [.github/workflows/ci.yml:38-42]()
4. **Sample Regression Suite**: Executes `test_samples.py` across the entire corpus of downloaded binary samples to guard against regressions across diverse vendor implementations (AMI, Insyde, Phoenix, Intel ME, Dell PFS) [/.github/workflows/ci.yml:43-46]().

Sources: `.github/workflows/ci.yml`, `tests/`

---

# Page: CI/CD and Packaging Pipeline

# CI/CD and Packaging Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [setup.py](setup.py)
- [tests/test_dump_paths.py](tests/test_dump_paths.py)

</details>



The CI/CD and packaging infrastructure for `uefi-firmware-parser` automates testing, source/binary distribution building, and publishing to PyPI. It relies on GitHub Actions workflows for continuous integration (`.github/workflows/ci.yml`) and multi-platform wheel/sdist generation (`.github/workflows/release.yml`), alongside `setuptools_scm` for dynamic versioning and `setup.py` for extension compilation and package metadata.

---

## 1. Continuous Integration (CI) Workflow (`ci.yml`)

The CI workflow (`.github/workflows/ci.yml`) triggers on pushes to the `master` branch and on all pull requests. It provisions an Ubuntu runner, sets up Python 3.12, installs system and Python development dependencies, clones the public firmware sample repository, and executes both unit tests and sample-based regression tests.

```
+-------------------------------------------------------------------------------------------------+
|                                    GitHub Actions: ci.yml                                       |
|                                                                                                 |
|  [Checkout] ---> [Setup Python 3.12] ---> [Install dependencies] ---> [Clone uefi-firmware-samples] |
|                                                    |                                            |
|                                           (pip install '.[tests]')                              |
+-------------------------------------------------------------------------------------------------+
                                                     |
                                                     v
+-------------------------------------------------------------------------------------------------+
|  Test Execution Stage                                                                           |
|                                                                                                 |
|  1. Unit Tests: cd tests && python -bb -m unittest discover                                    |
|  2. Sample Tests: cd samples && python -bb ./test_samples.py                                    |
+-------------------------------------------------------------------------------------------------+
```

### Workflow Steps Breakdown
* **Environment Provisioning**: The workflow checks out the repository with full history (`fetch-depth: 0`) to allow `setuptools_scm` to compute version tags [`.github/workflows/ci.yml:18-20`](). Python 3.12 is configured via `actions/setup-python@v5` [`.github/workflows/ci.yml:21-24`]().
* **Dependency Installation**: Updates `apt` packages, installs `python3-dev`, upgrades `importlib-metadata`, and installs the package in editable or test mode with extra test dependencies (`pip install '.[tests]'`) [`.github/workflows/ci.yml:26-34`]().
* **Sample Regression Testing**: Clones `https://github.com/theopolis/uefi-firmware-samples` into a local `samples` directory [`.github/workflows/ci.yml:35-37]() and executes regression scripts against real firmware image fixtures [`.github/workflows/ci.yml:43-46`]().
* **Strict Bytecode Warnings**: Unit tests and sample tests are run with the `-bb` interpreter flag, which triggers errors on-bytes-vs-str comparisons [`.github/workflows/ci.yml:39-46`]().

Sources: [setup.py:1-125](), [.github/workflows/ci.yml:1-46]()

---

## 2. Dynamic Versioning and Packaging Configuration (`setup.py`)

Python packaging is configured through `setup.py`, defining dependencies, metadata, extension modules, and custom commands.

```
+-----------------------------------------------------------------------------------------+
|                                    setup.py & setuptools_scm                            |
|                                                                                         |
|  [setuptools_scm] ---> writes ---> [uefi_firmware/_version.py]                          |
|                                                                                         |
|  [Compression C Sources] ---> [Extension("uefi_firmware.efi_compressor")]               |
|                                         |                                               |
|                              (Py_LIMITED_API / ABI3)                                    |
+-----------------------------------------------------------------------------------------+
```

### Key Packaging Mechanics
* **Version Management**: Uses `setuptools_scm` via `use_scm_version` to automatically derive version strings from Git tags and commits, writing them to `uefi_firmware/_version.py` with a fallback version of `0.1.0+unknown` [setup.py:84-87]().
* **C Extension Compilation (`efi_compressor`)**: Automatically walks `uefi_firmware/compression` to gather C source and header files [setup.py:55-63](). It builds the `uefi_firmware.efi_compressor` extension module [setup.py:99-107]() supporting the Python Limited API (`Py_LIMITED_API`, `py_limited_api: true`) for ABI3 wheel compatibility across Python versions when the GIL is enabled [setup.py:64-76]().
* **Custom Lint Command**: Implements a `LintCommand` subclass of `setuptools.Command` that runs `pylint` with configured line-length and import-checking options across `uefi_firmware`, `tests`, and `scripts` directories [setup.py:10-43,95-97]().

Sources: [setup.py:1-125]()

---

## 3. Release and Distribution Pipeline (`release.yml`)

The release workflow (`.github/workflows/release.yml`) handles multi-platform wheel building, source distribution packaging, and automated trusted publishing to PyPI.

```
+--------------------------------------------------------------------------------------------------+
|                                    GitHub Actions: release.yml                                   |
|                                                                                                  |
|  [build_sdist] --------> [python -m build -s] ---------> Upload Artifact (sdist)                 |
|                                                                                                  |
|  [build_wheels] -------> [cibuildwheel matrix] --------> Upload Artifact (wheels-ubuntu/win/mac)   |
|                                                                                                  |
|  [publish_pypi] -------> (on tag push) --------> [pypa/gh-action-pypi-publish] (Trusted OIDC)    |
+--------------------------------------------------------------------------------------------------+
```

### Release Jobs
1. **Source Distribution (`build_sdist`)**: Runs on `ubuntu-latest`, installs `build>=0.10.0`, and generates the source distribution tarball using `python -m build -s -o dist` [non-code/release.yml:6-30]().
2. **Binary Wheels (`build_wheels`)**: Leverages `cibuildwheel` across a matrix of operating systems (`ubuntu-latest`, `windows-latest`, `macos-latest`) [non-code/release.yml:31-38]() and architectures:
   * **Linux (`CIBW_ARCHS_LINUX`)**: `x86_64`, `i686`, `aarch64` (via Docker/QEMU setup) [non-code/release.yml:45-48,60]().
   * **macOS (`CIBW_ARCHS_MACOS`)**: `x86_64`, `universal2`, `arm64` [non-code/release.yml:59]().
   * **Windows (`CIBW_ARCHS_WINDOWS`)**: `AMD64`, `x86`, `ARM64` [non-code/release.yml:61]().
3. **PyPI Trusted Publishing (`publish_pypi`)**: Triggered exclusively on pushes to git tags (`refs/tags`) [non-code/release.yml:72](). It depends on successful completion of `build_sdist` and `build_wheels` [non-code/release.yml:73](), flattens downloaded artifacts into a single `dist/` directory [non-code/release.yml:77-83](), and publishes to PyPI using OpenID Connect (OIDC) via `pypa/gh-action-pypi-publish` with `id-token: write` permissions [non-code/release.yml:74-87]().

Sources: [.github/workflows/release.yml:1-86]()

---

## 4. Path Traversal and Security Checks in CI

To ensure robust handling of untrusted firmware images, path sanitization and directory confinement helpers like `safe_path` and `safe_path_component` are explicitly validated in the test suite (`tests/test_dump_paths.py`) during CI runs [tests/test_dump_paths.py:1-28]().

```
+----------------------------------------------------------------------------------------------------+
|                                    Security Path Validation Flow                                   |
|                                                                                                    |
|  [safe_path_component] ---> Strips path separators (e.g., "../testing.partition" -> ".._testing.p") |
|                                                                                                    |
|  [safe_path]           ---> Confines untrusted output paths strictly within target parent directory |
|                                                                                                    |
|  [dump_data]           ---> Safely writes extracted payload data to disk without traversal risk     |
+----------------------------------------------------------------------------------------------------+
```

Sources: [tests/test_dump_paths.py:1-28]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.rst](README.rst)
- [uefi_firmware/flash.py](uefi_firmware/flash.py)
- [uefi_firmware/guids/efiguids_qualcomm.py](uefi_firmware/guids/efiguids_qualcomm.py)
- [uefi_firmware/me.py](uefi_firmware/me.py)
- [uefi_firmware/structs/flash_structs.py](uefi_firmware/structs/flash_structs.py)
- [uefi_firmware/structs/uefi_structs.py](uefi_firmware/structs/uefi_structs.py)
- [uefi_firmware/uefi.py](uefi_firmware/uefi.py)

</details>



## Purpose and Scope

This page provides a comprehensive technical reference for the UEFI, Intel Management Engine, and codebase-specific jargon used throughout `uefi-firmware-parser`. It connects conceptual firmware engineering terminology (such as Firmware Volumes, FFS formatting, dependency expressions, variable stores, and Intel Flash Descriptor regions) directly to their implementation classes, parsing functions, and data structures within the codebase.

---

## 1. UEFI Architecture and Firmware Jargon

### FV (Firmware Volume) & `_FVH`
A **Firmware Volume (FV)** is a container for UEFI firmware files (FFS files). It is identified in binary blobs by the unique 4-byte ASCII signature `_FVH` (`0x5F465648`), which stands for Firmware Volume Header. The parser locates volumes by scanning for `_FVH` offsets and backing up to read the complete `FirmwareVolumeType` structure [uefi_firmware/structs/uefi_structs.py:194](), computing size, checksums, and block maps.
- **Code Entity**: `FirmwareVolume` class and `find_volumes()` function [uefi_firmware/uefi.py:133-169]().

Sources: [uefi_firmware/uefi.py:133-169](), [uefi_firmware/structs/uefi_structs.py:194](), [README.rst:111]()

### FFS (Firmware File System)
**Firmware File System** is the hierarchical file layout stored inside a Firmware Volume. FFS files contain file headers ( GUID, type, attributes, state, and size) followed by data or a collection of component sections.
- **Code Entity**: `FirmwareFileSystem` and `FirmwareFile` classes in `uefi_firmware/uefi.py`. File types are cataloged in `EFI_FILE_TYPES` [uefi_firmware/structs/uefi_structs.py:51-70]().

Sources: [uefi_firmware/uefi.py:1]() , [uefi_firmware/structs/uefi_structs.py:51-70]()

### DEPEX (Dependency Expression)
A **Dependency Expression** is a byte-coded stack program embedded within PEIM, DXE, or SMM drivers that tells the dispatcher when the driver's initialization entry point can be executed relative to other GUID-identified protocols or drivers. Opcodes include `BEFORE`, `AFTER`, `PUSH`, `AND`, `OR`, `NOT`, `TRUE`, `FALSE`, `END`, and `SOR`.
- **Code Entity**: `parse_depex()` [uefi_firmware/uefi.py:19-69]() and section types `EFI_SECTION_TYPES` [uefi_firmware/structs/uefi_structs.py:72-91]().

Sources: [uefi_firmware/uefi.py:19-69](), [uefi_firmware/structs/uefi_structs.py:72-91]()

### NVAR (Non-Volatile Architecture Variant)
**NVAR** is a proprietary variable store format heavily utilized by AMI and other vendors for storing NVRAM variables. It relies on `NVAR` magic headers, total sizes, and attribute flags rather than standard UEFI VSS headers.
- **Code Entity**: `NVARVariable` class and `NVARVariableHeaderType` structure [uefi_firmware/structs/uefi_structs.py:125-131](), along with `FIRMWARE_VOLUME_GUIDS` [uefi_firmware/structs/uefi_structs.py:16]().

Sources: [uefi_firmware/uefi.py:208-228](), [uefi_firmware/structs/uefi_structs.py:16](), [uefi_firmware/structs/uefi_structs.py:125-131]()

### VSS / EVSA (Variable Storage Service)
**VSS** and **EVSA** represent standard UEFI variable storage structures found in NVRAM variable store volumes. They organize NVRAM data using variable headers (`UEFIVariableHeaderType`, `VSSHeaderType`, `VSSNewHeaderType`) containing attributes, name sizes, data sizes, and vendor GUIDs.
- **Code Entity**: `FirmwareVariableStore`, `FirmwareVariable` [uefi_firmware/uefi.py:188-207](), and structure definitions in `uefi_firmware/structs/uefi_structs.py` [uefi_firmware/structs/uefi_structs.py:113-168]().

Sources: [uefi_firmware/uefi.py:188-207](), [uefi_firmware/structs/uefi_structs.py:113-168]()

### Capsule & Aptio
A **Capsule** is a firmware update package container used to deliver system firmware updates through OS runtime services or pre-boot environments. **Aptio** refers to American Megatrends (AMI) proprietary signed (`APTIO_SIGNED_CAPSULE_GUID`) and unsigned (`APTIO_UNSIGNED_CAPSULE_GUID`) capsule wrappers.
- **Code Entity**: `FirmwareCapsule` class in `uefi_firmware/uefi.py` and capsule GUID tables [uefi_firmware/structs/uefi_structs.py:24-34]().

Sources: [uefi_firmware/structs/uefi_structs.py:24-34](), [README.rst:111]()

### PEI / DXE / SMM / SEC
The primary architectural execution phases of a UEFI BIOS:
- **SEC (Security Core)**: The initial execution root (type `0x03`).
- **PEI (Pre-EFI Initialization)**: Early initialization phase managing memory and core handoff (types `0x04`, `0x06`).
- **DXE (Driver Execution Environment)**: Main system initialization phase (types `0x05`, `0x07`).
- **SMM (System Management Mode)**: Specialized ring -2/3 management interrupt handlers (types `0x0a`, `0x0d`).
- **Code Entity**: `EFI_FILE_TYPES` mapping dictionary [uefi_firmware/structs/uefi_structs.py:53-66]().

Sources: [uefi_firmware/structs/uefi_structs.py:53-66]()

### GUID-Defined Section
A **GUID-Defined Section** is an FFS file section wrapper identified by a specific GUID rather than a standard numeric section type. These sections typically encapsulate compressed payloads, cryptographic signatures, or custom vendor payloads.
- **Code Entity**: `GuidDefinedSection` class in `uefi_firmware/uefi.py` and `FIRMWARE_GUIDED_GUIDS` [uefi_firmware/structs/uefi_structs.py:36-45]().

Sources: [uefi_firmware/structs/uefi_structs.py:36-45]()

### Tiano / EFI / LZMA Compression
Compression algorithms utilized to shrink firmware section payloads:
- **Tiano/EFI Compression**: Standard EDKII compression format (`a31280ad-481e-41b6-95e8-127f4c984779`).
- **LZMA Compression**: High-ratio compression via the 7-Zip SDK wrapper (`ee4e5898-3914-4259-9d6e-dc7bd79403cf`).
- **Code Entity**: `efi_compressor` C extension bindings and `decompress()` router [uefi_firmware/uefi.py:111-131]().

Sources: [uefi_firmware/uefi.py:111-131](), [uefi_firmware/structs/uefi_structs.py:36-45](), [README.rst:115]()

---

## 2. Vendor and Platform Format Terms

### FPT, CPD, LLUT
Intel Management Engine (ME) internal partitioning terms:
- **FPT (Flash Partition Table)**: Directory table indexing ME partitions.
- **CPD (Code Partition Directory)**: Structure organizing individual ME modules within a partition.
- **LLUT (Low-Level Huffman Table)**: Huffman compression tables used for compressed ME module streams.
- **Code Entity**: `MeContainer`, `MeModule`, and parsing classes in `uefi_firmware/me.py`.

Sources: [uefi_firmware/me.py:1-681](), [README.rst:112]()

### PFS (Platform Firmware Storage)
Dell's container format (`.hdr` / `.bin`) used for packaging BIOS update payloads, managed via zlib extraction and header validation.
- **Code Entity**: `PFSFile` class in `uefi_firmware/pfs.py` and `dell_extract_hdr.py`.

Sources: [README.rst:114]()

### Flash Descriptor Region
The **Intel Flash Descriptor** is a protected data structure located at the beginning of modern Intel SPI flash chips (starting with `0x5AA5F00F`). It divides the flash into distinct operational regions: **BIOS**, **ME** (Management Engine), **GbE** (Gigabit Ethernet), and **PDR** (Platform Data Region).
- **Code Entity**: `FlashDescriptor` and `FlashRegion` classes in `uefi_firmware/flash.py` [uefi_firmware/flash.py:33-184]().

Sources: [uefi_firmware/flash.py:33-184](), [uefi_firmware/structs/flash_structs.py:1-58](), [README.rst:112]()

### FDF (Flash Description File)
An EDK2 `GenFds`-compatible text representation generated by the framework to describe how firmware volumes, files, and sections are assembled.
- **Code Entity**: `FirmwareVolumeGenerator`, `FirmwareFileGenerator`, and `SectionGenerator` in `uefi_firmware/generator`.

Sources: [README.rst:84](), [README.rst:118]()

---

## 3. Codebase Architecture and Parser Terms

### AutoParser
The primary facade class that inspects an input byte stream, runs type-detection heuristics, and instantiates the correct top-level parser (`FirmwareVolume`, `EFICapsule`, `FlashDescriptor`, `MeContainer`, or `PFSFile`).
- **Code Entity**: `AutoParser` class in `uefi_firmware/base.py` and usage in `README.rst` [README.rst:36-47]().

Sources: [README.rst:36-47]()

### TypeTester
A hierarchy of checker classes and signature validation routines that inspect magic bytes, structure headers, and offsets to classify incoming binary blobs.
- **Code Entity**: Checkers registry in `uefi_firmware/misc/checker.py` and `TESTERS` dictionary.

Sources: [README.rst:101]()

### MultiObject
A container object used by parsers to encapsulate multiple distinct firmware objects or items discovered during scanning or brute-force extraction phases.
- **Code Entity**: `MultiObject` class in `uefi_firmware/base.py`.

Sources: [README.rst:36-54]()

### RawObject & AutoRawObject
Base wrapper classes for unparsed binary blocks or padding regions that do not match structured UEFI headers, preserving them in the object hierarchy.
- **Code Entity**: `RawObject` and `AutoRawObject` classes in `uefi_firmware/base.py` [uefi_firmware/uefi.py:11]().

Sources: [uefi_firmware/uefi.py:11]()

### Brute / Superbrute
Advanced parsing modes in the CLI and search utilities that bypass strict header alignment rules. `--brute` scans a blob for embedded `_FVH` signatures, while `--superbrute` performs byte-by-byte exhaustive object inspection across unstructured binary data.
- **Code Entity**: CLI flags `-b/--brute`, `--superbrute` [README.rst:74-76](), and `find_volumes()` [uefi_firmware/uefi.py:133-169]().

Sources: [README.rst:74-76](), [README.rst:101](), [uefi_firmware/uefi.py:133-169]()

---

## 4. Architectural Concept-to-Code Mapping Diagrams

### Diagram 1: Firmware Jargon to Core Classes
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        FV["FirmwareVolume"]
        FFS["FirmwareFileSystem"]
        CAP["Capsule"]
        DES["FlashDescriptor"]
    end

    subgraph "CodeEntitySpace"
        FV_CLS["FirmwareVolume uefi.py:FirmwareVolume"]
        FFS_CLS["FirmwareFileSystem uefi.py:FirmwareFileSystem"]
        CAP_CLS["EFICapsule uefi.py:EFICapsule"]
        DES_CLS["FlashDescriptor flash.py:FlashDescriptor"]
    end

    FV --> FV_CLS
    FFS --> FFS_CLS
    CAP --> CAP_CLS
    DES --> DES_CLS
```
Sources: [uefi_firmware/uefi.py:1](), [uefi_firmware/flash.py:89]()

### Diagram 2: Parsing Pipeline Concepts to Implementation
```mermaid
graph TD
    subgraph "ConceptSpace"
        AP["AutoParser Detection"]
        TT["TypeTester Heuristics"]
        BR["Superbrute Scan"]
    end

    subgraph "CodeEntitySpace"
        AP_CLS["AutoParser base.py:AutoParser"]
        TT_FUNC["TESTERS checker.py:TESTERS"]
        BR_FUNC["find_volumes uefi.py:find_volumes"]
    end

    AP --> AP_CLS
    TT --> TT_FUNC
    BR --> BR_FUNC
```
Sources: [uefi_firmware/uefi.py:133-169]()