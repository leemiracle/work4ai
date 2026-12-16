<!-- source: DeepWiki mcp.deepwiki.com · repo Washi1337/AsmResolver · page 3 Working with PE Files · fetched 2026-11-16 -->

# Working with PE Files

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/AsmResolver.PE.File/PEFile.cs](src/AsmResolver.PE.File/PEFile.cs)
- [src/AsmResolver.PE.File/PESection.cs](src/AsmResolver.PE.File/PESection.cs)
- [src/AsmResolver.PE.File/SerializedPEFile.cs](src/AsmResolver.PE.File/SerializedPEFile.cs)
- [src/AsmResolver.PE/Builder/IPEFileBuilder.cs](src/AsmResolver.PE/Builder/IPEFileBuilder.cs)
- [src/AsmResolver.PE/Builder/ManagedPEFileBuilder.cs](src/AsmResolver.PE/Builder/ManagedPEFileBuilder.cs)
- [src/AsmResolver.PE/Builder/PEFileBuilder.cs](src/AsmResolver.PE/Builder/PEFileBuilder.cs)
- [src/AsmResolver.PE/Builder/TrampolineTableBuffer.cs](src/AsmResolver.PE/Builder/TrampolineTableBuffer.cs)
- [src/AsmResolver.PE/PEImage.cs](src/AsmResolver.PE/PEImage.cs)
- [src/AsmResolver.PE/Relocations/SerializedRelocationList.cs](src/AsmResolver.PE/Relocations/SerializedRelocationList.cs)
- [src/AsmResolver.PE/SerializedPEImage.cs](src/AsmResolver.PE/SerializedPEImage.cs)
- [src/AsmResolver/EmptyErrorListener.cs](src/AsmResolver/EmptyErrorListener.cs)
- [src/AsmResolver/ThrowErrorListener.cs](src/AsmResolver/ThrowErrorListener.cs)
- [test/AsmResolver.PE.File.Tests/PEFileTest.cs](test/AsmResolver.PE.File.Tests/PEFileTest.cs)

</details>



This page explains the fundamentals of working with Portable Executable (PE) files in AsmResolver. It covers how to read, manipulate, and write PE files at a low level using the `AsmResolver.PE.File` namespace, as well as the higher-level `PEImage` abstraction.

## What are PE Files?

Portable Executable (PE) is the standard executable file format used by Windows for EXEs, DLLs, and other executable files. The PE format organizes code, data, and resources into a structured file with headers that describe its contents and properties required for loading and execution.

AsmResolver provides a comprehensive API for working with PE files through the `PEFile` class [src/AsmResolver.PE.File/PEFile.cs:15-16](), which represents the raw structure of a PE file.

```mermaid
flowchart TD
    subgraph "PE File Structure"
        A["DosHeader"] --> B["PE Signature (0x4550)"]
        B --> C["FileHeader"]
        C --> D["OptionalHeader"]
        D --> E["Data Directories"]
        E --> F["PESection Headers"]
        F --> G["PESection 1 (.text)"]
        F --> H["PESection 2 (.data)"]
        F --> I["PESection 3 (.rsrc)"]
        F --> J["..."]
        G & H & I & J --> K["EofData (optional)"]
    end
```
Sources: [src/AsmResolver.PE.File/PEFile.cs:12-124](), [src/AsmResolver.PE.File/SerializedPEFile.cs:29-53]()

## Loading PE Files

AsmResolver provides several static factory methods for loading PE files from various sources:

| Method | Description |
|--------|-------------|
| `PEFile.FromFile(string path)` | Loads an unmapped PE file from disk [src/AsmResolver.PE.File/PEFile.cs:132-132]() |
| `PEFile.FromBytes(byte[] raw)` | Loads an unmapped PE file from a byte array [src/AsmResolver.PE.File/PEFile.cs:153-153]() |
| `PEFile.FromModuleBaseAddress(IntPtr hInstance)` | Loads a PE file from a loaded module in memory [src/AsmResolver.PE.File/PEFile.cs:170-180]() |
| `PEFile.FromStream(Stream raw)` | Loads an unmapped PE file from a stream [src/AsmResolver.PE.File/PEFile.cs:161-161]() |
| `PEFile.FromDataSource(IDataSource dataSource)` | Loads a PE file from a data source [src/AsmResolver.PE.File/PEFile.cs:189-189]() |

When loading, the `PEMappingMode` determines how offsets are interpreted. `PEMappingMode.Unmapped` treats offsets as file positions, while `PEMappingMode.Mapped` treats them as memory addresses (RVAs) [src/AsmResolver.PE.File/PEFile.cs:96-104]().

Sources: [src/AsmResolver.PE.File/PEFile.cs:127-202](), [src/AsmResolver.PE.File/SerializedPEFile.cs:23-53]()

## PE File Structure

The `PEFile` class provides access to the main components of the file format.

