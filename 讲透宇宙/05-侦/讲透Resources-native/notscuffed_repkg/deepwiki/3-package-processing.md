<!-- source: DeepWiki mcp.deepwiki.com · repo notscuffed/repkg · page 3 Package Processing · fetched 2026-11-16 -->

# Package Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RePKG.Application/Package/PackageReader.cs](RePKG.Application/Package/PackageReader.cs)
- [RePKG.Application/Package/PackageWriter.cs](RePKG.Application/Package/PackageWriter.cs)
- [RePKG.Core/Package/Interfaces/IPackageReader.cs](RePKG.Core/Package/Interfaces/IPackageReader.cs)
- [RePKG.Core/Package/Interfaces/IPackageWriter.cs](RePKG.Core/Package/Interfaces/IPackageWriter.cs)
- [RePKG.Tests/PkgWriterTests.cs](RePKG.Tests/PkgWriterTests.cs)
- [RePKG.Tests/TestHelper.cs](RePKG.Tests/TestHelper.cs)
- [RePKG/Command/Extract.cs](RePKG/Command/Extract.cs)
- [RePKG/Command/Info.cs](RePKG/Command/Info.cs)

</details>



## Introduction

Package Processing is a core component of RePKG that handles reading, writing, and manipulating PKG files from Wallpaper Engine. PKG files are container formats that store multiple files such as textures, scripts, and other assets in a single archive. This document explains how the Package Processing component works, including the PKG file format structure, how packages are read and written, and how they integrate with the command-line interface.

