<!-- source: DeepWiki mcp.deepwiki.com · repo mete0r/pyhwp · page 8 API Reference · fetched 2026-11-16 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MANIFEST.in](MANIFEST.in)
- [classifiers.txt](classifiers.txt)
- [docs/.gitignore](docs/.gitignore)
- [docs/converters.rst](docs/converters.rst)
- [docs/hwp5.rst](docs/hwp5.rst)
- [docs/intro.rst](docs/intro.rst)
- [docs/static/.gitignore](docs/static/.gitignore)
- [docs/templates/.gitignore](docs/templates/.gitignore)
- [ez_setup.py](ez_setup.py)
- [samples/tabdef.hwp](samples/tabdef.hwp)
- [samples/textbox.hwp](samples/textbox.hwp)
- [setup.py](setup.py)

</details>



This document provides a comprehensive reference to the public API of the pyhwp library, focusing on the modules, classes, and functions available for programmatic use. It is intended for developers who wish to use pyhwp as a library for parsing, analyzing, or converting HWP v5 documents.

- For architectural overviews and internal design, see [Core Library Architecture](#3).
- For command-line tool usage, see [Command-Line Tools](#4).
- For details on the binary and XML model systems, see [Binary Models](#3.3) and [XML Models and Tree Operations](#3.4).

---

## Purpose and Scope

This page documents the main modules and APIs exposed by the pyhwp library, including:

- Core modules for file structure and record parsing
- Binary and XML model APIs
- Storage and data I/O abstractions
- Utility modules and tag identifiers

It does **not** cover command-line interface usage, XSLT conversion details, or build/test infrastructure. For those, refer to the appropriate sections in the documentation.

---

## System Overview: pyhwp API Surface

The following diagram maps the main API modules to their roles in the HWP document processing pipeline.

### Diagram: "pyhwp API Modules and Their Roles"

```mermaid
flowchart TD
    subgraph "HWP File Input"
        HWPFile["HWP v5 File"]
    end

    subgraph "Core Parsing"
        filestructure["hwp5.filestructure"]
        recordstream["hwp5.recordstream"]
        tagids["hwp5.tagids"]
    end

    subgraph "Model Layers"
        binmodel["hwp5.binmodel"]
        bintype["hwp5.bintype"]
        xmlmodel["hwp5.xmlmodel"]
        xmlformat["hwp5.xmlformat"]
        treeop["hwp5.treeop"]
    end

    subgraph "Storage & I/O"
        storage["hwp5.storage"]
        dataio["hwp5.dataio"]
    end

    subgraph "Utilities"
        utils["hwp5.utils"]
    end

    HWPFile --> storage
    storage --> filestructure
    filestructure --> recordstream
    recordstream --> tagids
    recordstream --> binmodel
    binmodel --> bintype
    binmodel --> xmlmodel
    xmlmodel --> xmlformat
    xmlmodel --> treeop
    filestructure --> dataio
    dataio --> binmodel
    dataio --> xmlmodel
    filestructure --> utils
```

**Sources:**  
- [docs/hwp5.rst:1-63]()
- [setup.py:147-156]()

---

## 1. Core Modules

The core modules provide the foundational APIs for parsing and representing the structure of HWP files.

| Module                | Description                                      |
|-----------------------|--------------------------------------------------|
| `hwp5.filestructure`  | High-level file structure and document interface |
| `hwp5.recordstream`   | Record stream parsing (tag, size, payload)       |
| `hwp5.tagids`         | Tag identifier constants (HWPTAG_*)              |
| `hwp5.utils`          | General utility functions                        |

### Diagram: "Core Module Relationships"

```mermaid
flowchart LR
    filestructure["hwp5.filestructure"] --> recordstream["hwp5.recordstream"]
    recordstream --> tagids["hwp5.tagids"]
    filestructure --> utils["hwp5.utils"]
```

**Sources:**  
- [docs/hwp5.rst:4-13]()

---

## 2. Binary Model API

The binary model API provides classes and functions for representing and manipulating the binary structures found in HWP files.

| Module                | Description                                      |
|-----------------------|--------------------------------------------------|
| `hwp5.binmodel`       | Binary model classes for HWP records             |
| `hwp5.bintype`        | Type definitions for binary fields               |

- Use these modules to access low-level document structures, such as paragraphs, sections, and controls, as Python objects.

**Sources:**  
- [docs/hwp5.rst:14-18]()

---

## 3. XML Model API

The XML model API enables conversion of HWP document structures into XML trees for further processing or transformation.

| Module                | Description                                      |
|-----------------------|--------------------------------------------------|
| `hwp5.xmlmodel`       | XML model builder for HWP documents              |
| `hwp5.xmlformat`      | XML formatting utilities                        |
| `hwp5.treeop`         | Tree manipulation operations for XML             |

- These modules are used internally for format conversion (e.g., to ODT, HTML) and for exposing document structure in a standard XML form.

**Sources:**  
- [docs/hwp5.rst:19-28]()

---

## 4. Storage API

The storage API abstracts access to the OLE compound file format used by HWP v5 documents.

| Module                | Description                                      |
|-----------------------|--------------------------------------------------|
| `hwp5.storage`        | OLE storage abstraction and stream access        |

- This module provides a uniform interface for reading internal streams (e.g., `FileHeader`, `DocInfo`, `BodyText`, `BinData`) from HWP files.

**Sources:**  
- [docs/hwp5.rst:29-33]()

---

## 5. Data I/O API

The data I/O API provides functions for reading and writing HWP data structures, supporting both binary and XML models.

| Module                | Description                                      |
|-----------------------|--------------------------------------------------|
| `hwp5.dataio`         | Data input/output for HWP structures             |

- Use this module to serialize or deserialize document components.

**Sources:**  
- [docs/hwp5.rst:34-38]()

---

## 6. Tag Identifiers

The tag identifier module defines constants for all known HWP record types.

| Module                | Description                                      |
|-----------------------|--------------------------------------------------|
| `hwp5.tagids`         | HWPTAG_* constants for record identification     |

- These constants are used throughout the parsing pipeline to identify and dispatch record types.

**Sources:**  
- [docs/hwp5.rst:39-43]()

---

## 7. Platform and Import Helpers

Additional modules provide platform abstraction and import utilities.

| Module                | Description                                      |
|-----------------------|--------------------------------------------------|
| `hwp5.plat`           | Platform-specific utilities                      |
| `hwp5.importhelper`   | Import helper functions                          |

**Sources:**  
- [docs/hwp5.rst:44-53]()

---

## 8. Utility Modules

General-purpose utilities for string handling, encoding, and other common tasks.

| Module                | Description                                      |
|-----------------------|--------------------------------------------------|
| `hwp5.utils`          | Utility functions used across the codebase       |

**Sources:**  
- [docs/hwp5.rst:59-63]()

---

## 9. API Module-to-Code Mapping

The following diagram bridges the natural language system names to their corresponding code modules and main classes/functions.

### Diagram: "API System Names to Code Entities"

```mermaid
flowchart TD
    "HWPFileStructure"["hwp5.filestructure"]
    "RecordStream"["hwp5.recordstream"]
    "TagIDs"["hwp5.tagids"]
    "BinaryModel"["hwp5.binmodel"]
    "BinaryType"["hwp5.bintype"]
    "XMLModel"["hwp5.xmlmodel"]
    "XMLFormat"["hwp5.xmlformat"]
    "TreeOp"["hwp5.treeop"]
    "Storage"["hwp5.storage"]
    "DataIO"["hwp5.dataio"]
    "Utils"["hwp5.utils"]

    "HWPFileStructure" --> "RecordStream"
    "RecordStream" --> "TagIDs"
    "RecordStream" --> "BinaryModel"
    "BinaryModel" --> "BinaryType"
    "BinaryModel" --> "XMLModel"
    "XMLModel" --> "XMLFormat"
    "XMLModel" --> "TreeOp"
    "HWPFileStructure" --> "Storage"
    "HWPFileStructure" --> "DataIO"
    "HWPFileStructure" --> "Utils"
```

**Sources:**  
- [docs/hwp5.rst:1-63]()

---

## 10. Package Structure

The following table summarizes the main packages and subpackages as defined in the distribution.

| Package/Subpackage                | Purpose                                 |
|-----------------------------------|-----------------------------------------|
| `hwp5`                            | Top-level package                       |
| `hwp5.binmodel`                   | Binary model classes                    |
| `hwp5.binmodel.controls`          | Control-specific binary models          |
| `hwp5.plat`                       | Platform abstraction                    |
| `hwp5.plat._uno`                  | UNO integration (LibreOffice)           |
| `hwp5.proc`                       | Processing utilities                    |
| `hwp5.storage`                    | Storage abstraction                     |
| `hwp5.transforms`                 | Transformation utilities                |

**Sources:**  
- [setup.py:147-156]()

---

## 11. Entry Points and Usage

The following entry points are provided for command-line tools, but the underlying modules can also be imported and used directly in Python code.

| Entry Point      | Module/Function                | Description                |
|------------------|-------------------------------|----------------------------|
| `hwp5proc`       | `hwp5.hwp5proc:main`          | Document analysis CLI      |
| `hwp5odt`        | `hwp5.hwp5odt:main`           | ODT conversion CLI         |
| `hwp5txt`        | `hwp5.hwp5txt:main`           | Text extraction CLI        |
| `hwp5html`       | `hwp5.hwp5html:main`          | HTML conversion CLI        |
| `hwp5view`       | `hwp5.hwp5view:main`          | Document viewer CLI        |
| `hwp5spec`       | `hwp5.binspec:main`           | Binary spec utility        |

**Sources:**  
- [setup.py:180-189]()

---

## 12. Further Reading

- For details on the parsing pipeline and how these modules interact, see [Parsing Pipeline](#3.2).
- For binary model details, see [Binary Model API](#8.2).
- For XML model details, see [XML Model API](#8.3).
- For storage abstraction, see [Storage API](#8.4).
- For data I/O, see [Data I/O API](#8.5).

---

**End of API Reference**

---