```mermaid
classDiagram
    class PEFile {
        +DosHeader DosHeader
        +FileHeader FileHeader
        +OptionalHeader OptionalHeader
        +IList~PESection~ Sections
        +ISegment? ExtraSectionData
        +ISegment? EofData
        +PEMappingMode MappingMode
        +RvaToFileOffset(uint rva)
        +FileOffsetToRva(ulong fileOffset)
    }
    class PESection {
        +Utf8String Name
        +SectionFlags Characteristics
        +ISegment? Contents
        +uint Rva
        +ulong Offset
        +bool IsContentCode
        +bool IsContentInitializedData
    }
    PEFile *-- DosHeader : [src/AsmResolver.PE.File/PEFile.cs:58-62]()
    PEFile *-- FileHeader : [src/AsmResolver.PE.File/PEFile.cs:67-71]()
    PEFile *-- OptionalHeader : [src/AsmResolver.PE.File/PEFile.cs:76-80]()
    PEFile *-- PESection : [src/AsmResolver.PE.File/PEFile.cs:85-93]()
```
Sources: [src/AsmResolver.PE.File/PEFile.cs:15-124](), [src/AsmResolver.PE.File/PESection.cs:10-121]()

### Headers and Sections
- **Headers**: Access to `DosHeader`, `FileHeader` (COFF), and `OptionalHeader` allows low-level modification of entry points, image bases, and machine types [src/AsmResolver.PE.File/PEFile.cs:58-80]().
- **Sections**: The `Sections` collection contains `PESection` objects. Each section has `Characteristics` (flags like `ContentCode` or `MemoryRead`) and `Contents` (the actual data segment) [src/AsmResolver.PE.File/PESection.cs:89-181]().

For details, see [PE File Structure](#3.1).

## Address Conversion and Data Access

`PEFile` implements `IOffsetConverter`, providing methods to translate between Relative Virtual Addresses (RVA) and File Offsets [src/AsmResolver.PE.File/PEFile.cs:15]().

- `RvaToFileOffset(uint rva)`: Calculates the physical file position for a given memory RVA [test/AsmResolver.PE.File.Tests/PEFileTest.cs:21-25]().
- `FileOffsetToRva(ulong fileOffset)`: Calculates the RVA for a physical file position [test/AsmResolver.PE.File.Tests/PEFileTest.cs:35-39]().
- `CreateDataDirectoryReader(DataDirectory directory)`: Creates a `BinaryStreamReader` specifically for a data directory entry [src/AsmResolver.PE/SerializedPEImage.cs:68-68]().

Sources: [src/AsmResolver.PE.File/PEFile.cs:15-16](), [test/AsmResolver.PE.File.Tests/PEFileTest.cs:21-46]()

## Higher-Level Abstraction: PEImage

While `PEFile` is a literal model of the file on disk, `PEImage` provides a semantic view of the PE file [src/AsmResolver.PE/PEImage.cs:23](). It parses data directories into mutable object models for:
- Imports (`ImportedModule`) [src/AsmResolver.PE/SerializedPEImage.cs:56-62]()
- Exports (`ExportDirectory`) [src/AsmResolver.PE/SerializedPEImage.cs:65-72]()
- Resources (`ResourceDirectory`) [src/AsmResolver.PE/SerializedPEImage.cs:75-82]()
- Relocations (`BaseRelocation`) [src/AsmResolver.PE/SerializedPEImage.cs:100-106]()
- .NET Metadata (`DotNetDirectory`) [src/AsmResolver.PE/SerializedPEImage.cs:109-116]()

For details, see [PE Images](#3.2).

## Building and Writing PE Files

To write a modified `PEImage` back to a `PEFile`, AsmResolver uses the `IPEFileBuilder` interface [src/AsmResolver.PE/Builder/IPEFileBuilder.cs:8]().

- **ManagedPEFileBuilder**: Specifically designed for .NET assemblies. It constructs standard sections like `.text`, `.sdata`, `.rsrc`, and `.reloc`, and handles CLR-specific requirements like the `_CorExeMain` import [src/AsmResolver.PE/Builder/ManagedPEFileBuilder.cs:43-96]().
- **UpdateHeaders()**: `PEFile` provides an `UpdateHeaders()` method to recalculate header fields (like `SizeOfImage` or `SizeOfHeaders`) based on the current sections before writing [src/AsmResolver.PE.File/PEFile.cs:125-125]().

```csharp
// Example: Adding a section and writing
var peFile = PEFile.FromBytes(data);
peFile.Sections.Add(new PESection(".test", SectionFlags.ContentInitializedData, new DataSegment(new byte[] { 1, 2, 3, 4 })));
peFile.UpdateHeaders();
peFile.Write("output.exe");
```

Sources: [src/AsmResolver.PE/Builder/ManagedPEFileBuilder.cs:15-42](), [src/AsmResolver.PE/Builder/PEFileBuilder.cs:28-41](), [test/AsmResolver.PE.File.Tests/PEFileTest.cs:58-90]()

## Low-Level Metadata Access

For .NET files, the `DotNetDirectory` within a `PEImage` provides access to the metadata tables. This allows for direct manipulation of the `TablesStream`, `MetadataTable`, and individual `MetadataToken` entries without the overhead of the full `DotNet` object model.

For details, see [Metadata Tables](#3.3).

---
**Child Pages:**
- [PE File Structure](#3.1)
- [PE Images](#3.2)
- [Metadata Tables](#3.3)

---

