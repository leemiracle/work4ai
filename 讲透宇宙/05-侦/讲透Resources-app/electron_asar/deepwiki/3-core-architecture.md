<!-- source: DeepWiki mcp.deepwiki.com · repo electron/asar · page 3 Core Architecture · fetched 2026-11-16 -->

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

