<!-- source: DeepWiki mcp.deepwiki.com · repo electron/asar · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.releaserc.json](.releaserc.json)
- [README.md](README.md)
- [package.json](package.json)

</details>



The `@electron/asar` library provides tools for creating and managing ASAR (Atom Shell ARchive) files, a simple archive format designed specifically for Electron applications. This overview introduces the ASAR format, its purpose, core architecture, and typical use cases. For more detailed information about the file format structure and integrity verification, see [ASAR Archive Format](#2). For details on the internal architecture, see [Core Architecture](#3).

## Purpose and Key Features

ASAR is an archive format that concatenates files without compression while still enabling random access to the contents. This makes it ideal for packaging Electron applications, as it allows the application to read files directly from the archive without needing to extract the entire contents.

Key features include:
- Random access to files within the archive
- JSON-based metadata for file information
- Simple parser implementation
- No compression (files are stored as-is)
- Support for file integrity verification
- Special handling for executables and symlinks

```mermaid
graph TD
    subgraph "ASAR in Electron Ecosystem"
        AppSource["Application Source<br>JS, HTML, CSS, assets"] -- "asar pack" --> AsarArchive["app.asar<br>ASAR Archive"]
        
        ElectronApp["Electron Application"] -- "Contains" --> AsarArchive
        ElectronApp -- "Contains" --> ElectronRuntime["Electron Runtime"]
        
        ElectronRuntime -- "Reads through" --> AsarVirtualFS["ASAR Virtual Filesystem"]
        AsarVirtualFS -- "Random access to" --> AsarArchive
        
        User["End User"] -- "Runs" --> ElectronApp
        Developer["Developer"] -- "Creates" --> AppSource
    end
```

Sources: [README.md:6-13](), [package.json:2-3]()

## System Architecture

The ASAR library provides both a command line interface and a programmatic API for creating, inspecting, and extracting ASAR archives. The architecture consists of several key components that work together to provide the ASAR functionality.

```mermaid
graph TD
    subgraph "User Interfaces"
        CLI["Command Line Interface<br>bin/asar.js"]
        API["Programmatic API<br>lib/asar.js"]
    end
    
    subgraph "Core Components"
        AsarCore["ASAR Core<br>src/asar.ts"]
        Filesystem["Filesystem<br>src/filesystem.ts"]
        CrawlFS["Filesystem Crawler<br>src/crawlfs.ts"]
        Disk["Disk Operations<br>src/disk.ts"]
        Integrity["Integrity Verification<br>src/integrity.ts"]
    end
    
    subgraph "Utilities"
        WrappedFS["Wrapped FS<br>src/wrapped-fs.ts"]
        Pickle["Pickle Serialization<br>lib/pickle.js"]
    end
    
    CLI --> AsarCore
    API --> AsarCore
    
    AsarCore --> Filesystem
    AsarCore --> CrawlFS
    AsarCore --> Integrity
    
    Filesystem --> Disk
    Disk --> WrappedFS
    CrawlFS --> WrappedFS
    Disk --> Pickle
```

Sources: [package.json:5-9](), [README.md:15-118]()

### Key Components

| Component | Description | File Path |
|-----------|-------------|-----------|
| Command Line Interface | Provides CLI commands for working with ASAR archives | bin/asar.js |
| Programmatic API | JavaScript API for integrating ASAR functionality | lib/asar.js |
| ASAR Core | Main implementation of the ASAR format | src/asar.ts |
| Filesystem | Represents files and directories in the archive structure | src/filesystem.ts |
| Filesystem Crawler | Traverses directories to build archive contents | src/crawlfs.ts |
| Disk Operations | Handles reading/writing archive files | src/disk.ts |
| Integrity Verification | Validates file integrity with hashing | src/integrity.ts |
| Pickle Serialization | Serializes binary data to file format | lib/pickle.js |

Sources: [package.json:5-9](), [README.md:15-118]()

## ASAR File Format

The ASAR format is structured as a simple concatenation of files with a header containing metadata. This design allows for random access to individual files within the archive without extracting the entire contents.

```mermaid
graph TD
    subgraph "ASAR Archive File Structure"
        AsarFile["ASAR Archive File"] --> Parts["Components"]
        
        Parts --> HeaderSize["Header Size<br>(UInt32)"]
        Parts --> Header["Header<br>(JSON String)"]
        Parts --> File1["File 1 Data"]
        Parts --> FileDots["..."]
        Parts --> FileN["File N Data"]
        
        Header --> FilesObject["Files Object"]
        
        FilesObject --> DirStructure["Directory Structure"]
        DirStructure --> FileEntries["File Entries"]
        
        FileEntries --> FileProps["File Properties"]
        FileProps --> Offset["offset: String (UINT64)"]
        FileProps --> Size["size: Number"]
        FileProps --> Executable["executable: Boolean"]
        FileProps --> IntegrityInfo["integrity: Object"]
        
        IntegrityInfo --> Algorithm["algorithm: SHA256"]
        IntegrityInfo --> Hash["hash: String"]
        IntegrityInfo --> BlockSize["blockSize: Number"]
        IntegrityInfo --> Blocks["blocks: Array<String>"]
    end
```

Sources: [README.md:119-207]()

The header contains a JSON structure that represents the directory and file hierarchy, with metadata for each file including:
- **offset**: Position of the file data within the archive (as a string representing UINT64)
- **size**: Size of the file in bytes
- **executable**: Flag indicating if the file is executable
- **integrity**: Optional object with hash information for verification

For more detailed information about the ASAR file format structure, see [ASAR Archive Format](#2).

## Usage

The ASAR library offers two interfaces: a command line tool and a JavaScript API.

```mermaid
graph TD
    subgraph "Usage Options"
        CLI["Command Line Interface<br>bin/asar.js"]
        API["JavaScript API<br>lib/asar.js"]
    end
    
    subgraph "Operations"
        Pack["Pack<br>Create archive from directory"]
        List["List<br>Display archive contents"]
        ExtractFile["Extract File<br>Extract single file"]
        ExtractAll["Extract All<br>Extract entire archive"]
    end
    
    CLI -- "asar pack" --> Pack
    CLI -- "asar list" --> List
    CLI -- "asar extract-file" --> ExtractFile
    CLI -- "asar extract" --> ExtractAll
    
    API -- "createPackage()" --> Pack
    API -- "listPackage()" --> List
    API -- "extractFile()" --> ExtractFile
    API -- "extractAll()" --> ExtractAll
    
    Pack -- "Creates" --> AsarArchive["ASAR Archive"]
    List -- "Reads" --> AsarArchive
    ExtractFile -- "Reads" --> AsarArchive
    ExtractAll -- "Reads" --> AsarArchive
```

Sources: [README.md:15-117](), [package.json:5-9]()

### Command Line Interface

The CLI provides four main commands:
- `pack`: Create an ASAR archive from a directory
- `list`: List the contents of an ASAR archive
- `extract-file`: Extract a single file from an archive
- `extract`: Extract the entire contents of an archive

Example usage:
```bash
# Create an ASAR archive
asar pack ./app app.asar

# List archive contents
asar list app.asar

# Extract a specific file
asar extract-file app.asar main.js

# Extract entire archive
asar extract app.asar ./extracted
```

Advanced options include:
- Excluding specific files/directories from packing
- Unpacking certain files to keep them as regular files alongside the archive
- Ordering files within the archive
- Excluding hidden files

For complete CLI documentation, see [Command Line Interface](#4).

### Programmatic API

The JavaScript API allows developers to integrate ASAR functionality into their applications:

```javascript
const asar = require('@electron/asar');

// Create an ASAR archive
await asar.createPackage('./app', 'app.asar');

// Create with options
await asar.createPackageWithOptions('./app', 'app.asar', {
  unpack: '*.node',
  transform: function(filename) {
    // Optional transform function
    return customTransformStream;
  }
});

// List archive contents
const files = await asar.listPackage('app.asar');

// Extract a file
await asar.extractFile('app.asar', 'main.js', './extracted/main.js');

// Extract entire archive
await asar.extractAll('app.asar', './extracted');
```

The API provides advanced features like transform functions for processing files during packing, integrity verification, and unpacking options.

For complete API documentation, see [Programmatic API](#5) and [API Reference](#5.1).

## Related Documentation

For more detailed information about specific aspects of the ASAR library, see these related pages:

- [ASAR Archive Format](#2): Detailed explanation of the ASAR file format
- [Core Architecture](#3): Overview of the internal architecture and component interactions
- [Filesystem Representation](#3.1): How files and directories are represented internally
- [Symlink Handling](#3.2): Special handling for symbolic links
- [Command Line Interface](#4): Complete CLI documentation
- [Programmatic API](#5): JavaScript API documentation
- [Development Guide](#6): Guide for contributors

Sources: [README.md](), [package.json]()

---