For information about processing the texture files contained within packages, see [Texture Processing](#4).

Sources: [RePKG/Command/Extract.cs:9-13](), [RePKG.Application/Package/PackageReader.cs:1-9]()

## Package File Format

The PKG file format consists of a header, an entry table listing all files in the package, and a data section containing the actual file contents.

```mermaid
graph TD
    subgraph "PKG File Structure"
        header["Header Section"] --> magic["Magic String (e.g., PKGV0005)"]
        header --> entryCount["Entry Count (32-bit integer)"]
        
        entryTable["Entry Table"] --> entry1["Entry 1"]
        entryTable --> entry2["Entry 2"]
        entryTable --> entryN["..."]
        
        entry1 --> path1["Full Path (string with length prefix)"]
        entry1 --> offset1["Offset (32-bit integer)"]
        entry1 --> length1["Length (32-bit integer)"]
        
        dataSection["Data Section"] --> data1["Entry 1 Data"]
        dataSection --> data2["Entry 2 Data"]
        dataSection --> dataN["..."]
    end
```

The header contains a magic string identifier (like "PKGV0005") and the number of entries in the package. The entry table lists metadata for each file including its path, offset in the data section, and length. The data section contains the actual file contents for each entry.

Sources: [RePKG.Application/Package/PackageReader.cs:13-34](), [RePKG.Application/Package/PackageWriter.cs:11-22]()

## Package Data Model

The package processing system uses the following core data structures:

```mermaid
classDiagram
    class Package {
        +string Magic
        +List~PackageEntry~ Entries
        +int HeaderSize
    }
    
    class PackageEntry {
        +string FullPath
        +int Offset
        +int Length
        +EntryType Type
        +byte[] Bytes
        +string Name
        +string Extension
        +string DirectoryPath
    }
    
    class IPackageReader {
        <<interface>>
        +bool ReadEntryBytes
        +Package ReadFrom(BinaryReader reader)
    }
    
    class IPackageWriter {
        <<interface>>
        +void WriteTo(BinaryWriter writer, Package package)
    }
    
    class PackageReader {
        +Package ReadFrom(BinaryReader reader)
        -ReadEntries(List~PackageEntry~ list, BinaryReader reader)
        -PopulateEntriesWithData(int dataStart, List~PackageEntry~ entries, BinaryReader reader)
    }
    
    class PackageWriter {
        +void WriteTo(BinaryWriter writer, Package package)
        -WriteEntriesHeader(ICollection~PackageEntry~ entries, BinaryWriter writer)
        -WriteBody(ICollection~PackageEntry~ entries, BinaryWriter writer)
    }
    
    Package "1" *-- "*" PackageEntry : contains
    IPackageReader <|.. PackageReader : implements
    IPackageWriter <|.. PackageWriter : implements
```

The key classes and interfaces are:

- `Package`: Represents a complete PKG file with its metadata and entries
- `PackageEntry`: Represents a single file within the package, including its path, size, and binary content
- `IPackageReader`/`PackageReader`: Handles reading PKG files from binary streams
- `IPackageWriter`/`PackageWriter`: Handles writing PKG files to binary streams

Sources: [RePKG.Core/Package/Interfaces/IPackageReader.cs:1-9](), [RePKG.Core/Package/Interfaces/IPackageWriter.cs:1-9](), [RePKG.Application/Package/PackageReader.cs:9-34](), [RePKG.Application/Package/PackageWriter.cs:9-22]()

## Reading Packages

The `PackageReader` class is responsible for parsing PKG files and converting them into `Package` objects. The reading process follows these steps:

```mermaid
sequenceDiagram
    participant Client
    participant PackageReader
    participant BinaryReader
    participant Package
    participant PackageEntry
    
    Client->>PackageReader: ReadFrom(reader)
    PackageReader->>BinaryReader: Read Magic String
    BinaryReader-->>PackageReader: Magic String
    PackageReader->>Package: Create Package with Magic
    
    PackageReader->>PackageReader: ReadEntries(package.Entries, reader)
    loop For Each Entry
        PackageReader->>BinaryReader: Read Full Path
        BinaryReader-->>PackageReader: Full Path
        PackageReader->>BinaryReader: Read Offset
        BinaryReader-->>PackageReader: Offset
        PackageReader->>BinaryReader: Read Length
        BinaryReader-->>PackageReader: Length
        PackageReader->>PackageEntry: Create Entry
        PackageReader->>Package: Add Entry
    end
    
    alt ReadEntryBytes is true
        PackageReader->>PackageReader: PopulateEntriesWithData(dataStart, entries, reader)
        loop For Each Entry
            PackageReader->>BinaryReader: Seek to Entry Offset
            PackageReader->>BinaryReader: Read Entry Bytes
            BinaryReader-->>PackageReader: Entry Bytes
            PackageReader->>PackageEntry: Set Bytes
        end
    end
    
    PackageReader-->>Client: Return Package
```

Key aspects of the implementation:
- The `ReadEntryBytes` property controls whether file contents are loaded (defaults to true)
- It calculates the header size based on the position after reading all entries
- Entry types are determined based on file extensions using `PackageEntryTypeGetter`

Sources: [RePKG.Application/Package/PackageReader.cs:13-34](), [RePKG.Application/Package/PackageReader.cs:36-52](), [RePKG.Application/Package/PackageReader.cs:54-61]()

## Writing Packages

The `PackageWriter` class handles serializing `Package` objects back to the PKG file format. The writing process involves:

```mermaid
sequenceDiagram
    participant Client
    participant PackageWriter
    participant BinaryWriter
    participant Package
    participant PackageEntry
    
    Client->>PackageWriter: WriteTo(writer, package)
    PackageWriter->>BinaryWriter: Write Magic String
    
    PackageWriter->>PackageWriter: WriteEntriesHeader(package.Entries, writer)
    PackageWriter->>BinaryWriter: Write Entry Count
    
    loop For Each Entry
        PackageWriter->>BinaryWriter: Write Full Path
        PackageWriter->>BinaryWriter: Write Offset
        PackageWriter->>BinaryWriter: Write Length
        PackageWriter->>PackageEntry: Update Offset and Length
    end
    
    PackageWriter->>PackageWriter: WriteBody(package.Entries, writer)
    loop For Each Entry
        PackageWriter->>BinaryWriter: Write Entry Bytes
    end
    
    PackageWriter-->>Client: Return
```

Important implementation details:
- Offsets for each entry are calculated sequentially based on the length of previous entries
- The writer validates that entries have all required properties set
- Entry offsets and lengths are updated during the writing process to maintain consistency

Sources: [RePKG.Application/Package/PackageWriter.cs:11-22](), [RePKG.Application/Package/PackageWriter.cs:24-51](), [RePKG.Application/Package/PackageWriter.cs:53-59]()

## Integration with RePKG Commands

The Package Processing component integrates with the primary commands in RePKG:

### Extract Command Integration

The Extract command uses the package processing system to:
1. Load packages from PKG files
2. Filter entries based on extension criteria
3. Extract entries to the filesystem
4. Optionally convert TEX files to standard image formats

```mermaid
graph TD
    subgraph "Extract Command Flow"
        cmd["Extract Command"] --> pkgFile{Is PKG file?}
        
        pkgFile -- Yes --> readPkg["Read PKG with PackageReader"]
        pkgFile -- No --> texFile{Is TEX file?}
        
        readPkg --> filter["Filter Entries (by extension)"]
        filter --> loopEntries["Process Each Entry"]
        
        loopEntries --> saveRaw["Save Raw File"]
        saveRaw --> checkTex{Is TEX file?}
        checkTex -- Yes --> convertTex["Convert to Image"]
        checkTex -- No --> next["Next Entry"]
        convertTex --> next
        next --> loopEntries
        
        texFile -- Yes --> readTex["Read and Convert TEX"]
        texFile -- No --> unsupported["Unsupported File Type"]
    end
```

The Extract command supports various options for controlling how packages are processed, including:
- Filtering entries by extension (include or exclude patterns)
- Preserving directory structure or flattening to a single directory
- Copying associated project files (project.json and preview images)

Sources: [RePKG/Command/Extract.cs:39-76](), [RePKG/Command/Extract.cs:184-220](), [RePKG/Command/Extract.cs:238-255]()

### Info Command Integration

The Info command uses package processing to:
1. Read package metadata
2. Display information about project files (project.json)
3. List package entries with optional sorting and filtering

```mermaid
graph TD
    subgraph "Info Command Flow"
        info["Info Command"] --> loadInfo["Get Project Info"]
        loadInfo --> filter["Apply Filters (title, etc.)"]
        filter --> display["Display Package Info"]
        
        display --> printEntries{Print Entries?}
        printEntries -- Yes --> readPkg["Read PKG with PackageReader"]
        printEntries -- No --> done["Done"]
        
        readPkg --> sort{Sort Entries?}
        sort -- Yes --> sortEntries["Sort by Name/Extension/Size"]
        sort -- No --> listEntries["List All Entries"]
        
        sortEntries --> listEntries
        listEntries --> done
    end
```

The Info command provides options for:
- Sorting entries by name, extension, or size
- Filtering packages based on project title
- Selecting specific project.json properties to display

Sources: [RePKG/Command/Info.cs:25-57](), [RePKG/Command/Info.cs:86-145](), [RePKG/Command/Info.cs:152-163]()

## Testing

The package processing component includes unit tests to verify functionality:

| Test | Purpose |
|------|---------|
| `TestWriteAndRead` | Verifies that a package can be written and then read back with the same contents |

The tests create test packages with known content, write them to a stream, read them back, and verify that all properties match the original data.

Sources: [RePKG.Tests/PkgWriterTests.cs:14-62]()

## Performance Considerations

When working with large packages, several performance considerations apply:

1. The `ReadEntryBytes` property of `PackageReader` can be set to `false` to avoid loading file contents into memory when only metadata is needed
2. Package entries are loaded sequentially, which minimizes memory usage but may affect performance when searching for specific files
3. When writing packages, all entry data must be available in memory, which could be a concern for very large packages

Sources: [RePKG.Application/Package/PackageReader.cs:11-34]()

---

