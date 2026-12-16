# Page: Overview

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

# Page: ASAR Archive Format

# ASAR Archive Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.releaserc.json](.releaserc.json)
- [README.md](README.md)
- [test/__snapshots__/api-spec.js.snap](test/__snapshots__/api-spec.js.snap)
- [test/expected/packthis-all-unpacked.asar](test/expected/packthis-all-unpacked.asar)
- [test/expected/packthis-transformed.asar](test/expected/packthis-transformed.asar)
- [test/expected/packthis-unicode-path.asar](test/expected/packthis-unicode-path.asar)
- [test/expected/packthis-without-hidden.asar](test/expected/packthis-without-hidden.asar)
- [test/expected/packthis.asar](test/expected/packthis.asar)

</details>



## Purpose and Scope

This document describes the technical specification of the ASAR (Atom Shell ARchive) file format. ASAR is a simple archive format that concatenates files without compression, while providing random access capabilities. The format is designed to be easy to parse and work with, making it suitable for bundling application resources in Electron applications. For information about how to use the ASAR API programmatically, see [Programmatic API](#5).

## Overview

ASAR archives are designed with the following key features:

- Support for random access to archived files
- JSON-based metadata for file information
- No built-in compression (files are stored as-is)
- Optional integrity verification
- Support for executable file flags
- Ability to leave certain files unpacked

## File Format Structure

An ASAR archive has a very simple, flat structure consisting of two main parts:
1. A header section containing metadata
2. The file contents section containing the raw file data

```mermaid
graph LR
    subgraph "ASAR Archive File"
        HS["Header Size (UInt32)"] --> H["Header (JSON String)"]
        H --> FC["File Contents"]
    end
```

Sources: [README.md:125-127]()

The exact byte layout is as follows:

```
| UInt32: header_size | String: header | Bytes: file1 | ... | Bytes: fileN |
```

Let's examine each component in detail:

### Header Size

The first component is a 32-bit unsigned integer that specifies the size of the header. This header size is serialized using the Pickle serialization format, and the resulting Pickle object is 8 bytes long.

Sources: [README.md:129-133]()

### Header

The header is a JSON string that describes the contents of the archive. It contains a hierarchical representation of the directory structure and metadata for each file in the archive. The header is also serialized using Pickle.

Sources: [README.md:129-133]()

### File Contents

Immediately following the header is the raw file data. Files are concatenated together without any separators or additional metadata. The header contains the necessary information (offset and size) to locate and extract each file from this section.

Sources: [README.md:125-127]()

## Header Format

The header JSON follows a nested structure that represents the file and directory hierarchy of the archived content. Here's a diagram illustrating this structure:

```mermaid
graph TD
    subgraph "Header JSON Structure"
        Root["Root Object"] --> Files["files Object"]
        Files --> Dir1["Directory Entry (Object)"]
        Files --> File1["File Entry (Object)"]
        
        Dir1 --> Dir1Files["files Object"]
        Dir1Files --> SubDir["Sub-Directory Entry"]
        Dir1Files --> SubFile["File Entry"]
        
        File1 --> Offset["offset: String"]
        File1 --> Size["size: Number"]
        File1 --> Executable["executable: Boolean (optional)"]
        File1 --> Integrity["integrity: Object (optional)"]
        File1 --> Unpacked["unpacked: Boolean (optional)"]
        File1 --> Link["link: String (for symlinks)"]
        
        Integrity --> Algorithm["algorithm: String"]
        Integrity --> Hash["hash: String"]
        Integrity --> BlockSize["blockSize: Number"]
        Integrity --> Blocks["blocks: Array of String"]
    end
```

Sources: [README.md:137-188](), [test/__snapshots__/api-spec.js.snap:3-89]()

### Example Header Structure

Here's a simplified example of the header JSON structure:

```json
{
  "files": {
    "dir1": {
      "files": {
        "file1.txt": {
          "offset": "100",
          "size": 200,
          "executable": true,
          "integrity": {
            "algorithm": "SHA256",
            "hash": "...",
            "blockSize": 4194304,
            "blocks": ["...", "..."]
          }
        }
      }
    },
    "file2.txt": {
      "offset": "300",
      "size": 150,
      "integrity": {
        "algorithm": "SHA256",
        "hash": "...",
        "blockSize": 4194304,
        "blocks": ["..."]
      }
    }
  }
}
```

Sources: [README.md:137-188]()

## File Metadata Properties

Each file entry in the header can have the following properties:

| Property | Type | Description |
|----------|------|-------------|
| `offset` | String | The offset from the beginning of the archive where the file data begins. Represented as a string to accommodate large values beyond JavaScript's Number precision. |
| `size` | Number | The size of the file in bytes. |
| `executable` | Boolean | Optional flag indicating if the file is executable. |
| `integrity` | Object | Optional object containing integrity verification information. |
| `unpacked` | Boolean | Optional flag indicating if the file is stored outside the archive. |
| `link` | String | For symlinks, this contains the target path. |

Sources: [README.md:191-206](), [test/__snapshots__/api-spec.js.snap:3-89]()

### ASAR Offset Handling

The `offset` property represents the position in the archive where the file's data begins, measured from the start of the file content section (not from the beginning of the archive). To calculate the actual offset from the beginning of the archive, you need to add the size of the header_size field (8 bytes) plus the size of the header.

```mermaid
graph LR
    subgraph "ASAR Archive File"
        HS["Header Size (8 bytes)"] --> H["Header (variable size)"]
        H --> FC["File Contents"]
        
        subgraph "File Offset Calculation"
            ActualOffset["Actual Offset = 8 + Header Size + File Offset"]
        end
    end
```

Sources: [README.md:191-199]()

## Unpacked Files

ASAR supports keeping certain files outside the archive in an `.asar.unpacked` directory. This is useful for native modules or other files that need to be accessed directly by the filesystem. When a file is marked as unpacked in the header (with the `unpacked: true` property), the ASAR library knows to look for that file in the `.asar.unpacked` directory instead of inside the archive.

```mermaid
flowchart LR
    subgraph "Filesystem Structure"
        A["app.asar"]
        U["app.asar.unpacked/"]
        U --> UF1["large-file.bin"]
        U --> UF2["native-module.node"]
    end
    
    subgraph "ASAR Header"
        H["Header JSON"]
        H --> F1["large-file.bin: { unpacked: true }"]
        H --> F2["native-module.node: { unpacked: true }"]
    end
    
    F1 -.-> UF1
    F2 -.-> UF2
```

Sources: [test/__snapshots__/api-spec.js.snap:3-89](), [test/expected/packthis-all-unpacked.asar:1]()

## Integrity Verification

ASAR supports file integrity verification through the optional `integrity` object in the file metadata. This helps ensure that the file content hasn't been corrupted or tampered with.

The integrity object contains the following fields:

| Field | Description |
|-------|-------------|
| `algorithm` | The hashing algorithm used (currently only "SHA256" is supported) |
| `hash` | The hash of the entire file, encoded as a hexadecimal string |
| `blockSize` | The size of each block in bytes (typically 4194304, or 4MB) |
| `blocks` | An array of hashes for each block of the file |

For files smaller than the block size, the `blocks` array will contain only one hash, which will be identical to the `hash` field.

```mermaid
graph TD
    subgraph "Integrity Verification Process"
        File["File Data"] --> Split["Split into Blocks"]
        Split --> B1["Block 1"]
        Split --> B2["Block 2"]
        Split --> Bn["Block n"]
        
        B1 --> H1["Calculate Hash 1"]
        B2 --> H2["Calculate Hash 2"]
        Bn --> Hn["Calculate Hash n"]
        
        H1 --> Blocks["Store in blocks Array"]
        H2 --> Blocks
        Hn --> Blocks
        
        File --> WholeHash["Calculate Hash of Entire File"]
        WholeHash --> StoreHash["Store in hash Field"]
    end
```

Sources: [README.md:202-207](), [test/__snapshots__/api-spec.js.snap:7-14]()

## Pickle Serialization

The ASAR format uses Chromium's Pickle serialization format to safely serialize binary values to file. The header size and header are both serialized using Pickle before being written to the archive file.

Pickle is a binary serialization format developed by the Chromium project that allows for efficient serialization and deserialization of data. In the context of ASAR, it's used to ensure that the header size and the header itself can be reliably read across different platforms and environments.

Sources: [README.md:121-133](), [README.md:208]()

## Symlink Handling

ASAR supports symlinks through the `link` property in the file metadata. When a file entry has a `link` property instead of an `offset` and `size`, it indicates that the file is a symlink, and the value of the `link` property is the target path.

```mermaid
graph LR
    subgraph "Symlink Entry in Header"
        F["real.txt"] --> L["link: Current/real.txt"]
    end
    
    subgraph "File System Representation"
        R["Current/real.txt (actual file)"]
        S["real.txt (symlink)"]
        S -.-> R
    end
```

Sources: [test/__snapshots__/api-spec.js.snap:517-543]()

## Complete Archive Structure

Putting it all together, here's a comprehensive view of the ASAR archive format structure:

```mermaid
graph TB
    subgraph "ASAR Archive File Structure"
        HS["Header Size (UInt32, 8 bytes)"] --> H["Header (JSON String, Pickled)"]
        H --> FC["File Contents"]
        
        H --> MD["Metadata"]
        MD --> FS["File Structure"]
        MD --> FM["File Metadata"]
        
        FM --> FO["Offsets"]
        FM --> FS2["Sizes"]
        FM --> EX["Executable Flags"]
        FM --> IV["Integrity Verification"]
        FM --> UP["Unpacked Flags"]
        FM --> SL["Symlink Information"]
        
        FC --> F1["File 1 Data"]
        FC --> F2["File 2 Data"]
        FC --> FN["File N Data"]
    end
```

Sources: [README.md:125-207]()

## Usage Considerations

When working with ASAR archives, keep in mind the following:

1. **File Size Limitations**: While offsets are stored as strings to handle values beyond JavaScript's Number precision, sizes are stored as JavaScript Numbers and are limited to `Number.MAX_SAFE_INTEGER` (approximately 9 petabytes).

2. **Unpacked Files**: Large files or files that need native filesystem access should be marked as unpacked. This keeps them outside the archive in the `.asar.unpacked` directory.

3. **No Compression**: ASAR does not provide compression. If compression is needed, files should be compressed before adding them to the archive, or the transform option can be used when creating the archive.

4. **Random Access**: ASAR's design allows for efficient random access to files without extracting the entire archive, making it suitable for application resources.

Sources: [README.md:191-199](), [README.md:6-13]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/asar.ts](src/asar.ts)
- [src/crawlfs.ts](src/crawlfs.ts)
- [src/disk.ts](src/disk.ts)
- [src/filesystem.ts](src/filesystem.ts)
- [src/integrity.ts](src/integrity.ts)
- [src/wrapped-fs.ts](src/wrapped-fs.ts)
- [test/expected/packthis-read-stream.asar](test/expected/packthis-read-stream.asar)
- [test/filesystem-spec.js](test/filesystem-spec.js)
- [test/util/createSymlinkApp.js](test/util/createSymlinkApp.js)

</details>



