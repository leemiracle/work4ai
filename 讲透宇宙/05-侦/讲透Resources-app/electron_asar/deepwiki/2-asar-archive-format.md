<!-- source: DeepWiki mcp.deepwiki.com · repo electron/asar · page 2 ASAR Archive Format · fetched 2026-11-16 -->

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

