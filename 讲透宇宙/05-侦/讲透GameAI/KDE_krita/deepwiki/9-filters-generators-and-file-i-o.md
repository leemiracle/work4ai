<!-- source: DeepWiki mcp.deepwiki.com · repo KDE/krita · page 9 Filters, Generators, and File I/O · fetched 2026-11-12 -->

# Filters, Generators, and File I/O

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CMakeLists.txt
- KoConfig.h.cmake

</details>



This section covers Krita's capabilities for processing image data through filters, generating content via fill layers, and the extensive framework for importing and exporting various file formats. These systems are modular, relying on a plugin-based architecture to extend Krita's core functionality.

## Filters and Generators

Krita provides a robust system for non-destructive and destructive image manipulation. This is built around the `KisFilter` and `KisGenerator` abstractions. Filters process existing pixel data (e.g., blurring, color adjustment), while generators create new data based on parameters (e.g., noise, gradients, or SeExpr scripts).

The management of these processors is handled by registries:
*   **`KisFilterRegistry`**: Acts as a singleton to manage all available filter plugins [libs/image/filter/kis_filter_registry.h:34-36]().
*   **`KisGeneratorRegistry`**: Manages all generator plugins used primarily by fill layers [libs/image/generator/kis_generator_registry.h:34-36]().

### Filter Application and Configuration
Filters use `KisFilterConfiguration` to store their parameters, allowing settings to be serialized and reused in filter layers or masks [libs/image/filter/kis_filter_configuration.h:42-45](). When a filter is applied to the image, Krita often uses a `KisProcessingApplicator`, which handles the multi-threaded application of the filter as an undoable stroke [libs/image/kis_processing_applicator.h:49-52]().

For details on the filter catalog and generator types, see **[Filters and Generators](#9.1)**.

### Filter System Architecture
The following diagram illustrates the relationship between the filter registry and the application of a filter to an image.

**Filter Entity Map**
```mermaid
graph TD
    subgraph "Registry Space"
        Registry["KisFilterRegistry"] -- "manages" --> Filter["KisFilter"]
    end

    subgraph "Configuration Space"
        Filter -- "creates" --> Config["KisFilterConfiguration"]
    end

    subgraph "Execution Space"
        Applicator["KisProcessingApplicator"] -- "executes" --> Stroke["KisFilterProcessingCommand"]
        Stroke -- "uses" --> Filter
        Stroke -- "reads" --> Config
        Applicator -- "modifies" --> Image["KisImage"]
    end

    style Registry stroke-dasharray: 5 5
    style Config stroke-dasharray: 5 5
```
**Sources:** [libs/image/filter/kis_filter_registry.h:34-40](), [libs/image/filter/kis_filter_configuration.h:42-50](), [libs/image/kis_processing_applicator.h:49-60]()

---

## File I/O and Import/Export Framework

Krita's file I/O system is designed to handle a vast array of raster and vector formats. The core of this system is the `KisImportExportManager`, which coordinates the conversion between on-disk files and the internal `KisDocument` structure [libs/ui/input/kis_import_export_manager.h:43-45]().

### The Import/Export Pipeline
Every supported file format is implemented as a plugin inheriting from `KisImportExportFilter` [libs/libkis/ImportExportFilter.h:23-25](). These filters are responsible for:
1.  **Decoding**: Converting file data into Krita's internal `KisImage` and `KisNode` structures.
2.  **Encoding**: Serializing the Krita document into the target format.
3.  **Metadata**: Handling Exif, IPTC, and XMP data via Krita's metadata framework.
4.  **Color Management**: Ensuring profiles are correctly embedded or converted during I/O.

### Native Format (KRA)
Krita's native format, `.kra`, is handled specially. It is essentially a ZIP archive containing XML for structure and tiled binary data for pixel information. This is managed through `KisKraLoader` and `KisKraSaver` [libs/ui/kis_kra_loader.h:35-37]().

For details on specific format support (PSD, TIFF, EXR, etc.) and the filter chain, see **[File Format Support](#9.2)**.

### File I/O Class Relationship
This diagram shows how a file on disk is transformed into a Krita Document.

**File I/O Entity Map**
```mermaid
graph LR
    File["File on Disk"] -- "Path/Mime" --> Manager["KisImportExportManager"]
    Manager -- "finds" --> Filter["KisImportExportFilter"]
    
    subgraph "Filter Implementation"
        Filter -- "populates" --> Doc["KisDocument"]
        Doc -- "contains" --> Image["KisImage"]
    end

    subgraph "Specialized Handlers"
        Filter -- "if .kra" --> KraLoader["KisKraLoader"]
        Filter -- "if .psd" --> PsdLoader["PsdImport"]
    end
```
**Sources:** [libs/ui/input/kis_import_export_manager.h:43-55](), [libs/ui/kis_kra_loader.h:35-45](), [libs/libkis/ImportExportFilter.h:23-30]()

| Component | Responsibility | Key Class |
| :--- | :--- | :--- |
| **Manager** | Orchestrates the import/export process and UI dialogs | `KisImportExportManager` |
| **Filter Base** | Interface for all file format plugins | `KisImportExportFilter` |
| **Native I/O** | Handles the `.kra` and `.krz` archive formats | `KisKraLoader` / `KisKraSaver` |
| **Metadata** | Manages embedding/extracting image metadata | `KisMetadata` |

**Sources:** [libs/ui/input/kis_import_export_manager.h:43-45](), [libs/libkis/ImportExportFilter.h:23-25](), [libs/ui/kis_kra_loader.h:35-37]()

---

