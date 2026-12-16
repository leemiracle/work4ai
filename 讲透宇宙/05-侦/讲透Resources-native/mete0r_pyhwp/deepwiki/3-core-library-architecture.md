<!-- source: DeepWiki mcp.deepwiki.com · repo mete0r/pyhwp · page 3 Core Library Architecture · fetched 2026-11-16 -->

# Core Library Architecture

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



## Purpose and Scope

This document describes the internal architecture of the `hwp5` core library package, explaining how its components are organized and how they work together to parse and process HWP v5 files. This page provides an architectural overview of the core library itself.

For details about the HWP file format structure, see [HWP File Format](#3.1). For the step-by-step data processing flow, see [Parsing Pipeline](#3.2). For information about command-line tools built on this library, see [Command-Line Tools](#4).

## Package Structure

The `hwp5` package is organized into several sub-packages and modules, each with distinct responsibilities:

```mermaid
graph TD
    hwp5["hwp5<br/>(main package)"]
    
    hwp5 --> filestructure["filestructure<br/>(file access)"]
    hwp5 --> recordstream["recordstream<br/>(record parsing)"]
    hwp5 --> tagids["tagids<br/>(tag identifiers)"]
    hwp5 --> dataio["dataio<br/>(I/O primitives)"]
    hwp5 --> utils["utils<br/>(utilities)"]
    
    hwp5 --> binmodel["binmodel/<br/>(binary models)"]
    binmodel --> controls["binmodel/controls/<br/>(control structures)"]
    
    hwp5 --> xmlmodel_pkg["xmlmodel<br/>(XML models)"]
    hwp5 --> xmlformat["xmlformat<br/>(XML formatting)"]
    hwp5 --> treeop["treeop<br/>(tree operations)"]
    
    hwp5 --> storage_pkg["storage/<br/>(storage layer)"]
    
    hwp5 --> transforms["transforms/<br/>(XSLT resources)"]
    
    hwp5 --> plat["plat/<br/>(platform integration)"]
    plat --> uno["plat/_uno/<br/>(UNO bridge)"]
    
    hwp5 --> proc["proc/<br/>(processing tools)"]
```

**Sources:** [setup.py:147-156](), [docs/hwp5.rst:4-62]()

## Layered Architecture

The core library implements a four-layer parsing architecture that progressively transforms HWP binary data into structured models:

```mermaid
graph TB
    subgraph Layer1["Layer 1: Storage Access"]
        olefile["olefile library<br/>(external)"]
        storage["hwp5.storage<br/>(storage abstraction)"]
        filestructure["hwp5.filestructure<br/>(HWP file structure)"]
    end
    
    subgraph Layer2["Layer 2: Decompression"]
        compressed["compressed streams<br/>(zlib -15 wbits)"]
        rawstream["raw byte streams"]
    end
    
    subgraph Layer3["Layer 3: Record Structure"]
        recordstream["hwp5.recordstream<br/>(record parser)"]
        tagids["hwp5.tagids<br/>(HWPTAG_* constants)"]
        dataio["hwp5.dataio<br/>(data I/O)"]
    end
    
    subgraph Layer4["Layer 4: Models"]
        binmodel["hwp5.binmodel<br/>(binary models)"]
        xmlmodel["hwp5.xmlmodel<br/>(XML models)"]
        xmlformat["hwp5.xmlformat<br/>(XML output)"]
        treeop["hwp5.treeop<br/>(tree manipulation)"]
    end
    
    Layer1 --> Layer2
    Layer2 --> Layer3
    Layer3 --> Layer4
```

**Sources:** [docs/hwp5.rst:4-62]()

## Core Modules

### File Structure and Storage

| Module | Purpose | Key Classes/Functions |
|--------|---------|---------------------|
| `hwp5.filestructure` | Provides high-level access to HWP file structure | `Hwp5File` class for file access |
| `hwp5.storage` | Abstracts OLE compound file storage | Storage layer interfaces |

The `filestructure` module is the entry point for opening HWP files. It wraps the storage layer to provide convenient access to internal streams like `FileHeader`, `DocInfo`, `BodyText`, and `BinData`.

**Sources:** [docs/hwp5.rst:4-7](), [setup.py:154]()

### Record Parsing

| Module | Purpose | Key Components |
|--------|---------|----------------|
| `hwp5.recordstream` | Parses the record structure from decompressed streams | Record iteration and parsing |
| `hwp5.tagids` | Defines tag ID constants | `HWPTAG_*` constants for record types |
| `hwp5.dataio` | Provides low-level data I/O operations | Struct reading/writing primitives |

The `recordstream` module reads tagged records from decompressed streams. Each record has a tag ID (from `tagids`), size, and payload. The `dataio` module handles reading typed data from byte streams.

**Sources:** [docs/hwp5.rst:9-12,34-37,39-42]()

### Binary Models

```mermaid
graph LR
    recordstream["recordstream<br/>(tag+size+payload)"]
    binmodel["binmodel<br/>(struct definitions)"]
    controls["binmodel/controls<br/>(control models)"]
    
    recordstream --> binmodel
    binmodel --> controls
    
    binmodel --> |"parse"| instances["Model Instances<br/>(Python objects)"]
```

The `hwp5.binmodel` package defines Python classes that correspond to HWP binary data structures. It includes:

- **binmodel**: Core model definitions and parsing logic
- **binmodel/controls**: Specialized models for control structures (e.g., tables, images, text boxes)

Binary models use type annotations (via `bintype`) to declaratively specify field types, sizes, and parsing rules.

**Sources:** [docs/hwp5.rst:14-17](), [setup.py:149-150]()

### XML Models

```mermaid
graph LR
    binmodel_instances["Binary Model<br/>Instances"]
    xmlmodel["hwp5.xmlmodel<br/>(event generation)"]
    xmlformat["hwp5.xmlformat<br/>(SAX formatting)"]
    treeop["hwp5.treeop<br/>(tree manipulation)"]
    
    binmodel_instances --> xmlmodel
    xmlmodel --> xmlformat
    xmlmodel --> treeop
    
    xmlformat --> xml_output["XML Output<br/>(bytes/text)"]
    treeop --> xml_trees["XML Trees<br/>(lxml)"]
```

The XML modeling layer converts binary models to XML representations:

- **xmlmodel**: Generates SAX-like events from binary models
- **xmlformat**: Formats events into XML text
- **treeop**: Provides utilities for XML tree construction and manipulation

This layer enables XSLT-based transformations for document conversion.

**Sources:** [docs/hwp5.rst:19-27,54-57]()

## Data Flow

The following diagram shows how data flows through the architecture when processing an HWP file:

```mermaid
graph TD
    hwp_file["HWP v5 File<br/>(OLE compound)"]
    
    hwp_file --> filestructure["hwp5.filestructure<br/>Hwp5File class"]
    
    filestructure --> streams["Internal Streams<br/>FileHeader, DocInfo, BodyText"]
    
    streams --> decompress["Decompression<br/>(zlib wbits=-15)"]
    
    decompress --> recordstream["hwp5.recordstream<br/>Record iteration"]
    
    recordstream --> records["Tagged Records<br/>HWPTAG_* + payload"]
    
    records --> choice{Processing Path}
    
    choice --> |"Binary"| binmodel["hwp5.binmodel<br/>Model parsing"]
    choice --> |"XML"| xmlmodel["hwp5.xmlmodel<br/>Event generation"]
    
    binmodel --> python_objects["Python Objects<br/>(structured data)"]
    
    xmlmodel --> xml_events["SAX Events"]
    
    xml_events --> xmlformat["hwp5.xmlformat<br/>XML serialization"]
    
    xmlformat --> xml_doc["XML Document"]
    
    xml_doc --> xslt["XSLT Transform<br/>(hwp5.transforms)"]
    
    xslt --> output["Output Formats<br/>ODT, HTML, TXT"]
```

**Sources:** [docs/hwp5.rst:1-62](), [setup.py:147-156]()

## Component Interactions

The following table summarizes how the major components interact:

| Component | Depends On | Consumed By | Primary Role |
|-----------|-----------|-------------|--------------|
| `filestructure` | `storage` | User code, proc tools | HWP file access |
| `storage` | `olefile` | `filestructure` | OLE abstraction |
| `recordstream` | `dataio`, `tagids` | `binmodel`, `xmlmodel` | Record parsing |
| `dataio` | Standard library | `recordstream`, `binmodel` | Binary I/O |
| `tagids` | None | `recordstream`, `binmodel` | Tag constants |
| `binmodel` | `recordstream`, `dataio` | User code, proc tools | Structure parsing |
| `xmlmodel` | `binmodel` | Converters | XML generation |
| `xmlformat` | `xmlmodel` | Converters | XML serialization |
| `treeop` | `lxml` | `xmlmodel`, converters | Tree utilities |
| `transforms` | None | Converters | XSLT resources |

**Sources:** [docs/hwp5.rst:1-62](), [setup.py:147-156]()

## Platform Integration

```mermaid
graph LR
    plat["hwp5.plat<br/>(platform module)"]
    uno["hwp5.plat._uno<br/>(UNO bridge)"]
    
    plat --> uno
    
    uno --> libreoffice["LibreOffice<br/>via UNO"]
```

The `hwp5.plat` package provides platform-specific integrations:

- **plat**: Platform detection and abstraction
- **plat/_uno**: Bridge to LibreOffice/OpenOffice via Universal Network Objects (UNO)

These modules enable the LibreOffice extension functionality.

**Sources:** [docs/hwp5.rst:44-47](), [setup.py:151-152]()

## Processing Tools

The `hwp5.proc` package contains implementation code for command-line processing tools:

```mermaid
graph TD
    proc["hwp5.proc<br/>(processing implementations)"]
    
    proc --> hwp5proc["hwp5proc CLI<br/>(analysis tool)"]
    proc --> converters["Conversion Tools<br/>hwp5odt, hwp5html, hwp5txt"]
    proc --> viewer["hwp5view<br/>(document viewer)"]
```

While the main command-line entry points are defined in [setup.py:180-189](), the actual implementation logic resides in the `proc` package.

**Sources:** [setup.py:153,180-189]()

## Design Principles

The architecture follows these key principles:

1. **Layered Processing**: Each layer builds on the previous layer, enabling progressive refinement of data
2. **Separation of Concerns**: Storage, parsing, modeling, and output are cleanly separated
3. **Multiple Output Paths**: Binary models and XML models serve different use cases
4. **Extensibility**: Platform-specific code is isolated in `plat`, and control structures are in separate sub-packages

For detailed information about each layer:
- Storage and file access: see [Storage Layer](#3.5)
- Decompression: see [Compression Handling](#3.6)
- Record parsing: see [Parsing Pipeline](#3.2)
- Binary structures: see [Binary Models](#3.3)
- XML generation: see [XML Models and Tree Operations](#3.4)

**Sources:** [setup.py:147-156](), [docs/hwp5.rst:1-62]()

---