This document provides a detailed overview of the internal architecture of the ASAR (Atom Shell ARchive) library and how its core components interact. It focuses on the internal implementation details, data structures, and control flows that make up the system. For information about how to use the library programmatically, see [Programmatic API](#5), and for command-line usage, see [Command Line Interface](#4).

## Overview

The ASAR library provides functionality to create, read, extract, and manipulate ASAR archives, which are single-file containers for packaging application resources. The core architecture consists of several key components that work together to efficiently handle file operations, maintain file integrity, and manage the ASAR file format.

```mermaid
graph TD
    subgraph "Core Components"
        AsarModule["Asar Module
        (src/asar.ts)"]
        FilesystemModule["Filesystem Module
        (src/filesystem.ts)"]
        DiskModule["Disk Module
        (src/disk.ts)"]
        CrawlFSModule["CrawlFS Module
        (src/crawlfs.ts)"]
        IntegrityModule["Integrity Module
        (src/integrity.ts)"]
        WrappedFSModule["Wrapped FS Module
        (src/wrapped-fs.ts)"]
    end

    AsarModule --> FilesystemModule
    AsarModule --> CrawlFSModule
    FilesystemModule --> DiskModule
    FilesystemModule --> IntegrityModule
    CrawlFSModule --> WrappedFSModule
    DiskModule --> WrappedFSModule
    IntegrityModule --> WrappedFSModule
```

Sources: [src/asar.ts:1-441](), [src/filesystem.ts:1-234](), [src/disk.ts:1-244](), [src/crawlfs.ts:1-63](), [src/integrity.ts:1-70](), [src/wrapped-fs.ts:1-39]()

## Core Components

### Asar Module

The Asar module (`src/asar.ts`) serves as the main entry point and orchestrator for all ASAR operations. It provides high-level functions for creating, reading, and extracting ASAR archives while coordinating between the filesystem representation, filesystem crawler, and disk operations.

Key functions include:
- `createPackage` - Creates an ASAR package from a directory
- `createPackageWithOptions` - Creates an ASAR package with custom options
- `createPackageFromFiles` - Creates an ASAR package from a list of files
- `createPackageFromStreams` - Creates an ASAR package from memory streams
- `extractFile` - Extracts a single file from an ASAR archive
- `extractAll` - Extracts all files from an ASAR archive
- `listPackage` - Lists the contents of an ASAR archive
- `statFile` - Retrieves information about a file in an ASAR archive

Sources: [src/asar.ts:36-426]()

### Filesystem Module

The Filesystem module (`src/filesystem.ts`) manages the internal representation of files within an ASAR archive. It provides a tree-like structure that mimics a file system, with methods to insert, retrieve, and manipulate files, directories, and symlinks.

```mermaid
classDiagram
    class "Filesystem" {
        -src: string
        -header: FilesystemEntry
        -headerSize: number
        -offset: bigint
        +constructor(src: string)
        +getRootPath(): string
        +getHeader(): FilesystemEntry
        +getHeaderSize(): number
        +setHeader(header, headerSize)
        +searchNodeFromDirectory(p: string)
        +searchNodeFromPath(p: string)
        +insertDirectory(p: string, shouldUnpack: boolean)
        +insertFile(p: string, streamGenerator, shouldUnpack, file, options)
        +insertLink(p: string, shouldUnpack, parentPath, symlink, src)
        +listFiles(options): string[]
        +getNode(p: string, followLinks: boolean): FilesystemEntry
        +getFile(p: string, followLinks: boolean): FilesystemEntry
    }

    class "FilesystemEntry" {
        <<interface>>
    }

    class "FilesystemDirectoryEntry" {
        +files: Record<string, FilesystemEntry>
        +unpacked?: boolean
    }

    class "FilesystemFileEntry" {
        +unpacked: boolean
        +executable: boolean
        +offset: string
        +size: number
        +integrity: FileIntegrity
    }

    class "FilesystemLinkEntry" {
        +link: string
        +unpacked?: boolean
    }

    FilesystemEntry <|-- FilesystemDirectoryEntry
    FilesystemEntry <|-- FilesystemFileEntry
    FilesystemEntry <|-- FilesystemLinkEntry
    Filesystem --> FilesystemEntry
```

Sources: [src/filesystem.ts:10-233]()

### Disk Module

The Disk module (`src/disk.ts`) handles the actual reading and writing of data to disk. It manages the serialization and deserialization of the filesystem structure, as well as caching to improve performance.

Key functions include:
- `writeFilesystem` - Writes a filesystem to disk as an ASAR archive
- `streamFilesystem` - Streams a filesystem to disk
- `readArchiveHeaderSync` - Reads the header of an ASAR archive
- `readFilesystemSync` - Reads an entire filesystem from an ASAR archive
- `readFileSync` - Reads a file from an ASAR archive
- `uncacheFilesystem` - Removes a filesystem from the cache
- `uncacheAll` - Clears the entire filesystem cache

Sources: [src/disk.ts:1-244]()

### CrawlFS Module

The CrawlFS module (`src/crawlfs.ts`) is responsible for traversing directories and collecting file information when creating ASAR archives. It handles the discovery of files, directories, and symlinks, and determines their types.

Key functions include:
- `crawl` - Traverses a directory and returns file paths and metadata
- `determineFileType` - Determines the type of a file (file, directory, or symlink)

Sources: [src/crawlfs.ts:1-63]()

### Integrity Module

The Integrity module (`src/integrity.ts`) provides functionality for calculating and verifying file integrity. It uses SHA256 hashing to ensure files are not corrupted or tampered with.

Key functions include:
- `getFileIntegrity` - Calculates the integrity information for a file
- `hashBlock` - Hashes a block of data

Sources: [src/integrity.ts:1-70]()

### Wrapped FS Module

The Wrapped FS module (`src/wrapped-fs.ts`) provides a wrapper around Node.js's filesystem module, adding promisified versions of common functions and extra functionality like `mkdirp`. It handles filesystem differences between Electron's `original-fs` and Node.js's `fs` module.

Sources: [src/wrapped-fs.ts:1-39]()

## Key Workflows

### Creating an ASAR Archive

The process of creating an ASAR archive involves several steps:

```mermaid
sequenceDiagram
    participant "Client" as Client
    participant "asar.ts" as Asar
    participant "crawlfs.ts" as CrawlFS
    participant "filesystem.ts" as Filesystem
    participant "integrity.ts" as Integrity
    participant "disk.ts" as Disk
    participant "wrapped-fs.ts" as WrappedFS

    Client->>Asar: "createPackageWithOptions(src, dest, options)"
    Asar->>CrawlFS: "crawl(pattern, globOptions)"
    CrawlFS->>WrappedFS: "lstat(filename)"
    CrawlFS-->>Asar: "[filenames, metadata]"
    
    Asar->>Asar: "createPackageFromFiles(src, dest, filenames, metadata, options)"
    
    Asar->>Filesystem: "new Filesystem(src)"
    
    loop For each file
        Asar->>Filesystem: "insertFile(filename, streamGenerator, shouldUnpack, file, options)"
        Filesystem->>Integrity: "getFileIntegrity(streamGenerator())"
        Integrity-->>Filesystem: "integrity"
    end
    
    loop For each directory
        Asar->>Filesystem: "insertDirectory(filename, shouldUnpack)"
    end
    
    loop For each symlink
        Asar->>Filesystem: "insertLink(filename, shouldUnpack)"
    end
    
    Asar->>WrappedFS: "mkdirp(path.dirname(dest))"
    Asar->>Disk: "writeFilesystem(dest, filesystem, {files, links}, metadata)"
    Disk->>WrappedFS: "createWriteStream(dest)"
    Disk->>WrappedFS: "readFile/createReadStream"
    Disk-->>Asar: "Promise<void>"
    Asar-->>Client: "Promise<void>"
```

Sources: [src/asar.ts:36-216](), [src/filesystem.ts:99-177](), [src/crawlfs.ts:32-62](), [src/disk.ts:87-95](), [src/integrity.ts:23-69]()

### Reading and Extracting from an ASAR Archive

Reading and extracting files from an ASAR archive also involves several components:

```mermaid
sequenceDiagram
    participant "Client" as Client
    participant "asar.ts" as Asar
    participant "disk.ts" as Disk
    participant "filesystem.ts" as Filesystem
    participant "wrapped-fs.ts" as WrappedFS

    Client->>Asar: "extractFile(archivePath, filename)"
    Asar->>Disk: "readFilesystemSync(archivePath)"
    Disk->>Disk: "readArchiveHeaderSync(archivePath)"
    Disk->>WrappedFS: "openSync(archivePath, 'r')"
    Disk->>WrappedFS: "readSync(fd, sizeBuf, 0, 8, null)"
    Disk->>WrappedFS: "readSync(fd, headerBuf, 0, size, null)"
    Disk->>WrappedFS: "closeSync(fd)"
    
    Disk->>Filesystem: "new Filesystem(archivePath)"
    Disk->>Filesystem: "setHeader(header, headerSize)"
    Disk-->>Asar: "filesystem"
    
    Asar->>Filesystem: "getFile(filename, followLinks)"
    Filesystem-->>Asar: "fileInfo"
    
    Asar->>Disk: "readFileSync(filesystem, filename, fileInfo)"
    
    alt If unpacked
        Disk->>WrappedFS: "readFileSync(path.join(`${filesystem.getRootPath()}.unpacked`, filename))"
    else If packed
        Disk->>WrappedFS: "openSync(filesystem.getRootPath(), 'r')"
        Disk->>WrappedFS: "readSync(fd, buffer, 0, info.size, offset)"
        Disk->>WrappedFS: "closeSync(fd)"
    end
    
    Disk-->>Asar: "buffer"
    Asar-->>Client: "buffer"
```

Sources: [src/asar.ts:340-347](), [src/asar.ts:349-406](), [src/disk.ts:144-211](), [src/filesystem.ts:206-232]()

## ASAR Archive Format

The ASAR archive format consists of:

1. A header size (4 bytes)
2. A JSON header containing metadata about files
3. The actual file data

```mermaid
graph TD
    subgraph "ASAR Archive Structure"
        ASARFile["ASAR File"]
        HeaderSize["Header Size (4 bytes)"]
        Header["Header (JSON)"]
        FileData["File Data"]
        
        ASARFile --> HeaderSize
        ASARFile --> Header
        ASARFile --> FileData
        
        subgraph "Header Structure"
            FilesDict["files: Dictionary"]
            FilenameKey["filename: Key"]
            FileEntry["FileEntry"]
            
            FilesDict --> FilenameKey
            FilenameKey --> FileEntry
            
            subgraph "File Entry Types"
                DirectoryEntry["Directory Entry
                - files: Dictionary
                - unpacked?: boolean"]
                
                FileDataEntry["File Entry
                - size: number
                - offset: string
                - executable?: boolean
                - unpacked?: boolean
                - integrity: FileIntegrity"]
                
                LinkEntry["Link Entry
                - link: string
                - unpacked?: boolean"]
            end
            
            FileEntry --> DirectoryEntry
            FileEntry --> FileDataEntry
            FileEntry --> LinkEntry
        end
    end
```

Sources: [src/filesystem.ts:14-34](), [src/disk.ts:144-167]()

## Key Data Structures

### FilesystemEntry Hierarchy

The `FilesystemEntry` interface and its derived types (`FilesystemDirectoryEntry`, `FilesystemFileEntry`, and `FilesystemLinkEntry`) form the core data structure for representing files within an ASAR archive:

| Type | Properties | Description |
|------|------------|-------------|
| `FilesystemDirectoryEntry` | `files: Record<string, FilesystemEntry>`, `unpacked?: boolean` | Represents a directory with child files/directories |
| `FilesystemFileEntry` | `unpacked: boolean`, `executable: boolean`, `offset: string`, `size: number`, `integrity: FileIntegrity` | Represents a file with its metadata |
| `FilesystemLinkEntry` | `link: string`, `unpacked?: boolean` | Represents a symbolic link |

Sources: [src/filesystem.ts:14-34]()

### FileIntegrity

The `FileIntegrity` type is used to store integrity information for files:

| Property | Type | Description |
|----------|------|-------------|
| `algorithm` | `'SHA256'` | The hashing algorithm used |
| `hash` | `string` | The hash of the entire file |
| `blockSize` | `number` | The size of each block (default: 4MB) |
| `blocks` | `string[]` | Array of hashes for each block |

Sources: [src/integrity.ts:16-21]()

## Filesystem Caching

The ASAR library implements a caching mechanism to improve performance when repeatedly accessing the same archive:

```mermaid
graph TD
    subgraph "Filesystem Cache Management"
        Cache["filesystemCache: Record<string, Filesystem>"]
        
        ReadFS["readFilesystemSync(archivePath)"]
        UncacheFS["uncacheFilesystem(archivePath)"]
        UncacheAll["uncacheAll()"]
        
        ReadFS --> |"Check if cached"| Cache
        ReadFS --> |"If not cached"| ReadHeader["readArchiveHeaderSync(archivePath)"]
        ReadHeader --> CreateFS["new Filesystem(archivePath)"]
        CreateFS --> SetHeader["filesystem.setHeader(header, headerSize)"]
        SetHeader --> |"Store in cache"| Cache
        
        UncacheFS --> |"Remove from"| Cache
        UncacheAll --> |"Clear"| Cache
    end
```

Sources: [src/disk.ts:12-189]()

## Symlink Handling

The ASAR library provides special handling for symlinks, which can be either packed into the archive or kept as regular files. This involves several steps:

1. During crawling, symlinks are identified by `determineFileType`
2. When inserting links, the target path is resolved and validated to ensure it doesn't point outside the package
3. When unpacking, symlinks are recreated with the correct relative path

For platforms like Windows that don't fully support symlinks, the library provides fallback mechanisms.

Sources: [src/filesystem.ts:159-183](), [src/asar.ts:365-387](), [src/disk.ts:231-243](), [test/util/createSymlinkApp.js:1-47]()

## Error Handling

The ASAR library implements robust error handling for various failure scenarios:

- File size limitations (files cannot exceed 4.2GB)
- Path traversal protection (preventing extracted files from writing outside the target directory)
- Symlink security checks (preventing symlinks from pointing outside the package)
- Windows-specific symlink creation errors (with helpful error messages)

Sources: [src/filesystem.ts:145-148](), [src/filesystem.ts:167-169](), [src/asar.ts:365-368](), [src/asar.ts:381-385](), [src/disk.ts:231-243]()

## Platform-Specific Considerations

The ASAR library handles platform-specific differences:

- Windows: Symlinks are handled differently, and special error messages are provided for permission issues
- Executable bit: The library preserves the executable bit on Unix-like platforms (ignored on Windows)
- Filesystem differences: The library handles differences between Electron's `original-fs` and Node.js's `fs`

Sources: [src/asar.ts:354](), [src/filesystem.ts:153-155](), [src/wrapped-fs.ts:1-39](), [src/disk.ts:231-243]()

For more detailed information about symlink handling, refer to [Symlink Handling](#3.2).

---

# Page: Filesystem Representation

# Filesystem Representation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/disk.ts](src/disk.ts)
- [src/filesystem.ts](src/filesystem.ts)
- [src/wrapped-fs.ts](src/wrapped-fs.ts)

</details>



## Purpose and Scope

This document describes how the ASAR library internally represents filesystem structures. It covers the data structures used to model directories, files, and symbolic links, as well as the algorithms for traversing, searching, and manipulating this virtual filesystem. The filesystem representation is a core component that bridges the raw ASAR archive format (discussed in [ASAR Archive Format](#2)) with the higher-level operations exposed via the API and CLI.

Sources: [src/filesystem.ts:36-233]()

## Filesystem Data Model

### Key Data Structures

The ASAR filesystem representation is built around a hierarchical tree structure with the following key types:

```typescript
FilesystemEntry                      // Base type for all filesystem entries
├── FilesystemDirectoryEntry         // Directory containing other entries
├── FilesystemFileEntry              // File with metadata
└── FilesystemLinkEntry              // Symbolic link entry
```

Each entry type has specific properties:

- **FilesystemDirectoryEntry**: Contains a map of child entries under the `files` property
- **FilesystemFileEntry**: Contains metadata such as `size`, `offset`, `executable` flag, and integrity information
- **FilesystemLinkEntry**: Contains the `link` property pointing to the target path

Sources: [src/filesystem.ts:14-34]()

### Type Structure Diagram

```mermaid
classDiagram
    class EntryMetadata {
        +boolean? unpacked
    }
    
    class FilesystemEntry {
        <<interface>>
    }
    
    class FilesystemDirectoryEntry {
        +Record~string, FilesystemEntry~ files
    }
    
    class FilesystemFileEntry {
        +boolean unpacked
        +boolean executable
        +string offset
        +number size
        +FileIntegrity integrity
    }
    
    class FilesystemLinkEntry {
        +string link
    }
    
    EntryMetadata <|-- FilesystemEntry
    FilesystemEntry <|-- FilesystemDirectoryEntry
    FilesystemEntry <|-- FilesystemFileEntry
    FilesystemEntry <|-- FilesystemLinkEntry
```

Sources: [src/filesystem.ts:14-34]()

## Filesystem Class

The `Filesystem` class is the main interface for working with the filesystem representation. It maintains internal state about the root path, header structure, and provides methods to navigate and manipulate the filesystem.

### Core Properties

- `src`: The root path of the filesystem
- `header`: The root entry of the filesystem (a `FilesystemDirectoryEntry`)
- `headerSize`: Size of the serialized header
- `offset`: Current byte offset for new file entries

Sources: [src/filesystem.ts:36-47]()

### Primary Responsibilities

1. **Managing the filesystem tree structure**
2. **Providing navigation and search functionality**
3. **Inserting and manipulating files, directories, and links**
4. **Supporting integrity verification**
5. **Handling unpacked files**

Sources: [src/filesystem.ts:36-233]()

## Navigation and Traversal

The Filesystem class provides several methods for navigating the tree structure:

### Path Resolution

- `searchNodeFromDirectory(p)`: Navigates through the directory structure
- `searchNodeFromPath(p)`: Resolves a path relative to the root
- `getNode(p, followLinks)`: Gets a node at a specific path, optionally following symbolic links
- `getFile(p, followLinks)`: Gets a file at a specific path, with error handling

```mermaid
flowchart TD
    subgraph "Path Resolution Flow"
        A["getFile(path)"] --> B["getNode(path)"]
        B --> C["searchNodeFromDirectory(dirname)"]
        B --> D["basename(path)"]
        C --> E["Traverse directory structure"]
        E --> F["Return directory node"]
        F --> G["Get file from directory node"]
        G --> H["Return file node"]
        
        I["Check if symlink"] --> J{"Is symlink?"}
        J -- "Yes" --> K["Resolve link"]
        K --> A
        J -- "No" --> H
        
        B --> I
    end
```

Sources: [src/filesystem.ts:66-232]()

### Directory Structure Traversal

The `searchNodeFromDirectory` method splits a path into its components and traverses the directory structure:

```mermaid
flowchart TB
    subgraph "searchNodeFromDirectory(path)"
        A["Start with header node"] --> B["Split path into components"]
        B --> C["For each component"]
        C --> D{"Is component '.'?"}
        D -- "Yes" --> C
        D -- "No" --> E{"Is current node a directory?"}
        E -- "Yes" --> F["Get child entry or create it"]
        F --> C
        E -- "No" --> G["Error: Not a directory"]
        C --> H["Return final node"]
    end
```

Sources: [src/filesystem.ts:66-82]()

## File and Directory Operations

### Inserting Directories

```typescript
insertDirectory(p: string, shouldUnpack: boolean)
```

This method creates or updates a directory entry at the specified path. If `shouldUnpack` is true, the directory and its contents will not be packed into the archive.

Sources: [src/filesystem.ts:100-107]()

### Inserting Files

```typescript
async insertFile(
  p: string,
  streamGenerator: () => NodeJS.ReadableStream,
  shouldUnpack: boolean,
  file: CrawledFileType,
  options: { transform?: (filePath: string) => NodeJS.ReadWriteStream | void } = {},
)
```

This method adds a file to the filesystem with the following considerations:
- If the file or its parent directory is marked for unpacking, it's kept outside the archive
- Otherwise, its metadata is added to the header and its content will be included in the archive
- Integrity information is calculated for the file
- Files can optionally be transformed

Sources: [src/filesystem.ts:109-157]()

### Inserting Symbolic Links

```typescript
insertLink(
  p: string,
  shouldUnpack: boolean,
  parentPath?: string,
  symlink?: string,
  src?: string,
)
```

This method adds a symbolic link to the filesystem. It resolves the link target and ensures it doesn't point outside the package.

Sources: [src/filesystem.ts:159-183]()

## Filesystem Operations Diagram

```mermaid
sequenceDiagram
    participant Client as "Client Code"
    participant FS as "Filesystem Class"
    participant Node as "FilesystemEntry"
    participant Integrity as "Integrity Module"
    
    Client->>FS: insertFile(path, stream, unpack, file, options)
    FS->>FS: searchNodeFromPath(dirname(path))
    FS->>Node: Create/update file node
    
    alt shouldUnpack == true
        FS->>Integrity: getFileIntegrity(stream)
        Integrity-->>FS: integrity data
        FS->>Node: Set size, unpacked=true, integrity
    else shouldUnpack == false
        alt has transform
            FS->>FS: Create temp file
            FS->>FS: Apply transform
        end
        FS->>Node: Set size, offset, executable flag
        FS->>Integrity: getFileIntegrity(stream)
        Integrity-->>FS: integrity data
        FS->>Node: Set integrity
        FS->>FS: Increment offset
    end
    
    FS-->>Client: Promise<void>
```

Sources: [src/filesystem.ts:109-157]()

## Unpacked Files Handling

ASAR supports keeping certain files outside the archive in an `.unpacked` directory. This is useful for:

1. Large files that don't benefit from being in the archive
2. Files that need to be accessed by native modules
3. Files that require native file permissions (like executables)

When a file or directory is marked as `unpacked`:
- Its `unpacked` property is set to `true`
- It's physically stored in the `<archive-name>.unpacked` directory
- Its metadata is still included in the archive header

Sources: [src/filesystem.ts:120-125](), [src/disk.ts:68-72]()

## Filesystem to Disk Serialization

The in-memory filesystem representation is serialized to disk in the following format:

```mermaid
graph TD
    subgraph "ASAR Archive Structure"
        A["ASAR Archive File"]
        B["Size (8 bytes)"]
        C["Header JSON"]
        D["File Data"]
        
        A --> B
        A --> C
        A --> D
        
        B --> B1["Header Size (uint32)"]
        C --> C1["Directory Structure"]
        C --> C2["File Metadata"]
        D --> D1["Raw File Contents"]
    end
    
    subgraph "Unpacked Directory"
        E["<archive>.unpacked/"]
        E --> F["Unpacked Files"]
    end
```

Sources: [src/disk.ts:213-229](), [src/disk.ts:60-85]()

## Serialization Process

When writing the filesystem to disk:

1. The header is serialized to JSON
2. The header size is written as the first 8 bytes
3. The serialized header is written next
4. File contents are written sequentially
5. Unpacked files are copied to the `.unpacked` directory

```mermaid
sequenceDiagram
    participant Client as "Client Code"
    participant Disk as "Disk Module"
    participant FS as "Filesystem Class"
    participant Pickle as "Pickle Serializer"
    participant FileSystem as "Node.js fs"
    
    Client->>Disk: writeFilesystem(dest, filesystem, lists, metadata)
    Disk->>Disk: createFilesystemWriteStream(filesystem, dest)
    Disk->>Pickle: createEmpty()
    Disk->>FS: getHeader()
    FS-->>Disk: header object
    Disk->>Pickle: writeString(JSON.stringify(header))
    Pickle-->>Disk: headerBuf
    Disk->>Pickle: createEmpty()
    Disk->>Pickle: writeUInt32(headerBuf.length)
    Pickle-->>Disk: sizeBuf
    Disk->>FileSystem: createWriteStream(dest)
    Disk->>FileSystem: write(sizeBuf)
    Disk->>FileSystem: write(headerBuf)
    
    loop For each file
        alt file.unpack
            Disk->>Disk: copyFile(dest.unpacked, src, filename)
        else
            Disk->>FileSystem: createReadStream(file.filename)
            Disk->>FileSystem: pipe to output stream
        end
    end
    
    Disk-->>Client: Promise<void>
```

Sources: [src/disk.ts:87-122](), [src/disk.ts:213-229]()

## Reading From an Archive

To read from an ASAR archive:

1. The first 8 bytes are read to determine the header size
2. The header is read and parsed from JSON
3. A `Filesystem` instance is created with the header data
4. File content is accessed by adding the header size + 8 bytes + file offset

Sources: [src/disk.ts:144-177](), [src/disk.ts:191-211]()

## Caching Mechanism

The `disk.ts` module maintains a cache of filesystem instances to improve performance:

```typescript
let filesystemCache: Record<string, Filesystem | undefined> = Object.create(null);
```

When reading an archive, it first checks the cache before creating a new instance.

Sources: [src/disk.ts:12](), [src/disk.ts:169-177]()

## File System Integrity

Every file in the filesystem has integrity information calculated using cryptographic hashing:

```typescript
interface FileIntegrity {
  algorithm: 'SHA256';
  hash: string;
  blockSize: number;
  blocks: string[];
}
```

This integrity data is used to verify file contents when reading from the archive.

Sources: [src/filesystem.ts:27](), [src/disk.ts:124-131]()

## Platform-Specific Considerations

- When determining if a file is executable, the filesystem checks if the file has execute permissions on non-Windows platforms:
  ```typescript
  if (process.platform !== 'win32' && file.stat.mode & 0o100) {
    node.executable = true;
  }
  ```

- The `wrapped-fs.ts` module uses `original-fs` when running in Electron context, allowing access to the real filesystem even when the code is running inside an ASAR archive:
  ```typescript
  const fs = 'electron' in process.versions ? require('original-fs') : require('fs');
  ```

Sources: [src/filesystem.ts:153-155](), [src/wrapped-fs.ts:1-38]()

## Summary

The filesystem representation in ASAR forms the core of the library, providing a virtual filesystem that maps to the ASAR archive format. It handles the complex tasks of navigating directory structures, tracking file metadata, and supporting special features like unpacked files and symbolic links. The design allows for efficient serialization to disk and provides mechanisms for ensuring file integrity.

---

# Page: Symlink Handling

# Symlink Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/asar.ts](src/asar.ts)
- [test/expected/packthis-read-stream-symlink.asar](test/expected/packthis-read-stream-symlink.asar)
- [test/filesystem-spec.js](test/filesystem-spec.js)
- [test/input/packthis-with-symlink-same-prefix/AA/real.txt](test/input/packthis-with-symlink-same-prefix/AA/real.txt)
- [test/input/packthis-with-symlink-same-prefix/real.txt](test/input/packthis-with-symlink-same-prefix/real.txt)
- [test/input/packthis-with-symlink/A/reverse-symlink.txt](test/input/packthis-with-symlink/A/reverse-symlink.txt)
- [test/input/packthis-with-symlink/B/reverse-symlink.txt](test/input/packthis-with-symlink/B/reverse-symlink.txt)
- [test/util/createReadstreams.js](test/util/createReadstreams.js)
- [test/util/createSymlinkApp.js](test/util/createSymlinkApp.js)

</details>



## Purpose and Scope

This document explains how symbolic links (symlinks) are handled within the ASAR library. It covers the representation of symlinks in the ASAR archive format, the process of packing directories containing symlinks, and the extraction of symlinks when unpacking archives. Special attention is given to security considerations and platform-specific behavior.

For information about the overall ASAR archive format structure, see [ASAR Archive Format](#2).

## Symlink Representation in ASAR

Symlinks in ASAR archives are represented as special entries in the filesystem metadata, distinct from regular files and directories.

```mermaid
flowchart TD
    subgraph "ASAR Archive Structure"
        ArchiveFile["ASAR Archive File"]
        Header["Header Metadata"]
        Content["File Content"]
        
        ArchiveFile --> Header
        ArchiveFile --> Content
        
        Header --> Files["Files Object"]
        Files --> RegularFiles["Regular Files"]
        Files --> Directories["Directories"]
        Files --> Symlinks["Symlinks"]
        
        RegularFiles --> |Properties| Size["size"]
        RegularFiles --> |Properties| Offset["offset"]
        RegularFiles --> |Properties| Integrity["integrity"]
        
        Symlinks --> |Property| Link["link: Target Path"]
    end
```

In the ASAR header JSON metadata, regular files have `size`, `offset`, and `integrity` properties, while symlinks only have a `link` property that contains the target path.

Sources: [src/asar.ts:316-347](). [test/expected/packthis-read-stream-symlink.asar:1-2]()

## Creating Packages with Symlinks

When creating an ASAR package, the library processes symlinks differently from regular files.

```mermaid
flowchart TD
    subgraph "Symlink Packing Process"
        DetermineFT["determineFileType()"]
        HandleFile["handleFile()"]
        InsertLink["filesystem.insertLink()"]
        WriteFS["disk.writeFilesystem()"]
        
        DetermineFT -->|"file.type === 'link'"| HandleFile
        HandleFile -->|"Add to links array"| InsertLink
        InsertLink -->|"Store in filesystem metadata"| WriteFS
    end
    
    subgraph "Symlink Types"
        RegularSymlink["Regular Symlink\n(points to file in archive)"]
        UnpackedSymlink["Unpacked Symlink\n(stored outside archive)"]
    end
```

During the packing process:

1. The file type is determined using `determineFileType()` which identifies symlinks
2. Symlinks are added to a separate `links` array with their target paths
3. The `Filesystem` class stores symlink information in the metadata
4. When writing the filesystem, symlinks only have their metadata stored (no content)

Sources: [src/asar.ts:76-197](), [src/asar.ts:252-317]()

## Extracting Symlinks

When extracting an ASAR archive, symlinks are handled with special consideration for security and cross-platform compatibility.

```mermaid
flowchart TD
    subgraph "Symlink Extraction Process"
        ExtractAll["extractAll()"]
        GetFile["filesystem.getFile()"]
        CheckLink["Check if file is symlink"]
        CheckOutOfPackage["Check if link points outside package"]
        CreateSymlink["fs.symlinkSync()"]
        ExtractAsFile["Extract as regular file"]
        
        ExtractAll --> GetFile
        GetFile --> CheckLink
        CheckLink -->|"'link' in file"| CheckOutOfPackage
        CheckOutOfPackage -->|"Safe"| CreateSymlink
        CheckOutOfPackage -->|"Unsafe"| ThrowError["Throw error"]
        CheckLink -->|"Windows platform"| ExtractAsFile
    end
```

Key aspects of symlink extraction:

1. The `extractAll()` function retrieves file information for each entry
2. For symlinks (entries with a `link` property), the system checks the target path
3. If the target points outside the package, an error is thrown for security
4. On Windows, symlinks are extracted as regular files rather than as symlinks
5. For other platforms, a relative symlink is created using `fs.symlinkSync()`

Sources: [src/asar.ts:349-406]()

## Security Considerations

The ASAR library implements several security measures for symlink handling to prevent potential vulnerabilities:

| Security Check | Implementation | Purpose |
|----------------|----------------|---------|
| Path traversal validation | `path.relative(dest, destFilename).startsWith('..')` | Prevents extracting files outside the target directory |
| Symlink target validation | `path.relative(dest, linkSrcPath).startsWith('..')` | Prevents symlinks from pointing outside the package |
| Relative path calculation | `path.relative(linkDestPath, linkSrcPath)` | Ensures symlinks use relative paths within the package |

When a symlink attempts to point outside the package boundary during extraction, an error is thrown with a detailed message indicating which file attempted to link outside the package and to which path.

Sources: [src/asar.ts:365-366](), [src/asar.ts:381-385]()

## Platform-Specific Behavior

Symlink handling differs based on the operating system platform:

```mermaid
flowchart LR
    subgraph "Platform-Specific Symlink Handling"
        Check["Check platform"]
        
        Check -->|"process.platform === 'win32'"| Windows["Windows:\nFollow links,\nExtract as regular files"]
        Check -->|"Other platforms"| Unix["Unix-like:\nCreate actual symlinks,\nPreserve link relationships"]
    end
```

On Windows:
- The `followLinks` flag is set to `true` by default
- Symlinks are extracted as regular files with the contents of their target
- This avoids permission issues since creating symlinks on Windows often requires administrator privileges

On Unix-like platforms (Linux, macOS):
- Actual symlinks are created during extraction
- The link relationship is preserved rather than copying the target file content

Sources: [src/asar.ts:354](), [src/asar.ts:372-386]()

## Testing Symlink Handling

The ASAR library includes comprehensive tests for symlink handling with specialized test utilities:

```mermaid
flowchart TD
    subgraph "Symlink Testing Infrastructure"
        CreateSymlinkApp["createSymlinkApp()"]
        TestDirectory["Test Directory Structure"]
        FilesystemTests["filesystem-spec.js"]
        
        CreateSymlinkApp --> TestDirectory
        TestDirectory --> FilesystemTests
    end
    
    subgraph "Test Directory Structure"
        Root["testPath"]
        Private["private/"]
        Var["var/ (symlink)"]
        PrivateVar["private/var/"]
        App["var/app/"]
        FileTxt["private/var/file.txt"]
        LinkFileTxt["var/app/file.txt (symlink)"]
        
        Root --> Private
        Root --> Var
        Private --> PrivateVar
        PrivateVar --> FileTxt
        Var --> App
        App --> LinkFileTxt
        Var -.->|"symlinks to"| PrivateVar
        LinkFileTxt -.->|"symlinks to"| FileTxt
    end
```

The test utilities create a standardized directory structure with various symlink types:
- A directory symlink (`var` pointing to `private/var`)
- A file symlink (`var/app/file.txt` pointing to `../file.txt`)
- Nested symlinks to verify correct handling of complex symlink chains

Tests verify that:
- Symlinks are correctly identified during packing
- Symlinks within the package's boundaries are preserved
- Security checks properly catch symlinks that point outside the package

Sources: [test/util/createSymlinkApp.js:1-47](), [test/filesystem-spec.js:1-24]()

## Symlinks in Stream-Based Packing

The ASAR library also supports creating packages from streams, which includes special handling for symlink streams:

| Stream Type | Interface | Special Properties |
|-------------|-----------|-------------------|
| Regular Files | `AsarFileStream` | `type: 'file'`, `streamGenerator` |
| Directories | `AsarDirectory` | `type: 'directory'`, `unpacked` | 
| Symlinks | `AsarSymlinkStream` | `type: 'link'`, `symlink` (target path) |

When processing a symlink stream, the library:
1. Normalizes the destination path
2. Adds the stream to the `links` array with the target path
3. Inserts the link information into the filesystem metadata

Sources: [src/asar.ts:218-244](), [src/asar.ts:252-317](), [test/util/createReadstreams.js:1-26]()

## Relative Path Resolution

One of the key aspects of symlink handling in ASAR is the calculation of relative paths when extracting symlinks:

1. The source path of the symlink target is determined
2. The destination path where the symlink will be created is identified
3. A relative path from the destination to the source is calculated
4. The symlink is created with this relative path to maintain the link relationship

This approach ensures that extracted symlinks continue to work correctly in their new location, maintaining the same relationships as in the original directory structure.

Sources: [src/asar.ts:373-386]()

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.releaserc.json](.releaserc.json)
- [README.md](README.md)
- [bin/asar.js](bin/asar.js)
- [test/cli-spec.js](test/cli-spec.js)

</details>



This document details the command line interface (CLI) for the ASAR (Atom Shell ARchive) tool. The CLI provides a set of commands for creating, inspecting, and extracting ASAR archives without writing code. For using ASAR programmatically in your applications, see [Programmatic API](#5).

## Overview

The ASAR command line tool allows you to:
- Pack directories into ASAR archives
- List contents of existing archives
- Extract entire archives or individual files
- Control packing behavior with options like excluding files or unpacking specific content

The CLI is implemented as a thin wrapper around the core ASAR library functions, providing convenient access to ASAR functionality from the terminal.

Sources: [bin/asar.js:1-82](), [README.md:15-25]()

## Installation

The ASAR CLI requires Node.js 10 or later. Install it globally using npm:

```bash
npm install --engine-strict -g @electron/asar
```

After installation, the `asar` command will be available in your terminal.

Sources: [README.md:19-23]()

## CLI Architecture

The CLI acts as an interface layer between user commands and the core ASAR library functionality. Here's how it fits into the overall architecture:

```mermaid
flowchart TD
    subgraph "User"
        UserTerminal["Terminal"]
    end

    subgraph "CLI Layer"
        AsarCLI["bin/asar.js"]
        Commander["Commander.js<br/>Command Parser"]
    end

    subgraph "Core Library"
        AsarLib["lib/asar.js<br/>Core API"]
        PackFn["createPackageWithOptions()"]
        ListFn["listPackage()"]
        ExtractFileFn["extractFile()"]
        ExtractAllFn["extractAll()"]
    end

    UserTerminal -->|"Input commands"| AsarCLI
    AsarCLI -->|"Parse commands"| Commander
    Commander -->|"pack"| PackFn
    Commander -->|"list"| ListFn
    Commander -->|"extract-file"| ExtractFileFn
    Commander -->|"extract"| ExtractAllFn
```

The CLI uses Commander.js to parse commands and options, then calls the appropriate functions in the core ASAR library to perform the requested operations.

Sources: [bin/asar.js:14-82]()

## Available Commands

The ASAR CLI supports four main commands:

```mermaid
flowchart LR
    subgraph "ASAR CLI Commands"
        CLI["asar"]
        Pack["pack (p)<br/>Create archive"]
        List["list (l)<br/>List contents"]
        ExtractFile["extract-file (ef)<br/>Extract one file"]
        Extract["extract (e)<br/>Extract entire archive"]
    end

    CLI --> Pack
    CLI --> List
    CLI --> ExtractFile
    CLI --> Extract

    subgraph "Common Options"
        PackOptions["--ordering<br/>--unpack<br/>--unpack-dir<br/>--exclude-hidden"]
        ListOptions["--is-pack"]
    end

    Pack --- PackOptions
```

Below is a detailed explanation of each command and its options.

Sources: [bin/asar.js:21-71](), [README.md:30-50]()

### Pack Command

The `pack` command (alias: `p`) creates an ASAR archive from a directory.

**Syntax:**
```
asar pack|p <dir> <output> [options]
```

**Arguments:**
- `<dir>`: Source directory to pack
- `<output>`: Output file path for the created archive

**Options:**
- `--ordering <file>`: Specifies a text file that determines the order of files in the archive
- `--unpack <expression>`: Files matching the glob pattern will not be packed into the archive
- `--unpack-dir <expression>`: Directories matching the glob pattern will not be packed
- `--exclude-hidden`: Exclude hidden files (those starting with a dot)

**Example:**
```bash
asar pack ./app app.asar --unpack *.png --exclude-hidden
```

Sources: [bin/asar.js:21-42](), [README.md:34-35](), [test/cli-spec.js:37-143]()

### List Command

The `list` command (alias: `l`) displays the contents of an ASAR archive.

**Syntax:**
```
asar list|l <archive> [options]
```

**Arguments:**
- `<archive>`: Path to the ASAR archive

**Options:**
- `-i, --is-pack`: Shows whether each file is packed or unpacked

**Example:**
```bash
asar list app.asar
asar list app.asar --is-pack
```

Sources: [bin/asar.js:44-56](), [README.md:37-38](), [test/cli-spec.js:61-155]()

### Extract File Command

The `extract-file` command (alias: `ef`) extracts a single file from an ASAR archive.

**Syntax:**
```
asar extract-file|ef <archive> <filename>
```

**Arguments:**
- `<archive>`: Path to the ASAR archive
- `<filename>`: Path of the file to extract within the archive

**Example:**
```bash
asar extract-file app.asar path/to/file.txt
```

Sources: [bin/asar.js:58-64](), [README.md:40-41](), [test/cli-spec.js:108-113]()

### Extract Command

The `extract` command (alias: `e`) extracts an entire ASAR archive to a directory.

**Syntax:**
```
asar extract|e <archive> <dest>
```

**Arguments:**
- `<archive>`: Path to the ASAR archive
- `<dest>`: Destination directory

**Example:**
```bash
asar extract app.asar ./extracted-app
```

Sources: [bin/asar.js:66-71](), [README.md:43-44](), [test/cli-spec.js:100-107]()

## Advanced Usage

### File Ordering

The `--ordering` option allows you to specify the order in which files appear in the archive. This can be useful for optimization or specific use cases.

The ordering file should contain one file path per line in any of these formats:
1. `filepath`
2. `: filepath`
3. `<number> : filepath`

**Example:**
```bash
asar pack ./app app.asar --ordering=order.txt
```

Sources: [test/cli-spec.js:184-237]()

### Unpacking Files and Directories

ASAR allows you to choose specific files and directories to remain unpacked, which is useful for:
- Files that need to be accessed directly by the filesystem
- Large files that would slow down archive loading
- Files that need system native permissions (like executables)

#### Unpacking Files with Glob Patterns

The `--unpack` option accepts glob patterns to specify which files should remain unpacked:

```bash
asar pack ./app app.asar --unpack "*.png"
```

This creates a regular `.asar` archive plus a `.asar.unpacked` directory containing the unpacked files.

#### Unpacking Directories

The `--unpack-dir` option allows you to specify directories to be unpacked:

**Example with simple directory names:**
```bash
asar pack ./app app.asar --unpack-dir "node_modules"
```

**Example with glob patterns:**
```bash
asar pack ./app app.asar --unpack-dir "{x1,x2}"
```

**Example with nested paths using globstar:**
```bash
asar pack ./app app.asar --unpack-dir "**/{x1,x2}"
```

Sources: [README.md:54-82](), [test/cli-spec.js:114-175]()

## Internal Command Flow

When you execute an ASAR CLI command, the following process occurs:

```mermaid
sequenceDiagram
    participant User as "User"
    participant CLI as "bin/asar.js"
    participant Commander as "Commander Parser"
    participant CoreAPI as "lib/asar.js API"
    participant Filesystem as "Filesystem Operations"
    
    User->>CLI: asar command [args] [options]
    CLI->>Commander: Parse command and options
    
    alt pack command
        Commander->>CoreAPI: createPackageWithOptions()
        CoreAPI->>Filesystem: Read source directory
        CoreAPI->>Filesystem: Create archive file
        Filesystem-->>User: Output: .asar file
    else list command
        Commander->>CoreAPI: listPackage()
        CoreAPI->>Filesystem: Read archive header
        Filesystem-->>CLI: Return file list
        CLI-->>User: Display file list
    else extract-file command
        Commander->>CoreAPI: extractFile()
        CoreAPI->>Filesystem: Read archive
        CoreAPI->>Filesystem: Extract specific file
        Filesystem-->>User: Output: extracted file
    else extract command
        Commander->>CoreAPI: extractAll()
        CoreAPI->>Filesystem: Read archive
        CoreAPI->>Filesystem: Extract all files
        Filesystem-->>User: Output: extracted directory
    end
```

Each command maps directly to a corresponding function in the core ASAR API, which then performs the necessary filesystem operations.

Sources: [bin/asar.js:21-71]()

## Common Use Cases and Examples

### Creating a Basic Archive

To create a simple ASAR archive from a directory:

```bash
asar pack ./my-app my-app.asar
```

### Creating an Archive with Unpacked Files

To create an archive but keep image files unpacked:

```bash
asar pack ./my-app my-app.asar --unpack "*.png" --unpack "*.jpg"
```

### Excluding Multiple Resources from Being Packed

Given the following directory structure:
```
app
├── x1
├── x2
├── y3
│   ├── x1
│   └── z1
│       └── x2
└── z4
    └── w1
```

**To exclude x1 and x2 at the top level:**
```bash
asar pack app app.asar --unpack-dir "{x1,x2}"
```

**To exclude all directories named x1 or x2 at any level:**
```bash
asar pack app app.asar --unpack-dir "**/{x1,x2}"
```

**To exclude specific paths:**
```bash
asar pack app app.asar --unpack-dir "{**/x1,**/x2,z4/w1}"
```

Sources: [README.md:54-82]()

### Listing Archive Contents

To see what's inside an archive:

```bash
asar list my-app.asar
```

To also show whether files are packed or unpacked:

```bash
asar list my-app.asar --is-pack
```

### Extracting Files

To extract a single file:

```bash
asar extract-file my-app.asar path/to/file.js
```

To extract the entire archive:

```bash
asar extract my-app.asar ./extracted-app
```

## Error Handling

The CLI provides basic error handling for common issues:

| Error Scenario | Behavior |
|----------------|----------|
| Missing arguments | Displays help message |
| File not found | Reports file not found error |
| Invalid archive | Reports error reading archive |
| Invalid command | Shows "not an asar command" message |
| Insufficient Node.js version | Displays version requirement error |

Sources: [bin/asar.js:8-12](), [bin/asar.js:73-82](), [test/cli-spec.js:108-113]()

## Relationship to the Programmatic API

The CLI is a thin wrapper around the core ASAR API. Each command corresponds directly to a function in the API:

| CLI Command | API Function |
|-------------|--------------|
| `pack` | `createPackageWithOptions()` |
| `list` | `listPackage()` |
| `extract-file` | `extractFile()` |
| `extract` | `extractAll()` |

For programmatic usage of these functions, see the [Programmatic API](#5) page.

Sources: [bin/asar.js:14-71]()

---

# Page: Programmatic API

# Programmatic API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/asar.ts](src/asar.ts)
- [test/api-spec.js](test/api-spec.js)
- [test/filesystem-spec.js](test/filesystem-spec.js)
- [test/util/createSymlinkApp.js](test/util/createSymlinkApp.js)

</details>



This page documents the JavaScript API provided by the ASAR library for programmatically creating, inspecting, and extracting ASAR (Atom Shell ARchive) files. The API allows developers to integrate ASAR archive functionality directly into their applications and build tools.

For information about using the command line interface instead, see [Command Line Interface](#4).

## API Overview

The ASAR library provides a set of functions to work with ASAR archives that can be imported into a Node.js application:

```javascript
// CommonJS
const asar = require('@electron/asar');

// ESM
import asar from '@electron/asar';
```

## API Architecture

The following diagram illustrates the main API functions and how they relate to the internal components of the ASAR system:

```mermaid
graph TD
    subgraph "External API"
        create["createPackage()"]
        createOpts["createPackageWithOptions()"]
        createFiles["createPackageFromFiles()"]
        createStreams["createPackageFromStreams()"]
        
        stat["statFile()"]
        raw["getRawHeader()"]
        list["listPackage()"]
        
        extractF["extractFile()"]
        extractA["extractAll()"]
        
        unca["uncache()"]
        uncaAll["uncacheAll()"]
    end
    
    subgraph "Internal Components"
        filesystem["Filesystem"]
        diskOps["Disk Operations"]
        crawl["Filesystem Crawler"]
        wrap["Wrapped FS"]
    end
    
    create --> createOpts
    createOpts --> createFiles
    createFiles --> filesystem
    createStreams --> filesystem
    
    stat --> diskOps
    raw --> diskOps
    list --> diskOps
    
    extractF --> diskOps
    extractA --> diskOps
    
    unca --> diskOps
    uncaAll --> diskOps
    
    createFiles --> crawl
    filesystem --> diskOps
    diskOps --> wrap
```

Sources: [src/asar.ts:36-440]()

## Package Creation Functions

### Basic Package Creation

The simplest way to create an ASAR archive is with the `createPackage` function:

```javascript
await asar.createPackage(sourceDirectory, outputFile);
```

Parameters:
- `sourceDirectory`: Path to the directory to be archived
- `outputFile`: Path where the ASAR archive will be created

Sources: [src/asar.ts:36-38]()

### Creating Packages with Options

For more control over the archive creation process:

```javascript
await asar.createPackageWithOptions(sourceDirectory, outputFile, options);
```

The `options` parameter is an object with the following properties:

| Option | Type | Description |
|--------|------|-------------|
| `dot` | boolean | Whether to include dot files (defaults to true) |
| `globOptions` | object | Options passed to the glob module |
| `ordering` | string | Path to a file specifying file order in the archive |
| `pattern` | string | Glob pattern for files to include (defaults to '/**/*') |
| `transform` | function | Function to transform file contents |
| `unpack` | string | Pattern for files to exclude from the archive |
| `unpackDir` | string | Pattern for directories to exclude from the archive |

Sources: [src/asar.ts:40-55](), [src/asar.ts:57-65]()

### Creating Packages from Specific Files

To create an archive with specific files:

```javascript
await asar.createPackageFromFiles(
  sourceDirectory, 
  outputFile, 
  filenames, 
  metadata, 
  options
);
```

Parameters:
- `sourceDirectory`: Base path for the archive
- `outputFile`: Path where the ASAR archive will be created
- `filenames`: Array of file paths relative to the source directory
- `metadata`: (Optional) Object with file metadata
- `options`: (Optional) Creation options as described above

Sources: [src/asar.ts:76-216]()

### Creating Packages from Streams

For advanced use cases, create an archive from streams:

```javascript
await asar.createPackageFromStreams(outputFile, streams);
```

The `streams` parameter is an array of objects representing files, directories, or symlinks:

```javascript
const streams = [
  {
    path: 'file.txt',           // Path in the archive
    type: 'file',               // 'file', 'directory', or 'link'
    streamGenerator: () => fs.createReadStream('/path/to/file.txt'),
    unpacked: false,            // Whether to unpack this file
    stat: fs.statSync('/path/to/file.txt')
  },
  {
    path: 'directory',
    type: 'directory',
    unpacked: false
  }
];
```

Sources: [src/asar.ts:218-317]()

### Package Creation Flow

The following diagram illustrates the process of creating an ASAR package:

```mermaid
flowchart TD
    Start["createPackage(src, dest)"]
    WithOpts["createPackageWithOptions"]
    Crawl["crawlFilesystem"]
    FromFiles["createPackageFromFiles"]
    
    InitFS["Initialize Filesystem"]
    
    subgraph "Process Files"
        ProcessFile["Process next file"]
        CheckType{"File Type?"}
        InsertDir["insertDirectory"]
        InsertFile["insertFile"]
        InsertLink["insertLink"]
        CheckUnpack{"Should Unpack?"}
        AddToUnpacked["Add to unpacked files"]
    end
    
    WriteFS["writeFilesystem"]
    
    Start --> WithOpts
    WithOpts --> Crawl
    Crawl --> FromFiles
    FromFiles --> InitFS
    
    InitFS --> ProcessFile
    
    ProcessFile --> CheckType
    CheckType -->|"Directory"| InsertDir
    CheckType -->|"File"| CheckUnpack
    CheckType -->|"Symlink"| InsertLink
    
    CheckUnpack -->|"Yes"| AddToUnpacked
    CheckUnpack -->|"No"| InsertFile
    AddToUnpacked --> InsertFile
    
    InsertDir --> ProcessFile
    InsertFile --> ProcessFile
    InsertLink --> ProcessFile
    
    ProcessFile -->|"All files processed"| WriteFS
```

Sources: [src/asar.ts:76-216]()

## Package Inspection Functions

### Listing Files

To list all files in an archive:

```javascript
const files = asar.listPackage(archivePath, options);
```

Parameters:
- `archivePath`: Path to the ASAR archive
- `options`: (Optional) Object with listing options
  - `isPack`: Boolean indicating whether to include unpacked files

Returns an array of file paths relative to the archive root.

Sources: [src/asar.ts:332-338]()

### Getting File Information

To get information about a specific file in an archive:

```javascript
const fileInfo = asar.statFile(archivePath, filename, followLinks);
```

Parameters:
- `archivePath`: Path to the ASAR archive
- `filename`: Path to the file within the archive
- `followLinks`: (Optional) Whether to follow symlinks (defaults to true)

Returns an object with file metadata such as size, offset, and executable flag.

Sources: [src/asar.ts:319-326]()

### Reading Raw Header

To get the raw header of an archive:

```javascript
const header = asar.getRawHeader(archivePath);
```

Returns the raw buffer containing the header of the ASAR archive.

Sources: [src/asar.ts:328-330]()

## Package Extraction Functions

### Extracting a Single File

To extract a single file from an archive:

```javascript
const content = asar.extractFile(archivePath, filename, followLinks);
```

Parameters:
- `archivePath`: Path to the ASAR archive
- `filename`: Path to the file within the archive
- `followLinks`: (Optional) Whether to follow symlinks (defaults to true)

Returns a buffer containing the file contents.

Sources: [src/asar.ts:340-347]()

### Extracting All Files

To extract all files from an archive:

```javascript
asar.extractAll(archivePath, destinationDirectory);
```

Parameters:
- `archivePath`: Path to the ASAR archive
- `destinationDirectory`: Directory where files will be extracted

Sources: [src/asar.ts:349-406]()

### Extraction Process

The following diagram illustrates the process of extracting files from an ASAR archive:

```mermaid
flowchart TD
    Start["extractAll(archivePath, dest)"]
    ReadFS["readFilesystemSync"]
    ListFiles["listFiles"]
    CreateDest["Create Destination Directory"]
    
    subgraph "For Each File"
        GetFile["getFile (with followLinks)"]
        CheckType{"Entry Type?"}
        MakeDir["Create Directory (mkdirpSync)"]
        HandleLink["Create Symlink (symlinkSync)"]
        ExtractFile["readFileSync"]
        WriteFile["writeFileSync"]
        SetExec{"Is Executable?"}
        Chmod["Set permissions (chmodSync)"]
    end
    
    Start --> ReadFS
    ReadFS --> ListFiles
    ListFiles --> CreateDest
    CreateDest --> GetFile
    
    GetFile --> CheckType
    CheckType -->|"Directory"| MakeDir
    CheckType -->|"Symlink"| HandleLink
    CheckType -->|"File"| ExtractFile
    
    ExtractFile --> WriteFile
    WriteFile --> SetExec
    SetExec -->|"Yes"| Chmod
    
    MakeDir --> GetFile
    HandleLink --> GetFile
    Chmod --> GetFile
    SetExec -->|"No"| GetFile
```

Sources: [src/asar.ts:349-406]()

## Cache Management Functions

### Uncaching a Single Archive

To remove a specific archive from the cache:

```javascript
asar.uncache(archivePath);
```

This is useful to free memory or ensure the latest version of an archive is used.

Sources: [src/asar.ts:408-410]()

### Uncaching All Archives

To clear all cached archives:

```javascript
asar.uncacheAll();
```

Sources: [src/asar.ts:412-414]()

## Advanced Features

### File Ordering

The order of files in an ASAR archive can impact performance. The `ordering` option allows specifying the exact order of files:

```javascript
await asar.createPackageWithOptions(src, dest, {
  ordering: 'ordering.txt'
});
```

The ordering file should contain one file path per line, relative to the source directory. The file format supports:
- Plain paths: `path/to/file.js`
- Paths with prefixes: `:path/to/file.js` or `prefix:path/to/file.js`

Sources: [src/asar.ts:95-137]()

### Unpacking Files

Some files may need to be accessed directly from the filesystem. The `unpack` and `unpackDir` options allow specifying files to be stored alongside the archive:

```javascript
await asar.createPackageWithOptions(src, dest, {
  // Unpack all .node files
  unpack: '*.node',
  // Unpack the entire node_modules directory
  unpackDir: 'node_modules'
});
```

Unpacked files are stored in a directory named `[archive-name].asar.unpacked`.

Sources: [src/asar.ts:151-164]()

### File Transformations

The `transform` option allows modifying files as they're added to the archive:

```javascript
await asar.createPackageWithOptions(src, dest, {
  transform: function(filePath) {
    if (filePath.endsWith('.js')) {
      return someTransformStream;
    }
    return undefined; // No transformation
  }
});
```

The transform function takes a file path and should return:
- A transform stream (instance of `stream.Transform`)
- `undefined` to use the file as-is

Sources: [src/asar.ts:40-55]()

### Symlink Handling

ASAR archives can include symlinks with platform-specific considerations:

- On Windows, symlinks are extracted as regular files
- On Unix-like systems, symlinks are preserved

The `followLinks` parameter in `statFile` and `extractFile` controls whether symlinks should be followed.

Sources: [src/asar.ts:351-386](), [test/util/createSymlinkApp.js:1-47]()

## Type Definitions

The ASAR library exports several TypeScript types and interfaces:

| Type | Description |
|------|-------------|
| `CreateOptions` | Options for creating packages |
| `ListOptions` | Options for listing files |
| `AsarStream` | Base type for streams in `createPackageFromStreams` |
| `AsarDirectory` | Directory entry for `createPackageFromStreams` |
| `AsarFileStream` | File entry for `createPackageFromStreams` |
| `AsarSymlinkStream` | Symlink entry for `createPackageFromStreams` |

Sources: [src/asar.ts:40-244]()

For additional details on advanced features and options, see [Advanced Features](#5.2).

## Example Usage

Here's an example showing how to create an ASAR package with various options:

```javascript
const asar = require('@electron/asar');
const path = require('path');

async function createAppPackage() {
  // Create a basic package
  await asar.createPackage('./app', './app.asar');
  
  // Create a package with options
  await asar.createPackageWithOptions('./app', './app-custom.asar', {
    // Include hidden files
    dot: true,
    // Unpack native modules
    unpack: '*.node',
    // Keep node_modules outside the archive
    unpackDir: 'node_modules',
    // Custom ordering for faster startup
    ordering: './ordering.txt'
  });
  
  // List files in the package
  const files = asar.listPackage('./app.asar');
  console.log('Files in package:', files);
  
  // Extract a specific file
  const configContent = asar.extractFile('./app.asar', 'config.json');
  console.log('Config:', JSON.parse(configContent));
  
  // Extract the entire package
  asar.extractAll('./app.asar', './extracted-app');
}

createAppPackage().catch(console.error);
```

Sources: [test/api-spec.js:27-31](), [test/api-spec.js:38-49](), [test/api-spec.js:71-75](), [test/api-spec.js:83-88](), [test/api-spec.js:100-102]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/asar.ts](src/asar.ts)
- [test/api-spec.js](test/api-spec.js)
- [test/filesystem-spec.js](test/filesystem-spec.js)
- [test/util/createSymlinkApp.js](test/util/createSymlinkApp.js)

</details>



This document provides a comprehensive reference for the programmatic API of the @electron/asar library. It covers all exported functions, their parameters, return types, and usage patterns. For information about using the command-line interface, see [Command Line Interface](#4).

## API Overview

The ASAR API provides functions for creating, reading, and extracting ASAR archives. All functions are available both as named exports and as properties on the default export.

```mermaid
flowchart TD
    subgraph "API Functions"
        API["asar API"]
        
        subgraph "Package Creation"
            Create["createPackage"]
            CreateWithOptions["createPackageWithOptions"]
            CreateFromFiles["createPackageFromFiles"]
            CreateFromStreams["createPackageFromStreams"]
        end
        
        subgraph "Archive Reading"
            Stat["statFile"]
            Header["getRawHeader"]
            List["listPackage"]
        end
        
        subgraph "Archive Extraction"
            ExtractFile["extractFile"]
            ExtractAll["extractAll"]
        end
        
        subgraph "Cache Management"
            Uncache["uncache"]
            UncacheAll["uncacheAll"]
        end
        
        API --> Create
        API --> CreateWithOptions
        API --> CreateFromFiles
        API --> CreateFromStreams
        API --> Stat
        API --> Header
        API --> List
        API --> ExtractFile
        API --> ExtractAll
        API --> Uncache
        API --> UncacheAll
    end
```

Sources: [src/asar.ts:36-414](), [src/asar.ts:428-440]()

## Usage

To use the ASAR API in your project, first install the package:

```
npm install @electron/asar
```

Then import it in your code:

```javascript
// CommonJS
const asar = require('@electron/asar');

// ES Modules
import asar from '@electron/asar';
// OR import specific functions
import { createPackage, extractAll } from '@electron/asar';
```

## Package Creation Functions

### createPackage

Creates an ASAR archive from a directory with default options.

```mermaid
sequenceDiagram
    participant Client
    participant createPackage
    participant createPackageWithOptions
    participant FilesystemCrawler
    participant Filesystem
    participant DiskOperations

    Client->>createPackage: src, dest
    createPackage->>createPackageWithOptions: src, dest, {}
    createPackageWithOptions->>FilesystemCrawler: crawl(pattern, globOptions)
    FilesystemCrawler-->>createPackageWithOptions: filenames, metadata
    createPackageWithOptions->>Filesystem: new Filesystem(src)
    createPackageWithOptions->>Filesystem: insertDirectory/insertFile/insertLink
    createPackageWithOptions->>DiskOperations: writeFilesystem(dest, filesystem, files, links)
    DiskOperations-->>createPackageWithOptions: Promise<void>
    createPackageWithOptions-->>createPackage: Promise<void>
    createPackage-->>Client: Promise<void>
```

**Signature:**
```typescript
function createPackage(src: string, dest: string): Promise<void>
```

**Parameters:**
- `src` - Source directory path to pack
- `dest` - Destination path for the ASAR archive

**Returns:** Promise that resolves when archive creation is complete

**Example:**
```javascript
await asar.createPackage('./app', './app.asar');
```

Sources: [src/asar.ts:36-38]()

### createPackageWithOptions

Creates an ASAR archive with customizable options.

**Signature:**
```typescript
function createPackageWithOptions(src: string, dest: string, options: CreateOptions): Promise<void>
```

**Parameters:**
- `src` - Source directory path to pack
- `dest` - Destination path for the ASAR archive
- `options` - Object with the following properties:
  - `dot` - Whether to include dotfiles (default: true)
  - `globOptions` - Options to pass to the glob module
  - `ordering` - Path to a file specifying the order of files in the archive
  - `pattern` - Glob pattern for selecting files (default: '/**/*')
  - `transform` - Function that can transform files during packing
  - `unpack` - Pattern for files that should remain unpacked
  - `unpackDir` - Pattern for directories that should remain unpacked

**Returns:** Promise that resolves when archive creation is complete

**Example:**
```javascript
await asar.createPackageWithOptions('./app', './app.asar', {
  dot: false, // Exclude dotfiles
  unpack: '*.node', // Keep native modules unpacked
  unpackDir: 'node_modules/native-module', // Keep directory unpacked
});
```

Sources: [src/asar.ts:40-55](), [src/asar.ts:57-65]()

### createPackageFromFiles

Creates an ASAR archive from a specific list of files.

**Signature:**
```typescript
function createPackageFromFiles(
  src: string,
  dest: string,
  filenames: string[],
  metadata?: InputMetadata,
  options?: CreateOptions
): Promise<void>
```

**Parameters:**
- `src` - Base path for the files
- `dest` - Destination path for the ASAR archive
- `filenames` - Array of filenames relative to the src path
- `metadata` - (Optional) Object with file metadata
- `options` - (Optional) Same options as createPackageWithOptions

**Returns:** Promise that resolves when archive creation is complete

**Example:**
```javascript
const filenames = ['index.html', 'styles.css', 'app.js'];
await asar.createPackageFromFiles('./app', './app.asar', filenames);
```

Sources: [src/asar.ts:76-216]()

### createPackageFromStreams

Creates an ASAR archive from a list of streams, allowing for in-memory creation of archives.

**Signature:**
```typescript
function createPackageFromStreams(dest: string, streams: AsarStreamType[]): Promise<void>
```

**Parameters:**
- `dest` - Destination path for the ASAR archive
- `streams` - Array of stream objects with the following properties:
  - `path` - Relative path within the archive
  - `streamGenerator` - Function that returns a readable stream
  - `unpacked` - Whether the file should be unpacked
  - `stat` - File stats object
  - `type` - Type of entry ('file', 'directory', or 'link')
  - `symlink` - For symlinks, the link target

**Returns:** Promise that resolves when archive creation is complete

**Example:**
```javascript
const streams = [
  {
    path: 'index.html',
    type: 'file',
    unpacked: false,
    streamGenerator: () => fs.createReadStream('path/to/index.html'),
    stat: fs.statSync('path/to/index.html')
  }
];
await asar.createPackageFromStreams('./app.asar', streams);
```

Sources: [src/asar.ts:218-244](), [src/asar.ts:252-317]()

## Archive Reading Functions

### statFile

Gets the metadata for a file in an ASAR archive.

**Signature:**
```typescript
function statFile(
  archivePath: string,
  filename: string,
  followLinks: boolean = true
): FilesystemEntry
```

**Parameters:**
- `archivePath` - Path to the ASAR archive
- `filename` - Path to the file inside the archive
- `followLinks` - Whether to follow symlinks (default: true)

**Returns:** Object with file metadata

**Example:**
```javascript
const stats = asar.statFile('./app.asar', 'index.html');
console.log(stats.size); // File size in bytes
```

Sources: [src/asar.ts:319-326]()

### getRawHeader

Gets the raw header data from an ASAR archive.

**Signature:**
```typescript
function getRawHeader(archivePath: string): Buffer
```

**Parameters:**
- `archivePath` - Path to the ASAR archive

**Returns:** Buffer containing the raw header data

**Example:**
```javascript
const header = asar.getRawHeader('./app.asar');
```

Sources: [src/asar.ts:328-330]()

### listPackage

Lists all files in an ASAR archive.

**Signature:**
```typescript
function listPackage(archivePath: string, options?: ListOptions): string[]
```

**Parameters:**
- `archivePath` - Path to the ASAR archive
- `options` - (Optional) Object with options:
  - `isPack` - Whether to include unpacked files in the listing

**Returns:** Array of file paths inside the archive

**Example:**
```javascript
const files = asar.listPackage('./app.asar');
console.log(files); // ['/index.html', '/styles.css', '/app.js', ...]
```

Sources: [src/asar.ts:332-338]()

## Archive Extraction Functions

### extractFile

Extracts a single file from an ASAR archive.

**Signature:**
```typescript
function extractFile(
  archivePath: string,
  filename: string,
  followLinks: boolean = true
): Buffer
```

**Parameters:**
- `archivePath` - Path to the ASAR archive
- `filename` - Path to the file inside the archive
- `followLinks` - Whether to follow symlinks (default: true)

**Returns:** Buffer containing the file contents

**Example:**
```javascript
const content = asar.extractFile('./app.asar', 'index.html');
console.log(content.toString()); // Contents of index.html
```

Sources: [src/asar.ts:340-347]()

### extractAll

Extracts all files from an ASAR archive to a directory.

**Signature:**
```typescript
function extractAll(archivePath: string, dest: string): void
```

**Parameters:**
- `archivePath` - Path to the ASAR archive
- `dest` - Destination directory for extracted files

**Returns:** void

**Example:**
```javascript
asar.extractAll('./app.asar', './extracted-app');
```

Sources: [src/asar.ts:349-406]()

## Cache Management Functions

### uncache

Removes an ASAR archive from the internal cache.

**Signature:**
```typescript
function uncache(archivePath: string): void
```

**Parameters:**
- `archivePath` - Path to the ASAR archive to remove from cache

**Returns:** void

**Example:**
```javascript
asar.uncache('./app.asar');
```

Sources: [src/asar.ts:408-410]()

### uncacheAll

Clears all ASAR archives from the internal cache.

**Signature:**
```typescript
function uncacheAll(): void
```

**Parameters:** None

**Returns:** void

**Example:**
```javascript
asar.uncacheAll();
```

Sources: [src/asar.ts:412-414]()

## Type Definitions

The ASAR library exports several TypeScript interfaces and types that are useful when working with the API:

| Type/Interface | Description |
|----------------|-------------|
| `CreateOptions` | Options for creating ASAR archives |
| `ListOptions` | Options for listing files in an archive |
| `AsarStream` | Base interface for stream objects |
| `AsarDirectory` | Interface for directory entries in streams |
| `AsarFileStream` | Interface for file entries in streams |
| `AsarSymlinkStream` | Interface for symlink entries in streams |
| `AsarStreamType` | Union type of all stream entry types |
| `EntryMetadata` | Metadata for archive entries |
| `InputMetadata` | Metadata used when creating archives |
| `DirectoryRecord` | Directory record in archive header |
| `FileRecord` | File record in archive header |
| `ArchiveHeader` | Complete archive header structure |

Sources: [src/asar.ts:40-55](), [src/asar.ts:218-244](), [src/asar.ts:332-334](), [src/asar.ts:418-425]()

## API Integration with ASAR Format

```mermaid
flowchart TD
    subgraph "API Functions"
        Create["createPackage*"]
        Read["statFile
        getRawHeader
        listPackage"]
        Extract["extractFile
        extractAll"]
    end
    
    subgraph "ASAR Archive Format"
        Archive["ASAR Archive File"]
        Header["Header (JSON Metadata)"]
        Content["File Content"]
        Unpacked["Unpacked Files (.asar.unpacked/)"]
        
        Archive --> Header
        Archive --> Content
        Archive -.-> Unpacked
    end
    
    Create --> Archive
    Header --> Read
    Content --> Extract
    Unpacked --> Extract
```

Sources: [src/asar.ts:36-406]()

## Advanced Usage Examples

### Creating an Archive with Ordered Files

```javascript
const fs = require('fs');
const path = require('path');
const asar = require('@electron/asar');

// Create an ordering file
const orderingContent = `
app.js
index.html
styles/main.css
`;
fs.writeFileSync('ordering.txt', orderingContent);

// Create the archive with custom ordering
await asar.createPackageWithOptions('./app', './app.asar', {
  ordering: 'ordering.txt'
});
```

### Creating an Archive with Transformed Files

```javascript
const asar = require('@electron/asar');
const { createGzip } = require('zlib');

// Simple transform function that compresses files
function transform(filePath) {
  if (filePath.endsWith('.js') || filePath.endsWith('.css')) {
    return createGzip();
  }
  return undefined; // No transformation for other files
}

await asar.createPackageWithOptions('./app', './app.asar', {
  transform: transform
});
```

### Using Stream-Based API for In-Memory Archive Creation

```javascript
const asar = require('@electron/asar');
const fs = require('fs');

// Create stream objects
const streams = [
  {
    path: 'index.html',
    type: 'file',
    unpacked: false,
    streamGenerator: () => fs.createReadStream('index.html'),
    stat: fs.statSync('index.html')
  },
  {
    path: 'assets',
    type: 'directory',
    unpacked: false
  },
  {
    path: 'assets/logo.png',
    type: 'file',
    unpacked: true, // Keep this file unpacked
    streamGenerator: () => fs.createReadStream('logo.png'),
    stat: fs.statSync('logo.png')
  }
];

await asar.createPackageFromStreams('./app.asar', streams);
```

Sources: [src/asar.ts:40-55](), [src/asar.ts:218-244](), [src/asar.ts:252-317](), [test/api-spec.js:50-61]()

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/asar.ts](src/asar.ts)
- [test/api-spec.js](test/api-spec.js)
- [test/cli-spec.js](test/cli-spec.js)
- [test/filesystem-spec.js](test/filesystem-spec.js)
- [test/util/createSymlinkApp.js](test/util/createSymlinkApp.js)

</details>



This page documents the advanced features and customization options available in the ASAR library. While the basic functionality is covered in the [Programmatic API](#5.1) section, this document focuses on more specialized capabilities that allow for fine-tuned control over ASAR archive creation and extraction.

## Table of Contents

## 1. Unpacking Options

ASAR provides the ability to keep certain files or directories outside the archive while still tracking them in the header metadata. This feature is useful for files that need to be accessed directly by the operating system, such as native modules, or large files that you want to access without loading the entire archive.

### Unpacking Files

Files can be excluded from packing using the `unpack` option, which accepts glob patterns:

```javascript
await asar.createPackageWithOptions(
  'source/directory',
  'output.asar',
  { unpack: '*.png' } // All PNG files will be unpacked
);
```

Unpacked files are stored in a directory named `output.asar.unpacked` alongside the ASAR archive.

### Unpacking Directories

Entire directories can be unpacked using the `unpackDir` option:

```javascript
await asar.createPackageWithOptions(
  'source/directory',
  'output.asar',
  { unpackDir: 'node_modules' } // Keep node_modules outside the archive
);
```

You can also use glob patterns with the `unpackDir` option:

```javascript
await asar.createPackageWithOptions(
  'source/directory',
  'output.asar',
  { unpackDir: '{dir1,dir2}' } // Unpack dir1 and dir2
);
```

Sources: [src/asar.ts:21-34](), [src/asar.ts:151-164]()

### Smart Unpacking Logic

The diagram below illustrates how the ASAR library determines whether a file or directory should be unpacked:

```mermaid
flowchart TD
    subgraph "Unpacking Decision Process"
        Start["Process file/directory"]
        IsDir["Is it a directory?"]
        CheckUnpackDirPattern["Check against unpackDir pattern"]
        CheckParentDir["Check if parent directory is unpacked"]
        CheckUnpackPattern["Check against unpack pattern"]
        UnpackItem["Mark for unpacking"]
        PackItem["Include in ASAR archive"]
        
        Start --> IsDir
        IsDir -->|"Yes"| CheckUnpackDirPattern
        IsDir -->|"No"| CheckUnpackPattern
        
        CheckUnpackDirPattern -->|"Matches"| UnpackItem
        CheckUnpackDirPattern -->|"No match"| CheckParentDir
        CheckParentDir -->|"Parent unpacked"| UnpackItem
        CheckParentDir -->|"Parent not unpacked"| PackItem
        
        CheckUnpackPattern -->|"Matches"| UnpackItem
        CheckUnpackPattern -->|"No match"| CheckParentDir
    end
```

Sources: [src/asar.ts:151-164](), [src/asar.ts:166-195]()

## 2. File Ordering

ASAR allows you to specify the order in which files are packed into the archive. This can be useful for optimizing load performance by ensuring frequently accessed files are located at the beginning of the archive.

### Ordering File Format

The ordering is specified via a text file that lists the relative paths of files in the desired order. The library supports three formats for this file:

1. Simple paths:
   ```
   file1.txt
   dir1/file2.txt
   ```

2. Colon-prefixed paths:
   ```
   : file1.txt
   : dir1/file2.txt
   ```

3. Numbered paths:
   ```
   1 : file1.txt
   2 : dir1/file2.txt
   ```

### Using File Ordering

The ordering file is specified with the `ordering` option:

```javascript
await asar.createPackageWithOptions(
  'source/directory',
  'output.asar',
  { ordering: 'path/to/ordering-file.txt' }
);
```

The library outputs the percentage of files covered by the ordering file and places any files not specified in the ordering at the end of the archive.

```mermaid
flowchart TD
    subgraph "File Ordering Process"
        Start["Start packing"]
        ReadOrderFile["Read ordering file"]
        ParseOrderFile["Parse file paths"]
        SortFiles["Sort files according to ordering"]
        AddRemaining["Add remaining files"]
        PackFiles["Write files to archive"]
        
        Start --> ReadOrderFile
        ReadOrderFile --> ParseOrderFile
        ParseOrderFile --> SortFiles
        SortFiles --> AddRemaining
        AddRemaining --> PackFiles
    end
```

Sources: [src/asar.ts:95-139](), [test/cli-spec.js:184-237]()

## 3. File Transformations

ASAR provides the ability to transform files as they're being packed into the archive. This can be used for tasks like minification, transpilation, or encryption.

### Transform Function

The transform option accepts a function that receives the file path and returns a transform stream or undefined:

```javascript
await asar.createPackageWithOptions(
  'source/directory',
  'output.asar',
  {
    transform: function(filePath) {
      if (filePath.endsWith('.js')) {
        // Return a transform stream for JavaScript files
        return someTransformStream;
      }
      // Return undefined for other files (no transformation)
      return undefined;
    }
  }
);
```

The transform function allows for selective file processing:

```mermaid
flowchart TD
    subgraph "File Transformation Process"
        FileRead["Read file from disk"]
        TransformCheck["Check if transform needed"]
        ApplyTransform["Apply transformation"]
        SkipTransform["Use original content"]
        WriteToArchive["Write to archive"]
        
        FileRead --> TransformCheck
        TransformCheck -->|"Yes"| ApplyTransform
        TransformCheck -->|"No"| SkipTransform
        ApplyTransform --> WriteToArchive
        SkipTransform --> WriteToArchive
    end
```

Sources: [src/asar.ts:41-55](), [test/api-spec.js:50-61]()

## 4. Stream-Based API

ASAR provides a powerful API for creating archives from streams, which is useful for scenarios where files exist in memory or are generated on-the-fly.

### Creating Packages from Streams

The `createPackageFromStreams` function accepts an array of stream objects that define files, directories, and symbolic links:

```javascript
await asar.createPackageFromStreams('output.asar', [
  {
    // Directory entry
    type: 'directory',
    path: 'dir1',
    unpacked: false
  },
  {
    // File entry
    type: 'file',
    path: 'dir1/file.txt',
    unpacked: false,
    stat: { mode: 0o644 },
    streamGenerator: () => createReadStream('some-content')
  }
]);
```

Each stream object must include:
- `type`: 'file', 'directory', or 'link'
- `path`: Relative path within the archive
- `unpacked`: Whether the item should be unpacked
- For files: `stat` and `streamGenerator`
- For symlinks: `symlink` property containing the link target

```mermaid
flowchart TD
    subgraph "Stream-Based Package Creation"
        Start["Start stream-based packing"]
        ProcessStreams["Process stream entries in order"]
        HandleDirectory["Create directory entry"]
        HandleFile["Create file entry"]
        HandleSymlink["Create symlink entry"]
        WriteArchive["Write archive to disk"]
        
        Start --> ProcessStreams
        ProcessStreams --> HandleDirectory
        ProcessStreams --> HandleFile
        ProcessStreams --> HandleSymlink
        HandleDirectory --> WriteArchive
        HandleFile --> WriteArchive
        HandleSymlink --> WriteArchive
    end
```

Sources: [src/asar.ts:218-244](), [src/asar.ts:252-317](), [test/api-spec.js:177-202]()

## 5. Advanced Glob Options

When creating packages, you can pass additional glob options to control how files are discovered and included.

### Glob Configuration

The `globOptions` property allows you to configure the underlying glob implementation:

```javascript
await asar.createPackageWithOptions(
  'source/directory',
  'output.asar',
  {
    globOptions: {
      dot: true,       // Include dot files
      ignore: ['*.log'], // Exclude log files
      nosort: true     // Don't sort the files (better performance)
    }
  }
);
```

This can be especially important when dealing with large directories or specialized filename patterns.

Sources: [src/asar.ts:57-62](), [test/api-spec.js:165-176]()

## 6. Excluding Hidden Files

Hidden files (those starting with a dot on Unix-like systems) can be excluded using the `dot` option:

```javascript
await asar.createPackageWithOptions(
  'source/directory',
  'output.asar',
  { dot: false }
);
```

This is useful for avoiding packaging of version control files (.git), editor config files (.vscode), and other hidden files that aren't needed in the distributed application.

Sources: [src/asar.ts:38-49](), [test/api-spec.js:38-49]()

## 7. ASAR Archive Integrity Verification

The ASAR library includes functionality to verify the integrity of archives. This is particularly important for archives containing unpacked files and symlinks.

```mermaid
flowchart TD
    subgraph "ASAR Structure with Advanced Features"
        Archive["ASAR Archive"]
        Header["Header"]
        Files["Packed Files"]
        UnpackedDir["Unpacked Directory"]
        
        Archive --> Header
        Archive --> Files
        Header --> Metadata["File Metadata"]
        Metadata --> FileEntries["File Entries"]
        FileEntries --> Properties["Properties:
        - Size
        - Offset
        - Executable Flag
        - Integrity Hash
        - Unpacked Flag"]
        
        Archive -.-> UnpackedDir
        UnpackedDir --> UnpackedFiles["Unpacked Files"]
    end
```

When an ASAR archive is created with unpacked files or directories, the library ensures that the header maintains correct references to these files, and verifies their integrity and existence when the archive is accessed.

Sources: [test/api-spec.js:28-30](), [test/api-spec.js:43-45](), [test/api-spec.js:56-57](), [test/api-spec.js:66-67](), [test/api-spec.js:174-175]()

## Summary

The ASAR library provides a rich set of advanced features that allow for fine-tuned control over archive creation and extraction. These features enable specialized use cases such as optimizing load time, selectively transforming files, handling symbolic links securely, and working with in-memory file streams.

This flexibility makes ASAR suitable for a wide range of applications beyond basic file archiving, particularly in the Electron ecosystem where resource management and load optimization are critical.

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package.json](package.json)
- [tsconfig.json](tsconfig.json)
- [yarn.lock](yarn.lock)

</details>



This guide provides detailed instructions for developers who want to contribute to the @electron/asar library. It covers setting up your development environment, building from source, running tests, and understanding the contribution workflow. For specific details about the development environment setup, see [Development Environment](#6.1), for testing details see [Testing Framework](#6.2), and for CI/CD information see [CI/CD Pipeline](#6.3).

## Getting Started

The ASAR project is a TypeScript-based library that helps create, extract, and manipulate ASAR archive files for Electron applications. To contribute effectively, you'll need to set up a proper development environment.

### Prerequisites

- Node.js >= 10.12.0
- Yarn package manager
- Git

Sources: [package.json:14-16]()

## Development Environment Setup

1. Clone the repository:
   ```bash
   git clone https://github.com/electron/asar.git
   cd asar
   ```

2. Install dependencies:
   ```bash
   yarn install
   ```

3. Build the project:
   ```bash
   yarn build
   ```

### Project Structure

```mermaid
graph TD
    subgraph "Project Structure"
        S["Source Code"] --> SRC["src/"]
        S --> LIB["lib/"]
        S --> BIN["bin/"]
        
        SRC --> TS["TypeScript Files<br/>.ts"]
        LIB --> JS["Compiled JavaScript<br/>.js"]
        BIN --> ENTRY["Entry Point<br/>asar.js"]
        
        TEST["test/"] --> TEST_FILES["Test Files<br/>.js"]
    end
```

Sources: [package.json:5-13](), [tsconfig.json:1-28]()

## Building the Project

The ASAR project uses TypeScript, which is compiled to JavaScript. The build process is handled by the TypeScript compiler with the configuration defined in `tsconfig.json`.

### Build Commands

- `yarn build`: Builds the project using TypeScript
- `yarn prepare`: Also builds the project (runs during npm install)

### TypeScript Configuration

The TypeScript configuration is set up with the following key settings:

| Setting | Value | Purpose |
|---------|-------|---------|
| Module | CommonJS | For Node.js compatibility |
| Target | ES2017 | JavaScript version to compile to |
| Output Directory | lib/ | Destination for compiled files |
| Source Maps | Enabled | For debugging |
| Declaration | Enabled | Generates TypeScript definition files |
| Strict Mode | Enabled | For type safety |

Sources: [tsconfig.json:2-23](), [package.json:29-39]()

## Code Structure and Dependencies

### Core Dependencies

ASAR relies on several key libraries to function properly:

| Dependency | Version | Purpose |
|------------|---------|---------|
| commander | ^5.0.0 | Command-line interface parsing |
| glob | ^7.1.6 | File pattern matching |
| minimatch | ^3.0.4 | Matching file paths against patterns |

### Development Dependencies

These libraries help with development, testing, and building:

| Dev Dependency | Purpose |
|----------------|---------|
| typescript | Compiles TypeScript to JavaScript |
| mocha | Test framework |
| electron-mocha | Electron-specific test runner |
| chai | Assertion library for tests |
| prettier | Code formatting |

Sources: [package.json:41-58]()

## Source Code Architecture

The ASAR codebase is organized into several core components that work together to provide the archive functionality:

```mermaid
graph TD
    subgraph "Source Code Architecture"
        CLI["Command Line Interface<br/>bin/asar.js"] --> API["API Layer<br/>lib/asar.js"]
        API --> Core["Core Implementation<br/>src/asar.ts"]
        
        Core --> FS["Filesystem<br/>src/filesystem.ts"]
        Core --> CR["Crawler<br/>src/crawlfs.ts"]
        Core --> DISK["Disk Operations<br/>src/disk.ts"]
        Core --> INT["Integrity<br/>src/integrity.ts"]
        
        FS --> WFS["Wrapped FS<br/>src/wrapped-fs.ts"]
        CR --> WFS
        DISK --> WFS
    end
```

Sources: [package.json:5-8]()

## Testing

ASAR uses a comprehensive testing approach with both Mocha for standard tests and Electron-Mocha for Electron-specific tests.

### Running Tests

- `yarn test`: Runs linting and all tests
- `yarn mocha`: Runs just the tests
- `yarn mocha:watch`: Runs tests in watch mode for development
- `yarn mocha:update`: Updates test snapshots

### Test Structure

Tests in the ASAR project verify both the programmatic API and the command-line interface:

```mermaid
flowchart TD
    subgraph "Testing Framework"
        TestRunner["Test Runner<br/>Mocha/Electron-Mocha"]
        
        subgraph "API Tests"
            API_Create["Create Archive Tests"]
            API_Extract["Extract Tests"]
            API_List["List Tests"]
            API_Integrity["Integrity Tests"]
        end
        
        subgraph "CLI Tests"
            CLI_Pack["pack Command Tests"]
            CLI_Extract["extract Command Tests"]
            CLI_ExtractFile["extract-file Command Tests"]
            CLI_List["list Command Tests"]
        end
        
        TestRunner --> API_Tests["API Tests"]
        TestRunner --> CLI_Tests["CLI Tests"]
        
        API_Tests --> API_Create
        API_Tests --> API_Extract
        API_Tests --> API_List
        API_Tests --> API_Integrity
        
        CLI_Tests --> CLI_Pack
        CLI_Tests --> CLI_Extract
        CLI_Tests --> CLI_ExtractFile
        CLI_Tests --> CLI_List
    end
```

Sources: [package.json:31-34]()

## Contribution Workflow

When contributing to the ASAR project, follow these steps to ensure a smooth process:

### 1. Code Style and Formatting

The project uses Prettier for code formatting:

- `yarn prettier:check`: Checks code formatting
- `yarn prettier:write`: Automatically fixes formatting issues

### 2. Development Cycle

```mermaid
flowchart LR
    subgraph "Development Cycle"
        A["Fork Repository"] --> B["Create Branch"]
        B --> C["Make Changes"]
        C --> D["Run Tests"]
        D --> E["Format Code"]
        E --> F["Submit PR"]
        F --> G["Code Review"]
        G --> H["Merge"]
    end
```

Sources: [package.json:35-38]()

## CI/CD Pipeline

The ASAR project uses GitHub Actions for continuous integration and deployment.

### Test Workflow

Tests run automatically on:
- Pull requests
- Pushes to the main branch
- Weekly scheduled runs

The test matrix includes multiple Node.js versions and operating systems to ensure cross-platform compatibility.

### Release Workflow

When changes are merged to the main branch, the release workflow:
1. Runs all tests
2. Updates the version number
3. Publishes the package to npm

```mermaid
flowchart TD
    subgraph "CI/CD Pipeline"
        PR["Pull Request"] --> Tests["Run Tests"]
        Push["Push to main"] --> Tests
        Schedule["Weekly Schedule"] --> Tests
        
        Tests --> Success["Tests Pass"]
        Success --> Release["Release Workflow"]
        
        Release --> Publish["Publish to npm"]
    end
```

Sources: [package.json:18-28]()

## Debugging Tips

When developing features or fixing bugs in ASAR, these debugging approaches can be helpful:

1. **Source Maps**: The project generates source maps for easier debugging
2. **Manual Testing**: Test your changes with actual ASAR archives
3. **Logging**: Add temporary console logs for troubleshooting
4. **Incremental Building**: TypeScript is configured for incremental builds

Sources: [tsconfig.json:8]()

## Common Development Tasks

Here are some common tasks you might need to perform during development:

### Adding a New Feature

1. Determine whether the feature belongs in the CLI, the API, or both
2. Implement the core functionality in the appropriate TypeScript file
3. If it's a CLI feature, add it to the command handler in `bin/asar.js`
4. If it's an API feature, expose it through `lib/asar.js`
5. Add tests to verify the feature works correctly
6. Update documentation to reflect the new functionality

### Fixing a Bug

1. Write a failing test that demonstrates the bug
2. Fix the implementation to make the test pass
3. Ensure all other tests continue to pass
4. Submit a pull request with the fix

Sources: [package.json:29-39]()

By following this development guide, you should be able to contribute effectively to the ASAR project. If you have any questions or need further clarification, feel free to open an issue on the GitHub repository.

---

# Page: Development Environment

# Development Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package.json](package.json)
- [tsconfig.json](tsconfig.json)
- [yarn.lock](yarn.lock)

</details>



This document provides information about setting up a development environment for the ASAR project, building the codebase from source, and understanding the code organization. It serves as a guide for new contributors who want to work on the ASAR library codebase.

For information about the test infrastructure, see [Testing Framework](#6.2). For information about the CI/CD pipeline, see [CI/CD Pipeline](#6.3).

## Prerequisites

To work with the ASAR codebase, you need the following prerequisites installed:

- **Node.js**: Version 10.12.0 or higher (as specified in package.json)
- **Yarn**: For package management (alternatively npm can be used)

Sources: [package.json:14-16]()

## Setting Up the Development Environment

Setting up a development environment for ASAR is straightforward:

1. Clone the repository:
   ```bash
   git clone https://github.com/electron/asar.git
   cd asar
   ```

2. Install dependencies:
   ```bash
   yarn install
   ```

3. Build the project:
   ```bash
   yarn build
   ```

## Project Structure

The ASAR codebase is organized as follows:

```mermaid
graph TD
    subgraph "Project Structure"
        root["Root Directory"]
        src["src/ - TypeScript Source"]
        lib["lib/ - Compiled JavaScript"]
        bin["bin/ - Command-line Executable"]
        test["test/ - Test Files"]
        
        root --> src
        root --> lib
        root --> bin
        root --> test
        
        srcFiles["TypeScript Files:
        - asar.ts
        - filesystem.ts
        - disk.ts
        - crawlfs.ts
        - integrity.ts
        - wrapped-fs.ts"]
        
        src --> srcFiles
    end
```

Sources: [package.json:10-12](), [tsconfig.json:25-27]()

### Key Files and Directories

- **src/**: Contains the TypeScript source code for the ASAR library
- **lib/**: Contains the compiled JavaScript code (generated from TypeScript)
- **bin/**: Contains the command-line executable (asar.js)
- **test/**: Contains test files for verifying functionality

The compiled output in the `lib` directory is what gets published to npm.

## Build Configuration

The ASAR project uses TypeScript for development. The TypeScript configuration is defined in `tsconfig.json`:

```mermaid
graph TD
    subgraph "TypeScript Configuration"
        tsconfig["tsconfig.json"]
        
        moduleSettings["Module Settings:
        - CommonJS module system
        - ES2017 target
        - Node.js module resolution"]
        
        strictSettings["Type Checking:
        - strict: true
        - noImplicitAny: true
        - strictNullChecks: true"]
        
        outputSettings["Output Settings:
        - outDir: lib/
        - sourceMap: true
        - declaration: true"]
        
        tsconfig --> moduleSettings
        tsconfig --> strictSettings
        tsconfig --> outputSettings
    end
```

Sources: [tsconfig.json:2-23]()

Key TypeScript configuration options:
- Uses CommonJS module system for Node.js compatibility
- Targets ES2017 JavaScript
- Generates source maps for debugging
- Enables strict type checking
- Outputs declaration files (.d.ts) for TypeScript consumers
- Outputs compiled JavaScript to the `lib` directory

## Build Process

The build process for ASAR is handled by the TypeScript compiler. When you run the build command, it compiles the TypeScript code in the `src` directory to JavaScript in the `lib` directory.

```mermaid
flowchart LR
    subgraph "Build Process"
        src["src/*.ts"] --> tsc["TypeScript Compiler (tsc)"] --> lib["lib/*.js + lib/*.d.ts"]
    end
```

Sources: [package.json:29-30](), [tsconfig.json:10]()

To build the project:

```bash
yarn build
```

This runs the TypeScript compiler with the configuration specified in `tsconfig.json`.

## Development Workflow

The development workflow for ASAR typically involves the following steps:

```mermaid
flowchart TD
    subgraph "Development Workflow"
        clone["Clone Repository"]
        install["Install Dependencies"]
        modify["Modify Source Code"]
        build["Build (yarn build)"]
        test["Run Tests (yarn test)"]
        lint["Check Formatting (yarn lint)"]
        fix["Fix Formatting (yarn prettier:write)"]
        
        clone --> install
        install --> modify
        modify --> build
        build --> test
        test --> |Passes| PR["Create Pull Request"]
        test --> |Fails| modify
        lint --> |Passes| PR
        lint --> |Fails| fix
        fix --> lint
    end
```

Sources: [package.json:29-39]()

### Common Development Tasks

The project includes several npm scripts for common development tasks:

| Command | Description |
|---------|-------------|
| `yarn build` | Compiles TypeScript code to JavaScript |
| `yarn test` | Runs linting and tests |
| `yarn mocha` | Runs tests with both electron-mocha and regular mocha |
| `yarn lint` | Checks code formatting |
| `yarn prettier` | Runs the Prettier formatter |
| `yarn prettier:check` | Checks if files comply with Prettier rules |
| `yarn prettier:write` | Fixes formatting issues automatically |

Sources: [package.json:29-39]()

## Dependencies

The ASAR project has a minimal set of runtime dependencies and development dependencies.

### Runtime Dependencies

These are the libraries that ASAR depends on at runtime:

```mermaid
graph TD
    subgraph "Runtime Dependencies"
        asar["@electron/asar"]
        commander["commander - Command-line parsing"]
        glob["glob - File pattern matching"]
        minimatch["minimatch - Pattern matching"]
        
        asar --> commander
        asar --> glob
        asar --> minimatch
    end
```

Sources: [package.json:41-45]()

### Development Dependencies

These are the tools used during development but not required at runtime:

```mermaid
graph TD
    subgraph "Development Dependencies"
        devDeps["Development Tools"]
        
        typescript["typescript - Language compiler"]
        types["@types/* - TypeScript definitions"]
        testing["Testing:
        - chai
        - mocha
        - electron-mocha"]
        formatting["Formatting:
        - prettier"]
        
        devDeps --> typescript
        devDeps --> types
        devDeps --> testing
        devDeps --> formatting
    end
```

Sources: [package.json:46-58]()

## CI Environment

The project uses continuous integration to ensure code quality. When you submit a pull request or push to the main branch, automated tests run in the GitHub Actions workflow.

To ensure your changes will pass in CI:

1. Make sure your code builds without errors: `yarn build`
2. Verify tests pass: `yarn test`
3. Ensure code formatting is correct: `yarn lint`

## Debugging

When debugging ASAR, you can leverage the source maps that are generated during the build process. This allows you to debug the TypeScript code directly, even though Node.js is executing the compiled JavaScript.

You can use standard Node.js debugging techniques with the source maps enabled.

## Conclusion

The ASAR development environment is straightforward to set up and uses common JavaScript/TypeScript development tools. By following the workflow described in this document, you can contribute to the ASAR project effectively.

For more detailed information about the testing framework, refer to the [Testing Framework](#6.2) page, and for information about the CI/CD pipeline, see the [CI/CD Pipeline](#6.3) page.

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.mocharc.js](.mocharc.js)
- [test/__snapshots__/cli-spec.js.snap](test/__snapshots__/cli-spec.js.snap)
- [test/mocha.setup.js](test/mocha.setup.js)
- [test/util/compareDirectories.js](test/util/compareDirectories.js)
- [test/util/compareFiles.js](test/util/compareFiles.js)

</details>



## Purpose and Scope

This document describes the testing infrastructure of the ASAR project, detailing how tests are organized, how they can be run, and how to add new tests. The framework ensures that ASAR's functionality remains correct and reliable across operating systems and Node.js versions. This page focuses on the technical implementation of the testing system itself, not the specific test cases or testing strategy.

For information about the CI/CD pipeline that runs these tests, see [CI/CD Pipeline](#6.3).

## Overview of Testing Architecture

The ASAR project employs a comprehensive testing framework built on Mocha with additional utilities for comparing files, directories, and handling test fixtures. Tests are organized to cover both the programmatic API and the command-line interface.

```mermaid
graph TD
    subgraph "Test Runner"
        Mocha["Mocha Test Runner"]
        MochaConfig[".mocharc.js"]
        SetupFile["test/mocha.setup.js"]
    end

    subgraph "Test Categories"
        APITests["API Tests"]
        CLITests["CLI Tests"]
        FilesystemTests["Filesystem Tests"]
    end

    subgraph "Test Utilities"
        CompareFiles["compareFiles.js"]
        CompareDirectories["compareDirectories.js"]
    end

    subgraph "Assertion & Snapshot"
        Chai["Chai Assertions"]
        JestSnapshot["Jest Snapshot Plugin"]
    end

    Mocha --> MochaConfig
    MochaConfig --> SetupFile
    SetupFile --> Chai
    SetupFile --> JestSnapshot

    Mocha --> APITests
    Mocha --> CLITests
    Mocha --> FilesystemTests

    APITests --> CompareFiles
    APITests --> CompareDirectories
    CLITests --> CompareFiles
    CLITests --> JestSnapshot
    FilesystemTests --> CompareDirectories
```

Sources: [.mocharc.js:1-8](), [test/mocha.setup.js:1-4]()

## Test Configuration

The ASAR project uses Mocha as its test runner, with a specific configuration defined in `.mocharc.js`. This configuration includes:

- Watching specific files for changes during development
- Running tests recursively through directories
- Loading a setup file before tests
- Preventing accidental merges of `test.only` in CI
- Using the "spec" reporter for readable output
- Defining the test file pattern

```mermaid
flowchart LR
    subgraph "Mocha Configuration"
        MochaConfig[".mocharc.js"]
        WatchFiles["watch-files: test/**/*.js, lib/**/*.js"]
        Recursive["recursive: true"]
        SetupFile["file: ./test/mocha.setup.js"]
        ForbidOnly["forbid-only: process.env.CI ?? false"]
        Reporter["reporter: spec"]
        Spec["spec: test/**/*-spec.js"]
    end

    MochaConfig --> WatchFiles
    MochaConfig --> Recursive
    MochaConfig --> SetupFile
    MochaConfig --> ForbidOnly
    MochaConfig --> Reporter
    MochaConfig --> Spec
```

Sources: [.mocharc.js:1-8]()

## Test Utilities

The ASAR project includes specialized utilities to assist with testing, particularly for comparing files and directories. These utilities enable verification that archives are created and extracted correctly.

### File Comparison Utility

The `compareFiles.js` utility compares two files to ensure they have identical content and properties, including symlink status and targets if applicable.

```mermaid
flowchart TD
    compFiles["compFiles(actualFilePath, expectedFilePath)"] --> SpecUpdate{{"ELECTRON_ASAR_SPEC_UPDATE?"}}
    SpecUpdate -->|Yes| UpdateExpected["Update expected file content"]
    SpecUpdate -->|No| SkipUpdate["Skip update"]
    UpdateExpected --> ReadFiles
    SkipUpdate --> ReadFiles
    
    ReadFiles["Read both files"] --> CompareContent["Compare file content"]
    CompareContent --> CheckSymlink["Check if files are symlinks"]
    CheckSymlink --> CompareSymlink["Compare symlink targets if applicable"]
    
    subgraph "Helper Functions"
        isSymbolicLinkSync["isSymbolicLinkSync(path)"]
    end
```

Sources: [test/util/compareFiles.js:1-36]()

### Directory Comparison Utility

The `compareDirectories.js` utility compares two directories recursively, checking for differences in file structure, content, and metadata.

```mermaid
flowchart TD
    CompareDir["compareDirectories(dirA, dirB)"] --> CrawlFS["crawlFilesystem for both directories"]
    CrawlFS --> GetRelativePaths["Get relative paths"]
    GetRelativePaths --> FindDifferences["Find files only in A, only in B, or in both"]
    FindDifferences --> CheckBothFiles["For files in both, check content"]
    CheckBothFiles --> BuildErrorMsg["Build error message if differences found"]
    
    subgraph "Error Reporting Categories"
        OnlyInA["Files only in directory A"]
        OnlyInB["Files only in directory B"]
        DifferentContent["Files with different content"]
    end
    
    BuildErrorMsg --> OnlyInA
    BuildErrorMsg --> OnlyInB
    BuildErrorMsg --> DifferentContent
```

Sources: [test/util/compareDirectories.js:1-60]()

## Testing Methodologies

### Snapshot Testing

The ASAR project incorporates snapshot testing, which captures the output of various operations (like archive creation) and compares it against previously stored snapshots to detect regressions.

```mermaid
flowchart LR
    subgraph "Snapshot Testing Flow"
        TestCode["Test Code"]
        GenerateOutput["Generate Output"]
        CompareSnapshot["Compare with Stored Snapshot"]
        UpdateSnapshot["Update Snapshot (if needed)"]
        Assert["Assert Result"]
    end
    
    TestCode --> GenerateOutput
    GenerateOutput --> CompareSnapshot
    CompareSnapshot -->|"Matches"| Assert
    CompareSnapshot -->|"Doesn't Match"| ManualCheck["Manual verification needed"]
    ManualCheck -->|"Expected change"| UpdateSnapshot
    UpdateSnapshot --> Assert
```

Sources: [test/mocha.setup.js:1-4](), [test/__snapshots__/cli-spec.js.snap:1-1047]()

### Test Structure Example

Below is an example of how a typical CLI test might be structured, based on the snapshot files:

```mermaid
flowchart TD
    CLITest["CLI Test"] --> SetupFixture["Create test fixture directory"]
    SetupFixture --> CreateFiles["Create test files"]
    CreateFiles --> ExecuteCLI["Execute CLI command"]
    ExecuteCLI --> VerifyOutput["Verify command output"]
    VerifyOutput --> CheckArchive["Check archive structure"]
    CheckArchive --> CheckUnpacked["Check unpacked files"]
    CheckUnpacked --> Cleanup["Clean up test fixture"]
```

Sources: [test/__snapshots__/cli-spec.js.snap:3-77]()

## Running Tests

To run the ASAR tests, you can use the following commands:

| Command | Description |
|---------|-------------|
| `npm test` | Run all tests once |
| `npm test -- --watch` | Run tests and watch for changes |
| `npm test -- -g "pattern"` | Run tests matching a specific pattern |
| `ELECTRON_ASAR_SPEC_UPDATE=1 npm test` | Run tests and update snapshots |

The test runner will execute all tests found in the `test/**/*-spec.js` pattern.

Sources: [.mocharc.js:1-8]()

## Writing New Tests

When writing new tests for the ASAR project, follow these guidelines:

### Test File Organization

Tests should be organized into appropriate categories:

| Test Type | Location | Purpose |
|-----------|----------|---------|
| API Tests | `test/api-spec.js` | Test the programmatic API functions |
| CLI Tests | `test/cli-spec.js` | Test the command-line interface |
| Filesystem Tests | `test/filesystem-spec.js` | Test filesystem operations |

### Using Test Utilities

The test utilities provide powerful functions to verify ASAR's behavior:

```mermaid
flowchart TD
    subgraph "Test File Structure"
        Describe["describe('feature')"]
        BeforeEach["beforeEach() - Setup test fixtures"]
        AfterEach["afterEach() - Clean up"]
        It["it('should do something')"]
    end

    subgraph "Test Utilities"
        CompareFiles["compareFiles()"]
        CompareDirectories["compareDirectories()"]
    end

    Describe --> BeforeEach
    BeforeEach --> It
    It --> CompareFiles
    It --> CompareDirectories
    It --> AfterEach
```

Sources: [test/util/compareFiles.js:1-36](), [test/util/compareDirectories.js:1-60]()

### Snapshot Testing

For CLI tests, snapshot testing is particularly useful:

1. Write a test that produces deterministic output
2. Use `.toMatchSnapshot()` to capture the output
3. Run tests with `ELECTRON_ASAR_SPEC_UPDATE=1` to update snapshots when making intentional changes

Sources: [test/mocha.setup.js:1-4]()

## Integration with CI/CD

The testing framework is integrated with the CI/CD pipeline, ensuring tests run automatically on different platforms and Node.js versions before changes are merged or released.

```mermaid
flowchart LR
    subgraph "CI Test Matrix"
        Windows["Windows"]
        macOS["macOS"]
        Linux["Linux"]
        NodeCurrent["Node.js Current"]
        NodeLTS["Node.js LTS"]
    end

    PR["Pull Request"] --> RunTests["Run All Tests"]
    RunTests --> Windows
    RunTests --> macOS
    RunTests --> Linux
    Windows --> NodeCurrent
    Windows --> NodeLTS
    macOS --> NodeCurrent
    macOS --> NodeLTS
    Linux --> NodeCurrent
    Linux --> NodeLTS
```

For more details on the CI/CD pipeline, see [CI/CD Pipeline](#6.3).

Sources: The CI/CD details are referenced from the high-level diagrams in the project overview.

## Best Practices

When working with the ASAR testing framework, follow these best practices:

1. **Isolate tests**: Ensure each test has its own isolated environment
2. **Clean up**: Always clean up temporary files and directories after tests
3. **Use utilities**: Leverage the provided utilities for file and directory comparison
4. **Descriptive names**: Use clear, descriptive test names that explain what's being tested
5. **Snapshot with care**: Only update snapshots when you're confident the changes are correct

Sources: [test/util/compareDirectories.js:1-60](), [test/util/compareFiles.js:1-36]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [.releaserc.json](.releaserc.json)
- [README.md](README.md)
- [test/util/constants.js](test/util/constants.js)

</details>



This document describes the Continuous Integration and Continuous Deployment (CI/CD) pipeline for the @electron/asar project. It covers the GitHub Actions workflows for testing and releasing the package, the semantic release process, and the integration with npm. For information about the development environment setup, see [Development Environment](#6.1), and for details on the testing framework, see [Testing Framework](#6.2).

## Overview

The @electron/asar project uses GitHub Actions for its CI/CD pipeline, with two primary workflows: a test workflow that ensures code quality and a release workflow that publishes new versions to npm. The pipeline follows modern CI/CD practices with automated testing across multiple platforms and Node.js versions, and automated semantic versioning based on commit messages.

```mermaid
flowchart TB
    subgraph "CI/CD Pipeline Overview"
        PR["Pull Request"]
        Push["Push to main branch"]
        Weekly["Weekly Schedule<br>(Wednesday 22:00 UTC)"]
        
        subgraph "Test Workflow"
            TestMatrix["Test Matrix<br>- Node.js versions<br>- Operating systems"]
        end
        
        subgraph "Release Workflow"
            TestCheck["Run Tests"]
            SemanticRelease["Semantic Release"]
            NPMPublish["Publish to npm"]
        end
        
        PR --> TestMatrix
        Weekly --> TestMatrix
        Push --> TestCheck
        TestCheck --> SemanticRelease
        SemanticRelease --> NPMPublish
    end
```

Sources: [.github/workflows/test.yml](), [.github/workflows/release.yml]()

## Test Workflow

The test workflow is the foundation of the CI/CD pipeline, ensuring that the codebase remains functional across various environments.

### Triggers

The test workflow is triggered by:
- Pull requests targeting the main branch
- A weekly schedule (Wednesday at 22:00 UTC)
- Calls from other workflows (specifically the release workflow)

### Test Matrix

The test workflow runs tests across a matrix of different environments to ensure compatibility:

```mermaid
flowchart LR
    subgraph "Test Matrix"
        subgraph "Node.js Versions"
            Node20["Node 20.19"]
            Node18["Node 18.18"]
            Node16["Node 16.20"]
        end
        
        subgraph "Operating Systems"
            macOS["macOS-latest"]
            Ubuntu["Ubuntu 22.04"]
            Windows["Windows-latest"]
        end
    end
    
    Test["yarn test"] --- Node20 & Node18 & Node16
    Test --- macOS & Ubuntu & Windows
```

Sources: [.github/workflows/test.yml:15-27]()

### Workflow Steps

```mermaid
flowchart TD
    Start["Workflow Triggered"]
    --> LinuxDeps["Install Linux Dependencies<br>(Ubuntu only)"]
    --> Checkout["Checkout Repository"]
    --> SetupNode["Setup Node.js<br>Based on matrix version"]
    --> Install["Install Dependencies<br>yarn install --frozen-lockfile"]
    --> RunTests["Run Tests<br>yarn test"]
    --> End["Complete"]
```

Sources: [.github/workflows/test.yml:29-43]()

## Release Workflow

The release workflow is responsible for publishing new versions of the package to npm when changes are pushed to the main branch.

### Triggers

The release workflow is triggered by:
- Pushes to the main branch

### Workflow Steps

```mermaid
flowchart TD
    Push["Push to main branch"]
    --> RunTests["Run Test Workflow<br>All environments must pass"]
    --> Checkout["Checkout Repository"]
    --> SetupNode["Setup Node.js 20.x"]
    --> Install["Install Dependencies"]
    --> CFA["Continuous Authentication<br>For npm publish"]
    --> Publish["Publish to npm<br>With provenance"]
```

Sources: [.github/workflows/release.yml]()

## Semantic Release Configuration

The project uses semantic-release to automate the versioning and release process based on conventional commit messages.

### Configuration

The semantic release configuration is defined in the `.releaserc.json` file and includes the following plugins:

| Plugin | Purpose |
|--------|---------|
| @semantic-release/commit-analyzer | Analyzes commit messages to determine version bump |
| @semantic-release/release-notes-generator | Generates release notes from commits |
| @continuous-auth/semantic-release-npm | Publishes to npm with Continuous Authentication |
| @semantic-release/github | Creates GitHub releases |

Sources: [.releaserc.json]()

### Release Process

```mermaid
flowchart TB
    Commits["Conventional Commits"]
    --> CommitAnalyzer["Commit Analyzer<br>Determines version"]
    --> NotesGenerator["Release Notes Generator"]
    --> NPMRelease["NPM Release<br>with Continuous Auth"]
    --> GitHubRelease["GitHub Release"]
```

Sources: [.releaserc.json:2-7]()

## Continuous Authentication and NPM Provenance

The project uses Continuous Authentication (CFA) and npm provenance to secure the publishing process and provide supply chain security.

### Continuous Authentication

Continuous Authentication allows for secure automation of npm publishing without storing long-lived credentials.

```mermaid
flowchart LR
    subgraph "Continuous Authentication"
        GHA["GitHub Actions"]
        CFA["CFA Service"]
        NPM["npm Registry"]
        
        GHA -- "1. Request token" --> CFA
        CFA -- "2. Issue short-lived token" --> GHA
        GHA -- "3. Publish with token" --> NPM
    end
```

Sources: [.github/workflows/release.yml:31-35]()

### NPM Provenance

The release workflow is configured with the `id-token: write` permission, which enables npm provenance. This feature links the published package to the GitHub Actions build that created it, enhancing supply chain security.

## Integration with GitHub Repository

The CI/CD pipeline is tightly integrated with the GitHub repository:

1. Test status is displayed as a badge in the README.md
2. Test results are shown on pull requests
3. Automated releases are created when changes are merged to main

Sources: [README.md:3-4]()

## Summary

The CI/CD pipeline for @electron/asar provides:

1. **Comprehensive Testing**: Across multiple Node.js versions and operating systems
2. **Automated Releases**: Using semantic versioning based on commit messages
3. **Supply Chain Security**: Through npm provenance and continuous authentication
4. **Quality Assurance**: By ensuring all tests pass before releases

This pipeline ensures that the @electron/asar package remains high-quality, secure, and compatible across various environments.