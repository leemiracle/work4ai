<!-- source: DeepWiki mcp.deepwiki.com · repo theopolis/uefi-firmware-parser · page 2 Core Object Model · fetched 2026-11-16 -->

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

