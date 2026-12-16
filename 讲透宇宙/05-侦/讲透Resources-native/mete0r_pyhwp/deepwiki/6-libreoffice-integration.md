<!-- source: DeepWiki mcp.deepwiki.com · repo mete0r/pyhwp · page 6 LibreOffice Integration · fetched 2026-11-16 -->

# LibreOffice Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [misc/test-in-lo.py](misc/test-in-lo.py)
- [oxt/Addons.xcu](oxt/Addons.xcu)
- [oxt/Filter.xcu](oxt/Filter.xcu)
- [oxt/META-INF/manifest.xml](oxt/META-INF/manifest.xml)
- [oxt/Makefile](oxt/Makefile)
- [oxt/Types.xcu](oxt/Types.xcu)
- [oxt/description.xml](oxt/description.xml)
- [oxt/doc/references.txt](oxt/doc/references.txt)
- [pyhwp_uno/hwp5_uno/tests/__init__.py](pyhwp_uno/hwp5_uno/tests/__init__.py)
- [pyhwp_uno/setup.py](pyhwp_uno/setup.py)

</details>



This document describes the integration of pyhwp with LibreOffice and OpenOffice via the `hwp5.oxt` extension. It covers the architecture, configuration, and build process of the extension, as well as its role in enabling HWP v5 document import into LibreOffice Writer. The focus is on the technical structure and code artifacts that implement this integration.

