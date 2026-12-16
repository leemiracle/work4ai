<!-- source: DeepWiki mcp.deepwiki.com · repo Storyyeller/Krakatau · page 4 File Format Support · fetched 2026-11-16 -->

# File Format Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/file_input_util.rs](src/file_input_util.rs)
- [src/file_output_util.rs](src/file_output_util.rs)

</details>



This document covers Krakatau's file input/output system, including supported file formats, format detection, archive handling, and output generation. The file format support system provides a unified interface for reading from and writing to various Java-related file types.

For information about the assembly language syntax used in `.j` files, see [Assembly Language Specification](#5). For details about the command-line interface that uses these file operations, see [Command Line Interface](#3.3).

## Overview

Krakatau supports reading from and writing to multiple file formats commonly used in Java development:

| Format | Extension | Input Support | Output Support | Description |
|--------|-----------|---------------|----------------|-------------|
| Java Class Files | `.class` | ✓ | ✓ | Compiled Java bytecode |
| Java Archives | `.jar` | ✓ | ✓ | ZIP archives containing class files |
| ZIP Archives | `.zip` | ✓ | ✓ | General ZIP archives |
| Assembly Files | `.j` | ✓ | ✓ | Krakatau assembly language |

The file format support system consists of two main components:
- **Input processing** via `read_files` function in [src/file_input_util.rs]()
- **Output processing** via `Writer` enum in [src/file_output_util.rs]()

## Input File Processing

### File Format Detection and Reading

The input system uses extension-based detection to determine how to process files:

```mermaid
flowchart TD
    A["read_files()"] --> B["Extension Detection"]
    B --> C{".class or .j?"}
    B --> D{".jar or .zip?"}
    
    C -->|Yes| E["Direct File Read"]
    D -->|Yes| F["ZIP Archive Processing"]
    
    E --> G["fs::read()"]
    F --> H["ZipArchive::new()"]
    
    H --> I["Iterate entries"]
    I --> J["Filter by extension"]
    J --> K["file.read_to_end()"]
    
    G --> L["Callback with data"]
    K --> L
    
    B --> M{Other extension}
    M --> N["Error: Unsupported"]
```

Sources: [src/file_input_util.rs:9-45]()

### Archive Entry Processing

When processing ZIP or JAR archives, the system:

1. Opens the archive using `zip::ZipArchive`
2. Iterates through all entries using `zip.len()`
3. Filters entries by target extension
4. Reads matching entries into memory
5. Calls the provided callback with entry name and data

The archive processing logic handles both JAR files (which are ZIP archives) and regular ZIP files identically. Directory entries (ending with '/') are automatically skipped during filtering.

Sources: [src/file_input_util.rs:19-43]()

## Output File Processing

### Writer Architecture

The output system uses a unified `Writer` enum that handles different output modes:

```mermaid
classDiagram
    class Writer {
        <<enumeration>>
        Dir(PathBuf)
        Jar(&Path, ZipWriter)
        Merged(&Path, File)
        Single(&Path, File, bool)
        +new(path) Writer
        +write(name, data) Result
    }
    
    class OutputModes {
        Directory Output
        Archive Creation
        Single File Output
        Merged Assembly Output
    }
    
    Writer --> OutputModes
    
    note for Writer : "Extension-based mode selection:\n.jar/.zip -> Jar\n.j -> Merged\n.class -> Single\ndirectory -> Dir"
```

Sources: [src/file_output_util.rs:11-44]()

### Output Mode Selection

The `Writer::new()` function determines the output mode based on the target path:

- **Directory**: If the path is an existing directory, creates individual files within it
- **JAR/ZIP Archive**: For `.jar` or `.zip` extensions, creates a ZIP archive
- **Merged Assembly**: For `.j` extension, writes all content to a single assembly file
- **Single Class**: For `.class` extension, writes exactly one class file

Sources: [src/file_output_util.rs:18-44]()

### Writing Operations

The `write()` method handles different output scenarios:

| Output Mode | Behavior | Error Conditions |
|-------------|----------|------------------|
| Dir | Creates subdirectories as needed, writes individual files | Path traversal protection |
| Jar | Adds entries to ZIP archive with no compression | Requires valid entry name |
| Merged | Appends all data to single file | None |
| Single | Writes one file only | Error on multiple writes |

The system includes safety checks such as path traversal protection (`name.contains("..")`) and prevents multiple writes to single-file outputs.

Sources: [src/file_output_util.rs:46-89]()

## Archive Processing Details

### ZIP Archive Reading

Archive reading uses the `zip` crate to handle both JAR and ZIP files:

```mermaid
sequenceDiagram
    participant C as "Calling Code"
    participant R as "read_files()"
    participant Z as "ZipArchive"
    participant CB as "Callback"
    
    C->>R: read_files(path, ext, callback)
    R->>R: Detect .jar/.zip extension
    R->>Z: ZipArchive::new(file)
    
    loop For each archive entry
        R->>Z: zip.by_index(i)
        R->>R: Check if name ends with target extension
        alt Extension matches
            R->>Z: file.read_to_end(&mut buffer)
            R->>CB: callback(name, data)
        end
    end
```

Sources: [src/file_input_util.rs:19-40]()

### ZIP Archive Writing

Archive creation uses `zip::ZipWriter` with specific configuration:

- **Compression**: `CompressionMethod::Stored` (no compression)
- **Timestamp**: `zip::DateTime::default()` for reproducible builds
- **File options**: Default permissions and attributes

This configuration ensures fast processing and deterministic output for build systems.

Sources: [src/file_output_util.rs:67-73]()

## Integration with Core Components

The file format support system integrates with Krakatau's core processing components:

```mermaid
graph LR
    subgraph "Input Processing"
        A["read_files()"]
        B["Extension Detection"]
        C["Archive Processing"]
    end
    
    subgraph "Core Components"
        D["Disassembler"]
        E["Assembler"]
        F["Class File Parser"]
    end
    
    subgraph "Output Processing"
        G["Writer enum"]
        H["Format Selection"]
        I["File Generation"]
    end
    
    A --> B
    B --> C
    C --> D
    C --> E
    
    D --> F
    E --> F
    
    D --> G
    E --> G
    G --> H
    H --> I
```

Sources: [src/file_input_util.rs](), [src/file_output_util.rs]()

The file I/O system serves as the bridge between external file formats and Krakatau's internal processing logic. Both the disassembler and assembler components rely on this system for consistent file handling across different input and output scenarios.

---