For details on the XSLT-based document conversion pipeline, see [XSLT Conversion System](#5). For information about the UNO (Universal Network Objects) integration and Python UNO bridge, see [UNO Integration](#6.3).

---

## Purpose and Scope

This page documents:

- The structure and configuration of the `hwp5.oxt` LibreOffice extension.
- How type detection and import filtering are registered and implemented.
- The build and installation process for the extension.
- The mapping between pyhwp code entities and LibreOffice extension components.

It does **not** cover the internal parsing pipeline of HWP files (see [Parsing Pipeline](#3.2)), nor the details of the XSLT conversion system (see [XSLT Conversion System](#5)).

---

## Overview of LibreOffice Integration

The `hwp5.oxt` extension allows LibreOffice Writer to recognize and import HWP v5 documents. It does this by registering a new document type and import filter, and by providing the necessary configuration and Python UNO components to bridge pyhwp's conversion capabilities into the LibreOffice environment.

### Diagram: High-Level Integration Flow

```mermaid
flowchart TB
    subgraph "LibreOffice"
        A["TypeDetection (Types.xcu)"]
        B["Filter (Filter.xcu)"]
        C["UNO Service: hwp5.Detector"]
        D["UNO Service: hwp5.Importer"]
        E["Writer (com.sun.star.text.TextDocument)"]
    end
    subgraph "pyhwp"
        F["pyhwp core library"]
        G["hwp5odt converter"]
    end
    A --> C
    B --> D
    C --> D
    D --> G
    G --> F
    D --> E
```
**Sources:**  
[oxt/Types.xcu:1-22](), [oxt/Filter.xcu:1-19](), [oxt/META-INF/manifest.xml:1-11](), [oxt/description.xml:1-38]()

---

## Extension Structure and Configuration

The `hwp5.oxt` extension is a package containing configuration files, UNO service definitions, and Python code. Its main components are:

| File/Directory         | Purpose                                                      |
|-----------------------|--------------------------------------------------------------|
| `Types.xcu`           | Registers the HWP v5 document type and associates it with the `.hwp` extension and MIME type. |
| `Filter.xcu`          | Registers the import filter and links it to the HWP v5 type. |
| `META-INF/manifest.xml` | Declares the extension's configuration and Python components. |
| `description.xml`     | Provides metadata, version, and display information for the extension. |
| `components.py`       | (Not shown here) Implements UNO services for type detection and import. |
| `Addons.xcu`          | (Optional) Adds menu entries or UI elements.                 |

### Table: Key Configuration Properties

| File         | Property            | Value / Description                                 |
|--------------|---------------------|-----------------------------------------------------|
| Types.xcu    | Extensions          | `hwp`                                               |
| Types.xcu    | MediaType           | `application/x-hwp`                                 |
| Types.xcu    | DetectService       | `hwp5.Detector`                                     |
| Types.xcu    | PreferredFilter     | `hwp5`                                              |
| Filter.xcu   | FilterService       | `hwp5.Importer`                                     |
| Filter.xcu   | DocumentService     | `com.sun.star.text.TextDocument`                    |
| Filter.xcu   | Flags               | `IMPORT ALIEN 3RDPARTYFILTER`                       |

**Sources:**  
[oxt/Types.xcu:1-22](), [oxt/Filter.xcu:1-19](), [oxt/META-INF/manifest.xml:1-11](), [oxt/description.xml:1-38](), [oxt/Addons.xcu:1-40]()

---

## Type Detection and Import Filter Registration

LibreOffice uses XML configuration files to register new document types and filters. The following files are central to this process:

- **Types.xcu**: Defines the HWP v5 type, associates it with `.hwp` files, and specifies the detection service (`hwp5.Detector`).
- **Filter.xcu**: Registers the import filter (`hwp5.Importer`) and links it to the HWP v5 type.

### Diagram: Configuration File Relationships

```mermaid
graph TD
    TypesXCU["Types.xcu [hwp5 Type]"]
    FilterXCU["Filter.xcu [hwp5 Filter]"]
    Manifest["META-INF/manifest.xml"]
    Description["description.xml"]
    Components["components.py"]
    UNO_Detector["hwp5.Detector (UNO Service)"]
    UNO_Importer["hwp5.Importer (UNO Service)"]

    TypesXCU --> UNO_Detector
    FilterXCU --> UNO_Importer
    Manifest --> Components
    Description --> Manifest
    UNO_Importer --> UNO_Detector
```
**Sources:**  
[oxt/Types.xcu:1-22](), [oxt/Filter.xcu:1-19](), [oxt/META-INF/manifest.xml:1-11](), [oxt/description.xml:1-38]()

---

## Build and Installation Process

The extension is built and installed using a Makefile and the `unopkg` tool provided by LibreOffice. The process involves packaging the extension, validating it, and installing it into the user's LibreOffice environment.

### Build Steps

1. **Build the OXT Package**:  
   The Makefile target invokes `../bin/oxt-build` to create the `.oxt` file.

2. **Validate the Extension**:  
   `unopkg validate -v hwp5.oxt` checks the extension for correctness.

3. **Install the Extension**:  
   `unopkg add -v -s hwp5.oxt` installs the extension system-wide.

4. **Uninstall/Reinstall**:  
   The Makefile provides targets for uninstalling and reinstalling the extension.

### Table: Makefile Targets

| Target      | Command                                      | Description                        |
|-------------|----------------------------------------------|------------------------------------|
| (default)   | `../bin/oxt-build`                           | Build the OXT package              |
| validate    | `unopkg validate -v hwp5.oxt`                | Validate the extension             |
| install     | `unopkg add -v -s hwp5.oxt`                  | Install the extension              |
| uninstall   | `unopkg remove -f hwp5.oxt`                  | Uninstall the extension            |
| reinstall   | Uninstall then install                       | Reinstall the extension            |
| clean       | Remove built OXT package                     | Clean build artifacts              |

**Sources:**  
[oxt/Makefile:1-22]()

---

## Mapping: pyhwp Entities to LibreOffice Extension Components

The following diagram shows how pyhwp code entities are mapped to LibreOffice extension components and UNO services.

### Diagram: Code Entity Mapping

```mermaid
flowchart LR
    subgraph "LibreOffice Extension (hwp5.oxt)"
        A["Types.xcu [hwp5 Type]"]
        B["Filter.xcu [hwp5 Filter]"]
        C["components.py"]
        D["hwp5.Detector (UNO Service)"]
        E["hwp5.Importer (UNO Service)"]
    end
    subgraph "pyhwp"
        F["pyhwp.hwp5odt (converter)"]
        G["pyhwp core library"]
    end
    D -- "Type detection" --> E
    E -- "Calls" --> F
    F -- "Uses" --> G
```
**Sources:**  
[oxt/Types.xcu:1-22](), [oxt/Filter.xcu:1-19](), [oxt/META-INF/manifest.xml:1-11]()

---

## Extension Metadata and Compatibility

The extension metadata is defined in `description.xml`. It specifies the extension identifier, version, display names (in English and Korean), supported platforms, and LibreOffice version compatibility.

### Table: Metadata Fields

| Field                | Value                                  |
|----------------------|----------------------------------------|
| Identifier           | `hwp5.oxt`                             |
| Version              | `0.1b1`                                |
| Display Name (en)    | `HWP Document Format v5 Filter`         |
| Display Name (ko)    | `HWP 문서 포맷 (버젼 5) 필터`           |
| Platform             | `all`                                  |
| Min LibreOffice Ver. | `3.3`                                  |
| Max LibreOffice Ver. | `3.6`                                  |
| Publisher            | `mete0r`                               |

**Sources:**  
[oxt/description.xml:1-38]()

---

## References and Further Reading

The file `oxt/doc/references.txt` contains references to relevant LibreOffice and OpenOffice documentation, including filter configuration, type detection, and the document loading process. This is useful for developers extending or debugging the integration.

**Sources:**  
[oxt/doc/references.txt:1-277]()

---

## Summary

The `hwp5.oxt` extension enables LibreOffice to recognize and import HWP v5 documents by registering new document types and import filters, and by bridging pyhwp's conversion logic into the LibreOffice environment via UNO services. The extension is built and installed using standard LibreOffice tools, and its configuration is defined in a set of XML files and Python components.

---

**Sources for this page:**  
[oxt/Types.xcu:1-22](), [oxt/Filter.xcu:1-19](), [oxt/META-INF/manifest.xml:1-11](), [oxt/description.xml:1-38](), [oxt/Makefile:1-22](), [oxt/Addons.xcu:1-40](), [oxt/doc/references.txt:1-277]()

---

